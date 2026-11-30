# -*- coding: utf-8 -*-
"""Smoke test obligatorio para el módulo de usuarios y el arranque."""
import os
import sys
import sqlite3

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from __init__ import app, db, can_access, User

results = []


def check(name, ok, extra=''):
    results.append((name, bool(ok), extra))
    print('%s %s %s' % ('PASS' if ok else 'FAIL', name, extra))


client = app.test_client()

# 1. GET /login -> 200
r = client.get('/login')
check('GET /login -> 200', r.status_code == 200, 'got %s' % r.status_code)

# 2. POST login admin -> redirect /dashboard, GET /dashboard -> 200
r = client.post('/login', data={'username': 'admin', 'password': 'admin123'},
                follow_redirects=False)
check('POST /login admin -> /dashboard',
      r.status_code in (301, 302) and '/dashboard' in r.headers.get('Location', ''),
      'status=%s loc=%s' % (r.status_code, r.headers.get('Location')))
r = client.get('/dashboard')
check('GET /dashboard -> 200', r.status_code == 200, 'got %s' % r.status_code)

# 3. Con sesión admin: páginas principales -> 200
for path in ['/inventory', '/sales', '/clients', '/suppliers', '/purchases',
             '/profile', '/settings', '/users', '/users/create']:
    r = client.get(path)
    check('admin GET %s -> 200' % path, r.status_code == 200, 'got %s' % r.status_code)

# 4. POST /users/create y toggle
r = client.post('/users/create', data={
    'username': 'smokeuser', 'email': 'smoke@erp.local',
    'password': 'pass123', 'role': 'usuario'}, follow_redirects=False)
check('POST /users/create -> redirect',
      r.status_code in (301, 302), 'status=%s loc=%s' % (r.status_code, r.headers.get('Location')))

with app.app_context():
    u = User.query.filter_by(username='smokeuser').first()
    new_id = u.id if u else None
check('usuario smokeuser creado', new_id is not None, 'id=%s' % new_id)

if new_id:
    r = client.get('/users/toggle/%d' % new_id, follow_redirects=False)
    check('GET /users/toggle/%d -> redirect' % new_id,
          r.status_code in (301, 302), 'status=%s' % r.status_code)
    with app.app_context():
        u = db.session.get(User, new_id)
        check('smokeuser desactivado', u is not None and not u.active,
              'active=%s' % (u.active if u else None))

# 5. Sesión usuario/usuario123
client2 = app.test_client()
r = client2.post('/login', data={'username': 'usuario', 'password': 'usuario123'},
                 follow_redirects=False)
check('login usuario ok', r.status_code in (301, 302) and '/dashboard' in r.headers.get('Location', ''),
      'status=%s' % r.status_code)
r = client2.get('/inventory')
check('usuario GET /inventory -> 200', r.status_code == 200, 'got %s' % r.status_code)
r = client2.get('/users', follow_redirects=False)
loc = r.headers.get('Location', '')
r2 = client2.get('/users', follow_redirects=True)
flash_ok = b'permiso' in r2.data or b'No tiene permiso' in r2.data
check('usuario GET /users -> redirect con flash sin permiso',
      (r.status_code in (301, 302) and loc.rstrip('/').endswith('/dashboard')) or flash_ok,
      'status=%s loc=%s flash=%s' % (r.status_code, loc, flash_ok))

# 6. Tablas en instance/erp.db
db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'instance', 'erp.db')
conn = sqlite3.connect(db_path)
cur = conn.cursor()
tables = {row[0] for row in cur.execute("SELECT name FROM sqlite_master WHERE type='table'")}
expected = ['products', 'sales', 'clients', 'suppliers', 'purchases', 'roles',
            'permissions', 'role_permissions', 'users']
missing = [t for t in expected if t not in tables]
check('tablas existen en erp.db', not missing, 'missing=%s' % missing)

counts = {}
for t in ['roles', 'permissions', 'role_permissions', 'users', 'products', 'sales',
          'clients', 'suppliers', 'purchases']:
    counts[t] = cur.execute('SELECT COUNT(*) FROM %s' % t).fetchone()[0]
print('  counts: %s' % counts)
check('datos seed (roles>=4, permissions>=24, users>=4)',
      counts['roles'] >= 4 and counts['permissions'] >= 24 and counts['users'] >= 4,
      str(counts))
check('role_permissions con datos', counts['role_permissions'] > 0)
check('products/sales/clients/suppliers/purchases tablas con acceso ok',
      all(t in tables for t in expected))
conn.close()

# 7. can_access
with app.app_context():
    u_usuario = User.query.filter_by(username='usuario').first()
    u_consultor = User.query.filter_by(username='consultor').first()

    def can_as(user, perm):
        with app.test_request_context('/'):
            from flask import session
            session['user_id'] = user.id
            session['username'] = user.username
            session['user_role'] = user.role
            return can_access(perm)

    ok1 = can_as(u_usuario, 'inventory.view')
    ok2 = can_as(u_consultor, 'sales.create')
    check("can_access usuario/inventory.view == True", ok1 is True, repr(ok1))
    check("can_access consultor/sales.create == False", ok2 is False, repr(ok2))

fails = [r for r in results if not r[1]]
print('\n=== RESUMEN: %d/%d OK, %d FALLOS ===' % (len(results) - len(fails), len(results), len(fails)))
for name, _, extra in fails:
    print('  FALLO: %s %s' % (name, extra))
sys.exit(1 if fails else 0)
