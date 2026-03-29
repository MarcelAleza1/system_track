# API Documentation rapide

## Base URL
```
http://localhost:8000
```

## Authentication
Tous les endpoints sauf `/auth/*` nécessitent un Bearer token JWT:

```html
Authorization: Bearer <access_token>
```

---

## 🔐 Auth Endpoints

### Register
```http
POST /api/auth/register
Content-Type: application/json

{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "securepassword123"
}

Response: 200
{
  "id": "uuid",
  "username": "john_doe",
  "email": "john@example.com",
  "role": "viewer",
  "created_at": "2024-03-29T..."
}
```

### Login
```http
POST /api/auth/login
Content-Type: application/json

{
  "username": "john_doe",
  "password": "securepassword123"
}

Response: 200
{
  "access_token": "eyJhbGc...",
  "token_type": "bearer",
  "user_id": "uuid"
}
```

---

## 👤 Subscriber Endpoints

### Search by Phone
```http
GET /api/subscribers/search?phone=+33612345678
Authorization: Bearer <token>

Response: 200
{
  "subscriber": {
    "id": "uuid",
    "phone_number": "+33612345678",
    "name": "User 5678",
    "carrier": "Orange",
    "created_at": "2024-03-29T..."
  },
  "current_location": {
    "id": "uuid",
    "subscriber_id": "uuid",
    "antenna_id": "uuid",
    "latitude": 48.8566,
    "longitude": 2.3522,
    "accuracy": 25,
    "timestamp": "2024-03-29T..."
  },
  "antenna": {
    "id": "uuid",
    "name": "Tour Eiffel",
    "carrier": "Orange",
    "latitude": 48.8584,
    "longitude": 2.2945,
    "coverage_radius": 5000,
    "frequency": "2G/3G/4G"
  },
  "location_history": [
    {
      "id": "uuid",
      "subscriber_id": "uuid",
      "antenna_id": "uuid",
      "latitude": 48.8566,
      "longitude": 2.3522,
      "accuracy": 25,
      "timestamp": "2024-03-29T..."
    },
    ...
  ]
}
```

### List Subscribers
```http
GET /api/subscribers/
Authorization: Bearer <token>

Response: 200
[
  {
    "id": "uuid",
    "phone_number": "+33612345678",
    "name": "User 5678",
    "carrier": "Orange",
    "created_at": "2024-03-29T..."
  },
  ...
]
```

### Get Recent Locations
```http
GET /api/subscribers/{subscriber_id}/locations/recent?hours=24
Authorization: Bearer <token>

Response: 200
[
  {
    "id": "uuid",
    "subscriber_id": "uuid",
    "antenna_id": "uuid",
    "latitude": 48.8566,
    "longitude": 2.3522,
    "accuracy": 25,
    "timestamp": "2024-03-29T..."
  },
  ...
]
```

---

## 📡 Antenna Endpoints

### List Antennas
```http
GET /api/antennas
Authorization: Bearer <token>

Response: 200
[
  {
    "id": "uuid",
    "name": "Tour Eiffel",
    "carrier": "Orange",
    "latitude": 48.8584,
    "longitude": 2.2945,
    "coverage_radius": 5000,
    "frequency": "2G/3G/4G"
  },
  ...
]
```

### Create Antenna
```http
POST /api/antennas
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "New Tower",
  "carrier": "SFR",
  "latitude": 48.9000,
  "longitude": 2.4000,
  "coverage_radius": 6000,
  "frequency": "4G/5G"
}

Response: 201
{
  "id": "uuid",
  "name": "New Tower",
  "carrier": "SFR",
  "latitude": 48.9000,
  "longitude": 2.4000,
  "coverage_radius": 6000,
  "frequency": "4G/5G"
}
```

---

## 📍 Location Endpoints

### Create Location
```http
POST /api/locations
Authorization: Bearer <token>
Content-Type: application/json

{
  "subscriber_id": "uuid",
  "antenna_id": "uuid",
  "latitude": 48.8566,
  "longitude": 2.3522,
  "accuracy": 25
}

Response: 201
{
  "id": "uuid",
  "subscriber_id": "uuid",
  "antenna_id": "uuid",
  "latitude": 48.8566,
  "longitude": 2.3522,
  "accuracy": 25,
  "timestamp": "2024-03-29T..."
}
```

### Get Current Location Stream
```http
GET /api/subscribers/{subscriber_id}/location-stream
Authorization: Bearer <token>

Response: 200
{
  "id": "uuid",
  "subscriber_id": "uuid",
  "antenna_id": "uuid",
  "latitude": 48.8566,
  "longitude": 2.3522,
  "accuracy": 25,
  "timestamp": "2024-03-29T..."
}
```

---

## 🔍 Common Query Parameters

- `phone`: Numéro de téléphone (format: +33...)
- `hours`: Nombre d'heures pour l'historique (défaut: 24)
- `limit`: Nombre de résultats (défaut: 50)
- `offset`: Pagination offset (défaut: 0)

---

## ❌ Error Responses

### 401 Unauthorized
```json
{
  "detail": "Invalid or missing token"
}
```

### 403 Forbidden
```json
{
  "detail": "Insufficient permissions"
}
```

### 404 Not Found
```json
{
  "detail": "Subscriber not found"
}
```

### 400 Bad Request
```json
{
  "detail": "Invalid request parameters"
}
```

### 500 Server Error
```json
{
  "detail": "Internal server error"
}
```

---

## 🧪 Test avec cURL

```bash
# Register
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"test","email":"test@example.com","password":"pass123"}'

# Login
TOKEN=$(curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}' | jq -r '.access_token')

# Search subscriber
curl -X GET "http://localhost:8000/api/subscribers/search?phone=%2B33612345678" \
  -H "Authorization: Bearer $TOKEN"

# List antennas
curl -X GET http://localhost:8000/api/antennas \
  -H "Authorization: Bearer $TOKEN"
```

---

## 📚 OpenAPI Documentation

Interactive API docs disponibles à:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
