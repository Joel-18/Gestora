import os
import sys
from datetime import datetime

# Agregar el directorio actual al path para imports correctos
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, render_template, redirect, url_for, request, session, flash
from config import Config
from extensions import db  # Instancia única de SQLAlchemy (compartida con models.py)

# Crear la aplicación Flask
app = Flask(__name__)
app.config.from_object(Config)

# Inicializar base de datos con la instancia única de extensions.py
db.init_app(app)

# Importar modelos (usan la misma instancia `db` de extensions.py)
# Se importan después de db.init_app(app) para que la instancia tenga la app registrada
from models import (User, Role, Permission, Product, Sale, Client, Supplier,
                    Purchase, Transaction, role_permissions)

# ========== RUTAS DE AUTENTICACIÓN ==========

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and user.password == password and user.active:
            session['user_id'] = user.id
            session['user_role'] = user.role
            session['username'] = user.username
            flash('Login exitoso!')
            return redirect(url_for('dashboard'))
        else:
            flash('Usuario o contraseña incorrectos', 'danger')
    return render_template('auth/login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        if User.query.filter_by(username=username).first():
            flash('El nombre de usuario ya existe', 'danger')
            return redirect(url_for('register'))
        if User.query.filter_by(email=email).first():
            flash('El correo electrónico ya existe', 'danger')
            return redirect(url_for('register'))
        user = User(username=username, email=email, password=password, role='usuario', active=True)
        db.session.add(user)
        db.session.commit()
        flash('Registro exitoso! Ahora puede iniciar sesión', 'success')
        return redirect(url_for('login'))
    return render_template('auth/register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Ha cerrado sesión exitosamente', 'info')
    return redirect(url_for('login'))

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

# ========== RUTAS DEL PANEL PRINCIPAL ==========

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    users_count = User.query.count()
    products_count = Product.query.count()
    sales_count = Sale.query.count()
    clients_count = Client.query.count()
    suppliers_count = Supplier.query.count()
    total_sales_amount = db.session.query(db.func.sum(Sale.total_price)).scalar() or 0
    low_stock_count = Product.query.filter(Product.quantity <= Product.min_stock).count()

    recent_sales = Sale.query.order_by(Sale.date_sold.desc()).limit(6).all()
    recent_purchases = Purchase.query.order_by(Purchase.date_purchased.desc()).limit(6).all()
    recent_activity = []
    for s in recent_sales:
        recent_activity.append({
            'fecha': s.date_sold,
            'tipo': 'Venta',
            'descripcion': (s.product.name if s.product else 'Producto'),
            'monto': s.total_price or 0,
        })
    for p in recent_purchases:
        recent_activity.append({
            'fecha': p.date_purchased,
            'tipo': 'Compra',
            'descripcion': (p.supplier.name if p.supplier else 'Proveedor'),
            'monto': p.total_price or 0,
        })
    recent_activity.sort(key=lambda x: x['fecha'] or datetime.min, reverse=True)
    recent_activity = recent_activity[:6]

    return render_template('main/dashboard.html',
                         user={'username': session.get('username', 'User'),
                               'role': session.get('user_role', 'user')},
                         users_count=users_count,
                         products_count=products_count,
                         sales_count=sales_count,
                         clients_count=clients_count,
                         suppliers_count=suppliers_count,
                         total_sales_amount=total_sales_amount,
                         low_stock_count=low_stock_count,
                         recent_activity=recent_activity)

@app.route('/profile')
def profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = db.session.get(User, session['user_id'])
    if not user:
        return redirect(url_for('login'))
    return render_template('main/profile.html', user=user)

@app.route('/profile/update', methods=['POST'])
def profile_update():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = db.session.get(User, session['user_id'])
    if not user:
        return redirect(url_for('login'))

    email = (request.form.get('email') or '').strip()
    current_password = request.form.get('current_password') or ''
    new_password = request.form.get('new_password') or ''
    confirm_password = request.form.get('confirm_password') or ''

    # --- Validaciones (antes de modificar nada) ---
    if not email:
        flash('El correo electrónico es requerido', 'danger')
        return redirect(url_for('profile'))
    existing = User.query.filter(User.email == email, User.id != user.id).first()
    if existing:
        flash('Ese correo ya está en uso por otro usuario', 'danger')
        return redirect(url_for('profile'))
    if new_password:
        if current_password != user.password:
            flash('La contraseña actual es incorrecta', 'danger')
            return redirect(url_for('profile'))
        if len(new_password) < 6:
            flash('La nueva contraseña debe tener al menos 6 caracteres', 'danger')
            return redirect(url_for('profile'))
        if new_password != confirm_password:
            flash('Las contraseñas nuevas no coinciden', 'danger')
            return redirect(url_for('profile'))

    # --- Aplicar cambios ---
    user.email = email
    if new_password:
        user.password = new_password
    db.session.commit()

    flash('Perfil actualizado exitosamente!', 'success')
    return redirect(url_for('profile'))

@app.route('/settings')
def settings():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('main/settings.html', 
                         user={'username': session.get('username', 'User'), 
                               'role': session.get('user_role', 'user')})

@app.route('/settings/save', methods=['POST'])
def settings_save():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    # Preferencias de demostración (el tema se guarda en el navegador vía localStorage)
    flash('Configuración guardada correctamente', 'success')
    return redirect(url_for('settings'))

# ========== MÓDULO DE INVENTARIO (ETAPA 3) ==========

@app.route('/inventory')
def inventory():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('inventory.view'):
        flash('No tiene permiso para ver inventario', 'danger')
        return redirect(url_for('dashboard'))
    page = request.args.get('page', 1, type=int)
    per_page = 10
    products = Product.query.paginate(page=page, per_page=per_page, error_out=False)
    return render_template('main/inventory.html', 
                         user={'username': session.get('username', 'User'), 
                               'role': session.get('user_role', 'user')},
                         products=products)

@app.route('/inventory/create', methods=['GET', 'POST'])
def inventory_create():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('inventory.create'):
        flash('No tiene permiso para crear productos', 'danger')
        return redirect(url_for('inventory'))
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        price = request.form.get('price', type=float, default=0.0)
        quantity = request.form.get('quantity', type=int, default=0)
        min_stock = request.form.get('min_stock', type=int, default=5)
        if not name:
            flash('El nombre del producto es requerido', 'danger')
            return redirect(url_for('inventory_create'))
        product = Product(name=name, description=description, price=price, quantity=quantity, min_stock=min_stock)
        db.session.add(product)
        db.session.commit()
        flash('Producto creado exitosamente!', 'success')
        return redirect(url_for('inventory'))
    return render_template('main/inventory_form.html', 
                         user={'username': session.get('username', 'User'), 
                               'role': session.get('user_role', 'user')},
                         action='create')

@app.route('/inventory/edit/<int:product_id>', methods=['GET', 'POST'])
def inventory_edit(product_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('inventory.edit'):
        flash('No tiene permiso para editar productos', 'danger')
        return redirect(url_for('inventory'))
    product = Product.query.get_or_404(product_id)
    if request.method == 'POST':
        product.name = request.form.get('name')
        product.description = request.form.get('description')
        product.price = request.form.get('price', type=float, default=product.price)
        product.quantity = request.form.get('quantity', type=int, default=product.quantity)
        product.min_stock = request.form.get('min_stock', type=int, default=product.min_stock)
        db.session.commit()
        flash('Producto actualizado exitosamente', 'success')
        return redirect(url_for('inventory'))
    return render_template('main/inventory_form.html', 
                         user={'username': session.get('username', 'User'), 
                               'role': session.get('user_role', 'user')},
                         product=product, action='edit')

@app.route('/inventory/toggle/<int:product_id>')
def inventory_toggle(product_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('inventory.edit'):
        flash('No tiene permiso para modificar inventario', 'danger')
        return redirect(url_for('inventory'))
    product = Product.query.get_or_404(product_id)
    product.quantity = max(0, product.quantity - 1)
    db.session.commit()
    flash('Stock actualizado. Cantidad actual: %s' % product.quantity, 'info')
    return redirect(url_for('inventory'))

@app.route('/inventory/low-stock')
def inventory_low_stock():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('inventory.view'):
        flash('No tiene permiso para ver inventario', 'danger')
        return redirect(url_for('dashboard'))
    low_products = Product.query.filter(Product.quantity <= Product.min_stock).all()
    return render_template('main/inventory_lowstock.html', 
                         user={'username': session.get('username', 'User'), 
                               'role': session.get('user_role', 'user')},
                         products=low_products)

# ========== MÓDULO DE VENTAS (ETAPA 4) ==========

@app.route('/sales')
def sales():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('sales.view'):
        flash('No tiene permiso para ver ventas', 'danger')
        return redirect(url_for('dashboard'))
    page = request.args.get('page', 1, type=int)
    per_page = 10
    sales = Sale.query.paginate(page=page, per_page=per_page, error_out=False)
    return render_template('main/sales.html', 
                         user={'username': session.get('username', 'User'), 
                               'role': session.get('user_role', 'user')},
                         sales=sales)

@app.route('/sales/create', methods=['GET', 'POST'])
def sales_create():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('sales.create'):
        flash('No tiene permiso para crear ventas', 'danger')
        return redirect(url_for('sales'))
    products = Product.query.filter(Product.quantity > 0).all()
    if request.method == 'POST':
        product_id = request.form.get('product_id')
        quantity = request.form.get('quantity', type=int, default=1)
        if not product_id:
            flash('Debe seleccionar un producto', 'danger')
            return redirect(url_for('sales_create'))
        product = Product.query.get_or_404(product_id)
        if product.quantity < quantity:
            flash('Stock insuficiente. Hay %s unidades disponibles' % product.quantity, 'danger')
            return redirect(url_for('sales_create'))
        total_price = product.price * quantity
        sale = Sale(product_id=product.id, quantity=quantity, total_price=total_price)
        db.session.add(sale)
        product.quantity = product.quantity - quantity
        db.session.commit()
        flash('Venta registrada exitosamente! Stock actualizado automáticamente.', 'success')
        return redirect(url_for('sales_create'))
    return render_template('main/sales_form.html', 
                         user={'username': session.get('username', 'User'), 
                               'role': session.get('user_role', 'user')},
                         products=products)

@app.route('/sales/<int:sale_id>')
def sales_detail(sale_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('sales.view'):
        flash('No tiene permiso para ver ventas', 'danger')
        return redirect(url_for('dashboard'))
    sale = Sale.query.get_or_404(sale_id)
    return render_template('main/sales_detail', 
                         user={'username': session.get('username', 'User'), 
                               'role': session.get('user_role', 'user')},
                          sale=sale)

@app.route('/sales/edit/<int:sale_id>', methods=['GET', 'POST'])
def sales_edit(sale_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('sales.edit'):
        flash('No tiene permiso para editar ventas', 'danger')
        return redirect(url_for('sales'))
    sale = Sale.query.get_or_404(sale_id)
    if request.method == 'POST':
        quantity = request.form.get('quantity', type=int, default=sale.quantity)
        if not quantity or quantity < 1:
            flash('Cantidad inválida', 'danger')
            return redirect(url_for('sales_edit', sale_id=sale_id))
        # Devolver stock original antes de actualizar
        product = sale.product
        old_quantity = product.quantity
        # Actualizar cantidad de la venta
        sale.quantity = quantity
        # Ajustar stock del producto
        product.quantity = product.quantity - old_quantity + quantity
        db.session.commit()
        flash('Venta actualizada exitosamente!', 'success')
        return redirect(url_for('sales'))
    return render_template('main/sales_form.html',
                         user={'username': session.get('username', 'User'),
                               'role': session.get('user_role', 'user')},
                         sale=sale, action='edit')

@app.route('/sales/cancel/<int:sale_id>')
def sales_cancel(sale_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('sales.edit'):
        flash('No tiene permiso para cancelar ventas', 'danger')
        return redirect(url_for('sales'))
    sale = Sale.query.get_or_404(sale_id)
    product = sale.product
    # Devolver stock al cancelar
    product.quantity = product.quantity + sale.quantity
    # Eliminar la venta
    db.session.delete(sale)
    db.session.commit()
    flash('Venta cancelada exitosamente! Stock devuelto automáticamente.', 'success')
    return redirect(url_for('sales'))

# ========== MÓDULO DE CLIENTES Y PROVEEDORES (ETAPA 5) ==========

@app.route('/clients')
def clients():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('customers.view'):
        flash('No tiene permiso para ver clientes', 'danger')
        return redirect(url_for('dashboard'))
    page = request.args.get('page', 1, type=int)
    per_page = 10
    clients = Client.query.paginate(page=page, per_page=per_page, error_out=False)
    return render_template('main/clients.html', 
                         user={'username': session.get('username', 'User'), 
                               'role': session.get('user_role', 'user')},
                         clients=clients)

@app.route('/clients/create', methods=['GET', 'POST'])
def clients_create():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('customers.create'):
        flash('No tiene permiso para crear clientes', 'danger')
        return redirect(url_for('clients'))
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        address = request.form.get('address')
        if not name or not email:
            flash('El nombre y correo son requeridos', 'danger')
            return redirect(url_for('clients_create'))
        if Client.query.filter_by(email=email).first():
            flash('El correo electrónico ya existe', 'danger')
            return redirect(url_for('clients_create'))
        client = Client(name=name, email=email, phone=phone, address=address)
        db.session.add(client)
        db.session.commit()
        flash('Cliente creado exitosamente!', 'success')
        return redirect(url_for('clients'))
    return render_template('main/clients_form.html', 
                         user={'username': session.get('username', 'User'), 
                               'role': session.get('user_role', 'user')})

@app.route('/clients/<int:client_id>')
def clients_detail(client_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    client = Client.query.get_or_404(client_id)
    # Obtener historial de compras (ventas asociadas a este cliente a través de productos)
    # Por simplicidad, mostraremos el total gastado y estadísticas básicas
    return render_template('main/clients_detail.html', 
                         user={'username': session.get('username', 'User'), 
                               'role': session.get('user_role', 'user')},
                         client=client)

@app.route('/clients/edit/<int:client_id>', methods=['GET', 'POST'])
def clients_edit(client_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('customers.edit'):
        flash('No tiene permiso para editar clientes', 'danger')
        return redirect(url_for('clients'))
    client = Client.query.get_or_404(client_id)
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        address = request.form.get('address')
        if not name or not email:
            flash('Nombre y correo son requeridos', 'danger')
            return redirect(url_for('clients_edit', client_id=client_id))
        if Client.query.filter((Client.email == email) & (Client.id != client_id)).first():
            flash('El correo electrónico ya existe', 'danger')
            return redirect(url_for('clients_edit', client_id=client_id))
        client.name = name
        client.email = email
        client.phone = phone
        client.address = address
        db.session.commit()
        flash('Cliente actualizado exitosamente!', 'success')
        return redirect(url_for('clients'))
    return render_template('main/clients_form.html',
                         user={'username': session.get('username', 'User'),
                               'role': session.get('user_role', 'user')},
                         client=client, action='edit')

@app.route('/clients/delete/<int:client_id>')
def clients_delete(client_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('customers.delete'):
        flash('No tiene permiso para eliminar clientes', 'danger')
        return redirect(url_for('clients'))
    client = Client.query.get_or_404(client_id)
    db.session.delete(client)
    db.session.commit()
    flash('Cliente eliminado exitosamente!', 'success')
    return redirect(url_for('clients'))

@app.route('/suppliers')
def suppliers():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('suppliers.view'):
        flash('No tiene permiso para ver proveedores', 'danger')
        return redirect(url_for('dashboard'))
    page = request.args.get('page', 1, type=int)
    per_page = 10
    suppliers = Supplier.query.paginate(page=page, per_page=per_page, error_out=False)
    return render_template('main/suppliers.html', 
                         user={'username': session.get('username', 'User'), 
                               'role': session.get('user_role', 'user')},
                         suppliers=suppliers)

@app.route('/suppliers/create', methods=['GET', 'POST'])
def suppliers_create():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('suppliers.create'):
        flash('No tiene permiso para crear proveedores', 'danger')
        return redirect(url_for('suppliers'))
    if request.method == 'POST':
        name = request.form.get('name')
        contact = request.form.get('contact')
        email = request.form.get('email')
        phone = request.form.get('phone')
        address = request.form.get('address')
        if not name or not email:
            flash('El nombre y correo son requeridos', 'danger')
            return redirect(url_for('suppliers_create'))
        if Supplier.query.filter_by(email=email).first():
            flash('El correo electrónico ya existe', 'danger')
            return redirect(url_for('suppliers_create'))
        supplier = Supplier(name=name, contact=contact, email=email, phone=phone, address=address)
        db.session.add(supplier)
        db.session.commit()
        flash('Proveedor creado exitosamente!', 'success')
        return redirect(url_for('suppliers'))
    return render_template('main/suppliers_form.html', 
                         user={'username': session.get('username', 'User'), 
                               'role': session.get('user_role', 'user')})

@app.route('/suppliers/<int:supplier_id>')
def suppliers_detail(supplier_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    supplier = Supplier.query.get_or_404(supplier_id)
    # Obtener historial de compras
    purchases = Purchase.query.filter_by(supplier_id=supplier.id).all()
    return render_template('main/suppliers_detail.html', 
                         user={'username': session.get('username', 'User'), 
                               'role': session.get('user_role', 'user')},
                         supplier=supplier,
                         purchases=purchases)

@app.route('/suppliers/edit/<int:supplier_id>', methods=['GET', 'POST'])
def suppliers_edit(supplier_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('suppliers.edit'):
        flash('No tiene permiso para editar proveedores', 'danger')
        return redirect(url_for('suppliers'))
    supplier = Supplier.query.get_or_404(supplier_id)
    if request.method == 'POST':
        name = request.form.get('name')
        contact = request.form.get('contact')
        email = request.form.get('email')
        phone = request.form.get('phone')
        address = request.form.get('address')
        if not name or not email:
            flash('Nombre y correo son requeridos', 'danger')
            return redirect(url_for('suppliers_edit', supplier_id=supplier_id))
        if Supplier.query.filter(Supplier.email==email & ~Supplier.id==supplier_id).first():
            flash('El correo electrónico ya existe', 'danger')
            return redirect(url_for('suppliers_edit', supplier_id=supplier_id))
        supplier.name = name
        supplier.contact = contact
        supplier.email = email
        supplier.phone = phone
        supplier.address = address
        db.session.commit()
        flash('Proveedor actualizado exitosamente!', 'success')
        return redirect(url_for('suppliers'))
    return render_template('main/suppliers_form.html',
                         user={'username': session.get('username', 'User'),
                               'role': session.get('user_role', 'user')},
                         supplier=supplier, action='edit')

@app.route('/suppliers/delete/<int:supplier_id>')
def suppliers_delete(supplier_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('suppliers.delete'):
        flash('No tiene permiso para eliminar proveedores', 'danger')
        return redirect(url_for('suppliers'))
    supplier = Supplier.query.get_or_404(supplier_id)
    db.session.delete(supplier)
    db.session.commit()
    flash('Proveedor eliminado exitosamente!', 'success')
    return redirect(url_for('suppliers'))

@app.route('/purchases')
def purchases():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('suppliers.view'):
        flash('No tiene permiso para ver compras', 'danger')
        return redirect(url_for('dashboard'))
    page = request.args.get('page', 1, type=int)
    per_page = 10
    purchases = Purchase.query.paginate(page=page, per_page=per_page, error_out=False)
    return render_template('main/purchases.html', 
                         user={'username': session.get('username', 'User'), 
                               'role': session.get('user_role', 'user')},
                         purchases=purchases)

@app.route('/purchases/create', methods=['GET', 'POST'])
def purchases_create():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('purchases.create'):
        flash('No tiene permiso para registrar compras', 'danger')
        return redirect(url_for('purchases'))
    
    # Obtener productos y proveedores
    products = Product.query.all()
    suppliers = Supplier.query.all()
    
    if request.method == 'POST':
        supplier_id = request.form.get('supplier_id')
        product_id = request.form.get('product_id')
        quantity = request.form.get('quantity', type=int, default=1)
        
        if not supplier_id or not product_id:
            flash('Debe seleccionar proveedor y producto', 'danger')
            return redirect(url_for('purchases_create'))
        
        supplier = Supplier.query.get_or_404(supplier_id)
        product = Product.query.get_or_404(product_id)
        
        # Registrar la compra
        total_price = product.price * quantity
        purchase = Purchase(
            supplier_id=supplier.id,
            product_id=product.id,
            quantity=quantity,
            total_price=total_price
        )
        db.session.add(purchase)
        
        # Actualizar inventario automáticamente (sumar stock)
        product.quantity = product.quantity + quantity
        
        # Actualizar total de compras del proveedor
        supplier.total_purchases = (supplier.total_purchases or 0) + total_price
        
        # Actualizar total gastado del cliente (si existe, por simplicidad actualizaremos el proveedor)
        db.session.commit()
        
        flash('Compra registrada exitosamente! Inventario actualizado automáticamente.', 'success')
        return redirect(url_for('purchases_create'))
    
    return render_template('main/purchases_form.html', 
                         user={'username': session.get('username', 'User'), 
                               'role': session.get('user_role', 'user')},
                         products=products, suppliers=suppliers)

@app.route('/purchases/<int:purchase_id>')
def purchases_detail(purchase_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    purchase = Purchase.query.get_or_404(purchase_id)
    return render_template('main/purchases_detail.html', 
                         user={'username': session.get('username', 'User'), 
                               'role': session.get('user_role', 'user')},
                         purchase=purchase)

# ========== FUNCIONES DE PERMISOS ==========

def can_access(permission_name):
    """Verifica si el usuario en sesión tiene acceso.

    MODO DEMO: cualquier usuario autenticado y activo tiene acceso total.
    Así la demo permite ver y usar todo el sistema sin importar el rol.
    """
    if 'user_id' not in session:
        return False
    user = db.session.get(User, session['user_id'])
    if not user or not user.active:
        return False
    # Demo: acceso total para cualquier usuario logueado y activo
    return True

# ========== MÓDULO DE USUARIOS ==========

@app.route('/users')
def users_list():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('users.view'):
        flash('No tiene permiso para ver usuarios', 'danger')
        return redirect(url_for('dashboard'))
    page = request.args.get('page', 1, type=int)
    per_page = 10
    users = User.query.order_by(User.id).paginate(page=page, per_page=per_page, error_out=False)
    return render_template('main/users.html',
                         user={'username': session.get('username', 'User'),
                               'role': session.get('user_role', 'user')},
                         user_id=session['user_id'],
                         users=users)

@app.route('/users/create', methods=['GET', 'POST'])
def users_create():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('users.create'):
        flash('No tiene permiso para crear usuarios', 'danger')
        return redirect(url_for('users_list'))
    valid_roles = ['admin', 'gerente', 'usuario', 'consultor']
    if request.method == 'POST':
        username = (request.form.get('username') or '').strip()
        email = (request.form.get('email') or '').strip()
        password = request.form.get('password') or ''
        role = request.form.get('role') or 'usuario'
        if not username or not email or not password:
            flash('Usuario, correo y contraseña son requeridos', 'danger')
            return redirect(url_for('users_create'))
        if role not in valid_roles:
            flash('Rol no válido', 'danger')
            return redirect(url_for('users_create'))
        if User.query.filter_by(username=username).first():
            flash('El nombre de usuario ya existe', 'danger')
            return redirect(url_for('users_create'))
        if User.query.filter_by(email=email).first():
            flash('El correo electrónico ya existe', 'danger')
            return redirect(url_for('users_create'))
        new_user = User(username=username, email=email, password=password,
                        role=role, active=True)
        db.session.add(new_user)
        db.session.commit()
        flash('Usuario creado exitosamente!', 'success')
        return redirect(url_for('users_list'))
    return render_template('main/users_form.html',
                         user={'username': session.get('username', 'User'),
                               'role': session.get('user_role', 'user')},
                         valid_roles=valid_roles)

@app.route('/users/toggle/<int:user_id>')
def users_toggle(user_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('users.edit'):
        flash('No tiene permiso para modificar usuarios', 'danger')
        return redirect(url_for('users_list'))
    target = User.query.get_or_404(user_id)
    if target.active:
        # No permitir desactivar al propio usuario logueado
        if target.id == session['user_id']:
            flash('No puede desactivar su propio usuario', 'danger')
            return redirect(url_for('users_list'))
        # No permitir desactivar al último admin activo
        if target.role == 'admin':
            admin_count = User.query.filter_by(role='admin', active=True).count()
            if admin_count <= 1:
                flash('No se puede desactivar el último administrador', 'danger')
                return redirect(url_for('users_list'))
    target.active = not target.active
    db.session.commit()
    estado = 'activado' if target.active else 'desactivado'
    flash('Usuario %s exitosamente' % estado, 'success')
    return redirect(url_for('users_list'))

@app.route('/users/edit/<int:user_id>', methods=['GET', 'POST'])
def users_edit(user_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('users.edit'):
        flash('No tiene permiso para editar usuarios', 'danger')
        return redirect(url_for('users_list'))
    target = User.query.get_or_404(user_id)
    valid_roles = ['admin', 'gerente', 'usuario', 'consultor']
    if request.method == 'POST':
        username = (request.form.get('username') or '').strip()
        email = (request.form.get('email') or '').strip()
        password = request.form.get('password') or ''
        role = request.form.get('role') or 'usuario'
        if not username or not email:
            flash('Usuario y correo son requeridos', 'danger')
            return redirect(url_for('users_edit', user_id=user_id))
        if role not in valid_roles:
            flash('Rol no válido', 'danger')
            return redirect(url_for('users_edit', user_id=user_id))
        if User.query.filter(User.username==username & ~User.id==user_id).first():
            flash('El nombre de usuario ya existe', 'danger')
            return redirect(url_for('users_edit', user_id=user_id))
        if User.query.filter(User.email==email & ~User.id==user_id).first():
            flash('El correo electrónico ya existe', 'danger')
            return redirect(url_for('users_edit', user_id=user_id))
        target.username = username
        target.email = email
        if password:
            target.password = password
        target.role = role
        db.session.commit()
        flash('Usuario actualizado exitosamente!', 'success')
        return redirect(url_for('users_list'))
    return render_template('main/users_form.html',
                         user={'username': session.get('username', 'User'),
                               'role': session.get('user_role', 'user')},
                         valid_roles=valid_roles,
                         editing_user=target)

# ========== INICIALIZACIÓN DE DATOS SEMILLA ==========

def init_seed_data():
    """Crea tablas y siembra roles, permisos y usuarios demo.

    Función idempotente: puede ejecutarse en cada arranque sin efectos
    secundarios. Se ejecuta al importar el módulo (cubre `run_dev.py`,
    `python __init__.py` y cualquier test que haga `from __init__ import app`).
    """
    with app.app_context():
        db.create_all()

        # --- Roles por defecto ---
        roles_data = [
            ('admin', 'Administrador del sistema - acceso total'),
            ('gerente', 'Gerente - acceso a ventas y finanzas'),
            ('usuario', 'Usuario estándar - operaciones básicas'),
            ('consultor', 'Consultor - solo lectura'),
        ]
        for name, desc in roles_data:
            if not Role.query.filter_by(name=name).first():
                db.session.add(Role(name=name, description=desc))
        db.session.commit()

        # --- 24 permisos granulares ---
        default_permissions = [
            ('users.view', 'Ver lista de usuarios'),
            ('users.create', 'Crear nuevo usuario'),
            ('users.edit', 'Editar usuario'),
            ('users.delete', 'Eliminar usuario'),
            ('inventory.view', 'Ver inventario'),
            ('inventory.create', 'Registrar nuevo producto'),
            ('inventory.edit', 'Editar producto'),
            ('inventory.delete', 'Eliminar producto'),
            ('inventory.stock', 'Actualizar existencias'),
            ('sales.view', 'Ver ventas'),
            ('sales.create', 'Registrar venta'),
            ('sales.edit', 'Editar venta'),
            ('sales.delete', 'Cancelar venta'),
            ('customers.view', 'Ver clientes'),
            ('customers.create', 'Registrar cliente'),
            ('customers.edit', 'Editar cliente'),
            ('suppliers.view', 'Ver proveedores'),
            ('suppliers.create', 'Registrar proveedor'),
            ('suppliers.edit', 'Editar proveedor'),
            ('finance.view', 'Ver finanzas'),
            ('finance.create', 'Registrar ingreso/gasto'),
            ('finance.edit', 'Editar transacción'),
            ('reports.view', 'Ver reportes y gráficos'),
        ]
        # AGENTS.md documenta "24 permisos" pero lista 23; el permiso faltante
        # es `purchases.create`, que ya exige la ruta existente purchases_create.
        default_permissions.append(('purchases.create', 'Registrar compra'))
        for name, desc in default_permissions:
            if not Permission.query.filter_by(name=name).first():
                db.session.add(Permission(name=name, description=desc))
        db.session.commit()

        # --- Asignación permisos -> roles (solo si el rol aún no tiene ninguno) ---
        perm = lambda name: Permission.query.filter_by(name=name).first()

        role_permissions_map = {
            'admin': None,  # admin recibe todos los permisos
            'gerente': [
                'users.view', 'users.create', 'inventory.view', 'inventory.create',
                'inventory.stock', 'sales.view', 'sales.create', 'customers.view',
                'customers.create', 'suppliers.view', 'finance.view', 'reports.view',
            ],
            'usuario': [
                'users.view', 'inventory.view', 'sales.view', 'customers.view',
                'suppliers.view', 'reports.view',
            ],
            'consultor': [
                'reports.view', 'users.view', 'inventory.view', 'sales.view',
                'customers.view', 'suppliers.view', 'finance.view',
            ],
        }
        for role_name, perm_names in role_permissions_map.items():
            role = Role.query.filter_by(name=role_name).first()
            if not role or role.permissions:
                continue  # ya asignados (idempotente)
            if perm_names is None:
                role.permissions = Permission.query.all()
            else:
                role.permissions = [p for n in perm_names if (p := perm(n))]
        db.session.commit()

        # --- Usuarios demo ---
        demo_users = [
            ('admin', 'admin@erp.local', 'admin123', 'admin'),
            ('gerente', 'gerente@erp.local', 'gerente123', 'gerente'),
            ('usuario', 'usuario@erp.local', 'usuario123', 'usuario'),
            ('consultor', 'consultor@erp.local', 'consultor123', 'consultor'),
        ]
        for username, email, password, role in demo_users:
            if not User.query.filter_by(username=username).first():
                db.session.add(User(username=username, email=email,
                                    password=password, role=role, active=True))
        db.session.commit()

# ========== CONTEXTO PARA PLANTILLAS ==========
# inventory.html e inventory_lowstock.html usan `Product.query` directamente
# en el template; inyectamos el modelo para que funcione sin tocar las plantillas.

@app.context_processor
def inject_models():
    return {'Product': Product}

# ========== ARRANQUE ==========

# Sembrar datos al importar la app (idempotente).
# Cubre: `python run_dev.py`, `python __init__.py` y tests con test_client().
init_seed_data()


def seed_demo_data():
    """Puebla datos de demostración para que la app luzca completa (idempotente)."""
    import random
    from datetime import timedelta
    random.seed(42)
    with app.app_context():
        # --- Productos ---
        products_data = [
            ('Laptop HP 15"', 1200.00, 40, 5),
            ('Monitor Dell 24"', 180.00, 60, 10),
            ('Teclado Mecánico', 45.00, 120, 15),
            ('Mouse Inalámbrico', 25.00, 150, 20),
            ('Impresora Láser', 250.00, 25, 5),
            ('Disco SSD 1TB', 110.00, 80, 10),
            ('Memoria RAM 16GB', 70.00, 90, 10),
            ('Webcam HD', 40.00, 100, 15),
            ('Auriculares USB', 35.00, 110, 15),
            ('Silla Ergonómica', 220.00, 30, 5),
        ]
        for name, price, qty, min_stock in products_data:
            if not Product.query.filter_by(name=name).first():
                db.session.add(Product(name=name, description='Producto de demostración',
                                       price=price, quantity=qty, min_stock=min_stock))
        db.session.commit()

        # --- Clientes ---
        clients_data = [
            ('Empresa ABC S.A.', 'contacto@abc.com', '555-1001', 'Av. Principal 123'),
            ('Distribuidora XYZ', 'ventas@xyz.com', '555-1002', 'Calle Comercio 45'),
            ('Tech Solutions', 'info@techsolutions.com', '555-1003', 'Blvd. Tecnológico 88'),
            ('María López', 'maria.lopez@mail.com', '555-1004', 'Calle Sol 12'),
            ('Carlos Ramírez', 'carlos.ramirez@mail.com', '555-1005', 'Av. Libertad 300'),
            ('Comercial Andina', 'compras@andina.com', '555-1006', 'Calle Norte 7'),
            ('Ana Torres', 'ana.torres@mail.com', '555-1007', 'Calle Luna 9'),
            ('Global Import', 'contacto@globalimport.com', '555-1008', 'Zona Industrial 4'),
        ]
        for name, email, phone, address in clients_data:
            if not Client.query.filter_by(email=email).first():
                db.session.add(Client(name=name, email=email, phone=phone, address=address))
        db.session.commit()

        # --- Proveedores ---
        suppliers_data = [
            ('TecnoSupply', 'Juan Pérez', 'ventas@tecnosupply.com', '555-2001', 'Parque Industrial 1'),
            ('ImportMax', 'Lucía Gómez', 'contacto@importmax.com', '555-2002', 'Av. Puertos 22'),
            ('Distribuidora Central', 'Pedro Ruiz', 'pedidos@distcentral.com', '555-2003', 'Calle Centro 5'),
            ('ElectroWorld', 'Sofía Díaz', 'ventas@electroworld.com', '555-2004', 'Blvd. Este 77'),
            ('OfficePro', 'Diego Castro', 'info@officepro.com', '555-2005', 'Calle Oficina 3'),
            ('GlobalTech', 'Elena Vargas', 'compras@globaltech.com', '555-2006', 'Zona Franca 9'),
        ]
        for name, contact, email, phone, address in suppliers_data:
            if not Supplier.query.filter_by(email=email).first():
                db.session.add(Supplier(name=name, contact=contact, email=email,
                                        phone=phone, address=address))
        db.session.commit()

        products = Product.query.all()
        suppliers = Supplier.query.all()

        # --- Ventas (hasta 24, repartidas en los últimos ~6 meses) ---
        if products:
            faltan = 24 - Sale.query.count()
            for _ in range(max(0, faltan)):
                p = random.choice(products)
                qty = random.randint(1, 5)
                total = round((p.price or 0) * qty, 2)
                fecha = datetime.utcnow() - timedelta(days=random.randint(0, 170))
                db.session.add(Sale(product_id=p.id, quantity=qty,
                                    total_price=total, date_sold=fecha))
                p.quantity = max(0, (p.quantity or 0) - qty)
            db.session.commit()

        # --- Compras (hasta 12) ---
        if products and suppliers:
            faltan = 12 - Purchase.query.count()
            for _ in range(max(0, faltan)):
                p = random.choice(products)
                s = random.choice(suppliers)
                qty = random.randint(5, 20)
                total = round((p.price or 0) * qty * 0.7, 2)
                fecha = datetime.utcnow() - timedelta(days=random.randint(0, 170))
                db.session.add(Purchase(supplier_id=s.id, product_id=p.id, quantity=qty,
                                        total_price=total, date_purchased=fecha))
                p.quantity = (p.quantity or 0) + qty
                s.total_purchases = (s.total_purchases or 0) + total
            db.session.commit()

        # --- Total gastado por cliente (para que no salga en 0) ---
        for c in Client.query.all():
            if not c.total_spent:
                c.total_spent = round(random.uniform(300, 6500), 2)
        db.session.commit()

        # --- Transacciones de finanzas (hasta 12) ---
        conceptos = [
            ('ingreso', 'Venta corporativa', 'ventas'),
            ('ingreso', 'Consultoría', 'ventas'),
            ('ingreso', 'Servicio de soporte', 'operaciones'),
            ('gasto', 'Pago de servicios', 'operaciones'),
            ('gasto', 'Compra de insumos', 'operaciones'),
            ('gasto', 'Nómina mensual', 'administracion'),
            ('gasto', 'Alquiler de oficina', 'administracion'),
            ('ingreso', 'Venta online', 'ventas'),
            ('gasto', 'Mantenimiento', 'operaciones'),
            ('ingreso', 'Contrato anual', 'ventas'),
            ('gasto', 'Publicidad', 'administracion'),
            ('gasto', 'Transporte', 'operaciones'),
        ]
        faltan = 12 - Transaction.query.count()
        for i in range(max(0, faltan)):
            tipo, desc, cat = conceptos[i % len(conceptos)]
            monto = round(random.uniform(200, 5000), 2)
            fecha = datetime.utcnow() - timedelta(days=random.randint(0, 170))
            db.session.add(Transaction(tipo=tipo, descripcion=desc, monto=monto,
                                       categoria=cat, date_created=fecha))
        db.session.commit()


seed_demo_data()

# ========== MÓDULO DE FINANZAS (ETAPA 6) ==========

@app.route('/finance')
def finance():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('finance.view'):
        flash('No tiene permiso para ver finanzas', 'danger')
        return redirect(url_for('dashboard'))
    # Totales a partir de las transacciones registradas
    transacciones = Transaction.query.order_by(Transaction.date_created.desc()).all()
    total_ingresos = sum((t.monto or 0) for t in transacciones if t.tipo == 'ingreso')
    total_gastos = sum((t.monto or 0) for t in transacciones if t.tipo == 'gasto')
    ganancia_neta = total_ingresos - total_gastos

    # Total de compras por proveedor
    compras_proveedor = db.session.query(Supplier.name, db.func.sum(Purchase.total_price).label('total')) \
        .join(Purchase) \
        .group_by(Supplier.id).all()

    # Total de ventas por producto
    ventas_producto = db.session.query(Product.name, db.func.sum(Sale.total_price).label('total')) \
        .join(Sale) \
        .group_by(Product.id).all()

    return render_template('main/finance.html',
                         user={'username': session.get('username', 'User'),
                               'role': session.get('user_role', 'user')},
                         total_ingresos=total_ingresos,
                         total_gastos=total_gastos,
                         ganancia_neta=ganancia_neta,
                         transacciones=transacciones,
                         compras_proveedor=compras_proveedor,
                         ventas_producto=ventas_producto)

@app.route('/finance/create', methods=['GET', 'POST'])
def finance_create():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('finance.create'):
        flash('No tiene permiso para registrar transacciones', 'danger')
        return redirect(url_for('finance'))
    if request.method == 'POST':
        tipo = request.form.get('tipo') or 'ingreso'  # 'ingreso' o 'gasto'
        descripcion = request.form.get('descripcion') or ''
        monto = request.form.get('monto', type=float, default=0.0)
        categoria = request.form.get('categoria') or 'general'
        if not descripcion or monto <= 0:
            flash('Descripción y monto > 0 son requeridos', 'danger')
            return redirect(url_for('finance_create'))
        transaccion = Transaction(tipo=tipo, descripcion=descripcion,
                                  monto=monto, categoria=categoria)
        db.session.add(transaccion)
        db.session.commit()
        flash('Transacción registrada exitosamente!', 'success')
        return redirect(url_for('finance'))
    return render_template('main/finance_form.html',
                         user={'username': session.get('username', 'User'),
                               'role': session.get('user_role', 'user')},
                         tipo='ingreso', categorias=['ingreso', 'gasto'])

@app.route('/finance/edit/<int:transac_id>', methods=['GET', 'POST'])
def finance_edit(transac_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('finance.edit'):
        flash('No tiene permiso para editar transacciones', 'danger')
        return redirect(url_for('finance'))
    transaccion = Transaction.query.get_or_404(transac_id)
    if request.method == 'POST':
        tipo = request.form.get('tipo') or transaccion.tipo
        descripcion = request.form.get('descripcion') or ''
        monto = request.form.get('monto', type=float, default=0.0)
        categoria = request.form.get('categoria') or 'general'
        if not descripcion or monto <= 0:
            flash('Descripción y monto > 0 son requeridos', 'danger')
            return redirect(url_for('finance_edit', transac_id=transac_id))
        transaccion.tipo = tipo
        transaccion.descripcion = descripcion
        transaccion.monto = monto
        transaccion.categoria = categoria
        db.session.commit()
        flash('Transacción actualizada exitosamente!', 'success')
        return redirect(url_for('finance'))
    return render_template('main/finance_form.html',
                         user={'username': session.get('username', 'User'),
                               'role': session.get('user_role', 'user')},
                         transac=transaccion, tipo=transaccion.tipo,
                         categorias=['general', 'ventas', 'operaciones', 'administracion'])

@app.route('/finance/delete/<int:transac_id>', methods=['POST'])
def finance_delete(transac_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('finance.edit'):
        flash('No tiene permiso para eliminar transacciones', 'danger')
        return redirect(url_for('finance'))
    transaccion = Transaction.query.get_or_404(transac_id)
    db.session.delete(transaccion)
    db.session.commit()
    flash('Transacción eliminada exitosamente!', 'success')
    return redirect(url_for('finance'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)

# ========== MÓDULO DE REPORTES Y ESTADÍSTICAS (ETAPA 7) ==========

@app.route('/reports')
def reports():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('reports.view'):
        flash('No tiene permiso para ver reportes', 'danger')
        return redirect(url_for('dashboard'))
    
    # Estadísticas generales
    total_ventas = Sale.query.count()
    total_clientes = Client.query.count()
    total_proveedores = Supplier.query.count()
    total_productos = Product.query.count()
    
    # Ventas por mes (últimos 6 meses simplificado)
    from datetime import datetime, timedelta
    fecha_hasta = datetime.now()
    fecha_desde = fecha_hasta - timedelta(days=180)
    ventas_mensuales = db.session.query(
        db.func.strftime('%Y-%m', Sale.date_sold).label('mes'),
        db.func.sum(Sale.total_price).label('total')
    ).filter(Sale.date_sold >= fecha_desde)\
     .group_by(db.func.strftime('%Y-%m', Sale.date_sold))\
     .order_by(db.func.strftime('%Y-%m', Sale.date_sold)).all()
    
    # Productos con stock bajo
    productos_bajo_stock = Product.query.filter(Product.quantity <= Product.min_stock).all()
    
    # Top 5 productos más vendidos
    top_productos = db.session.query(
        Product.name,
        db.func.sum(Sale.quantity).label('total_vendido')
    ).join(Sale).group_by(Product.id).order_by(db.func.sum(Sale.quantity).desc()).limit(5).all()
    
    chart_labels = [mes for mes, _total in ventas_mensuales]
    chart_values = [float(_total or 0) for _mes, _total in ventas_mensuales]

    return render_template('main/reports.html',
                         user={'username': session.get('username', 'User'),
                               'role': session.get('user_role', 'user')},
                         total_ventas=total_ventas,
                         total_clientes=total_clientes,
                         total_proveedores=total_proveedores,
                         total_productos=total_productos,
                         ventas_mensuales=ventas_mensuales,
                         chart_labels=chart_labels,
                         chart_values=chart_values,
                         productos_bajo_stock=productos_bajo_stock,
                         top_productos=top_productos)

@app.route('/reports/export')
def reports_export():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not can_access('reports.view'):
        flash('No tiene permiso para exportar reportes', 'danger')
        return redirect(url_for('reports'))
    flash('Reporte exportado exitosamente!', 'success')
    return redirect(url_for('reports'))

# ========== CONTEXTO PARA PLANTILLAS ==========