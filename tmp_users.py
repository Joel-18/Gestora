import sqlite3
c = sqlite3.connect('instance/erp.db')
for r in c.execute('select id,username,email,role,active from users'):
    print(r)
