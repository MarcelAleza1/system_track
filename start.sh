#!/bin/bash
# Script de démarrage rapide

echo "🚀 Démarrage du Geolocation Tracking System..."
echo ""

# Vérifier Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker n'est pas installé. Veuillez installer Docker et Docker Compose."
    exit 1
fi

# Vérifier Docker Compose
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose n'est pas installé."
    exit 1
fi

echo "✅ Docker et Docker Compose détectés"
echo ""

# Démarrer les services
echo "📦 Démarrage des services..."
docker-compose up -d

# Attendre que PostgreSQL soit prêt
echo "⏳ Attente du démarrage de PostgreSQL..."
sleep 10

# Initialiser la base de données
echo "🔧 Initialisation de la base de données..."
docker-compose exec -T backend python init_db.py

echo ""
echo "✅ Système démarré avec succès!"
echo ""
echo "🌐 Accédez à l'application:"
echo "   Frontend: http://localhost:5173"
echo "   Backend API: http://localhost:8000"
echo "   API Docs: http://localhost:8000/docs"
echo ""
echo "🔐 Identifiants de test:"
echo "   Username: admin"
echo "   Password: admin123"
echo ""
echo "📱 Numéros de téléphone à tester:"
echo "   +33612345678"
echo "   +33687654321"
echo "   +33645678901"
echo ""
echo "❌ Pour arrêter: docker-compose down"
