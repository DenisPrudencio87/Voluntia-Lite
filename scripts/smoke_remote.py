"""Limited deployment checks, exclusively against the provisioned Render origin.

Does not invoke Pytest or change business records. Results contain no credentials.
"""
import json
import sys
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / '.local' / 'deploy'


def main():
    manifest = json.loads((PRIVATE / 'credentials.json').read_text(encoding='utf-8'))
    if manifest['status'] != 'provisioned':
        raise ValueError('Remote provisioning must finish first')
    base = manifest['environment']['PUBLIC_BASE_URL']
    if not base.startswith('https://') or not base.endswith('.onrender.com'):
        raise ValueError('Only the configured HTTPS Render service is allowed')
    results = {'origin': base, 'checks': [], 'weather_available': None}

    def check(client, path, status=200):
        response = client.get(path)
        assert response.status_code == status, f'Unexpected status for {path.split("?")[0]}'
        results['checks'].append({'path': path if 'verificar/' not in path else '/api/v1/certificados/verificar/[code]', 'status': status})
        return response

    with httpx.Client(base_url=base, timeout=60, follow_redirects=False) as client:
        for path in ('/', '/actividades', '/api/health'):
            check(client, path)
        ready = check(client, '/api/ready').json()
        assert ready == {'status': 'ready', 'revision': '0002', 'tablas': 10}
        results['readiness'] = ready
        assert check(client, '/api/v1/configuracion').json()['registro_habilitado'] is False
        catalog = check(client, '/api/v1/actividades').json()
        assert catalog and any(item.get('imagen_url') for item in catalog)
        activity = manifest['fixtures']['activities'][0]
        check(client, f'/api/v1/actividades/{activity}')
        results['weather_available'] = check(client, f'/api/v1/actividades/{activity}/clima').json()['disponible']
        certificate = check(client, '/api/v1/certificados/verificar/' + manifest['fixtures']['certificate_code']).json()
        assert certificate['valido'] is True and 'nombre' not in certificate
        check(client, '/api/v1/auth/me', 401)

    paths = {
        'admin': ('administrador', '/admin/estadisticas', '/organizacion/resumen'),
        'organizacion': ('organizacion', '/organizacion/resumen', '/admin/estadisticas'),
        'voluntario': ('voluntario', '/voluntario/inscripciones', '/admin/estadisticas'),
    }
    for username, (role, allowed, denied) in paths.items():
        with httpx.Client(base_url=base, timeout=60) as client:
            token = check(client, '/api/v1/auth/csrf').json()['csrf_token']
            response = client.post('/api/v1/auth/login', json={'username': username, 'password': manifest['accounts'][username]},
                                   headers={'origin': base, 'x-csrf-token': token})
            assert response.status_code == 200 and response.json()['rol'] == role
            session = next(cookie for cookie in client.cookies.jar if cookie.name == 'vl_session')
            assert session.secure and 'HttpOnly' in session._rest and session._rest.get('SameSite', '').lower() == 'strict'
            assert check(client, '/api/v1/auth/me').json()['rol'] == role
            check(client, '/api/v1' + allowed)
            check(client, '/api/v1' + denied, 403)
            if username == 'voluntario':
                certs = check(client, '/api/v1/voluntario/certificados').json()
                assert certs
                check(client, '/api/v1/voluntario/certificados/' + str(certs[0]['id_certificado']))
            # Rejected logout verifies CSRF without modifying business records.
            assert client.post('/api/v1/auth/logout', headers={'origin': base}).status_code == 403
            token = check(client, '/api/v1/auth/csrf').json()['csrf_token']
            assert client.post('/api/v1/auth/logout', headers={'origin': 'https://invalid.example', 'x-csrf-token': token}).status_code == 403
            assert client.post('/api/v1/auth/registro/voluntario', json={}, headers={'origin': base, 'x-csrf-token': token}).status_code == 403
            assert client.post('/api/v1/auth/logout', headers={'origin': base, 'x-csrf-token': token}).status_code == 200
            results['checks'].append({'role': role, 'login': True, 'authorization': True, 'secure_cookie': True, 'csrf': True, 'registration_disabled': True})
    (PRIVATE / 'remote-checks.json').write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'Remote checks passed; readiness 0002/10; three roles; Open-Meteo available={results["weather_available"]}.')
    print('Evidence: .local/deploy/remote-checks.json. Browser/image rendering still requires visual verification.')


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print(f'Remote checks stopped ({type(exc).__name__}); credentials and response bodies omitted.', file=sys.stderr)
        sys.exit(1)
