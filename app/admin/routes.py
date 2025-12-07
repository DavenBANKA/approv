from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.admin import bp
from app.models import User, ActivityLog
from functools import wraps

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.has_role('admin'):
            flash('Accès refusé. Droits administrateur requis.', 'error')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

@bp.route('/users')
@login_required
@admin_required
def users():
    """Liste des utilisateurs"""
    users = User.query.all()
    return render_template('admin/users.html', title='Gestion des utilisateurs', users=users)

@bp.route('/user/<int:id>/toggle_status')
@login_required
@admin_required
def toggle_user_status(id):
    """Activer/désactiver un utilisateur"""
    user = User.query.get_or_404(id)
    
    if user.id == current_user.id:
        flash('Vous ne pouvez pas désactiver votre propre compte.', 'error')
        return redirect(url_for('admin.users'))
    
    user.is_active = not user.is_active
    status = 'activé' if user.is_active else 'désactivé'
    
    # Enregistrer l'activité
    log = ActivityLog(
        user_id=current_user.id,
        action='UPDATE',
        entity_type='User',
        entity_id=user.id,
        description=f'Utilisateur {user.username} {status}',
        ip_address=request.remote_addr
    )
    db.session.add(log)
    db.session.commit()
    
    flash(f'L\'utilisateur {user.username} a été {status}.', 'success')
    return redirect(url_for('admin.users'))

@bp.route('/user/<int:id>/change_role/<role>')
@login_required
@admin_required
def change_user_role(id, role):
    """Changer le rôle d'un utilisateur"""
    user = User.query.get_or_404(id)
    
    if user.id == current_user.id:
        flash('Vous ne pouvez pas modifier votre propre rôle.', 'error')
        return redirect(url_for('admin.users'))
    
    if role not in ['user', 'manager', 'admin']:
        flash('Rôle invalide.', 'error')
        return redirect(url_for('admin.users'))
    
    old_role = user.role
    user.role = role
    
    # Enregistrer l'activité
    log = ActivityLog(
        user_id=current_user.id,
        action='UPDATE',
        entity_type='User',
        entity_id=user.id,
        description=f'Rôle de {user.username} changé de {old_role} à {role}',
        ip_address=request.remote_addr
    )
    db.session.add(log)
    db.session.commit()
    
    flash(f'Le rôle de {user.username} a été changé en {role}.', 'success')
    return redirect(url_for('admin.users'))

@bp.route('/activity_logs')
@login_required
@admin_required
def activity_logs():
    """Journal d'activité"""
    page = request.args.get('page', 1, type=int)
    logs = ActivityLog.query.order_by(ActivityLog.created_at.desc()).paginate(
        page=page, per_page=50, error_out=False)
    return render_template('admin/activity_logs.html', title='Journal d\'activité', logs=logs)

@bp.route('/system_info')
@login_required
@admin_required
def system_info():
    """Informations système"""
    from app.models import Product, Supplier, PurchaseOrder
    
    stats = {
        'users_count': User.query.count(),
        'active_users': User.query.filter_by(is_active=True).count(),
        'products_count': Product.query.count(),
        'suppliers_count': Supplier.query.count(),
        'orders_count': PurchaseOrder.query.count(),
        'recent_activities': ActivityLog.query.order_by(ActivityLog.created_at.desc()).limit(10).all()
    }
    
    return render_template('admin/system_info.html', title='Informations système', stats=stats)
