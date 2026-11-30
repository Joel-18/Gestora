#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Fix the can_access bug in __init__.py"""

with open('C:\\Users\\Usuario\\Gestora\\erp_demo\\__init__.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find and replace the buggy can_access function
old_code = """def can_access(permission_name):
    if 'user_id' not in session:
        return False
    user = User.query.get(session['user_id'])
    if not user:
        return False
    if user.role == 'admin':
        return True
    has_perm = Permission.query.filter_by(name=permission_name).first()
    if has_perm:
        role_name = user.role
        role_exists = Role.query.filter_by(name=role_name).first()
        if role_exists:
            role_perms = Permission.query.filter(Role.name == role_name).all()
            return has_perm in role_perms
        return False
    return False"""

new_code = """def can_access(permission_name):
    if 'user_id' not in session:
        return False
    user = User.query.get(session['user_id'])
    if not user:
        return False
    if user.role == 'admin':
        return True
    has_perm = Permission.query.filter_by(name=permission_name).first()
    if has_perm:
        role_name = user.role
        role_exists = Role.query.filter_by(name=role_name).first()
        if role_exists:
            # Fix: Use the role's permissions relationship instead of buggy filter
            role_perms = role_exists.permissions
            return has_perm in role_perms
        return False
    return False"""

if old_code in content:
    content = content.replace(old_code, new_code)
    with open('C:\\Users\\Usuario\\Gestora\\erp_demo\\__init__.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print("Bug fix applied successfully")
else:
    print("Could not find the old code pattern")
    # Let's search for the can_access function
    idx = content.find('def can_access')
    if idx >= 0:
        print("Found can_access at index", idx)
        print("Content around it:")
        print(content[idx:idx+500])