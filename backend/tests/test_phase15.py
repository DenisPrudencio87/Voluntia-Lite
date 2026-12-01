import importlib.util
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from threading import Barrier
import hmac
import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from app.main import app
from app.db import engine, one
from app.config import settings
from app import identity
from app.profile_routes import registration_attempts
from conftest import sign_in


def body(username='nuevo', number=88):
    return {'username':username,'nombre':'Nueva','apellidos':'Persona','password':'mi frase segura local','password_confirmation':'mi frase segura local',
    'dni':f'{number:08d}','descripcion':'Me interesa colaborar','habilidades':[1,2],'acepta_privacidad':True}


def post(client, payload, kind='voluntario'):
    client.get('/api/v1/auth/csrf')
    return client.post('/api/v1/auth/registro/'+kind,json=payload,headers={'x-csrf-token':client.cookies.get('vl_csrf')})


def execute(statement, **params):
    with engine.begin() as conn:
        conn.execute(text(statement),params)


def apply_profile(client, **updates):
    current=client.get('/api/v1/voluntario/perfil').json()
    data={key:current[key] for key in ('nombre','apellidos','descripcion')}
    data['habilidades']=[item['id_habilidad'] for item in current['habilidades']]
    return client.put('/api/v1/voluntario/perfil',json={**data,**updates})


def enroll(client):
    sign_in(client,'vol')
    result=client.post('/api/v1/actividades/1/inscripciones')
    assert result.status_code==201
    return result.json()['id_inscripcion']


def test_registration_and_encryption(client):
    payload=body(username='NUEVO')
    result=post(client,payload)
    assert result.status_code==202
    assert 'dni' not in result.text
    with engine.connect() as conn:
        record=one(conn,"SELECT * FROM usuario u JOIN perfil_voluntario p USING(id_usuario) WHERE u.username='nuevo'")
        assert record['rol']=='voluntario' and record['fecha_aceptacion_privacidad'] is not None
        assert record['clave_hash'].startswith('$argon2id$')
        assert not hmac.compare_digest(record['dni_cifrado'],payload['dni'])
        assert hmac.compare_digest(identity.reveal_dni(record['dni_cifrado']),payload['dni'])
        assert one(conn,'SELECT count(*) AS n FROM voluntario_habilidad WHERE id_usuario=:id',id=record['id_usuario'])['n']==2
    token=client.cookies.get('vl_csrf')
    assert client.post('/api/v1/auth/login',json={'username':'nuevo','password':payload['password']},headers={'x-csrf-token':token}).status_code==200
    p=client.get('/api/v1/voluntario/perfil').json()
    assert p['perfil_completo'] and not p['puede_cambiar_nombre']
    assert 'dni_cifrado' not in p and 'dni_huella' not in p and 'dni' not in p


@pytest.mark.parametrize('invalid',[lambda:'0'*7,lambda:'0'*9,lambda:'abcd1234',lambda:'０'*8],ids=['short','long','letters','non-ascii'])
def test_dni_format_and_no_echo(client,invalid):
    payload=body();payload['dni']=invalid()
    result=post(client,payload)
    assert result.status_code==422
    assert 'input' not in result.text


@pytest.mark.parametrize('field,value',[('username','abc'),('password','Short1234'),('password_confirmation','otra frase distinta'),('acepta_privacidad',False),('rol','administrador'),('id_usuario',1)],ids=['short-username','short-password','mismatch','no-consent','admin-overpost','id-overpost'])
def test_registration_validation(client,field,value):
    assert post(client,{**body(),field:value}).status_code==422


def test_duplicate_identity_generic_and_atomic(client):
    initial=post(client,body())
    assert initial.status_code==202
    same_dni=post(client,body(username='otro'))
    same_username=post(client,body(number=89))
    assert same_dni.status_code==same_username.status_code==202
    assert same_dni.json()==same_username.json()==initial.json()
    with engine.connect() as conn:
        assert one(conn,"SELECT count(*) AS n FROM usuario WHERE username='otro'")['n']==0


def test_registration_concurrent_duplicate():
    barrier=Barrier(2)
    def register(index):
        with TestClient(app) as client:
            client.get('/api/v1/auth/csrf')
            barrier.wait(timeout=5)
            return client.post('/api/v1/auth/registro/voluntario',json=body(username=f'nuevo{index}'),headers={'x-csrf-token':client.cookies.get('vl_csrf')}).status_code
    with ThreadPoolExecutor(max_workers=2) as pool:
        results=list(pool.map(register,[1,2]))
    assert results==[202,202]
    with engine.connect() as conn:
        assert one(conn,"SELECT count(*) AS n FROM usuario WHERE username IN ('nuevo1','nuevo2')")['n']==1


