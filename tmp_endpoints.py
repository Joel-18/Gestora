import re, glob, os
pat = re.compile(r"url_for\('([^']+)'\)")
names = {}
for f in glob.glob('templates/**/*.html', recursive=True):
    for m in pat.findall(open(f, encoding='utf-8').read()):
        names.setdefault(m, set()).add(os.path.basename(f))
from __init__ import app
routes = set()
for r in app.url_map.iter_rules():
    routes.add(r.endpoint)
print('URL_FOR usado en templates -> existe?:')
for k in sorted(names):
    print(f"  {'OK ' if k in routes else 'FALTA'} {k:20} <- {sorted(names[k])}")
print()
print('Endpoints registrados:', sorted(routes))
