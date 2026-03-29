#!/usr/bin/env python3
"""
Script pour initialiser la base de données avec des données de test
"""
import os
import sys
import random
from datetime import datetime, timedelta

# Add parent directory to path
sys.path.insert(0, os.path.dirname(__file__))

from app.models import Base, User, Antenna, Subscriber, Location
from app.auth import hash_password
from app.config import settings
from app.database import engine, SessionLocal

def init_db():
    """Initialiser les tables"""
    print(f"🔌 Connexion DB: {settings.database_url}")

    # Create tables
    Base.metadata.create_all(bind=engine)
    print("✅ Tables créées avec succès")

def seed_data():
    """Ajouter des données de test"""
    db = SessionLocal()

    try:
        # Créer un utilisateur admin
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            admin = User(
                username="admin",
                email="admin@example.com",
                password_hash=hash_password("admin123"),
                role="admin"
            )
            db.add(admin)
            db.commit()
            db.refresh(admin)
            print("✅ Admin créé: admin/admin123")
        else:
            print("ℹ️ Admin déjà présent: admin/admin123")

        # Créer des antennes au Togo
        antennas_data = [
            ("Lome Centre", 6.1319, 1.2228, "TogoCell", "4G/5G"),
            ("Lome Port", 6.1375, 1.2826, "Moov", "4G"),
            ("Kara Hub", 9.5511, 1.1867, "TogoCell", "4G"),
            ("Sokode Node", 8.9833, 1.1333, "Moov", "3G/4G"),
            ("Atakpame Relay", 7.5333, 1.1333, "TogoCell", "4G"),
        ]

        antennas = []
        for name, lat, lon, carrier, freq in antennas_data:
            antenna = db.query(Antenna).filter(Antenna.name == name).first()
            if not antenna:
                antenna = Antenna(
                    name=name,
                    carrier=carrier,
                    latitude=lat,
                    longitude=lon,
                    coverage_radius=random.randint(3000, 7000),
                    frequency=freq
                )
                db.add(antenna)
            antennas.append((antenna, lat, lon))

        db.commit()
        print(f"✅ {len(antennas)} antennes créées")

        # Créer des abonnés avec localisations simulées
        phones = [
            "+22890123456",
            "+22891112233",
            "+22892223344",
            "+22893334455",
            "+22894445566"
        ]

        subscribers = []
        for phone in phones:
            subscriber = db.query(Subscriber).filter(Subscriber.phone_number == phone).first()
            if not subscriber:
                subscriber = Subscriber(
                    phone_number=phone,
                    name=f"Abonne {phone[-4:]}",
                    carrier=random.choice(["TogoCell", "Moov"]),
                    owner_id=admin.id
                )
                db.add(subscriber)
            subscribers.append(subscriber)

        db.commit()
        print(f"✅ {len(subscribers)} abonnés créés")

        # Créer des localisations pour chaque abonné
        for subscriber in subscribers:
            # Générer 10 positions aléatoires autour du Togo
            for i in range(10):
                antenna = random.choice([a[0] for a in antennas])
                base_lat = antenna.latitude if antenna.latitude is not None else 8.6195
                base_lon = antenna.longitude if antenna.longitude is not None else 0.8248

                # Ajouter du bruit autour des coordonnées de l'antenne
                lat = base_lat + random.uniform(-0.01, 0.01)
                lon = base_lon + random.uniform(-0.01, 0.01)

                location = Location(
                    subscriber_id=subscriber.id,
                    antenna_id=antenna.id,
                    user_id=admin.id,
                    latitude=lat,
                    longitude=lon,
                    accuracy=random.randint(5, 50),
                    timestamp=datetime.utcnow() - timedelta(hours=random.randint(0, 24))
                )
                db.add(location)

        db.commit()
        print(f"✅ Localisations créées pour tous les abonnés")

    except Exception as e:
        print(f"❌ Erreur: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    print("🔧 Initialisation de la base de données...")
    init_db()
    seed_data()
    print("\n✅ Base de données initialisée avec succès!")
    print("\n📝 Données de test:")
    print("   - Admin: admin / admin123")
    print("   - Numéros de test: +22890123456, +22891112233, +22892223344, +22893334455, +22894445566")
