from flask import render_template, flash, redirect, url_for, request, make_response, send_file
from flask_login import login_required, current_user
from app.reports import bp
from app import db
from app.models import Product, StockMovement, PurchaseOrder, PurchaseOrderItem, Supplier, Category
from app.forms import PurchaseOrderForm, PurchaseOrderItemForm
from sqlalchemy import desc, func, and_
from datetime import datetime, timedelta
import os
from io import BytesIO
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
import pandas as pd
from functools import wraps

def manager_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not (current_user.has_role('admin') or current_user.has_role('manager')):
            flash('Accès refusé. Droits de gestionnaire ou administrateur requis.', 'error')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

@bp.route('/purchase_orders')
@login_required
def purchase_orders():
    """Liste des bons de commande"""
    page = request.args.get('page', 1, type=int)
    status = request.args.get('status', '', type=str)
    supplier_id = request.args.get('supplier', 0, type=int)
    
    query = PurchaseOrder.query
    
    if status:
        query = query.filter_by(status=status)
    
    if supplier_id:
        query = query.filter_by(supplier_id=supplier_id)
    
    orders = query.order_by(desc(PurchaseOrder.order_date)).paginate(
        page=page, per_page=20, error_out=False
    )
    
    suppliers = Supplier.query.filter_by(is_active=True).all()
    
    return render_template('reports/purchase_orders.html',
                         orders=orders,
                         suppliers=suppliers,
                         status=status,
                         supplier_id=supplier_id)

@bp.route('/purchase_order/new', methods=['GET', 'POST'])
@login_required
def new_purchase_order():
    """Créer un nouveau bon de commande"""
    form = PurchaseOrderForm()
    if form.validate_on_submit():
        # Générer un numéro de commande unique
        last_order = PurchaseOrder.query.order_by(desc(PurchaseOrder.id)).first()
        order_number = f"BC{datetime.now().year}{(last_order.id + 1 if last_order else 1):04d}"
        
        order = PurchaseOrder(
            order_number=order_number,
            supplier_id=form.supplier_id.data,
            expected_delivery=form.expected_delivery.data,
            notes=form.notes.data,
            created_by=form.created_by.data or 'Système'
        )
        db.session.add(order)
        db.session.commit()
        flash(f'Bon de commande "{order.order_number}" créé avec succès!', 'success')
        return redirect(url_for('reports.edit_purchase_order', id=order.id))
    
    return render_template('reports/purchase_order_form.html', form=form, title='Nouveau Bon de Commande')

@bp.route('/purchase_order/<int:id>')
@login_required
def purchase_order_detail(id):
    """Détails d'un bon de commande"""
    order = PurchaseOrder.query.get_or_404(id)
    return render_template('reports/purchase_order_detail.html', order=order)

