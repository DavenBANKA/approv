from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user, login_required
from app import db
from app.auth import bp
from app.auth.forms import LoginForm, RegistrationForm, ChangePasswordForm, EditProfileForm
from app.models import User, ActivityLog
from datetime import datetime

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        
        if user is None or not user.check_password(form.password.data):
            flash('Nom d\'utilisateur ou mot de passe incorrect', 'error')
            return redirect(url_for('auth.login'))
        
        if not user.is_active:
            flash('Votre compte a été désactivé. Contactez l\'administrateur.', 'error')
            return redirect(url_for('auth.login'))
        
        # Mettre à jour la dernière connexion
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        # Enregistrer l'activité
        log = ActivityLog(
            user_id=user.id,
            action='LOGIN',
            entity_type='User',
            description=f'Connexion de {user.username}',
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
        
        login_user(user, remember=form.remember_me.data)
        next_page = request.args.get('next')
        if not next_page or not next_page.startswith('/'):
            next_page = url_for('main.index')
        
        flash(f'Bienvenue {user.first_name} !', 'success')
        return redirect(next_page)
    
    return render_template('auth/login.html', title='Connexion', form=form)

@bp.route('/logout')
def logout():
    if current_user.is_authenticated:
        # Enregistrer l'activité
        log = ActivityLog(
            user_id=current_user.id,
            action='LOGOUT',
            entity_type='User',
            description=f'Déconnexion de {current_user.username}',
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
        
        logout_user()
        flash('Vous avez été déconnecté avec succès.', 'info')
    
    return redirect(url_for('auth.login'))

@bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data,
            first_name=form.first_name.data,
            last_name=form.last_name.data,
            role=form.role.data
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        
        # Enregistrer l'activité
        log = ActivityLog(
            user_id=user.id,
            action='CREATE',
            entity_type='User',
            description=f'Création du compte {user.username}',
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
        
        flash('Félicitations, votre compte a été créé !', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/register.html', title='Créer un compte', form=form)

@bp.route('/profile')
@login_required
def profile():
    return render_template('auth/profile.html', title='Mon Profil')

@bp.route('/edit_profile', methods=['GET', 'POST'])
@login_required
def edit_profile():
    form = EditProfileForm(current_user.email)
    if form.validate_on_submit():
        current_user.first_name = form.first_name.data
        current_user.last_name = form.last_name.data
        current_user.email = form.email.data
        db.session.commit()
        
        # Enregistrer l'activité
        log = ActivityLog(
            user_id=current_user.id,
            action='UPDATE',
            entity_type='User',
            description=f'Modification du profil de {current_user.username}',
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
        
        flash('Votre profil a été mis à jour.', 'success')
        return redirect(url_for('auth.profile'))
    elif request.method == 'GET':
        form.first_name.data = current_user.first_name
        form.last_name.data = current_user.last_name
        form.email.data = current_user.email
    
    return render_template('auth/edit_profile.html', title='Modifier le profil', form=form)

@bp.route('/change_password', methods=['GET', 'POST'])
@login_required
def change_password():
    form = ChangePasswordForm()
    if form.validate_on_submit():
        if not current_user.check_password(form.current_password.data):
            flash('Mot de passe actuel incorrect.', 'error')
            return redirect(url_for('auth.change_password'))
        
        current_user.set_password(form.password.data)
        db.session.commit()
        
        # Enregistrer l'activité
        log = ActivityLog(
            user_id=current_user.id,
            action='UPDATE',
            entity_type='User',
            description=f'Changement de mot de passe pour {current_user.username}',
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
        
        flash('Votre mot de passe a été changé.', 'success')
        return redirect(url_for('auth.profile'))
    
    return render_template('auth/change_password.html', title='Changer le mot de passe', form=form)
