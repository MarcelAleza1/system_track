import csv
import io
import zipfile
import xml.etree.ElementTree as ET

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import Antenna, KMZFile, User


router = APIRouter(prefix="/api/kmz", tags=["kmz"])


TOGO_DEMO_SITES = [
    {"name": "Lome Centre", "latitude": 6.1319, "longitude": 1.2228, "carrier": "TogoCell", "frequency": "4G/5G"},
    {"name": "Lome Port", "latitude": 6.1375, "longitude": 1.2826, "carrier": "Moov", "frequency": "4G"},
    {"name": "Kara Hub", "latitude": 9.5511, "longitude": 1.1867, "carrier": "TogoCell", "frequency": "4G"},
    {"name": "Sokode Node", "latitude": 8.9833, "longitude": 1.1333, "carrier": "Moov", "frequency": "3G/4G"},
    {"name": "Atakpame Relay", "latitude": 7.5333, "longitude": 1.1333, "carrier": "TogoCell", "frequency": "4G"},
    {"name": "Dapaong North", "latitude": 10.8639, "longitude": 0.2050, "carrier": "Moov", "frequency": "3G/4G"},
]


def _parse_kmz_sites(file_bytes: bytes) -> list[dict]:
    try:
        with zipfile.ZipFile(io.BytesIO(file_bytes)) as zf:
            kml_names = [name for name in zf.namelist() if name.lower().endswith(".kml")]
            if not kml_names:
                raise HTTPException(status_code=400, detail="Aucun fichier KML trouve dans le KMZ")

            kml_content = zf.read(kml_names[0])
    except zipfile.BadZipFile as exc:
        raise HTTPException(status_code=400, detail="Fichier KMZ invalide") from exc

    root = ET.fromstring(kml_content)
    ns = {"kml": "http://www.opengis.net/kml/2.2"}
    placemarks = root.findall(".//kml:Placemark", ns)

    sites: list[dict] = []
    for idx, placemark in enumerate(placemarks, start=1):
        name_node = placemark.find("kml:name", ns)
        coord_node = placemark.find(".//kml:Point/kml:coordinates", ns)
        if coord_node is None or not coord_node.text:
            continue

        raw = coord_node.text.strip().split(",")
        if len(raw) < 2:
            continue

        try:
            longitude = float(raw[0])
            latitude = float(raw[1])
        except ValueError:
            continue

        sites.append(
            {
                "name": (name_node.text.strip() if name_node is not None and name_node.text else f"Site {idx}"),
                "latitude": latitude,
                "longitude": longitude,
                "carrier": "KMZ Import",
                "frequency": "N/A",
            }
        )

    return sites


@router.post("/upload")
async def upload_kmz(
    file: UploadFile = File(...),
    description: str = Form(default=""),
    import_as_antennas: bool = Form(default=True),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not file.filename.lower().endswith(".kmz"):
        raise HTTPException(status_code=400, detail="Le fichier doit etre au format .kmz")

    content = await file.read()
    sites = _parse_kmz_sites(content)
    if not sites:
        raise HTTPException(status_code=400, detail="Aucun point geographique valide trouve")

    record = KMZFile(
        filename=file.filename,
        description=description,
        geom_data={"sites": sites, "count": len(sites)},
        uploaded_by=current_user.id,
    )
    db.add(record)

    imported = 0
    if import_as_antennas:
        for site in sites:
            db.add(
                Antenna(
                    name=site["name"],
                    carrier=site.get("carrier", "KMZ Import"),
                    latitude=site["latitude"],
                    longitude=site["longitude"],
                    coverage_radius=5000,
                    frequency=site.get("frequency", "N/A"),
                )
            )
            imported += 1

    db.commit()

    return {
        "filename": file.filename,
        "saved_points": len(sites),
        "imported_antennas": imported,
    }


@router.get("/demo-sites")
async def get_demo_sites(current_user: User = Depends(get_current_user)):
    return {"country": "Togo", "sites": TOGO_DEMO_SITES}


@router.post("/import-demo")
async def import_demo_sites(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    imported = 0
    for site in TOGO_DEMO_SITES:
        exists = db.query(Antenna).filter(Antenna.name == site["name"]).first()
        if exists:
            continue
        db.add(
            Antenna(
                name=site["name"],
                carrier=site["carrier"],
                latitude=site["latitude"],
                longitude=site["longitude"],
                coverage_radius=5000,
                frequency=site["frequency"],
            )
        )
        imported += 1

    db.commit()
    return {"imported": imported}


@router.get("/demo-sites.csv")
async def download_demo_sites_csv(current_user: User = Depends(get_current_user)):
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["name", "latitude", "longitude", "carrier", "frequency"])
    for site in TOGO_DEMO_SITES:
        writer.writerow([site["name"], site["latitude"], site["longitude"], site["carrier"], site["frequency"]])

    data = io.BytesIO(buffer.getvalue().encode("utf-8"))
    headers = {"Content-Disposition": "attachment; filename=togo_demo_sites.csv"}
    return StreamingResponse(data, media_type="text/csv", headers=headers)


@router.get("/demo-sites.kmz")
async def download_demo_sites_kmz(current_user: User = Depends(get_current_user)):
    kml_points = []
    for site in TOGO_DEMO_SITES:
        kml_points.append(
            f"""
            <Placemark>
              <name>{site['name']}</name>
              <description>{site['carrier']} - {site['frequency']}</description>
              <Point><coordinates>{site['longitude']},{site['latitude']},0</coordinates></Point>
            </Placemark>
            """
        )

    kml = f"""<?xml version=\"1.0\" encoding=\"UTF-8\"?>
    <kml xmlns=\"http://www.opengis.net/kml/2.2\">
      <Document>
        <name>Togo Demo Sites</name>
        {''.join(kml_points)}
      </Document>
    </kml>
    """

    kmz_buffer = io.BytesIO()
    with zipfile.ZipFile(kmz_buffer, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("doc.kml", kml)

    kmz_buffer.seek(0)
    headers = {"Content-Disposition": "attachment; filename=togo_demo_sites.kmz"}
    return StreamingResponse(kmz_buffer, media_type="application/vnd.google-earth.kmz", headers=headers)