@bp.route('/purchase_order/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_purchase_order(id):
    """Modifier un bon de commande et gérer ses articles"""
    order = PurchaseOrder.query.get_or_404(id)
    form = PurchaseOrderForm(obj=order)
    item_form = PurchaseOrderItemForm(supplier_id=order.supplier_id)
    
    if form.validate_on_submit() and 'submit' in request.form:
        form.populate_obj(order)
        db.session.commit()
        flash('Bon de commande modifié avec succès!', 'success')
        return redirect(url_for('reports.purchase_order_detail', id=order.id))
    
    if item_form.validate_on_submit() and 'add_item' in request.form:
        # Vérifier si le produit n'est pas déjà dans la commande
        existing_item = PurchaseOrderItem.query.filter_by(
            purchase_order_id=order.id,
            product_id=item_form.product_id.data
        ).first()
        
        if existing_item:
            existing_item.quantity += item_form.quantity.data
            existing_item.unit_price = item_form.unit_price.data
        else:
            item = PurchaseOrderItem(
                purchase_order_id=order.id,
                product_id=item_form.product_id.data,
                quantity=item_form.quantity.data,
                unit_price=item_form.unit_price.data
            )
            db.session.add(item)
        
        db.session.commit()
        flash('Article ajouté au bon de commande!', 'success')
        return redirect(url_for('reports.edit_purchase_order', id=order.id))
    
    return render_template('reports/purchase_order_edit.html',
                         order=order,
                         form=form,
                         item_form=item_form)

@bp.route('/purchase_order/<int:order_id>/item/<int:item_id>/delete', methods=['POST'])
@login_required
def delete_purchase_order_item(order_id, item_id):
    """Supprimer un article d'un bon de commande"""
    item = PurchaseOrderItem.query.get_or_404(item_id)
    if item.purchase_order_id != order_id:
        flash('Erreur: Article non trouvé dans cette commande!', 'error')
        return redirect(url_for('reports.purchase_orders'))
    
    db.session.delete(item)
    db.session.commit()
    flash('Article supprimé du bon de commande!', 'success')
    return redirect(url_for('reports.edit_purchase_order', id=order_id))

@bp.route('/purchase_order/<int:id>/status/<status>')
@login_required
def update_order_status(id, status):
    """Mettre à jour le statut d'un bon de commande"""
    order = PurchaseOrder.query.get_or_404(id)
    valid_statuses = ['DRAFT', 'SENT', 'RECEIVED', 'CANCELLED']
    
    if status not in valid_statuses:
        flash('Statut invalide!', 'error')
        return redirect(url_for('reports.purchase_order_detail', id=id))
    
    order.status = status
    if status == 'RECEIVED':
        order.actual_delivery = datetime.utcnow()
        # Optionnel: mettre à jour automatiquement le stock
        # for item in order.items:
        #     item.product.current_stock += item.quantity
    
    db.session.commit()
    flash(f'Statut du bon de commande mis à jour: {status}', 'success')
    return redirect(url_for('reports.purchase_order_detail', id=id))

@bp.route('/purchase_order/<int:id>/pdf')
@login_required
def purchase_order_pdf(id):
    """Générer un PDF du bon de commande"""
    order = PurchaseOrder.query.get_or_404(id)
    
    # Créer le dossier reports s'il n'existe pas
    reports_dir = 'reports'
    if not os.path.exists(reports_dir):
        os.makedirs(reports_dir)
    
    filename = f"BC_{order.order_number}.pdf"
    filepath = os.path.join(reports_dir, filename)
    
    # Créer le document PDF
    doc = SimpleDocTemplate(filepath, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []
    
    # En-tête
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=30,
        alignment=1  # Centré
    )
    story.append(Paragraph(f"BON DE COMMANDE N° {order.order_number}", title_style))
    story.append(Spacer(1, 20))
    
    # Informations de la commande
    info_data = [
        ['Date de commande:', order.order_date.strftime('%d/%m/%Y')],
        ['Fournisseur:', order.supplier.name],
        ['Contact:', order.supplier.contact_person or 'N/A'],
        ['Email:', order.supplier.email or 'N/A'],
        ['Téléphone:', order.supplier.phone or 'N/A'],
        ['Livraison prévue:', order.expected_delivery.strftime('%d/%m/%Y') if order.expected_delivery else 'N/A'],
        ['Statut:', order.status]
    ]
    
    info_table = Table(info_data, colWidths=[2*inch, 3*inch])
    info_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 30))
    
    # Articles commandés
    if order.items:
        story.append(Paragraph("ARTICLES COMMANDÉS", styles['Heading2']))
        story.append(Spacer(1, 10))
        
        items_data = [['Produit', 'Référence', 'Quantité', 'Prix unitaire', 'Total']]
        
        for item in order.items:
            items_data.append([
                item.product.name,
                item.product.reference or 'N/A',
                str(item.quantity),
                f"{item.unit_price:.2f} €",
                f"{item.total_price:.2f} €"
            ])
        
        # Ligne de total
        items_data.append(['', '', '', 'TOTAL:', f"{order.total_amount:.2f} €"])
        
        items_table = Table(items_data, colWidths=[2.5*inch, 1*inch, 0.8*inch, 1*inch, 1*inch])
        items_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('BACKGROUND', (0, 1), (-1, -2), colors.beige),
            ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(items_table)
    
    # Notes
    if order.notes:
        story.append(Spacer(1, 30))
        story.append(Paragraph("NOTES:", styles['Heading3']))
        story.append(Paragraph(order.notes, styles['Normal']))
    
    # Construire le PDF
    doc.build(story)
    
    return send_file(filepath, as_attachment=True, download_name=filename)