def test_organization_pending_and_public_switch(client,monkeypatch):
    payload={key:value for key,value in body(username='nuevaorg').items() if key in ('username','nombre','apellidos','password','password_confirmation')}
    payload.update(nombre_organizacion='Organización nueva',descripcion='Participación comunitaria')
    assert post(client,payload,'organizacion').status_code==201
    token=client.cookies.get('vl_csrf')
    assert client.post('/api/v1/auth/login',json={'username':'nuevaorg','password':payload['password']},headers={'x-csrf-token':token}).status_code==200
    client.headers['x-csrf-token']=client.cookies.get('vl_csrf')
    assert client.get('/api/v1/organizacion/resumen').json()['estado']=='pendiente'
    assert client.post('/api/v1/organizacion/actividades/1/publicar').status_code==403
    monkeypatch.setattr(settings,'public_registration_enabled',False)
    assert post(client,body()).status_code==403


def test_registration_limit(client):
    for index in range(10):
        assert post(client,{**body(),'rol':'administrador'}).status_code==422
    assert post(client,body()).status_code==429


@pytest.mark.parametrize('selected,status',[([1,2,3,4,5],202),([1,2,3,4,5,6],422),([1,1],422),([999],422)],ids=['five','six','duplicate','missing'])
def test_skills_registration(client,selected,status):
    assert post(client,{**body(),'habilidades':selected}).status_code==status


def test_profile_cooldown_with_controlled_clock(client,monkeypatch):
    sign_in(client,'vol')
    created=datetime(2026,1,1,12,tzinfo=timezone.utc)
    execute('UPDATE perfil_voluntario SET fecha_creacion=:created WHERE id_usuario=4',created=created)
    clock=[created+timedelta(days=59,hours=23)]
    monkeypatch.setattr(identity,'now_utc',lambda:clock[0])
    assert apply_profile(client,nombre='Nuevo nombre').status_code==409
    assert apply_profile(client,descripcion='Nueva descripción',habilidades=[3,4]).status_code==200
    with engine.connect() as conn:
        assert one(conn,'SELECT fecha_ultimo_cambio_nombre FROM perfil_voluntario WHERE id_usuario=4')['fecha_ultimo_cambio_nombre'] is None
    clock[0]=created+timedelta(days=60)
    result=apply_profile(client,nombre='Nuevo nombre')
    assert result.status_code==200
    assert not result.json()['puede_cambiar_nombre']
    clock[0]+=timedelta(days=1)
    assert apply_profile(client,nombre='Otro nombre').status_code==409
    assert apply_profile(client,descripcion='Solo descripción').status_code==200
    with engine.connect() as conn:
        assert one(conn,'SELECT fecha_ultimo_cambio_nombre FROM perfil_voluntario WHERE id_usuario=4')['fecha_ultimo_cambio_nombre']==created+timedelta(days=60)


def test_concurrent_profile_updates_serialized(monkeypatch):
    execute("UPDATE perfil_voluntario SET fecha_creacion=CURRENT_TIMESTAMP-interval '61 days' WHERE id_usuario=4")
    barrier=Barrier(2)
    def update(index):
        with TestClient(app) as client:
            sign_in(client,'vol')
            barrier.wait(timeout=5)
            return client.put('/api/v1/voluntario/perfil',json={'nombre':f'Nuevo {index}','apellidos':'Prueba','descripcion':'Texto','habilidades':[index,index+2,index+4,index+6,index+8]}).status_code
    with ThreadPoolExecutor(max_workers=2) as pool:
        results=list(pool.map(update,[1,2]))
    assert sorted(results)==[200,409]
    with engine.connect() as conn:
        assert one(conn,'SELECT count(*) AS n FROM voluntario_habilidad WHERE id_usuario=4')['n']<=5


@pytest.mark.parametrize('field,value',[('dni',lambda:f'{1:08d}'),('username',lambda:'otro'),('fecha_ultimo_cambio_nombre',lambda:'2000-01-01T00:00:00Z')])
def test_identity_not_directly_editable(client,field,value):
    sign_in(client,'vol')
    assert apply_profile(client,**{field:value()}).status_code==422


