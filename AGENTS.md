# ERP Sistema - AGENTS.md

> **Importante**: Antes de hacer cualquier otra cosa, lee `CONTINUAR.md` para conocer el estado actual y los pasos siguientes. Este archivo te indicará en qué punto exactamente detenerte y qué hacer al reanudar.

Guía compacta para agentes OpenCode que trabajan en este proyecto ERP.

---

## ⚡ Inicio Rápido

**Comandos esenciales:**

```bash
# Instalar dependencias
python -m pip install -r requirements.txt

# Iniciar servidor de desarrollo
python run_dev.py

# La aplicación estará en: http://127.0.0.1:5000
```

---

## 🔐 Credenciales de Acceso

| Usuario | Contraseña | Rol | Permisos |
|---------|------------|-----|----------|
| `admin` | `admin123` | Admin | Acceso total a todo el sistema |
| `gerente` | `gerente123` | Gerente | Ventas, Clientes, Inventario, Finanzas, Reportes |
| `usuario` | `usuario123` | Usuario | Inventario, Ventas, Reportes (básico) |
| `consultor` | `consultor123` | Consultor | Solo lectura (Reportes) |

---

## 🌐 URLs Principales

- `http://127.0.0.1:5000/login` - Pantalla de inicio de sesión
- `http://127.0.0.1:5000/register` - Registro de nueva cuenta
- `http://127.0.0.1:5000/` - Redirige al login si no está autenticado
- `http://127.0.0.1:5000/dashboard` - Panel principal (requiere auth)
- `http://127.0.0.1:5000/profile` - Perfil de usuario
- `http://127.0.0.1:5000/settings` - Configuración del sistema
- `http://127.0.0.1:5000/users` - Lista de usuarios con paginación
- `http://127.0.0.1:5000/users/create` - Crear nuevo usuario
- `http://127.0.0.1:5000/users/toggle/<id>` - Activar/desactivar usuario

---

## 📁 Estructura del Proyecto

```
/erp_demo/
├── app/                # Módulo principal Flask
├── instance/           # Base de datos SQLite (erp.db)
├── static/             # Recursos estáticos CSS/JS
├── templates/
│   ├── auth/           # Templates de login/registro
│   └── main/           # Templates del panel principal
├── extensions.py         # SQLAlchemy db instance
├── models.py           # Modelos: User, Role, Permission
├── config.py           # Configuración de la app
├── requirements.txt    # Dependencias: Flask, Flask-SQLAlchemy
├── run_dev.py          # Punto de entrada del servidor
└── __init__.py         # Creación de la app Flask
```

---

## 👤 Sistema de Roles y Permisos

**4 roles definidos:**
- `admin` - Todo el sistema, CRUD completo
- `gerente` - Ventas, clientes, inventario básico, finanzas, reportes
- `usuario` - Operaciones básicas: ver inventario, ventas, reportes
- `consultor` - Solo lectura: ver reportes y datos

**24 permisos granulares:**
- users.view, users.create, users.edit, users.delete
- inventory.view, inventory.create, inventory.edit, inventory.delete, inventory.stock
- sales.view, sales.create, sales.edit, sales.delete
- customers.view, customers.create, customers.edit
- suppliers.view, suppliers.create, suppliers.edit
- finance.view, finance.create, finance.edit
- reports.view

**Verificar permiso:** `can_access('permission_name')` en el código Python.

---

## 🛠️ Comandos Útiles

```bash
# Inicializar/base de datos (solo la primera vez)
python -c "from __init__ import app; app.app_context().push(); from __init__ import db; db.create_all()"

# Verificar routes disponibles
python -c "from __init__ import app; print([rule.rule for rule in app.url_map.iter_rules()])"

# Probar que el usuario admin puede acceder
# El admin tiene permisos ilimitados, los otros roles están restringidos
```

---

## ⚠️ Gotchas y Consideraciones

1. **Contraseñas en texto plano:** El sistema usa contraseñas sin hash (solo para demo). En producción usar `bcrypt` o `werkzeug.security`.

2. **Sesión en memoria:** Las sesiones Flask usan cookies firmadas. Cerrar el navegador o limpiar cookies hace logout.

3. **Base de datos SQLite:** Archivo `instance/erp.db`. No usar en producción con múltiples concurrentes sin configuración adecuada.

4. **Cambios de rol:** Los permisos se asignan por rol. Cambiar el `role` de un usuario afecta inmediatamente sus accesos.

5. **Usuario admin por defecto:** Siempre crear el usuario admin después de migrar la base de datos.

---

## 🧪 Pruebas Rápidas

```bash
# 1. Iniciar servidor
python run_dev.py

# 2. Probar login admin
# Ir a http://127.0.0.1:5000/login con usuario: admin / password: admin123

# 3. Probar restricciones de rol
# Login como 'usuario' y intentar acceder a /users -> debe denegar acceso
# Login como 'admin' y /users -> debe permitir acceso

# 4. Probar creación de usuario
# Solo usuarios con permiso 'users.create' pueden crear
# Admin y gerente tienen este permiso
```

---

## 📝 Convenciones del Proyecto

- **Diseño:** Bootstrap 5 + CSS personalizado, apariencia profesional y limpia
- **Responsive:** Sidebar lateral que se adapta a móviles/desktop
- **Flash messages:** Todos los feedbacks al usuario usan `flash()` con categorías (success, info, warning, danger)
- **Templates:** Heredan de `base.html`, blocks: title, content, scripts
- **Rutas:** Blueprints separadas: `auth` y `main`
- **Modelos:** SQLAlchemy ORM con SQLite en desarrollo

---

## 📂 Archivos Importantes para Modificar

Si añade nuevas funcionalidades:

1. **models.py** - Agregar nuevos modelos (Productos, Ventas, etc.)
2. **__init__.py** - Registrar nuevos blueprints y routes
3. **templates/main/** - Crear templates HTML para nuevas vistas
4. **templates/auth/** - Si necesitan auth adicional
5. **AGENTS.md** - Actualizar si cambia la estructura o comandos

---

## 🔧 Flujo de Desarrollo

1. `python run_dev.py` - Iniciar servidor
2. Probar en navegador
3. Modificar código Python o templates
4. El servidor se recarga automáticamente (modo debug)
5. Reiniciar si es necesario después de cambios de modelo

---

*Este archivo fue generado para el proyecto ERP Sistema de Gestión Empresarial.*
*Desarrollado con Flask, SQLite y Bootstrap 5.*