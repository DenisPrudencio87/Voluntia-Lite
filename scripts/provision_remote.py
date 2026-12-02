"""Explicit provisioning of a NEW, empty, dedicated Supabase project.

Never invokes or relaxes the local seed. Secrets remain under ignored .local.
Usage: python scripts/provision_remote.py prepare
       python scripts/provision_remote.py provision --project-ref <new-project-ref>
"""
import argparse
import json
import os
import re
import secrets
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / '.local' / 'deploy'
CONFIG = PRIVATE / 'connection.json'
MANIFEST = PRIVATE / 'credentials.json'
sys.path.insert(0, str(ROOT / 'backend'))


def write_new(path, data):
    with path.open('x', encoding='utf-8') as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)


def prepare():
    from cryptography.fernet import Fernet
    PRIVATE.mkdir(parents=True, exist_ok=True)
    if CONFIG.exists() or MANIFEST.exists():
        raise ValueError('Private deployment files already exist; not overwritten')
    write_new(CONFIG, {'project_ref': '', 'pooler_host': '', 'admin_password': '',
                       'public_base_url': '', 'dedicated_new_project': False})
    write_new(MANIFEST, {
        'status': 'prepared',
        'migration_password': secrets.token_urlsafe(32),
        'runtime_password': secrets.token_urlsafe(32),
        'accounts': {name: secrets.token_urlsafe(18) for name in
                     ('admin', 'organizacion', 'voluntario', 'organizacion2', 'voluntario2')},
        'environment': {
            'APP_ENV': 'demo', 'JWT_SECRET': secrets.token_urlsafe(48),
            'DNI_ENCRYPTION_KEY': Fernet.generate_key().decode(),
            'DNI_HMAC_KEY': secrets.token_hex(32),
            'PUBLIC_REGISTRATION_ENABLED': 'false', 'WEATHER_ENABLED': 'true',
            'IMAGE_ALLOWED_HOSTS': 'images.unsplash.com,images.pexels.com',
        },
    })
    print('Prepared private files under .local/deploy; no remote connection made.')


