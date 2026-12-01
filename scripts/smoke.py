"""Recorrido HTTP de solo lectura con cuentas ficticias locales."""
import json
import sys
from pathlib import Path
import httpx

root = Path(__file__).resolve().parents[1]
base = sys.argv[1] if len(sys.argv)>1 else 'http://localhost:8000'
if not base.startswith(('http://localhost:', 'http://127.0.0.1:')):
    raise SystemExit('Smoke solo contra servidor local explícito')
manifest = json.loads((root/'.local/demo-credentials-local.json').read_text(encoding='utf-8'))
count = 0
with httpx.Client(base_url=base, timeout=10) as client:
    def get(path):
        global count
        response = client.get(path)
        assert response.status_code==200, f'{path}: {response.status_code}'
        count += 1
        return response
    for path in ['/','/actividades','/acceso','/panel/admin','/api/health','/api/ready','/docs','/openapi.json','/api/v1/categorias','/api/v1/estadisticas','/api/v1/actividades']:
        get(path)
    assets = list((root/'frontend/dist/frontend/browser').glob('*.js'))
    for file in assets:
        get('/'+file.name)
    get('/api/v1/actividades/1')
    weather = get('/api/v1/actividades/1/clima').json()
    print('Open-Meteo real: disponible =',weather['disponible'])
    for username,paths in [
        ('admin',['/admin/estadisticas','/admin/usuarios','/admin/organizaciones','/admin/actividades']),
        ('organizacion',['/organizacion/resumen','/organizacion/actividades','/organizacion/actividades/1','/organizacion/actividades/1/inscripciones']),
        ('voluntario',['/voluntario/perfil','/voluntario/inscripciones','/voluntario/certificados']),
    ]:
        token=get('/api/v1/auth/csrf').json()['csrf_token']
        response=client.post('/api/v1/auth/login',json={'username':username,'password':manifest['cuentas'][username]},headers={'x-csrf-token':token,'origin':base})
        assert response.status_code==200, f'login {username}: {response.status_code}'
        for path in paths:
            get('/api/v1'+path)
        if username=='voluntario':
            certs=get('/api/v1/voluntario/certificados').json()
            assert certs
            get('/api/v1/voluntario/certificados/'+str(certs[0]['id_certificado']))
            public=get('/api/v1/certificados/verificar/'+certs[0]['codigo_verificacion']).json()
            assert 'nombre' not in public
        token=get('/api/v1/auth/csrf').json()['csrf_token']
        assert client.post('/api/v1/auth/logout',headers={'x-csrf-token':token,'origin':base}).status_code==200
    assert client.get('/api/unknown').status_code==404
print(f'Smoke HTTP: {count} lecturas correctas; 3 accesos/cierres de sesión; sin cambios de negocio.')
