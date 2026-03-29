# Documentation - Extensibilité et Déploiement

## 🔧 Ajouter de nouvelles fonctionnalités

### 1. Upload de fichiers KMZ

Implémentation pour charger des fichiers KMZ contenant les zones de couverture réseau:

```python
# backend/app/routes/kmz.py
from fastapi import APIRouter, UploadFile, File
import geopandas as gpd
import tempfile
import os

router = APIRouter(prefix="/api/kmz", tags=["kmz"])

@router.post("/upload")
async def upload_kmz(file: UploadFile = File(...)):
    """Upload et parse un fichier KMZ"""
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        content = await file.read()
        tmp.write(content)
        tmp.flush()

        # Renommer en .zip pour les traiter
        kmz_path = tmp.name + ".zip"
        os.rename(tmp.name, kmz_path)

        # Charger avec GeoPandas
        gdf = gpd.read_file(kmz_path, driver='KML')

        # Traiter et sauvegarder...
        os.remove(kmz_path)

    return {"status": "success", "features": len(gdf)}
```

### 2. WebSocket pour mises à jour temps réel

```python
# backend/app/routes/websocket.py
from fastapi import WebSocket

@app.websocket("/ws/location/{subscriber_id}")
async def websocket_location_stream(websocket: WebSocket, subscriber_id: str):
    await websocket.accept()
    try:
        while True:
            # Récupérer la position actuelle
            location = db.query(Location).filter(...).first()
            await websocket.send_json({
                "latitude": location.latitude,
                "longitude": location.longitude,
                "timestamp": location.timestamp.isoformat()
            })
            await asyncio.sleep(5)  # Update every 5 seconds
    except WebSocketDisconnect:
        pass
```

### 3. Notifications en temps réel

Pour alerter quand un abonné se déplace:

```javascript
// frontend/src/hooks/useLocationTracking.js
import { useEffect, useState } from 'react'

export function useLocationTracking(subscriberId) {
  const [location, setLocation] = useState(null)

  useEffect(() => {
    const ws = new WebSocket(`ws://localhost:8000/ws/location/${subscriberId}`)

    ws.onmessage = (event) => {
      setLocation(JSON.parse(event.data))
    }

    return () => ws.close()
  }, [subscriberId])

  return location
}
```

### 4. Export de rapports (CSV, PDF)

```python
@router.get("/reports/{subscriber_id}/export")
async def export_report(subscriber_id: str, format: str = "csv"):
    """Exporte l'historique en CSV ou PDF"""
    locations = db.query(Location).filter(...).all()

    if format == "csv":
        import csv
        from io import StringIO

        output = StringIO()
        writer = csv.writer(output)
        writer.writerow(["Timestamp", "Latitude", "Longitude", "Antenna"])

        for loc in locations:
            writer.writerow([loc.timestamp, loc.latitude, loc.longitude, loc.antenna_id])

        return StreamingResponse(
            iter([output.getvalue()]),
            media_type="text/csv"
        )
```

### 5. Visualisation d'itinéraire sur la carte

```javascript
// frontend/src/components/RouteVisualization.jsx
import { useEffect } from 'react'
import L from 'leaflet'

export function RouteVisualization({ locations, mapRef }) {
  useEffect(() => {
    if (!locations || locations.length < 2) return

    const latlngs = locations.map(loc => [loc.latitude, loc.longitude])

    // Polyline pour montrer le trajet
    const polyline = L.polyline(latlngs, {
      color: 'blue',
      weight: 2,
      opacity: 0.7
    }).addTo(mapRef.current)

    // Fit to bounds
    mapRef.current.fitBounds(polyline.getBounds())
  }, [locations])
}
```

### 6. Système de rôles et permissions

```python
# backend/app/security.py
from enum import Enum

class Permission(str, Enum):
    VIEW_ALL = "view_all"
    VIEW_OWNED = "view_owned"
    EDIT = "edit"
    DELETE = "delete"
    ADMIN = "admin"

ROLE_PERMISSIONS = {
    "admin": [Permission.VIEW_ALL, Permission.EDIT, Permission.DELETE, Permission.ADMIN],
    "operator": [Permission.VIEW_ALL, Permission.EDIT],
    "viewer": [Permission.VIEW_OWNED]
}

def check_permission(current_user: User, permission: Permission):
    user_permissions = ROLE_PERMISSIONS.get(current_user.role, [])
    if permission not in user_permissions:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
```

## 🚀 Déploiement en production

### Avec Docker sur un serveur

```bash
# Sur un VPS / serveur Linux

# 1. Cloner le project
git clone <repo> system_track
cd system_track

# 2. Configurer les variables d'environnement
cat > .env << EOF
DATABASE_URL=postgresql://admin:securepassword@postgres:5432/track_db
JWT_SECRET=use-a-very-long-random-string-here
ENVIRONMENT=production
EOF

# 3. Modifier le docker-compose pour la production
# - Ajouter un reverse proxy (Nginx)
# - Configurer HTTPS/SSL
# - Configuration de base de données persistante

# 4. Déployer
docker-compose -f docker-compose.yml up -d

# 5. Setup Nginx reverse proxy
```

### Nginx configuration exemple:

```nginx
server {
    listen 80;
    server_name tracking.example.com;

    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl;
    server_name tracking.example.com;

    ssl_certificate /etc/letsencrypt/live/tracking.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/tracking.example.com/privkey.pem;

    location / {
        proxy_pass http://frontend:5173;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }

    location /api {
        proxy_pass http://backend:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 🧪 Tests

```bash
# Backend tests
cd backend
pip install pytest pytest-asyncio httpx

# Créer tests/test_auth.py
```

## 📊 Monitoring

```yaml
# docker-compose.yml - Ajouter Prometheus/Grafana

prometheus:
  image: prom/prometheus
  ports:
    - "9090:9090"
  volumes:
    - ./prometheus.yml:/etc/prometheus/prometheus.yml

grafana:
  image: grafana/grafana
  ports:
    - "3000:3000"
```

## 🔐 Sécurité - Checklist

- [ ] Changer tous les mots de passe par défaut
- [ ] Générer une clé JWT sécurisée
- [ ] Mettre en place HTTPS/SSL
- [ ] Configurer CORS correctement
- [ ] Ajouter rate limiting
- [ ] Mettre en place des logs d'audit
- [ ] Chiffrer les données sensibles
- [ ] Valider toutes les entrées utilisateur
- [ ] Ajouter des headers de sécurité HTTP
- [ ] Effectuer des audits de sécurité réguliers

## 📈 Scaling

Pour une utilisation à grande échelle:

1. **Base de données**: Ajouter des replicas PostgreSQL avec replication
2. **Cache**: Redis pour cacher les requêtes fréquentes
3. **Message Queue**: Celery + RabbitMQ pour les tâches asynchrones
4. **CDN**: CloudFlare ou similaire pour les assets
5. **Load Balancing**: Nginx, HAProxy ou cloud load balancer

## 🛠️ Troubleshooting

### PostGIS not working
```sql
-- Manuellement dans PostgreSQL
CREATE EXTENSION IF NOT EXISTS postgis;
SELECT PostGIS_version();
```

### Problèmes de connexion websocket
- Vérifier CORS
- Vérifier que le backend est en production mode
- Vérifier les proxy configurations

### Lenteurs de requête
```sql
-- Analyser les requêtes lentes
EXPLAIN ANALYZE SELECT * FROM locations WHERE subscriber_id = '...';

-- Ajouter des index
CREATE INDEX idx_subscriber_timestamp ON locations(subscriber_id, timestamp DESC);
```