@bp.route('/stock_report')
@login_required
def stock_report():
    """Rapport de stock détaillé"""
    # Statistiques générales
    total_products = Product.query.filter_by(is_active=True).count()
    total_stock_value = db.session.query(func.sum(Product.current_stock * Product.unit_price)).scalar() or 0
    low_stock_count = Product.query.filter(Product.current_stock <= Product.alert_threshold).count()
    
    # Produits par catégorie
    category_stats = db.session.query(
        Category.name,
        func.count(Product.id).label('count'),
        func.sum(Product.current_stock).label('total_stock'),
        func.sum(Product.current_stock * Product.unit_price).label('total_value')
    ).join(Product).filter(Product.is_active == True).group_by(Category.id).all()
    
    # Produits en alerte
    low_stock_products = Product.query.filter(
        Product.current_stock <= Product.alert_threshold,
        Product.is_active == True
    ).order_by(Product.current_stock).all()
    
    return render_template('reports/stock_report.html',
                         total_products=total_products,
                         total_stock_value=total_stock_value,
                         low_stock_count=low_stock_count,
                         category_stats=category_stats,
                         low_stock_products=low_stock_products,
                         current_datetime=datetime.now())

@bp.route('/movements_report')
@login_required
def movements_report():
    """Rapport des mouvements de stock"""
    # Paramètres de filtre
    start_date = request.args.get('start_date', (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
    end_date = request.args.get('end_date', datetime.now().strftime('%Y-%m-%d'))
    movement_type = request.args.get('type', '')
    
    # Convertir les dates
    start_datetime = datetime.strptime(start_date, '%Y-%m-%d')
    end_datetime = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1)
    
    # Requête de base
    query = StockMovement.query.filter(
        StockMovement.created_at >= start_datetime,
        StockMovement.created_at < end_datetime
    )
    
    if movement_type:
        query = query.filter_by(movement_type=movement_type)
    
    movements = query.order_by(desc(StockMovement.created_at)).all()
    
    # Statistiques
    total_movements = len(movements)
    total_in = sum(m.quantity for m in movements if m.movement_type == 'IN')
    total_out = sum(m.quantity for m in movements if m.movement_type == 'OUT')
    total_value = sum(m.total_value for m in movements if m.total_value)
    
    return render_template('reports/movements_report.html',
                         movements=movements,
                         start_date=start_date,
                         end_date=end_date,
                         movement_type=movement_type,
                         total_movements=total_movements,
                         total_in=total_in,
                         total_out=total_out,
                         total_value=total_value)

@bp.route('/export/stock_excel')
@login_required
def export_stock_excel():
    """Exporter la liste des produits en Excel"""
    products = Product.query.filter_by(is_active=True).all()
    
    data = []
    for product in products:
        data.append({
            'Nom': product.name,
            'Référence': product.reference,
            'Catégorie': product.category.name if product.category else 'N/A',
            'Fournisseur': product.supplier.name if product.supplier else 'N/A',
            'Unité': product.unit,
            'Stock actuel': product.current_stock,
            'Seuil d\'alerte': product.alert_threshold,
            'Prix unitaire': product.unit_price,
            'Valeur stock': product.stock_value,
            'Alerte': 'OUI' if product.is_low_stock else 'NON'
        })
    
    df = pd.DataFrame(data)
    
    # Créer le fichier Excel
    filename = f"stock_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    filepath = os.path.join('reports', filename)
    
    # Créer le dossier s'il n'existe pas
    os.makedirs('reports', exist_ok=True)
    
    df.to_excel(filepath, index=False)
    
    return send_file(filepath, as_attachment=True, download_name=filename)

@bp.route('/stock_report_pdf')
@login_required
def stock_report_pdf():
    """Générer un rapport de stock en PDF"""
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib import colors
    from reportlab.lib.units import inch
    from io import BytesIO
    
    # Récupérer les données
    total_products = Product.query.filter_by(is_active=True).count()
    total_stock_value = db.session.query(func.sum(Product.current_stock * Product.unit_price)).scalar() or 0
    low_stock_count = Product.query.filter(Product.current_stock <= Product.alert_threshold).count()
    
    # Produits en alerte
    low_stock_products = Product.query.filter(
        Product.current_stock <= Product.alert_threshold,
        Product.is_active == True
    ).order_by(Product.current_stock).all()
    
    # Créer le PDF
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()
    
    # Titre
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=30,
        alignment=1  # Center
    )
    elements.append(Paragraph("RAPPORT DE STOCK", title_style))
    elements.append(Spacer(1, 20))
    
    # Informations générales
    info_data = [
        ['Date du rapport:', datetime.now().strftime('%d/%m/%Y %H:%M')],
        ['Utilisateur:', current_user.full_name],
        ['Total produits actifs:', str(total_products)],
        ['Valeur totale du stock:', f"{total_stock_value:.0f} XOF"],
        ['Produits en alerte:', str(low_stock_count)]
    ]
    
    info_table = Table(info_data, colWidths=[2*inch, 3*inch])
    info_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.lightgrey),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    elements.append(info_table)
    elements.append(Spacer(1, 30))
    
    # Produits en alerte
    if low_stock_products:
        elements.append(Paragraph("PRODUITS EN ALERTE", styles['Heading2']))
        elements.append(Spacer(1, 12))
        
        alert_data = [['Produit', 'Référence', 'Stock', 'Seuil', 'Prix (XOF)', 'Statut']]
        
        for product in low_stock_products[:20]:  # Limiter à 20 produits
            status = 'Rupture' if product.current_stock == 0 else 'Stock faible'
            alert_data.append([
                product.name[:30],  # Limiter la longueur
                product.reference or 'N/A',
                f"{product.current_stock} {product.unit}",
                str(product.alert_threshold),
                f"{product.unit_price:.0f}",
                status
            ])
        
        alert_table = Table(alert_data, colWidths=[2*inch, 1*inch, 0.8*inch, 0.6*inch, 0.8*inch, 0.8*inch])
        alert_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(alert_table)
    
    # Construire le PDF
    doc.build(elements)
    buffer.seek(0)
    
    filename = f"rapport_stock_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    
    return send_file(
        BytesIO(buffer.read()),
        as_attachment=True,
        download_name=filename,
        mimetype='application/pdf'
    )

