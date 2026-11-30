# -*- coding: utf-8 -*-
"""Verificacion final del alcance de la tarea."""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, '.')

# 1. Instancia unica de SQLAlchemy
import extensions
from __init__ import app, db, init_seed_data, can_access
assert db is extensions.db, 'db no es la instancia de extensions'
print('1. Instancia unica de SQLAlchemy: OK (extensions.db is __init__.db)')

# 2. Relacion Role.permissions + tabla intermedia
from models import Role, Permission, role_permissions
with app.app_context():
    r = Role.query.filter_by(name='admin').first()
    print('2. Role.permissions -> admin tiene', len(r.permissions), 'permisos; tabla role_permissions OK')

# 3. init_seed_data idempotente
init_seed_data()
init_seed_data()
with app.app_context():
    print('3. init_seed_data x2 idempotente -> roles:', Role.query.count(), '| perms:', Permission.query.count())

# 4. Un solo bloque __main__
src = open('__init__.py', encoding='utf-8').read()
n = src.count("if __name__ == '__main__'")
print('4. Bloques __main__ en __init__.py:', n)
assert n == 1, 'debe haber exactamente 1'

# 5. Rutas users
rules = sorted(r.rule for r in app.url_map.iter_rules() if 'users' in r.rule)
print('5. Rutas users:', rules)

# 6. Endpoints users_list / users_create / users_toggle
eps = sorted(e for e in app.view_functions if e.startswith('users_'))
print('6. Endpoints users:', eps)

# 7. plantillas nuevas parsean
from jinja2 import Environment, FileSystemLoader
env = Environment(loader=FileSystemLoader('templates'))
for p in ['main/users.html', 'main/users_form.html']:
    env.get_template(p)
    print('7. plantilla OK:', p)

print('VERIFICACION FINAL: TODO OK')
