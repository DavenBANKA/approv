from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db

class Supplier(db.Model):
    """Modèle pour les fournisseurs"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    contact_person = db.Column(db.String(100))
    email = db.Column(db.String(120))
    phone = db.Column(db.String(20))
    address = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relations
    products = db.relationship('Product', backref='supplier', lazy=True)
    purchase_orders = db.relationship('PurchaseOrder', backref='supplier', lazy=True)
    
    def __repr__(self):
        return f'<Supplier {self.name}>'

class Category(db.Model):
    """Modèle pour les catégories de produits"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False, unique=True)
    description = db.Column(db.Text)
    
    # Relations
    products = db.relationship('Product', backref='category', lazy=True)
    
    def __repr__(self):
        return f'<Category {self.name}>'

class Product(db.Model):
    """Modèle pour les produits/fournitures"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    reference = db.Column(db.String(50), unique=True)
    unit = db.Column(db.String(20), nullable=False)  # pièce, paquet, boîte, etc.
    unit_price = db.Column(db.Float, default=0.0)
    alert_threshold = db.Column(db.Integer, default=10)
    current_stock = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Clés étrangères
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'))
    supplier_id = db.Column(db.Integer, db.ForeignKey('supplier.id'))
    
    # Relations
    stock_movements = db.relationship('StockMovement', backref='product', lazy=True)
    purchase_order_items = db.relationship('PurchaseOrderItem', backref='product', lazy=True)
    
    @property
    def is_low_stock(self):
        """Vérifie si le stock est en dessous du seuil d'alerte"""
        return self.current_stock <= self.alert_threshold
    
    @property
    def stock_value(self):
        """Calcule la valeur du stock actuel"""
        return self.current_stock * self.unit_price
    
    def __repr__(self):
        return f'<Product {self.name}>'

class StockMovement(db.Model):
    """Modèle pour les mouvements de stock (entrées/sorties)"""
    id = db.Column(db.Integer, primary_key=True)
    movement_type = db.Column(db.String(10), nullable=False)  # 'IN' ou 'OUT'
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Float)
    reason = db.Column(db.String(100))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by = db.Column(db.String(50))
    
    # Clés étrangères
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    
    @property
    def total_value(self):
        """Calcule la valeur totale du mouvement"""
        if self.unit_price:
            return self.quantity * self.unit_price
        return 0
    
    def __repr__(self):
        return f'<StockMovement {self.movement_type} {self.quantity}>'

class PurchaseOrder(db.Model):
    """Modèle pour les bons de commande"""
    id = db.Column(db.Integer, primary_key=True)
    order_number = db.Column(db.String(50), unique=True, nullable=False)
    status = db.Column(db.String(20), default='DRAFT')  # DRAFT, SENT, RECEIVED, CANCELLED
    order_date = db.Column(db.DateTime, default=datetime.utcnow)
    expected_delivery = db.Column(db.DateTime)
    actual_delivery = db.Column(db.DateTime)
    notes = db.Column(db.Text)
    created_by = db.Column(db.String(50))
    
    # Clés étrangères
    supplier_id = db.Column(db.Integer, db.ForeignKey('supplier.id'), nullable=False)
    
    # Relations
    items = db.relationship('PurchaseOrderItem', backref='purchase_order', lazy=True, cascade='all, delete-orphan')
    
    @property
    def total_amount(self):
        """Calcule le montant total de la commande"""
        return sum(item.total_price for item in self.items)
    
    @property
    def total_items(self):
        """Calcule le nombre total d'articles"""
        return sum(item.quantity for item in self.items)
    
    def __repr__(self):
        return f'<PurchaseOrder {self.order_number}>'

class PurchaseOrderItem(db.Model):
    """Modèle pour les articles d'un bon de commande"""
    id = db.Column(db.Integer, primary_key=True)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Float, nullable=False)
    received_quantity = db.Column(db.Integer, default=0)
    
    # Clés étrangères
    purchase_order_id = db.Column(db.Integer, db.ForeignKey('purchase_order.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    
    @property
    def total_price(self):
        """Calcule le prix total de l'article"""
        return self.quantity * self.unit_price
    
    @property
    def is_fully_received(self):
        """Vérifie si l'article a été entièrement reçu"""
        return self.received_quantity >= self.quantity
    
    def __repr__(self):
        return f'<PurchaseOrderItem {self.quantity}x {self.product.name}>'

class User(UserMixin, db.Model):
    """Modèle pour les utilisateurs du système"""
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    role = db.Column(db.String(20), default='user')  # admin, manager, user
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    def set_password(self, password):
        """Hasher le mot de passe"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Vérifier le mot de passe"""
        return check_password_hash(self.password_hash, password)
    
    @property
    def full_name(self):
        """Nom complet de l'utilisateur"""
        return f"{self.first_name} {self.last_name}"
    
    def has_role(self, role):
        """Vérifier si l'utilisateur a un rôle spécifique"""
        return self.role == role
    
    def can_edit(self):
        """Vérifier si l'utilisateur peut modifier"""
        return self.role in ['admin', 'manager']
    
    def can_delete(self):
        """Vérifier si l'utilisateur peut supprimer"""
        return self.role == 'admin'
    
    def __repr__(self):
        return f'<User {self.username}>'

class ActivityLog(db.Model):
    """Modèle pour le journal d'activité"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    action = db.Column(db.String(50), nullable=False)  # CREATE, UPDATE, DELETE
    entity_type = db.Column(db.String(50), nullable=False)  # Product, Supplier, etc.
    entity_id = db.Column(db.Integer)
    description = db.Column(db.Text)
    ip_address = db.Column(db.String(45))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relations
    user = db.relationship('User', backref='activity_logs')
    
    def __repr__(self):
        return f'<ActivityLog {self.action} {self.entity_type}>'