def test_legacy_completion_and_admin_privacy(client):
    execute('UPDATE perfil_voluntario SET dni_cifrado=NULL,dni_huella=NULL,fecha_aceptacion_privacidad=NULL,version_aviso_privacidad=NULL WHERE id_usuario=4')
    sign_in(client,'vol')
    assert client.post('/api/v1/actividades/1/inscripciones').status_code==409
    assert not client.get('/api/v1/voluntario/perfil').json()['perfil_completo']
    result=client.post('/api/v1/voluntario/perfil/completar',json={'dni':f'{42:08d}','acepta_privacidad':True})
    assert result.status_code==200
    assert client.post('/api/v1/voluntario/perfil/completar',json={'dni':f'{43:08d}','acepta_privacidad':True}).status_code==409
    assert client.post('/api/v1/actividades/1/inscripciones').status_code==201
    sign_in(client,'admin')
    payload=body(username='creado');payload.pop('acepta_privacidad')
    result=client.post('/api/v1/admin/usuarios',json=payload)
    assert result.status_code==201
    with engine.connect() as conn:
        assert one(conn,'SELECT fecha_aceptacion_privacidad FROM perfil_voluntario WHERE id_usuario=:id',id=result.json()['id_usuario'])['fecha_aceptacion_privacidad'] is None
    assert 'dni' not in client.get('/api/v1/admin/usuarios').text


def test_applicant_authorization_dni_and_certificates(client):
    id=enroll(client)
    # Dos participaciones históricas; una asistencia y una ausencia válidas, sin contadores almacenados.
    execute("""INSERT INTO actividad(id_organizacion,id_categoria,titulo,descripcion,lugar,fecha_inicio,fecha_fin,cupo_maximo,estado)
    VALUES(2,1,'Histórica','Descripción','Huancayo',CURRENT_TIMESTAMP-interval '4 days',CURRENT_TIMESTAMP-interval '3 days',5,'finalizada')""")
    execute("INSERT INTO inscripcion(id_usuario,id_actividad,estado) VALUES(4,2,'aceptada'),(5,2,'aceptada')")
    execute('INSERT INTO asistencia(id_inscripcion,asistio) VALUES(2,true),(3,true)')
    execute("INSERT INTO certificado(id_asistencia,codigo_verificacion) VALUES(1,'codigo-propio'),(2,'codigo-ajeno')")
    execute("""INSERT INTO actividad(id_organizacion,id_categoria,titulo,descripcion,lugar,fecha_inicio,fecha_fin,cupo_maximo,estado)
    VALUES(2,1,'Otra histórica','Descripción','Huancayo',CURRENT_TIMESTAMP-interval '4 days',CURRENT_TIMESTAMP-interval '3 days',5,'finalizada')""")
    execute("INSERT INTO inscripcion(id_usuario,id_actividad,estado) VALUES(4,3,'aceptada')")
    execute('INSERT INTO asistencia(id_inscripcion,asistio) VALUES(4,false)')
    sign_in(client,'org')
    url=f'/api/v1/organizacion/inscripciones/{id}/postulante'
    result=client.get(url)
    assert result.status_code==200
    p=result.json()
    assert p['participaciones']==1 and p['certificados']==1 and p['inasistencias']==1
    assert 'dni' not in p and p['dni_enmascarado'].startswith('****')
    assert len(p['certificados_obtenidos'])==1
    sensitive=client.get(url+'/dni')
    assert sensitive.status_code==200 and hmac.compare_digest(sensitive.json()['dni'],f'{4:08d}')
    assert sensitive.headers['cache-control']=='no-store'
    assert client.get(url+'/certificados/1').status_code==200
    assert client.get(url+'/certificados/2').status_code==404
    sign_in(client,'org2')
    assert client.get(url).status_code==404 and client.get(url+'/dni').status_code==404
    sign_in(client,'admin')
    assert client.get(url+'/dni').status_code==403
    sign_in(client,'org')
    execute("UPDATE organizacion SET estado='suspendida' WHERE id_organizacion=1")
    assert client.get(url).status_code==403 and client.get(url+'/dni').status_code==403


