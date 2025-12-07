# 🎓 Système de Gestion de Stock Scolaire

Application Flask complète pour la gestion des fournitures scolaires avec authentification sécurisée, suivi des stocks, alertes automatiques et génération de bons de commande.

## ✨ Fonctionnalités

### 🔐 Authentification et Sécurité
- **Système d'authentification complet** : Connexion, inscription, gestion des profils
- **Gestion des rôles** : Admin, Manager, Utilisateur avec permissions différenciées
- **Audit et logging** : Traçabilité complète des actions utilisateurs
- **Sécurité renforcée** : Hashage des mots de passe, sessions sécurisées

### 📦 Gestion des Stocks
- **Gestion des produits** : Ajout, modification, suppression avec références
- **Gestion des catégories** : Organisation hiérarchique des produits
- **Suivi des mouvements** : Entrées/sorties avec historique complet
- **Alertes automatiques** : Notifications pour les stocks faibles personnalisables

### 🚚 Gestion des Fournisseurs
- **Base de données fournisseurs** : Contacts, coordonnées, historique
- **Bons de commande** : Création, suivi, génération PDF
- **Statuts de commande** : Brouillon, Envoyé, Reçu, Annulé

### 📊 Rapports et Analytics
- **Tableaux de bord** : Statistiques en temps réel avec graphiques
- **Rapports détaillés** : Stock, mouvements, valeurs par catégorie
- **Export de données** : PDF et Excel
- **Graphiques interactifs** : Chart.js pour visualisation des données
- Gestion des livraisons

### 📈 Rapports et Analyses
- Tableau de bord avec statistiques en temps réel
- Rapports de stock détaillés
- Export Excel des données
- Analyses des mouvements

### ⚠️ Système d'Alertes
- Alertes automatiques pour stock faible
- Notifications de rupture de stock
- Seuils personnalisables par produit
- Interface dédiée aux alertes

## Installation

### Prérequis
- Python 3.8+
- pip (gestionnaire de packages Python)

### Étapes d'installation

1. **Cloner le projet**
```bash
git clone <url-du-projet>
cd Stock_approv
```

2. **Créer un environnement virtuel**
```bash
python -m venv .venv
```

3. **Activer l'environnement virtuel**
```bash
# Windows
.venv\Scripts\activate

# Linux/Mac
source .venv/bin/activate
```

4. **Installer les dépendances**
```bash
pip install -r requirements.txt
```

5. **Configurer les variables d'environnement**
Modifier le fichier `.env` avec vos paramètres :
```
SECRET_KEY=votre-clé-secrète-ici
DATABASE_URL=sqlite:///stock_management.db
FLASK_ENV=development
FLASK_DEBUG=True
```

6. **Initialiser la base de données**
```bash
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

7. **Lancer l'application**
```bash
python main.py
```

L'application sera accessible sur `http://localhost:5000`

## Structure du Projet

```
Stock_approv/
├── app/
│   ├── __init__.py              # Configuration Flask
│   ├── models.py                # Modèles de base de données
│   ├── forms.py                 # Formulaires WTF
│   ├── main/                    # Blueprint principal
│   │   ├── __init__.py
│   │   └── routes.py
│   ├── stock/                   # Gestion des stocks
│   │   ├── __init__.py
│   │   └── routes.py
│   ├── suppliers/               # Gestion des fournisseurs
│   │   ├── __init__.py
│   │   └── routes.py
│   ├── reports/                 # Rapports et commandes
│   │   ├── __init__.py
│   │   └── routes.py
│   └── templates/               # Templates HTML
│       ├── base.html
│       ├── main/
│       ├── stock/
│       ├── suppliers/
│       └── reports/
├── migrations/                  # Migrations de base de données
├── reports/                     # Fichiers générés
├── config.py                    # Configuration
├── main.py                      # Point d'entrée
├── requirements.txt             # Dépendances
└── README.md                    # Documentation
```

## Utilisation

### Premier démarrage

1. **Créer des catégories**
   - Aller dans "Catégories"
   - Créer des catégories comme "Papeterie", "Matériel informatique", etc.

2. **Ajouter des fournisseurs**
   - Aller dans "Fournisseurs"
   - Ajouter les informations de contact de vos fournisseurs

3. **Créer des produits**
   - Aller dans "Produits"
   - Créer vos produits avec leurs seuils d'alerte

4. **Enregistrer le stock initial**
   - Utiliser "Nouveau mouvement" avec type "Entrée"
   - Enregistrer les quantités initiales

### Workflow quotidien

1. **Vérifier les alertes**
   - Consulter le tableau de bord
   - Traiter les alertes de stock faible

2. **Enregistrer les mouvements**
   - Entrées : réceptions de marchandises
   - Sorties : utilisation en classe, distribution

3. **Créer des commandes**
   - Utiliser les alertes pour identifier les besoins
   - Générer des bons de commande PDF

4. **Suivre les livraisons**
   - Mettre à jour le statut des commandes
   - Enregistrer les réceptions

## Fonctionnalités Avancées

### API REST
L'application expose une API pour obtenir les informations de stock :
```
GET /stock/api/product/<id>/stock
```

### Export de données
- Export Excel de tous les produits
- Génération PDF des bons de commande
- Rapports personnalisables

### Sécurité
- Validation des formulaires avec WTForms
- Protection CSRF
- Validation des quantités de stock

## Personnalisation

### Thème et Interface
Le thème peut être personnalisé en modifiant les variables CSS dans `base.html` :
```css
:root {
    --primary-color: #2c3e50;
    --secondary-color: #3498db;
    --success-color: #27ae60;
    --warning-color: #f39c12;
    --danger-color: #e74c3c;
}
```

### Configuration
Modifier `config.py` pour ajuster :
- Seuil d'alerte par défaut
- Nombre d'éléments par page
- Dossier des rapports

## Dépannage

### Problèmes courants

1. **Erreur de base de données**
```bash
flask db upgrade
```

2. **Modules manquants**
```bash
pip install -r requirements.txt
```

3. **Permissions de fichiers**
Vérifier que le dossier `reports/` est accessible en écriture.

## Support

Pour toute question ou problème :
1. Vérifier la documentation
2. Consulter les logs de l'application
3. Vérifier la configuration de la base de données

## Licence

Ce projet est développé pour un usage éducatif et peut être adapté selon vos besoins.

---

**Développé avec ❤️ pour la gestion efficace des stocks scolaires**