def provision(project_ref):
    from sqlalchemy import create_engine, text
    from sqlalchemy.engine import URL
    from psycopg import sql
    from alembic import command
    from alembic.config import Config

    config = json.loads(CONFIG.read_text(encoding='utf-8-sig'))
    manifest = json.loads(MANIFEST.read_text(encoding='utf-8-sig'))
    if not re.fullmatch(r'[a-z]{20}', project_ref or '') or config['project_ref'] != project_ref:
        raise ValueError('Explicit new project reference must match private configuration')
    if config['dedicated_new_project'] is not True or manifest['status'] != 'prepared':
        raise ValueError('Only explicitly confirmed fresh projects may be provisioned once')
    host = config['pooler_host']
    if not re.fullmatch(r'aws-[a-z0-9-]+\.pooler\.supabase\.com', host):
        raise ValueError('Expected official Supabase session pooler hostname')
    origin = config['public_base_url']
    if origin and not re.fullmatch(r'https://[a-z0-9-]+\.onrender\.com', origin):
        raise ValueError('Expected real HTTPS Render service origin without trailing slash')
    if len(config['admin_password']) < 16:
        raise ValueError('A new independent strong project database password is required')

    def db_url(role, password):
        return URL.create('postgresql+psycopg', username=f'{role}.{project_ref}',
                          password=password, host=host, port=5432, database='postgres',
                          query={'sslmode': 'require', 'connect_timeout': '20'})

    migration_role, runtime_role = 'vl_migrator', 'vl_runtime'
    migration_url = db_url(migration_role, manifest['migration_password'])
    runtime_url = db_url(runtime_role, manifest['runtime_password'])
    admin_engine = create_engine(db_url('postgres', config['admin_password']), hide_parameters=True)
    # This first transaction refuses existing application tables, roles or migration state.
    with admin_engine.begin() as conn:
        tables = conn.execute(text("SELECT tablename FROM pg_tables WHERE schemaname='public'")).all()
        roles = conn.execute(text("SELECT rolname FROM pg_roles WHERE rolname IN ('vl_migrator','vl_runtime')")).all()
        if tables or roles:
            raise ValueError('Target is not a fresh project; no changes performed')
        if not conn.connection.driver_connection.pgconn.ssl_in_use:
            raise ValueError('TLS connection required')
        for name, key in ((migration_role, 'migration_password'), (runtime_role, 'runtime_password')):
            statement = sql.SQL('CREATE ROLE {} LOGIN PASSWORD {} NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION').format(
                sql.Identifier(name), sql.Literal(manifest[key])).as_string()
            conn.exec_driver_sql(statement)
        conn.exec_driver_sql('REVOKE CREATE ON SCHEMA public FROM PUBLIC')
        conn.exec_driver_sql('REVOKE ALL ON SCHEMA public FROM anon, authenticated')
        conn.exec_driver_sql('GRANT USAGE, CREATE ON SCHEMA public TO vl_migrator')
        conn.exec_driver_sql('GRANT USAGE ON SCHEMA public TO vl_runtime')
        conn.exec_driver_sql('GRANT vl_migrator TO postgres')
        conn.exec_driver_sql('ALTER DEFAULT PRIVILEGES FOR ROLE vl_migrator IN SCHEMA public REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC')
    admin_engine.dispose()
    # Store stage before migration: interrupted provisioning must be inspected, never blindly repeated.
    manifest['status'] = 'roles_created'
    manifest['project_ref'] = project_ref
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    environment = manifest['environment']
    # This placeholder is used only by migration settings, never exported to Render.
    environment.update(DATABASE_URL=runtime_url.render_as_string(hide_password=False),
                       PUBLIC_BASE_URL=origin or 'https://deployment-pending.invalid')
    os.environ.update(environment)
    os.environ['MIGRATION_DATABASE_URL'] = migration_url.render_as_string(hide_password=False)
    command.upgrade(Config(str(ROOT / 'backend' / 'alembic.ini')), 'head')
    migration_engine = create_engine(migration_url, hide_parameters=True)
    with migration_engine.begin() as conn:
        if conn.execute(text('SELECT version_num FROM alembic_version')).scalar() != '0002':
            raise ValueError('Unexpected migration head')
        count = conn.execute(text("SELECT count(*) FROM pg_tables WHERE schemaname='public' AND tablename<>'alembic_version'")).scalar()
        functions = conn.execute(text("SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='public' AND p.proname IN ('fn_cupos_disponibles','fn_aceptar_inscripcion','fn_estadisticas_organizacion')")).scalar()
        if count != 10 or functions != 3:
            raise ValueError('Expected ten business tables and three SQL functions')
        fixtures = seed_remote(conn, manifest['accounts'])
        conn.exec_driver_sql('REVOKE ALL ON ALL TABLES IN SCHEMA public FROM PUBLIC, anon, authenticated')
        conn.exec_driver_sql('REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM PUBLIC, anon, authenticated')
        conn.exec_driver_sql('REVOKE ALL ON FUNCTION fn_cupos_disponibles(bigint), fn_aceptar_inscripcion(bigint,bigint), fn_estadisticas_organizacion(bigint) FROM PUBLIC, anon, authenticated')
        conn.exec_driver_sql('GRANT SELECT, INSERT, UPDATE ON usuario, organizacion, actividad, inscripcion, asistencia, certificado, perfil_voluntario TO vl_runtime')
        conn.exec_driver_sql('GRANT SELECT ON categoria, habilidad TO vl_runtime')
        conn.exec_driver_sql('GRANT SELECT, INSERT, DELETE ON voluntario_habilidad TO vl_runtime')
        conn.exec_driver_sql('GRANT SELECT ON alembic_version TO vl_runtime')
        conn.exec_driver_sql('GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO vl_runtime')
        conn.exec_driver_sql('GRANT EXECUTE ON FUNCTION fn_cupos_disponibles(bigint), fn_aceptar_inscripcion(bigint,bigint), fn_estadisticas_organizacion(bigint) TO vl_runtime')
    migration_engine.dispose()
    runtime_engine = create_engine(runtime_url, hide_parameters=True)
    with runtime_engine.connect() as conn:
        if conn.execute(text("SELECT has_schema_privilege(current_user,'public','CREATE')")).scalar():
            raise ValueError('Runtime must not have schema CREATE privilege')
        roles = conn.execute(text('SELECT rolsuper,rolcreatedb,rolcreaterole FROM pg_roles WHERE rolname=current_user')).one()
        if any(roles):
            raise ValueError('Runtime has elevated role privileges')
        conn.execute(text('SELECT fn_cupos_disponibles(:id)'), {'id': fixtures['activities'][0]}).scalar_one()
        conn.execute(text('SELECT version_num FROM alembic_version')).scalar_one()
    runtime_engine.dispose()
    manifest.update(status='provisioned', fixtures=fixtures, environment=environment,
                    verified={'migration': '0002', 'tables': 10, 'functions': 3, 'runtime_ddl': False})
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    # Render dotenv contains ONLY runtime access, never migration/admin credentials.
    if origin:
        export_render(origin)
    print('Provisioned: Alembic 0002, ten tables, three functions, synthetic fixtures and restricted runtime role.')
    print('Private credentials and Render environment: .local/deploy (never commit).')


def export_render(origin):
    if not re.fullmatch(r'https://[a-z0-9-]+\.onrender\.com', origin or ''):
        raise ValueError('Provide the actual Render HTTPS origin without trailing slash')
    manifest = json.loads(MANIFEST.read_text(encoding='utf-8-sig'))
    if manifest['status'] != 'provisioned':
        raise ValueError('Provisioning must finish before exporting runtime access')
    environment = manifest['environment']
    environment['PUBLIC_BASE_URL'] = origin
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    config = json.loads(CONFIG.read_text(encoding='utf-8-sig'))
    config['public_base_url'] = origin
    CONFIG.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding='utf-8')
    # Re-export updates only the origin, preserving all generated credentials.
    (PRIVATE / 'render.env').write_text('\n'.join(f'{key}={value}' for key,value in environment.items())+'\n', encoding='utf-8')
    print('Runtime-only environment exported to .local/deploy/render.env; values omitted.')


