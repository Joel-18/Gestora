from app import create_app, db
from models import User, Role
import click

app = create_app()

@app.cli.command("init-db")
def init_db():
    """Inicializar la base de datos."""
    with app.app_context():
        db.create_all()
        # Crear roles por defecto
        if not Role.query.filter_by(name='admin').first():
            admin_role = Role(name='admin', description='Administrador del sistema')
            db.session.add(admin_role)
        
        if not Role.query.filter_by(name='user').first():
            user_role = Role(name='user', description='Usuario estándar')
            db.session.add(user_role)
        
        # Crear usuario administrador por defecto
        if not User.query.filter_by(username='admin').first():
            admin = User(
                username='admin',
                email='admin@erp.local',
                password='admin123',  # En producción usar hash
                role='admin',
                active=True
            )
            db.session.add(admin)
        
        db.session.commit()
        print('✅ Base de datos inicializada correctamente!')
        print('👤 Usuario admin creado:')
        print('   Usuario: admin')
        print('   Contraseña: admin123')
        print('   Rol: admin')

if __name__ == '__main__':
    init_db()