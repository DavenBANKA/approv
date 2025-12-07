"""
Script de test pour vérifier que l'application Flask fonctionne correctement
"""
import os
import sys
from app import create_app, db
from config import config

def test_app():
    """Test de base de l'application Flask"""
    try:
        # Créer l'application
        config_name = os.environ.get('FLASK_ENV') or 'development'
        app = create_app(config[config_name])
        
        print("✅ Application Flask créée avec succès")
        
        # Tester le contexte de l'application
        with app.app_context():
            # Créer les tables si elles n'existent pas
            db.create_all()
            print("✅ Base de données initialisée")
            
            # Lister les routes disponibles
            print("\n📋 Routes disponibles:")
            for rule in app.url_map.iter_rules():
                print(f"  {rule.methods} {rule.rule} -> {rule.endpoint}")
        
        print(f"\n🚀 Application prête à démarrer sur http://localhost:5000")
        print("📝 Routes principales:")
        print("  - http://localhost:5000/auth/login (Page de connexion)")
        print("  - http://localhost:5000/auth/register (Inscription)")
        print("  - http://localhost:5000/ (Tableau de bord - nécessite connexion)")
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors du test de l'application: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_app()
    sys.exit(0 if success else 1)
