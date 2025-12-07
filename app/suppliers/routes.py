from flask import render_template, flash, redirect, url_for, request
from flask_login import login_required, current_user
from app.suppliers import bp
from app import db
from app.models import Supplier, Product, PurchaseOrder
from app.forms import SupplierForm
from sqlalchemy import desc, or_

@bp.route('/')
@login_required
def suppliers():
    """Liste des fournisseurs avec pagination et recherche"""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '', type=str)
    active_only = request.args.get('active_only', True, type=bool)
    
    query = Supplier.query
    
    if active_only:
        query = query.filter_by(is_active=True)
    
    if search:
        query = query.filter(or_(
            Supplier.name.contains(search),
            Supplier.contact_person.contains(search),
            Supplier.email.contains(search)
        ))
    
    suppliers = query.order_by(Supplier.name).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template('suppliers/suppliers.html', 
                         suppliers=suppliers,
                         search=search,
                         active_only=active_only)

@bp.route('/new', methods=['GET', 'POST'])
@login_required
def new_supplier():
    """Créer un nouveau fournisseur"""
    form = SupplierForm()
    if form.validate_on_submit():
        supplier = Supplier(
            name=form.name.data,
            contact_person=form.contact_person.data,
            email=form.email.data,
            phone=form.phone.data,
            address=form.address.data
        )
        db.session.add(supplier)
        db.session.commit()
        flash(f'Fournisseur "{supplier.name}" créé avec succès!', 'success')
        return redirect(url_for('suppliers.suppliers'))
    
    return render_template('suppliers/supplier_form.html', form=form, title='Nouveau Fournisseur')

@bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_supplier(id):
    """Modifier un fournisseur"""
    supplier = Supplier.query.get_or_404(id)
    form = SupplierForm(obj=supplier)
    
    if form.validate_on_submit():
        form.populate_obj(supplier)
        db.session.commit()
        flash(f'Fournisseur "{supplier.name}" modifié avec succès!', 'success')
        return redirect(url_for('suppliers.suppliers'))
    
    return render_template('suppliers/supplier_form.html', 
                         form=form, 
                         supplier=supplier, 
                         title='Modifier Fournisseur')

@bp.route('/<int:id>')
@login_required
def supplier_detail(id):
    """Détails d'un fournisseur avec ses produits et commandes"""
    supplier = Supplier.query.get_or_404(id)
    
    # Produits du fournisseur
    products = Product.query.filter_by(supplier_id=id, is_active=True).all()
    
    # Dernières commandes
    recent_orders = PurchaseOrder.query.filter_by(supplier_id=id).order_by(
        desc(PurchaseOrder.order_date)
    ).limit(10).all()
    
    # Statistiques
    total_products = len(products)
    total_orders = PurchaseOrder.query.filter_by(supplier_id=id).count()
    pending_orders = PurchaseOrder.query.filter_by(
        supplier_id=id
    ).filter(PurchaseOrder.status.in_(['DRAFT', 'SENT'])).count()
    
    return render_template('suppliers/supplier_detail.html',
                         supplier=supplier,
                         products=products,
                         recent_orders=recent_orders,
                         total_products=total_products,
                         total_orders=total_orders,
                         pending_orders=pending_orders)

@bp.route('/<int:id>/toggle_status', methods=['POST'])
@login_required
def toggle_supplier_status(id):
    """Activer/désactiver un fournisseur"""
    supplier = Supplier.query.get_or_404(id)
    supplier.is_active = not supplier.is_active
    db.session.commit()
    
    status = "activé" if supplier.is_active else "désactivé"
    flash(f'Fournisseur "{supplier.name}" {status} avec succès!', 'success')
    return redirect(url_for('suppliers.suppliers'))

@bp.route('/<int:id>/products')
@login_required
def supplier_products(id):
    """Liste des produits d'un fournisseur"""
    supplier = Supplier.query.get_or_404(id)
    page = request.args.get('page', 1, type=int)
    
    products = Product.query.filter_by(
        supplier_id=id, 
        is_active=True
    ).order_by(Product.name).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template('suppliers/supplier_products.html',
                         supplier=supplier,
                         products=products)
