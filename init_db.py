"""
Script d'initialisation de la base de données avec des données d'exemple
"""
import os
from app import create_app, db
from app.models import Category, Supplier, Product, StockMovement, User, ActivityLog
from config import config
from datetime import datetime

def init_database():
    # Utiliser la configuration de développement par défaut
    config_name = os.environ.get('FLASK_ENV') or 'development'
    app = create_app(config[config_name])
    
    with app.app_context():
        # Créer toutes les tables
        db.create_all()
        
        # Vérifier si des données existent déjà
        if User.query.first():
            print("La base de données contient déjà des données.")
            return
        
        print("Initialisation de la base de données avec des données d'exemple...")
        
        # Créer un utilisateur administrateur par défaut
        admin_user = User(
            username='admin',
            email='admin@stock-management.com',
            first_name='Administrateur',
            last_name='Système',
            role='admin'
        )
        admin_user.set_password('admin123')  # Mot de passe par défaut à changer
        db.session.add(admin_user)
        
        # Créer un utilisateur gestionnaire de test
        manager_user = User(
            username='manager',
            email='manager@stock-management.com',
            first_name='Gestionnaire',
            last_name='Test',
            role='manager'
        )
        manager_user.set_password('manager123')
        db.session.add(manager_user)
        
        # Créer un utilisateur standard de test
        user_user = User(
            username='user',
            email='user@stock-management.com',
            first_name='Utilisateur',
            last_name='Test',
            role='user'
        )
        user_user.set_password('user123')
        db.session.add(user_user)
        
        db.session.commit()
        print("✅ Utilisateurs créés :")
        print("   - admin / admin123 (Administrateur)")
        print("   - manager / manager123 (Gestionnaire)")
        print("   - user / user123 (Utilisateur)")
        
        # Créer des catégories
        categories = [
            Category(name="Papeterie", description="Fournitures de bureau et papeterie"),
            Category(name="Matériel informatique", description="Ordinateurs, accessoires IT"),
            Category(name="Matériel pédagogique", description="Matériel pour l'enseignement"),
            Category(name="Entretien", description="Produits d'entretien et nettoyage"),
            Category(name="Mobilier", description="Tables, chaises, armoires")
        ]
        
        for category in categories:
            db.session.add(category)
        
        # Créer des fournisseurs
        suppliers = [
            Supplier(
                name="Papeterie Centrale",
                contact_person="Marie Dubois",
                email="marie@papeterie-centrale.fr",
                phone="01 23 45 67 89",
                address="123 Rue de la Papeterie, 75001 Paris"
            ),
            Supplier(
                name="TechnoSchool",
                contact_person="Pierre Martin",
                email="pierre@technoschool.com",
                phone="01 98 76 54 32",
                address="456 Avenue de la Technologie, 69000 Lyon"
            ),
            Supplier(
                name="EduMaterial",
                contact_person="Sophie Leroy",
                email="sophie@edumaterial.fr",
                phone="02 11 22 33 44",
                address="789 Boulevard de l'Education, 33000 Bordeaux"
            )
        ]
        
        for supplier in suppliers:
            db.session.add(supplier)
        
        db.session.commit()
        
        # Créer des produits
        products = [
            # Papeterie
            Product(
                name="Craies blanches",
                description="Boîte de 100 craies blanches",
                reference="CRAIE-B-100",
                unit="boîte",
                unit_price=5.50,
                alert_threshold=5,
                current_stock=25,
                category_id=1,
                supplier_id=1
            ),
            Product(
                name="Papier A4 80g",
                description="Ramette 500 feuilles A4 80g",
                reference="PAP-A4-80",
                unit="ramette",
                unit_price=4.20,
                alert_threshold=10,
                current_stock=50,
                category_id=1,
                supplier_id=1
            ),
            Product(
                name="Marqueurs tableau",
                description="Set de 4 marqueurs pour tableau blanc",
                reference="MARQ-TB-4",
                unit="set",
                unit_price=8.90,
                alert_threshold=3,
                current_stock=2,  # Stock faible pour démonstration
                category_id=1,
                supplier_id=1
            ),
            # Matériel informatique
            Product(
                name="Ordinateur portable",
                description="PC portable 15 pouces pour enseignants",
                reference="PC-PORT-15",
                unit="pièce",
                unit_price=650.00,
                alert_threshold=2,
                current_stock=8,
                category_id=2,
                supplier_id=2
            ),
            Product(
                name="Souris optique",
                description="Souris optique USB",
                reference="SOURIS-USB",
                unit="pièce",
                unit_price=12.50,
                alert_threshold=5,
                current_stock=15,
                category_id=2,
                supplier_id=2
            ),
            # Matériel pédagogique
            Product(
                name="Globe terrestre",
                description="Globe terrestre 30cm avec support",
                reference="GLOBE-30",
                unit="pièce",
                unit_price=45.00,
                alert_threshold=2,
                current_stock=6,
                category_id=3,
                supplier_id=3
            ),
            Product(
                name="Calculatrices scientifiques",
                description="Calculatrice scientifique pour lycée",
                reference="CALC-SCI",
                unit="pièce",
                unit_price=25.00,
                alert_threshold=10,
                current_stock=8,
                category_id=3,
                supplier_id=3
            ),
            # Entretien
            Product(
                name="Produit nettoyant multi-usage",
                description="Bidon 5L nettoyant multi-surfaces",
                reference="NETT-5L",
                unit="bidon",
                unit_price=18.50,
                alert_threshold=3,
                current_stock=1,  # Stock très faible
                category_id=4,
                supplier_id=1
            )
        ]
        
        for product in products:
            db.session.add(product)
        
        db.session.commit()
        
        # Créer quelques mouvements de stock pour l'historique
        movements = [
            StockMovement(
                product_id=1,
                movement_type="IN",
                quantity=30,
                unit_price=5.50,
                reason="Livraison initiale",
                created_by="Admin",
                created_at=datetime(2024, 1, 15)
            ),
            StockMovement(
                product_id=1,
                movement_type="OUT",
                quantity=5,
                reason="Distribution classe CM1",
                created_by="Mme Dupont",
                created_at=datetime(2024, 1, 20)
            ),
            StockMovement(
                product_id=2,
                movement_type="IN",
                quantity=60,
                unit_price=4.20,
                reason="Commande mensuelle",
                created_by="Admin",
                created_at=datetime(2024, 1, 10)
            ),
            StockMovement(
                product_id=2,
                movement_type="OUT",
                quantity=10,
                reason="Photocopies administratives",
                created_by="Secrétariat",
                created_at=datetime(2024, 1, 25)
            )
        ]
        
        for movement in movements:
            db.session.add(movement)
        
        db.session.commit()
        
        # Enregistrer l'activité de création initiale
        initial_log = ActivityLog(
            user_id=admin_user.id,
            action='CREATE',
            entity_type='Database',
            description='Initialisation de la base de données avec données d\'exemple',
            ip_address='127.0.0.1'
        )
        db.session.add(initial_log)
        db.session.commit()
        
        print("✅ Base de données initialisée avec succès !")
        print(f"✅ 3 utilisateurs créés")
        print(f"✅ {len(categories)} catégories créées")
        print(f"✅ {len(suppliers)} fournisseurs créés")
        print(f"✅ {len(products)} produits créés")
        print(f"✅ {len(movements)} mouvements de stock créés")
        print("\n🔐 Comptes utilisateurs disponibles :")
        print("   - admin / admin123 (Administrateur)")
        print("   - manager / manager123 (Gestionnaire)")
        print("   - user / user123 (Utilisateur)")
        print("\n🚀 Vous pouvez maintenant lancer l'application avec: python main.py")
        print("📝 N'oubliez pas de changer les mots de passe par défaut !")

if __name__ == "__main__":
    init_database()
