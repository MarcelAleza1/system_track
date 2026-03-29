import { useEffect, useRef } from 'react'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'

// Fix for default markers
delete L.Icon.Default.prototype._getIconUrl
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png',
})

export default function Map({ searchResults, antennas }) {
  const mapRef = useRef(null)
  const mapInstanceRef = useRef(null)
  const markersRef = useRef({})
  const TOGO_CENTER = [8.6195, 0.8248]

  useEffect(() => {
    if (!mapRef.current) return

    // Initialize map
    if (!mapInstanceRef.current) {
      mapInstanceRef.current = L.map(mapRef.current).setView(TOGO_CENTER, 7)
      L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png', {
        maxZoom: 19,
        attribution: '© OpenStreetMap contributors © CARTO'
      }).addTo(mapInstanceRef.current)
    }

    // Clear previous markers
    Object.values(markersRef.current).forEach(marker => {
      mapInstanceRef.current.removeLayer(marker)
    })
    markersRef.current = {}

    // Add antenna markers (red)
    if (antennas && antennas.length > 0) {
      antennas.forEach((antenna) => {
        if (Number.isFinite(antenna.latitude) && Number.isFinite(antenna.longitude)) {
          const marker = L.circleMarker(
            [antenna.latitude, antenna.longitude],
            {
              radius: 8,
              fillColor: '#ff0000',
              color: '#000',
              weight: 2,
              opacity: 1,
              fillOpacity: 0.8
            }
          ).bindPopup(`<b>${antenna.name}</b><br>${antenna.carrier}`)
          marker.addTo(mapInstanceRef.current)
          markersRef.current[`antenna-${antenna.id}`] = marker
        }
      })
    }

    // Add subscriber location (blue)
    if (searchResults?.current_location) {
      const loc = searchResults.current_location
      const marker = L.marker(
        [loc.latitude, loc.longitude],
        {
          icon: L.icon({
            iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-blue.png',
            shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/0.7.7/images/marker-shadow.png',
            iconSize: [25, 41],
            iconAnchor: [12, 41],
            popupAnchor: [1, -34],
            shadowSize: [41, 41]
          })
        }
      ).bindPopup(
        `<b>${searchResults.subscriber.name}</b><br>
         Phone: ${searchResults.subscriber.phone_number}<br>
         Carrier: ${searchResults.subscriber.carrier}`
      )
      marker.addTo(mapInstanceRef.current)
      markersRef.current['subscriber'] = marker

      // Center map on subscriber
      mapInstanceRef.current.setView([loc.latitude, loc.longitude], 16)
    } else {
      mapInstanceRef.current.setView(TOGO_CENTER, 7)
    }
  }, [searchResults, antennas])

  return (
    <div
      ref={mapRef}
      style={{ width: '100%', height: '600px', borderRadius: '8px' }}
      className="shadow-lg"
    />
  )
}
