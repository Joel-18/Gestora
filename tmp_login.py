import sys, traceback
sys.path.insert(0, '.')
from __init__ import app, db, User
c = app.test_client()
with app.app_context():
    u = User.query.filter_by(username='admin').first()
    print('admin user:', u)

r = c.post('/login', data={'username':'admin','password':'admin123'}, follow_redirects=False)
print('POST /login ->', r.status_code, r.headers.get('Location'))
try:
    r2 = c.get('/dashboard')
    print('GET /dashboard ->', r2.status_code, len(r2.data))
    body = r2.data.decode('utf8','replace')
    print(body[:1500])
except Exception as e:
    traceback.print_exc()
