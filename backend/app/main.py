from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine, Base
from app.routes import auth, subscribers, locations, kmz
from app.models import User, Antenna, Subscriber, Location, KMZFile

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Geolocation Tracking System",
    description="Real-time geolocation system for telephone network subscribers",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(auth.router)
app.include_router(subscribers.router)
app.include_router(locations.router)
app.include_router(kmz.router)

@app.get("/health")
async def health_check():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