@pytest.mark.parametrize('state,activity_state,ended',[('rechazada','publicada',False),('cancelada','publicada',False),('aceptada','finalizada',False),('pendiente','cancelada',False),('aceptada','publicada',True)])
def test_applicant_access_retracted(client,state,activity_state,ended):
    id=enroll(client)
    execute('UPDATE inscripcion SET estado=:state WHERE id_inscripcion=:id',state=state,id=id)
    execute('UPDATE actividad SET estado=:state WHERE id_actividad=1',state=activity_state)
    if ended:
        execute("UPDATE actividad SET fecha_inicio=CURRENT_TIMESTAMP-interval '2 days',fecha_fin=CURRENT_TIMESTAMP-interval '1 day' WHERE id_actividad=1")
    sign_in(client,'org')
    url=f'/api/v1/organizacion/inscripciones/{id}/postulante'
    for path in (url,url+'/dni',url+'/certificados/1'):
        assert client.get(path).status_code==404
    assert client.get('/api/v1/organizacion/actividades/1/inscripciones').status_code==200


def activity_payload():
    start=datetime.now(timezone.utc)+timedelta(days=5)
    return {'titulo':'Actividad','descripcion':'Descripción','lugar':'Huancayo','id_categoria':1,'fecha_inicio':start.isoformat(),'fecha_fin':(start+timedelta(hours=1)).isoformat(),'cupo_maximo':3,'imagen_url':'https://images.unsplash.com/photo-nature'}


@pytest.mark.parametrize('url',['http://images.unsplash.com/photo','javascript:alert(1)','data:image/png;base64,AA','file:///x','https://localhost/x','https://127.0.0.1/x','https://192.168.1.2/x','https://[::1]/x','https://user:password@images.unsplash.com/x','https://images.unsplash.com.evil.example/x','https://evil.example/x','https://images.unsplash.com:444/x','https://images.unsplash.com\\@evil.example/x'])
def test_unsafe_image_url(client,url):
    sign_in(client,'org')
    assert client.post('/api/v1/organizacion/actividades',json={**activity_payload(),'imagen_url':url}).status_code==422


def test_valid_image_and_dates(client):
    sign_in(client,'org')
    payload=activity_payload()
    result=client.post('/api/v1/organizacion/actividades',json=payload)
    assert result.status_code==201 and result.json()['imagen_url']==payload['imagen_url']
    id=result.json()['id_actividad']
    for end in (payload['fecha_inicio'],(datetime.fromisoformat(payload['fecha_inicio'])-timedelta(minutes=1)).isoformat()):
        bad={**payload,'fecha_fin':end}
        assert client.post('/api/v1/organizacion/actividades',json=bad).status_code==422
        assert client.put(f'/api/v1/organizacion/actividades/{id}',json=bad).status_code==422
    execute("UPDATE actividad SET fecha_inicio=CURRENT_TIMESTAMP-interval '2 days',fecha_fin=CURRENT_TIMESTAMP-interval '1 day' WHERE id_actividad=:id",id=id)
    assert client.post(f'/api/v1/organizacion/actividades/{id}/publicar').status_code==409
    with pytest.raises(IntegrityError):
        execute('UPDATE actividad SET fecha_fin=fecha_inicio WHERE id_actividad=1')


def test_migration_preserves_existing_data():
    # Esquema transaccional temporal en la base _test; el rollback lo retira sin afectar public.
    with engine.connect() as conn:
        transaction=conn.begin()
        conn.exec_driver_sql('CREATE SCHEMA migration_phase15')
        conn.exec_driver_sql('SET LOCAL search_path TO migration_phase15')
        folder=Path(__file__).resolve().parents[1]/'migrations/versions'
        modules=[]
        for file in ('0001_initial.py','0002_volunteer_profiles.py'):
            spec=importlib.util.spec_from_file_location('revision_test',folder/file)
            mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);modules.append(mod)
        with Operations.context(MigrationContext.configure(conn)):
            modules[0].upgrade()
            # No identidad ni privacidad inferida; hash válido ficticio, sin contraseña real.
            conn.exec_driver_sql("INSERT INTO usuario(username,nombre,apellidos,clave_hash,rol) VALUES('legacy','Nombre','Apellido','$argon2id$test','voluntario')")
            before=conn.exec_driver_sql('SELECT * FROM usuario').fetchall()
            modules[1].upgrade()
            assert conn.exec_driver_sql('SELECT * FROM usuario').fetchall()==before
            p=conn.exec_driver_sql('SELECT dni_cifrado,dni_huella,fecha_aceptacion_privacidad FROM perfil_voluntario').first()
            assert tuple(p)==(None,None,None)
        transaction.rollback()
