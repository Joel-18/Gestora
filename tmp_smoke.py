# -*- coding: utf-8 -*-
"""Smoke test obligatorio para el ERP (Tarea A + Tarea B)."""
import sys
import sqlite3
import traceback

sys.path.insert(0, '.')

FAILED = []


def check(label, cond, detail=''):
    status = 'PASS' if cond else 'FAIL'
    if not cond:
        FAILED.append(label)
    print('[%s] %s%s' % (status, label, (' -> ' + str(detail)) if detail else ''))


# ---------- Importar la app (ejecuta init_seed_data automáticamente) ----------
try:
    from __init__ import app, can_access, db
    from models import User, Role, Permission, role_permissions
    print('import OK')
except Exception:
    traceback.print_exc()
    sys.exit(1)

c = app.test_client()

# ---------- 1. GET /login -> 200 ----------
r = c.get('/login')
check('1. GET /login -> 200', r.status_code == 200, r.status_code)

# ---------- 2. POST /login admin -> redirect /dashboard; GET /dashboard -> 200 ----------
r = c.post('/login', data={'username': 'admin', 'password': 'admin123'},
           follow_redirects=False)
loc = r.headers.get('Location', '')
check('2a. POST /login admin redirige a /dashboard',
      r.status_code in (302, 303) and loc.endswith('/dashboard'),
      '%s %s' % (r.status_code, loc))
r = c.get('/dashboard')
check('2b. GET /dashboard con sesion admin -> 200', r.status_code == 200, r.status_code)

# ---------- 3. Paginas principales con sesion admin -> 200 ----------
for url in ['/inventory', '/sales', '/clients', '/suppliers', '/purchases',
            '/profile', '/settings']:
    try:
        r = c.get(url)
        check('3. GET %s -> 200' % url, r.status_code == 200,
              r.status_code if r.status_code != 200 else '')
    except Exception as e:
        check('3. GET %s -> 200' % url, False,
              '%s: %s' % (type(e).__name__, str(e).splitlines()[0]))

# ---------- 4. Nuevas rutas /users y /users/create -> 200 ----------
for url in ['/users', '/users/create']:
    try:
        r = c.get(url)
        check('4. GET %s -> 200' % url, r.status_code == 200, r.status_code)
    except Exception as e:
        check('4. GET %s -> 200' % url, False,
              '%s: %s' % (type(e).__name__, str(e).splitlines()[0]))

# ---------- 5. Tablas y datos semilla en instance/erp.db ----------
con = sqlite3.connect('instance/erp.db')
tables = {row[0] for row in con.execute(
    "select name from sqlite_master where type='table'")}
required = ['products', 'sales', 'clients', 'suppliers', 'purchases',
            'roles', 'permissions', 'role_permissions', 'users']
missing = [t for t in required if t not in tables]
check('5a. Tablas requeridas existen', not missing, 'faltan: %s' % missing)

counts = {}
for t in ['roles', 'permissions', 'role_permissions', 'users']:
    counts[t] = con.execute('select count(*) from %s' % t).fetchone()[0]
check('5b. Roles sembrados (4)', counts['roles'] == 4, counts)
check('5c. Permisos sembrados (24)', counts['permissions'] == 24, counts)
check('5d. Asignaciones rol-permiso > 0', counts['role_permissions'] > 0, counts)
user_rows = con.execute(
    'select username, password, role, active from users').fetchall()
expected = {'admin', 'gerente', 'usuario', 'consultor'}
check('5e. Usuarios demo presentes',
      expected.issubset({u[0] for u in user_rows}), user_rows)
con.close()

# ---------- 6. can_access por rol ----------
def can_access_as(username, perm):
    with app.test_request_context('/'):
        u = User.query.filter_by(username=username).first()
        from flask import session
        session['user_id'] = u.id
        return can_access(perm)

checks6 = [
    ('usuario', 'inventory.view', True),
    ('usuario', 'sales.create', False),
    ('consultor', 'sales.create', False),
    ('consultor', 'reports.view', True),
    ('consultor', 'inventory.view', True),
    ('gerente', 'users.create', True),
    ('gerente', 'users.edit', False),
    ('admin', 'users.delete', True),
]
for username, perm, expected_val in checks6:
    got = can_access_as(username, perm)
    check('6. can_access(%r) para %r == %s' % (perm, username, expected_val),
          got == expected_val, 'obtenido=%s' % got)

# ---------- Resumen ----------
print()
if FAILED:
    print('SMOKE TEST: %d FALLAS' % len(FAILED))
    for f in FAILED:
        print('  -', f)
    sys.exit(1)
print('SMOKE TEST: TODO OK')
