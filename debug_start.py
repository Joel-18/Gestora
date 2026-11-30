#!/usr/bin/env python
import sys
import os
from flask import Flask

# Agregar el directorio actual al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Probar importaciones
print("Probando importaciones...")
try:
    from __init__ import app
    print("  App importada correctamente")
except Exception as e:
    print("  Error importando app: " + str(e))
    sys.exit(1)

try:
    from extensions import db
    print("  Extensiones importadas correctamente")
except Exception as e:
    print("  Error importando extensiones: " + str(e))
    sys.exit(1)

try:
    from models import User, Role, Permission, Product, Sale, Client, Supplier, Purchase
    print("  Modelos importados correctamente")
except Exception as e:
    print("  Error importando modelos: " + str(e))
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Probar creacion de app
print("Creando aplicacion Flask...")
app = Flask(__name__)
app.config.from_object('config.Config')

# Inicializar SQLAlchemy
db = None
try:
    from extensions import SQLAlchemy
    db = SQLAlchemy(app)
    print("  SQLAlchemy inicializado correctamente")
except Exception as e:
    print("  Error inicializando SQLAlchemy: " + str(e))
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Probar creacion de tablas
print("Creando tablas de base de datos...")
try:
    with app.app_context():
        db.create_all()
        print("  Tablas creadas exitosamente")
except Exception as e:
    print("  Error creando tablas: " + str(e))
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n  Todo funciono correctamente! Iniciando servidor...")
print("  La aplicacion estara en: http://127.0.0.1:5000\n")

# Iniciar el servidor Flask
if __name__ == '__main__':
    app.run(debug=True, port=5000)