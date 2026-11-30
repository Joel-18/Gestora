import sqlite3
c = sqlite3.connect('instance/erp.db')
tables = [r[0] for r in c.execute("select name from sqlite_master where type='table'")]
for t in tables:
    sql = c.execute("select sql from sqlite_master where name=?", (t,)).fetchone()[0]
    print(t)
    print('   ', (sql or '')[:500].replace('\n', ' '))
print('counts:')
for t in tables:
    print(' ', t, c.execute('select count(*) from "%s"' % t).fetchone()[0])
