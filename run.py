#!/usr/bin/env python
"""
Script de démarrage simple pour l'application de gestion de stock
"""
import os
import sys
from app import create_app, db
from config import config

def run_app():
    """Démarre l'application Flask"""
    try:
        # Déterminer l'environnement
        config_name = os.environ.get('FLASK_ENV') or 'development'
        app = create_app(config[config_name])
        
        # Créer les tables si elles n'existent pas
        with app.app_context():
            db.create_all()
        
        print("🚀 Démarrage de l'application de gestion de stock...")
        print(f"📍 Environnement: {config_name}")
        print("🌐 Application disponible sur: http://localhost:5000")
        print("🔐 Comptes de test:")
        print("   - admin / admin123 (Administrateur)")
        print("   - manager / manager123 (Gestionnaire)")
        print("   - user / user123 (Utilisateur)")
        print("\n💡 Utilisez Ctrl+C pour arrêter l'application")
        
        # Démarrer l'application
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=(config_name == 'development')
        )
        
    except Exception as e:
        print(f"❌ Erreur lors du démarrage: {e}")
        sys.exit(1)

if __name__ == '__main__':
    run_app()
