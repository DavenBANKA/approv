from flask import render_template, flash, redirect, url_for, request, jsonify
from flask_login import login_required, current_user
from app.stock import bp
from app import db
from app.models import Product, StockMovement, Category, Supplier
from app.forms import ProductForm, CategoryForm, StockMovementForm
from sqlalchemy import desc, or_
from datetime import datetime

@bp.route('/products')
@login_required
def products():
    """Liste des produits avec pagination et recherche"""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '', type=str)
    category_id = request.args.get('category', 0, type=int)
    low_stock_only = request.args.get('low_stock', False, type=bool)
    
    query = Product.query.filter_by(is_active=True)
    
    # Filtres
    if search:
        query = query.filter(or_(
            Product.name.contains(search),
            Product.reference.contains(search),
            Product.description.contains(search)
        ))
    
    if category_id:
        query = query.filter_by(category_id=category_id)
    
    if low_stock_only:
        query = query.filter(Product.current_stock <= Product.alert_threshold)
    
    products = query.order_by(Product.name).paginate(
        page=page, per_page=20, error_out=False
    )
    
    categories = Category.query.all()
    
    return render_template('stock/products.html', 
                         products=products, 
                         categories=categories,
                         search=search,
                         category_id=category_id,
                         low_stock_only=low_stock_only)

@bp.route('/product/new', methods=['GET', 'POST'])
@login_required
def new_product():
    """Créer un nouveau produit"""
    form = ProductForm()
    if form.validate_on_submit():
        product = Product(
            name=form.name.data,
            description=form.description.data,
            reference=form.reference.data,
            unit=form.unit.data,
            unit_price=form.unit_price.data,
            alert_threshold=form.alert_threshold.data,
            category_id=form.category_id.data,
            supplier_id=form.supplier_id.data
        )
        db.session.add(product)
        db.session.commit()
        flash(f'Produit "{product.name}" créé avec succès!', 'success')
        return redirect(url_for('stock.products'))
    
    return render_template('stock/product_form.html', form=form, title='Nouveau Produit')

@bp.route('/product/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_product(id):
    """Modifier un produit"""
    product = Product.query.get_or_404(id)
    form = ProductForm(obj=product)
    
    if form.validate_on_submit():
        form.populate_obj(product)
        db.session.commit()
        flash(f'Produit "{product.name}" modifié avec succès!', 'success')
        return redirect(url_for('stock.products'))
    
    return render_template('stock/product_form.html', form=form, product=product, title='Modifier Produit')

@bp.route('/product/<int:id>')
@login_required
def product_detail(id):
    """Détails d'un produit avec historique des mouvements"""
    product = Product.query.get_or_404(id)
    page = request.args.get('page', 1, type=int)
    
    movements = StockMovement.query.filter_by(product_id=id).order_by(
        desc(StockMovement.created_at)
    ).paginate(page=page, per_page=10, error_out=False)
    
    return render_template('stock/product_detail.html', product=product, movements=movements)

@bp.route('/product/<int:id>/delete', methods=['POST'])
@login_required
def delete_product(id):
    """Supprimer (désactiver) un produit"""
    product = Product.query.get_or_404(id)
    product.is_active = False
    db.session.commit()
    flash(f'Produit "{product.name}" supprimé avec succès!', 'success')
    return redirect(url_for('stock.products'))

@bp.route('/categories')
@login_required
def categories():
    """Liste des catégories"""
    categories = Category.query.all()
    return render_template('stock/categories.html', categories=categories)

@bp.route('/category/new', methods=['GET', 'POST'])
@login_required
def new_category():
    """Créer une nouvelle catégorie"""
    form = CategoryForm()
    if form.validate_on_submit():
        category = Category(
            name=form.name.data,
            description=form.description.data
        )
        db.session.add(category)
        db.session.commit()
        flash(f'Catégorie "{category.name}" créée avec succès!', 'success')
        return redirect(url_for('stock.categories'))
    
    return render_template('stock/category_form.html', form=form, title='Nouvelle Catégorie')

@bp.route('/category/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_category(id):
    """Modifier une catégorie"""
    category = Category.query.get_or_404(id)
    form = CategoryForm(obj=category)
    
    if form.validate_on_submit():
        form.populate_obj(category)
        db.session.commit()
        flash(f'Catégorie "{category.name}" modifiée avec succès!', 'success')
        return redirect(url_for('stock.categories'))
    
    return render_template('stock/category_form.html', form=form, category=category, title='Modifier Catégorie')

@bp.route('/movements')
@login_required
def movements():
    """Liste des mouvements de stock"""
    page = request.args.get('page', 1, type=int)
    movement_type = request.args.get('type', '', type=str)
    product_id = request.args.get('product', 0, type=int)
    
    query = StockMovement.query
    
    if movement_type:
        query = query.filter_by(movement_type=movement_type)
    
    if product_id:
        query = query.filter_by(product_id=product_id)
    
    movements = query.order_by(desc(StockMovement.created_at)).paginate(
        page=page, per_page=20, error_out=False
    )
    
    products = Product.query.filter_by(is_active=True).all()
    
    return render_template('stock/movements.html', 
                         movements=movements, 
                         products=products,
                         movement_type=movement_type,
                         product_id=product_id)

@bp.route('/movement/new', methods=['GET', 'POST'])
@login_required
def new_movement():
    """Créer un nouveau mouvement de stock"""
    form = StockMovementForm()
    if form.validate_on_submit():
        product = Product.query.get(form.product_id.data)
        
        # Vérifier si c'est une sortie et qu'il y a assez de stock
        if form.movement_type.data == 'OUT' and product.current_stock < form.quantity.data:
            flash(f'Stock insuffisant! Stock actuel: {product.current_stock}', 'error')
            return render_template('stock/movement_form.html', form=form, title='Nouveau Mouvement')
        
        movement = StockMovement(
            product_id=form.product_id.data,
            movement_type=form.movement_type.data,
            quantity=form.quantity.data,
            unit_price=form.unit_price.data,
            reason=form.reason.data,
            notes=form.notes.data,
            created_by=form.created_by.data or 'Système'
        )
        
        # Mettre à jour le stock du produit
        if movement.movement_type == 'IN':
            product.current_stock += movement.quantity
        else:
            product.current_stock -= movement.quantity
        
        db.session.add(movement)
        db.session.commit()
        
        flash(f'Mouvement de stock enregistré avec succès!', 'success')
        return redirect(url_for('stock.movements'))
    
    return render_template('stock/movement_form.html', form=form, title='Nouveau Mouvement')

@bp.route('/alerts')
@login_required
def alerts():
    """Produits en alerte de stock faible"""
    low_stock_products = Product.query.filter(
        Product.current_stock <= Product.alert_threshold,
        Product.is_active == True
    ).order_by(Product.current_stock).all()
    
    return render_template('stock/alerts.html', products=low_stock_products)

@bp.route('/api/product/<int:id>/stock')
@login_required
def get_product_stock(id):
    """API pour obtenir le stock actuel d'un produit"""
    product = Product.query.get_or_404(id)
    return jsonify({
        'id': product.id,
        'name': product.name,
        'current_stock': product.current_stock,
        'alert_threshold': product.alert_threshold,
        'is_low_stock': product.is_low_stock
    })
