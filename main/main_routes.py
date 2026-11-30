from flask import Blueprint, render_template, redirect, url_for, flash, session
from extensions import db
from models import User
from flask_login import login_required, current_user

main_bp = Blueprint('main', __name__, template_folder='../templates/main')

@main_bp.route('/dashboard')
@login_required
def dashboard():
    """Panel principal del ERP"""
    # Estadísticas básicas para el dashboard
    users_count = User.query.count()
    
    return render_template(
        'dashboard.html', 
        user=current_user,
        users_count=users_count
    )

@main_bp.route('/profile')
@login_required
def profile():
    """Perfil de usuario"""
    return render_template('profile.html', user=current_user)

@main_bp.route('/settings')
@login_required
def settings():
    """Configuración del usuario"""
    return render_template('settings.html', user=current_user)