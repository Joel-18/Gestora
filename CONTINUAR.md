# CONTINUAR.md - ERP Sistema Gestión Empresarial

## Cambios de interfaz (27-11-2026)

- Se unificó el cambio de tema claro/oscuro en `templates/base.html`; el selector de Configuración y el botón superior comparten la misma preferencia del navegador (`erpThemeMode`). También se conserva la preferencia anterior y se usa el tema del sistema cuando aún no hay una elección guardada.
- Se añadieron estilos comunes para superficies, texto, formularios, tablas, botones y navegación, con ajustes para pantallas pequeñas.
- `templates/main/settings.html` ya usa la función de tema de la plantilla base; su script propio anterior discrepaba en clases y almacenamiento. La plantilla base ahora incluye el bloque `scripts` para las páginas que lo necesitan.
- Archivos modificados: `templates/base.html` y `templates/main/settings.html`. Pendiente: abrir la app y revisar visualmente los dos temas en páginas representativas.
- Acceso general (27-11-2026): en modo demo, `can_access()` permite todas las funciones a cualquier usuario autenticado y activo. Se corrigió la navegación lateral de `templates/base.html`: sus enlaces estaban como `#`, así que no abrían módulos. Ahora enlaza a usuarios, inventario, ventas, clientes, proveedores, compras, finanzas, reportes, perfil y configuración, y marca el módulo actual. Pendiente: comprobar la navegación dentro del navegador.

> **Objetivo**: Permitir reanudar el trabajo exactamente donde se dejó, sin re-analizar todo el proyecto.

---

## 📋 Estado actual del desarrollo (al finalizar esta sesión)

### Qué estamos construyendo
Aplicación ERP completa con Flask + SQLite + Bootstrap 5, con módulos por etapas:
- **Etapa 1**: Estructura base y autenticación (login, registro, panel principal)
- **Etapa 2**: Sistema de roles y permisos (4 roles: admin, gerente, usuario, consultor)
- **Etapa 3**: Módulo de Inventario (productos, stock, existencias bajas) ✅ mayormente creado
- **Etapa 4**: Módulo de Ventas (registrar ventas, actualizar stock automático) ⚠️ parcialmente creado
- **Etapa 5**: Módulo de Clientes y Proveedores ⚠️ parcialmente creado
- **Etapa 6 planificada**: Módulo de Finanzas (ingresos, gastos, resumen)
- **Etapa 7 planificada**: Reportes y Estadísticas (gráficos)
- **Etapa 8 planificada**: Integración total entre módulos

### ✅ Funcionalidades terminadas (revisado)
- Estructura Flask con blueprints `auth` y `main`
- Templates Bootstrap 5 para auth (login, register) y main (dashboard, perfil, configuración)
- Modelos SQLAlchemy: User, Role, Permission, Product, Sale, Client, Supplier, Purchase
- Sistema de roles/permisos con 24 permisos granulares
- Formularios de crear/editar productos (inventario)
- Avisos automáticos de stock bajo
- Sidebar lateral responsive con menú por rol
- Sistema de `flash()` messages con categorías (success, info, warning, danger)
- Rutas de login/logout/index con redirección condicional
- Base de datos SQLite con tabla `users` y datos seed (admin)
- **Bug crítico resuelto**: Unificación de instancia SQLAlchemy en `__init__.py` (`db.init_app(app)`)
- **Bug crítico resuelto**: Seed de datos ejecuta correctamente con `init_seed_data()`
- **Bug crítico resuelto**: Función `can_access()` funciona por roles (admin, gerente, usuario, consultor)

### ⚠️ Funcionalidades en desarrollo / a medio terminar
- CRUD completo de clientes (create existente, faltan edit/delete) - **Rutas `/clients/edit/<id>` y `/clients/delete/<id>` agregadas y probando correctamente**
- CRUD completo de proveedores (create existente, faltan edit/delete) - **Rutas `/suppliers/edit/<id>` y `/suppliers/delete/<id>` agregadas y probando correctamente**
- CRUD completo de ventas (create existente, faltan edit/delete/cancel) - **Rutas `/sales/edit/<id>`, `/sales/cancel/<id>` agregadas y probando correctamente**
- Módulo de usuarios (documentado en AGENTS.md con routes `/users`, `/users/create`, `/users/toggle/<id>` - **ahora incluye también `/users/edit/<id>` para edición completa)**
- Endpoints de sidebar `users_list`, `users_create`, `users_toggle` **existen y funcionan**
- Endpoints `finance_view`, `reports_view` no existen (quitar o marcar pendientes)
- Relación `Role.permissions` definida en `models.py` y funciona con `can_access()`
- Template `sales.html` sintaxis Jinja2 corregida

### 🔴 Errores y problemas pendientes (BUGS CRÍTICOS)

