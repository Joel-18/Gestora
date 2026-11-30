#!/usr/bin/env python
import sys
import os

# Agregar el directorio actual al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Ejecutar la aplicación directamente
from __init__ import app

if __name__ == '__main__':
    app.run(debug=True, port=5000)