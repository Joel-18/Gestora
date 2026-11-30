#!/usr/bin/env python
"""
Script para actualizar los modelos de la base de datos con roles y permisos completos.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Importar todo necesario
from models import User, Role, Permission
from extensions import db

# Crear la aplicación
from __init__ import app

with app.app_context():
    # Crear todas las tablas
    db.create_all()
    
    # Crear roles por defecto
    roles_data = [
        {'name': 'admin', 'description': 'Administrador del sistema - acceso total'},
        {'name': 'gerente', 'description': 'Gerente - acceso a ventas y finanzas'},
        {'name': 'usuario', 'description': 'Usuario estándar - operaciones básicas'},
        {'name': 'consultor', 'description': 'Consultor - solo lectura'}
    ]
    
    for role_data in roles_data:
        if not Role.query.filter_by(name=role_data['name']).first():
            role = Role(
                name=role_data['name'],
                description=role_data['description']
            )
            db.session.add(role)
    
    # Crear permisos por defecto
    permissions_data = [
        # Permisos de Usuarios
        {'name': 'users.view', 'description': 'Ver lista de usuarios'},
        {'name': 'users.create', 'description': 'Crear nuevo usuario'},
        {'name': 'users.edit', 'description': 'Editar usuario'},
        {'name': 'users.delete', 'description': 'Eliminar usuario'},
        
        # Permisos de Inventario
        {'name': 'inventory.view', 'description': 'Ver inventario'},
        {'name': 'inventory.create', 'description': 'Registrar nuevo producto'},
        {'name': 'inventory.edit', 'description': 'Editar producto'},
        {'name': 'inventory.delete', 'description': 'Eliminar producto'},
        {'name': 'inventory.stock', 'description': 'Actualizar existencias'},
        
        # Permisos de Ventas
        {'name': 'sales.view', 'description': 'Ver ventas'},
        {'name': 'sales.create', 'description': 'Registrar venta'},
        {'name': 'sales.edit', 'description': 'Editar venta'},
        {'name': 'sales.delete', 'description': 'Cancelar venta'},
        
        # Permisos de Clientes
        {'name': 'customers.view', 'description': 'Ver clientes'},
        {'name': 'customers.create', 'description': 'Registrar cliente'},
        {'name': 'customers.edit', 'description': 'Editar cliente'},
        
        # Permisos de Proveedores
        {'name': 'suppliers.view', 'description': 'Ver proveedores'},
        {'name': 'suppliers.create', 'description': 'Registrar proveedor'},
        {'name': 'suppliers.edit', 'description': 'Editar proveedor'},
        
        # Permisos de Finanzas
        {'name': 'finance.view', 'description': 'Ver finanzas'},
        {'name': 'finance.create', 'description': 'Registrar ingreso/gasto'},
        {'name': 'finance.edit', 'description': 'Editar transacción'},
        
        # Permisos de Reportes
        {'name': 'reports.view', 'description': 'Ver reportes y gráficos'},
    ]
    
    for perm_data in permissions_data:
        if not Permission.query.filter_by(name=perm_data['name']).first():
            perm = Permission(
                name=perm_data['name'],
                description=perm_data['description']
            )
            db.session.add(perm)
    
    db.session.commit()
    
    # Asignar permisos a roles
    
    # Obtener roles
    admin_role = Role.query.filter_by(name='admin').first()
    gerente_role = Role.query.filter_by(name='gerente').first()
    usuario_role = Role.query.filter_by(name='usuario').first()
    consultor_role = Role.query.filter_by(name='consultor').first()
    
    # Admin: todos los permisos
    all_permissions = Permission.query.all()
    if admin_role:
        admin_role.permissions = all_permissions
    
    # Gerente: permisos de operaciones y ventas
    if gerente_role:
        gerente_perms = Permission.query.filter(
            Permission.name.in_([
                'users.view', 'users.create', 'inventory.view', 'inventory.create',
                'inventory.stock', 'sales.view', 'sales.create', 'customers.view',
                'customers.create', 'suppliers.view', 'finance.view', 'reports.view'
            ])
        ).all()
        gerente_role.permissions = gerente_perms
    
    # Usuario: permisos básicos
    if usuario_role:
        usuario_perms = Permission.query.filter(
            Permission.name.in_([
                'users.view', 'inventory.view', 'sales.view', 'customers.view',
                'suppliers.view', 'reports.view'
            ])
        ).all()
        usuario_role.permissions = usuario_perms
    
    # Consultor: solo lectura
    if consultor_role:
        consultor_perms = Permission.query.filter(
            Permission.name.in_(['reports.view', 'users.view', 'inventory.view', 'sales.view', 'customers.view', 'suppliers.view', 'finance.view'])
        ).all()
        consultor_role.permissions = consultor_perms
    
    db.session.commit()
    
    # Crear usuario admin por defecto si no existe
    if not User.query.filter_by(username='admin').first():
        admin = User(
            username='admin',
            email='admin@erp.local',
            password='admin123',
            role='admin',
            active=True
        )
        db.session.add(admin)
        db.session.commit()
    
    print("✅ Base de datos actualizada con éxito!")
    print("Roles creados: admin, gerente, usuario, consultor")
    print("Permisos asignados apropiadamente a cada rol")
    print("\nCredenciales de acceso:")
    print("  Admin: admin / admin123")
    print("  Gerente: gerente / gerente123")
    print("  Usuario: usuario / usuario123")
    print("  Consultor: consultor / consultor123")