def seed_remote(conn, accounts):
    from app.db import one
    from app.security import hasher
    from app.identity import create_profile
    if one(conn, 'SELECT 1 FROM usuario LIMIT 1'):
        raise ValueError('Remote seed refuses existing users')
    ids = {}
    people = {'admin': ('Miguel', 'Torres'), 'organizacion': ('Maria', 'Fernandez'),
              'voluntario': ('Jose', 'Perez'), 'organizacion2': ('Ana', 'Rodriguez'),
              'voluntario2': ('Lucia', 'Mendoza')}
    for username, password in accounts.items():
        role = 'administrador' if username == 'admin' else ('organizacion' if username.startswith('organizacion') else 'voluntario')
        ids[username] = one(conn, '''INSERT INTO usuario(username,nombre,apellidos,clave_hash,rol)
            VALUES(:u,:n,:a,:h,:r) RETURNING id_usuario''', u=username, n=people[username][0],
            a=people[username][1], h=hasher.hash(password), r=role)['id_usuario']
        if role == 'voluntario':
            # Synthetic fixture accounts only; no claim of consent by a real person.
            create_profile(conn, ids[username], SimpleNamespace(dni=f'{ids[username]:08d}',
                           descripcion='Participacion comunitaria.', habilidades=[1,10]), accepted=True)
    orgs = []
    for owner, name, state in [('organizacion','Manos Solidarias','aprobada'),
                               ('organizacion2','Comunidad en Accion','pendiente')]:
        orgs.append(one(conn, '''INSERT INTO organizacion(id_responsable,nombre,descripcion,estado)
            VALUES(:id,:n,'Iniciativas comunitarias en Huancayo.',:s) RETURNING id_organizacion''',
            id=ids[owner], n=name, s=state)['id_organizacion'])
    now = datetime.now(timezone.utc)
    activities = []
    for title, days, state, outdoor, category in [
        ('Limpieza del parque',2,'publicada',True,1),
        ('Tutoria comunitaria',4,'borrador',False,2),
        ('Reforestacion comunitaria',5,'publicada',True,1),
        ('Jornada solidaria',-2,'publicada',False,3),
        ('Taller de apoyo escolar',-7,'finalizada',False,2)]:
        activities.append(one(conn, '''INSERT INTO actividad(id_organizacion,id_categoria,titulo,descripcion,lugar,
            fecha_inicio,fecha_fin,cupo_maximo,aire_libre,estado,imagen_url)
            VALUES(:o,:c,:t,'Comparte tu tiempo y participa en nuestra comunidad.','Huancayo, punto de encuentro comunitario',
            :ini,:fin,12,:air,:s,:image) RETURNING id_actividad''', o=orgs[0], c=category, t=title,
            ini=now+timedelta(days=days), fin=now+timedelta(days=days,hours=2), air=outdoor, s=state,
            image='https://images.unsplash.com/photo-1559027615-cd4628902d4a?auto=format&fit=crop&w=900&q=80')['id_actividad'])
    certificate = secrets.token_urlsafe(24)
    for index, state in [(2,'pendiente'), (3,'aceptada'), (4,'aceptada')]:
        enrollment = one(conn, '''INSERT INTO inscripcion(id_usuario,id_actividad,estado)
            VALUES(:u,:a,:s) RETURNING id_inscripcion''', u=ids['voluntario'], a=activities[index], s=state)['id_inscripcion']
        if index == 4:
            attendance = one(conn, 'INSERT INTO asistencia(id_inscripcion,asistio) VALUES(:i,true) RETURNING id_asistencia', i=enrollment)['id_asistencia']
            one(conn, 'INSERT INTO certificado(id_asistencia,codigo_verificacion) VALUES(:i,:c) RETURNING id_certificado', i=attendance, c=certificate)
    return {'users': ids, 'organizations': orgs, 'activities': activities, 'certificate_code': certificate}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare','provision','render-env'))
    parser.add_argument('--project-ref')
    parser.add_argument('--public-base-url')
    args = parser.parse_args()
    try:
        if args.action == 'prepare':
            prepare()
        elif args.action == 'render-env':
            export_render(args.public_base_url)
        else:
            provision(args.project_ref)
    except Exception as exc:
        # Database exceptions can contain credentials or encrypted identifiers: do not print them.
        state = getattr(getattr(exc, 'orig', None), 'sqlstate', None)
        detail = str(exc) if type(exc) is ValueError else 'Database/driver details omitted'
        print(f'Provisioning stopped ({type(exc).__name__}, SQLSTATE={state}): {detail}', file=sys.stderr)
        sys.exit(1)
