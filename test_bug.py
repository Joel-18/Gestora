from __init__ import app
from models import Role, Permission

with app.app_context():
    # Test the filter issue - this is the buggy line (line 461)
    try:
        # This is buggy: Role.name == 'admin' returns a Python bool, not a SQL expression
        test = Permission.query.filter(Role.name == 'admin').all()
        print('Filter result (buggy):', test)
    except Exception as e:
        print('Error type:', type(e).__name__)
        print('Error message:', str(e)[:300])
    
    # Test the correct way - get role first, then check its permissions
    try:
        role = Role.query.filter_by(name='admin').first()
        if role:
            # Correct way: use the relationship
            perms = role.permissions
            print('Role permissions via relationship:', [p.name for p in perms])
            
            # Check if a specific permission exists
            has_perm = Permission.query.filter_by(name='users.create').first()
            print('users.create permission exists:', has_perm is not None)
            if has_perm:
                print('users.create in role perms:', has_perm in perms)
    except Exception as e:
        print('Error2 type:', type(e).__name__)
        print('Error2 message:', str(e)[:300])