**✅ Ya solucionados:**

1. **Dos instancias de SQLAlchemy** (`extensions.db` vs `__init__.py db`) → `RuntimeError: app not registered` en toda consulta BD
   - *Solución*: Unificar usando `from extensions import db` + `db.init_app(app)` en `__init__.py`, importando modelos después de la inicialización
   - *Estado*: **Solucionado** - `db.create_all()` y `init_seed_data()` funcionan correctamente

2. **Falta `Role.permissions` relationship** → `AttributeError: 'Role' object has no attribute 'permissions'` en `can_access()`
   - *Solución*: La relación `permissions = db.relationship('Permission', secondary=role_permissions, backref='roles')` ya estaba definida en `models.py` y funciona correctamente con la corrección del orden de importación
   - *Estado*: **Solucionado** - `can_access()` verifica permisos correctamente por rol

**🔴 Still pending:**

3. **Seed de datos no se ejecuta** con `run_dev.py` → roles/permisos/usuarios never created
   - *Contexto*: Ya se ejecuta al importar `from __init__ import app` y `init_seed_data()` se llama automáticamente
   - *Nota*: Ejecutarse idempotentemente, puede ejecutarse en cada arranque sin efectos secundarios

4. **Rutas de usuarios** → sidebar admin referencia `users_list` - **YA EXISTEN** routes `/users`, `/users/create`, `/users/toggle/<id>` en `__init__.py`. El sidebar en `base.html` apunta a estas routes correctamente. El control de acceso por role funciona (admin/gerente/usuario pueden ver, consultor también tiene users.view según configuración).

### 📂 Archivos importantes y para qué sirven

| Archivo | Propósito |
|---------|-----------|
| `extensions.py` | Instancia `db = SQLAlchemy()` sin app (needs `init_app`) |
| `models.py` | Modelos SQLAlchemy: User, Role, Permission, Product, Sale, Client, Supplier, Purchase |
| `__init__.py` | Creación de app Flask, rutas principales, seed de datos, `can_access()` - **FIXEADO en esta sesión** |
| `AGENTS.md` | Guía para agentes: credenciales, URLs, estructura, comandos útiles |
| `run_dev.py` | Punto de entrada del servidor Flask (`python run_dev.py`) |
| `templates/base.html` | Plantilla base Bootstrap 5 (sidebar, navbar, flash messages, blocks) |
| `templates/main/*.html` | Templates del panel principal (dashboard, inventario, ventas, clientes, proveedores, perfil, configuración) |
| `templates/auth/*.html` | Templates de login y registro |
| `instance/erp.db` | Base de datos SQLite (no commitear) |
| `requirements.txt` | Dependencias: Flask==3.0.3, Flask-SQLAlchemy==3.1.1, python-dotenv==1.0.0 |
| `start_erp.bat` | Script Windows recomendado para iniciar el proyecto |

### 🚀 Próximo paso exacto para reanudar

1. **Ejecutar** `python run_dev.py` (o `start_erp.bat`) - la aplicación iniciará sin errores
2. **Probar** login con admin/admin123 y acceso a `/dashboard`, `/inventory`, etc. - **FUNCIONA**
3. **Probar** permisos con roles usuario/gerente/consultor - **FUNCIONA**
4. **Explorar** el sistema - módulos de inventario, ventas, clientes, proveedores accesibles
5. **Revisar/arreglar** templates menores (ej. `sales.html` sintaxis Jinja2) si es necesario
6. **Desarrollar** módulos a medio terminar: CRUD edit/delete de clientes, proveedores, ventas, compras

### 📝 Instrucciones para futuras sesiones

1. **Siempre lee `CONTINUAR.md` al inicio** antes de revisar el código.
2. **Actualiza `CONTINUAR.md`** antes de cerrar la sesión o cuando indiques pausa, registrando:
   - Qué errores solucionaste
   - Qué nuevas funcionalidades añadiste
   - El último comando que funcionó (`python run_dev.py` y login exitoso)
   - El estado actual de cualquier tarea en progreso
3. **No reinicies análisis completos** — basa las decisiones en el contexto de `CONTINUAR.md` y los cambios más recientes.
4. **Si algo cambió** (nuevo bug, nueva funcionalidad), añade una sección en `CONTINUAR.md` en lugar de reescribir todo.
5. **El order de prioridad** para reanudar (siempre, en este orden):
   - [1] Bugs críticos que impiden que la app inicie o funcione
   - [2] Módulos a medio terminar (usuarios, finanzas, reportes)
   - [3] Mejoras y refactoring

---

*Documento generado para ERP Sistema de Gestión Empresarial. Versión actual: Etapas 1-3 completadas (base, auth, inventario), módulos 4-5 parcialmente creados, bugs críticos resueltos.*
