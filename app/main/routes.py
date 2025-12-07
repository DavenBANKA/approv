from flask import render_template, flash, redirect, url_for, request
from flask_login import login_required, current_user
from app.main import bp
from app import db
from app.models import Product, StockMovement, PurchaseOrder, Supplier, Category
from sqlalchemy import func, desc

@bp.route('/')
def landing():
    """Page d'accueil publique (toujours visible)"""
    return render_template('public/landing.html')

@bp.route('/index')
@login_required
def index():
    """Tableau de bord"""
    # Statistiques générales
    total_products = Product.query.filter_by(is_active=True).count()
    total_suppliers = Supplier.query.filter_by(is_active=True).count()
    low_stock_products = Product.query.filter(Product.current_stock <= Product.alert_threshold).count()
    
    # Valeur totale du stock
    total_stock_value = db.session.query(func.sum(Product.current_stock * Product.unit_price)).scalar() or 0
    
    # Derniers mouvements de stock
    recent_movements = StockMovement.query.order_by(desc(StockMovement.created_at)).limit(5).all()
    
    # Produits en rupture ou faible stock
    low_stock_items = Product.query.filter(
        Product.current_stock <= Product.alert_threshold,
        Product.is_active == True
    ).order_by(Product.current_stock).limit(10).all()
    
    # Commandes en cours
    pending_orders = PurchaseOrder.query.filter(
        PurchaseOrder.status.in_(['DRAFT', 'SENT'])
    ).count()
    
    return render_template('main/index.html',
                         total_products=total_products,
                         total_suppliers=total_suppliers,
                         low_stock_products=low_stock_products,
                         total_stock_value=total_stock_value,
                         recent_movements=recent_movements,
                         low_stock_items=low_stock_items,
                         pending_orders=pending_orders)

@bp.route('/dashboard')
@login_required
def dashboard():
    """Tableau de bord détaillé"""
    # Mouvements par mois (6 derniers mois)
    monthly_movements_raw = db.session.query(
        func.strftime('%Y-%m', StockMovement.created_at).label('month'),
        func.count(StockMovement.id).label('count'),
        func.sum(StockMovement.quantity).label('total_quantity')
    ).group_by(func.strftime('%Y-%m', StockMovement.created_at)).order_by(desc('month')).limit(6).all()
    
    monthly_movements = [
        {
            'month': row.month,
            'count': row.count,
            'total_quantity': row.total_quantity or 0
        }
        for row in monthly_movements_raw
    ]
    
    # Top 10 des produits les plus utilisés
    top_products_raw = db.session.query(
        Product.name,
        func.sum(StockMovement.quantity).label('total_out')
    ).join(StockMovement).filter(
        StockMovement.movement_type == 'OUT'
    ).group_by(Product.id).order_by(desc('total_out')).limit(10).all()
    
    top_products = [
        {
            'name': row.name,
            'total_out': row.total_out or 0
        }
        for row in top_products_raw
    ]
    
    # Répartition par catégorie
    category_stats_raw = db.session.query(
        Category.name,
        func.count(Product.id).label('product_count'),
        func.sum(Product.current_stock * Product.unit_price).label('total_value')
    ).join(Product).filter(Product.is_active == True).group_by(Category.id).all()
    
    category_stats = [
        {
            'name': row.name,
            'product_count': row.product_count or 0,
            'total_value': row.total_value or 0
        }
        for row in category_stats_raw
    ]
    
    # Valeur totale du stock
    total_stock_value = db.session.query(func.sum(Product.current_stock * Product.unit_price)).scalar() or 0
    
    return render_template('main/dashboard.html',
                         monthly_movements=monthly_movements,
                         top_products=top_products,
                         category_stats=category_stats,
                         total_stock_value=total_stock_value)
