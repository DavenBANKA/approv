import os
from app import create_app, db
from app.models import *
from config import config

# Déterminer l'environnement
config_name = os.environ.get('FLASK_ENV') or 'development'
app = create_app(config[config_name])

@app.shell_context_processor
def make_shell_context():
    return {'db': db, 'Product': Product, 'Category': Category, 
            'Supplier': Supplier, 'StockMovement': StockMovement,
            'PurchaseOrder': PurchaseOrder, 'PurchaseOrderItem': PurchaseOrderItem,
            'User': User, 'ActivityLog': ActivityLog}

if __name__ == '__main__':
    app.run(debug=True)
