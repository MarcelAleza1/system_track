# Real-time Geolocation Tracking System

Système complet de géolocalisation en temps réel pour les abonnés d'un réseau téléphonique.

## Architecture

- **Frontend**: Vite + React + Leaflet + Tailwind CSS
- **Backend**: FastAPI + PostgreSQL + PostGIS
- **Authentication**: JWT avec rôles (Admin, Operator, Viewer)
- **Database**: PostgreSQL avec PostGIS pour les données géospatiales

## Prérequis

- Docker et Docker Compose
- ou Python 3.11+ et Node.js 18+

## Installation & Démarrage rapide

### Option 1: Avec Docker (Recommandé)

```bash
# Clone le projet et navigue dans le répertoire
cd system_track

# Démarrer les services
docker-compose up -d

# Initialiser la base de données
docker-compose exec backend python init_db.py

# Accéder à l'application
# Frontend: http://localhost:5173
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Option 2: Installation locale

#### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # ou `venv\Scripts\activate` sur Windows

pip install -r requirements.txt

# Démarrer PostgreSQL localement puis:
python init_db.py

uvicorn app.main:app --reload
```

#### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Utilisation

### 1. Créer un compte
- Accédez à http://localhost:5173/register
- Créez un compte utilisateur

### 2. Se connecter
- Utilisez les identifiants créés
- Ou utilisez: `admin` / `admin123`

### 3. Rechercher un abonné
- Entrez un numéro de téléphone (ex: +33612345678)
- Consultez la position actuelle sur la carte
- Visualisez l'historique des positions

## Données de test

Par défaut, l'initialisation crée:
- 1 utilisateur admin
- 5 antennes à Paris
- 5 abonnés avec historique de positions

### Admin credentials
- Username: `admin`
- Password: `admin123`

### Numéros de test
- Numéros de test: +22890123456, +22891112233, +22892223344, +22893334455, +22894445566
## API Endpoints

### Authentication
- `POST /api/auth/register` - Créer un compte
- `POST /api/auth/login` - Se connecter

### Subscribers
- `GET /api/subscribers/` - Lister les abonnés
- `GET /api/subscribers/search?phone=+33612345678` - Chercher un abonné
- `GET /api/subscribers/{id}/locations/recent?hours=24` - Sessions récentes

### Locations & Antennas
- `GET /api/antennas` - Lister les antennes
- `POST /api/antennas` - Ajouter une antenne
- `POST /api/locations` - Enregistrer une position

## Structure du projet

```
system_track/
├── backend/
│   ├── app/
│   │   ├── models.py          # Modèles SQLAlchemy
│   │   ├── schemas.py         # Schemas Pydantic
│   │   ├── auth.py            # Authentification JWT
│   │   ├── config.py          # Configuration
│   │   ├── database.py        # Database setup
│   │   ├── main.py            # Application FastAPI
│   │   └── routes/
│   │       ├── auth.py        # Routes authentification
│   │       ├── subscribers.py # Routes abonnés
│   │       └── locations.py   # Routes positions/antennes
│   ├── init_db.py             # Script d'initialisation
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Login.jsx
│   │   │   ├── Register.jsx
│   │   │   ├── Dashboard.jsx
│   │   │   └── Map.jsx
│   │   ├── store.js           # Zustand store (state management)
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

## Fonctionnalités

✅ Recherche par numéro de téléphone
✅ Affichage temps réel sur carte Leaflet
✅ Historique des positions
✅ Localisation des antennes
✅ Authentification JWT avec rôles
✅ Support géospatial (PostGIS)
✅ Interface responsive (Tailwind CSS)

## Développement

### Hot reload
- Frontend: Le hot reload est activé par défaut avec Vite
- Backend: Uvicorn se recharge automatiquement avec `--reload`

### Logs
```bash
docker-compose logs -f backend
docker-compose logs -f frontend
```

## Troubleshooting

### PostgreSQL ne démarre pas
```bash
# Clea le volume PostgreSQL
docker volume rm system_track_postgres_data
docker-compose up -d
```

### Port 5173 ou 8000 déjà utilisé
```bash
# Modifier les ports dans docker-compose.yml
# ou passer les services respectifs
```

## Variables d'environnement

Créez un fichier `.env` dans le répository root:

```env
DATABASE_URL=postgresql://admin:admin123@postgres:5432/track_db
JWT_SECRET=your-secret-key-change-in-production
```

## License

MIT
