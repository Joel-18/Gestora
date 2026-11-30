@echo off
cd C:\Users\Usuario\Gestora\erp_demo
python -c "
import sys
sys.path.insert(0, '.')
from __init__ import app
print('App created successfully')
with app.app_context():
    print('Creating tables...')
    from extensions import db
    db.create_all()
    print('Tables created successfully')
"
python run_dev.py