@bp.route('/stock_report_excel')
@login_required
def stock_report_excel():
    """Générer un rapport de stock en Excel"""
    # Récupérer tous les produits actifs
    products = Product.query.filter_by(is_active=True).order_by(Product.name).all()
    
    # Préparer les données
    data = []
    for product in products:
        status = 'Rupture' if product.current_stock == 0 else 'Stock faible' if product.is_low_stock else 'Normal'
        data.append({
            'Nom du produit': product.name,
            'Référence': product.reference or 'N/A',
            'Catégorie': product.category.name if product.category else 'N/A',
            'Fournisseur': product.supplier.name if product.supplier else 'N/A',
            'Unité': product.unit,
            'Stock actuel': product.current_stock,
            'Seuil d\'alerte': product.alert_threshold,
            'Prix unitaire (XOF)': product.unit_price,
            'Valeur stock (XOF)': product.stock_value,
            'Statut': status,
            'Date création': product.created_at.strftime('%d/%m/%Y') if product.created_at else 'N/A'
        })
    
    # Créer le DataFrame
    df = pd.DataFrame(data)
    
    # Créer le fichier Excel en mémoire
    output = BytesIO()
    
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        # Feuille principale avec tous les produits
        df.to_excel(writer, sheet_name='Stock complet', index=False)
        
        # Feuille avec seulement les produits en alerte
        alert_products = df[df['Statut'].isin(['Rupture', 'Stock faible'])]
        if not alert_products.empty:
            alert_products.to_excel(writer, sheet_name='Produits en alerte', index=False)
        
        # Feuille avec résumé par catégorie
        if not df.empty:
            summary = df.groupby('Catégorie').agg({
                'Stock actuel': 'sum',
                'Valeur stock (XOF)': 'sum',
                'Nom du produit': 'count'
            }).rename(columns={'Nom du produit': 'Nombre de produits'})
            summary.to_excel(writer, sheet_name='Résumé par catégorie')
    
    output.seek(0)
    
    filename = f"rapport_stock_complet_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    
    return send_file(
        output,
        as_attachment=True,
        download_name=filename,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
