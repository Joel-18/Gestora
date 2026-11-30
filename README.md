# ERP Sistema - Gestión Empresarial

Aplicación moderna para administrar una empresa desde un solo lugar.

## 📋 Estado Actual: Etapa 3 - Módulo de Inventario

El proyecto se está desarrollando por etapas. Actualmente en la **Etapa 3**: Módulo de Inventario completo.

## 🚀 Cómo Ejecutar el Proyecto

### Opción 1: Usando el script por lotes (Recomendado para Windows)

```bash
# Ejecutar el script de inicio
start_erp.bat
```

### Opción 2: Usando Python directamente

```bash
# Instalar dependencias (solo la primera vez)
python -m pip install -r requirements.txt

# Iniciar el servidor
python run_dev.py
```

### Opción 3: Usando npm (si tienes Node.js instalado)

```bash
npm install
npm start
```

> **Nota:** Si `npm run dev` o `npm start` fallan, usa la Opción 2 ya que este proyecto usa Python/Flask, no Node.js.

## 🌐 Acceso a la Aplicación

Una vez iniciado el servidor, abre tu navegador en:

**http://127.0.0.1:5000**

## 🔐 Credenciales de Acceso

| Usuario | Contraseña | Rol |
|---------|------------|-----|
| `admin` | `admin123` | Administrador - Acceso total |
| `gerente` | `gerente123` | Gerente - Ventas, Clientes, Inventario, Finanzas, Reportes |
| `usuario` | `usuario123` | Usuario - Inventario, Ventas, Reportes (básico) |
| `consultor` | `consultor123` | Consultor - Solo lectura |

## 📁 Estructura del Proyecto

```
/erp_demo/
├── app/                # Módulo principal Flask (vacío en esta versión)
├── instance/           # Base de datos SQLite (erp.db)
├── static/             # Recursos estáticos CSS/JS
├── templates/
│   ├── auth/           # login.html, register.html
│   └── main/           # Dashboard, inventario, perfil, configuración
├── extensions.py        # SQLAlchemy db instance
├── models.py           # Modelos: User, Role, Permission, Product, Sale
├── config.py           # Configuración de la app
├── requirements.txt     # Dependencias: Flask, Flask-SQLAlchemy
├── run_dev.py          # Punto de entrada del servidor
├── __init__.py         # Creación de la app Flask
├── package.json        # Configuración npm (scripts de ayuda)
├── AGENTS.md           # Guía para agentes OpenCode
└── README.md           # Esta documentación
```

## 📦 Módulos Implementados

### Etapa 1: Estructura Base y Autenticación
- Sistema de login/logout
- Panel principal con diseño responsive
- Base de datos SQLite configurada

### Etapa 2: Sistema de Roles y Permisos
- 4 roles: admin, gerente, usuario, consultor
- 24 permisos granulares
- Gestión completa de usuarios (CRUD)

### Etapa 3: Módulo de Inventario ✅
- Registro de productos con nombre, descripción, precio, stock
- Control de existencias con stock mínimo
- Avisos automáticos de stock bajo
- Formularios de crear/editar productos
- Sidebar navegable por roles

## 🛠️ Scripts Disponibles

### package.json (Node.js)

```json
{
  "scripts": {
    "start": "python run_dev.py",
    "dev": "python run_dev.py",
    "install": "python -m pip install -r requirements.txt",
    "test": "echo 'No tests configured yet'",
    "lint": "echo 'No lint configured yet'",
    "build": "echo 'Build step - could minify CSS/JS'",
    "css": "echo 'CSS processing - use Bootstrap CDN'",
    "js": "echo 'JS processing - use Bootstrap CDN'"
  }
}
```

### start_erp.bat (Windows - Recomendado)

Un script por lotes que:
1. Verifica que Python esté instalado
2. Instala dependencias si es necesario
3. Inicia el servidor Flask
4. Muestra credenciales de acceso
5. Mantiene la ventana abierta

## 📝 Desarrollo

### Añadir nuevas funcionalidades:

1. **models.py** - Agregar nuevos modelos (Productos, Ventas, etc.)
2. **__init__.py** - Registrar nuevos blueprints y routes
3. **templates/main/** - Crear templates HTML para nuevas vistas
4. **templates/auth/** - Si necesitan auth adicional
5. **AGENTS.md** - Actualizar si cambia la estructura

### Probar localmente:

```bash
# 1. Iniciar servidor
python run_dev.py

# 2. Probar en navegador http://127.0.0.1:5000

# 3. Probar login con los diferentes roles
#    - admin: todos los permisos
#    - gerente: permisos de gerente
#    - usuario: operaciones básicas
#    - consultor: solo lectura
```

## 📂 Próximas Etapas Planificadas

- **Etapa 4**: Módulo de Ventas (registrar ventas, generar comprobantes, actualizar inventario automáticamente)
- **Etapa 5**: Módulo de Clientes y Proveedores (gestión completa)
- **Etapa 6**: Módulo de Finanzas (ingresos, gastos, resumen económico)
- **Etapa 7**: Reportes y Estadísticas (gráficos y rendimiento)
- **Etapa 8**: Integración total entre todos los módulos

---

*Proyecto en desarrollo activo. Versión actual: Etapa 3 completada (Inventario).*