from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from datetime import datetime, timedelta, timezone
import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from app.main import app
from app.db import engine, one
from app.weather import forecast
from conftest import sign_in


def sql(statement):
    with engine.begin() as conn:
        return conn.execute(text(statement))


def registration(client, user='vol'):
    sign_in(client, user)
    response = client.post('/api/v1/actividades/1/inscripciones')
    assert response.status_code == 201, response.text
    return response.json()['id_inscripcion']


def test_auth_csrf_roles_suspension(client):
    assert client.get('/api/v1/auth/me').status_code == 401
    assert client.post('/api/v1/auth/login',json={'username':'vol','password':'Testing1234'}).status_code == 403
    response = sign_in(client, 'vol')
    assert 'HttpOnly' in response.headers['set-cookie']
    assert client.get('/api/v1/admin/usuarios').status_code == 403
    assert client.post('/api/v1/actividades/1/inscripciones',headers={'origin':'https://evil.example'}).status_code == 403
    sql('UPDATE usuario SET activo=false WHERE id_usuario=4')
    assert client.get('/api/v1/auth/me').status_code == 401


def test_login_wrong_password_rate_limit(client):
    client.get('/api/v1/auth/csrf')
    for _ in range(10):
        assert client.post('/api/v1/auth/login',json={'username':'vol','password':'Wrong1234'},headers={'x-csrf-token':client.cookies.get('vl_csrf')}).status_code == 401
    assert client.post('/api/v1/auth/login',json={'username':'vol','password':'Wrong1234'},headers={'x-csrf-token':client.cookies.get('vl_csrf')}).status_code == 429


def test_duplicate_cancel_persistence(client):
    id = registration(client)
    assert client.post('/api/v1/actividades/1/inscripciones').status_code == 409
    assert client.post(f'/api/v1/voluntario/inscripciones/{id}/cancelar').status_code == 200
    assert client.post('/api/v1/actividades/1/inscripciones').status_code == 409
    with engine.connect() as conn:
        assert one(conn,'SELECT estado FROM inscripcion WHERE id_inscripcion=:id',id=id)['estado'] == 'cancelada'
    assert client.post(f'/api/v1/voluntario/inscripciones/{id}/cancelar').status_code == 409


def test_foreign_resources_and_overposting(client):
    id = registration(client)
    sign_in(client,'vol2')
    assert client.post(f'/api/v1/voluntario/inscripciones/{id}/cancelar').status_code == 404
    sign_in(client,'org2')
    assert client.get('/api/v1/organizacion/actividades/1').status_code == 404
    assert client.post(f'/api/v1/organizacion/inscripciones/{id}/aceptar').status_code == 404
    sign_in(client,'admin')
    assert client.post('/api/v1/admin/usuarios',json={'username':'evil','nombre':'A','apellidos':'B','password':'Testing1234','rol':'administrador'}).status_code == 422
    assert client.patch('/api/v1/admin/usuarios/1/estado',json={'activo':False}).status_code == 409


def test_last_seat_concurrent():
    sql("INSERT INTO inscripcion(id_usuario,id_actividad) VALUES(4,1),(5,1)")
    barrier = Barrier(2)
    def accept(id):
        barrier.wait(timeout=5)
        try:
            with engine.begin() as conn:
                conn.execute(text('SELECT fn_aceptar_inscripcion(:id,2)'), {'id':id})
            return 'ok'
        except DBAPIError:
            return 'conflict'
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(accept,[1,2]))
    assert sorted(results) == ['conflict','ok']
    with engine.connect() as conn:
        assert one(conn,"SELECT count(*) AS n FROM inscripcion WHERE estado='aceptada'")['n'] == 1
        assert one(conn,'SELECT fn_cupos_disponibles(1) AS n')['n'] == 0


def test_attendance_finish_certificates(client):
    id = registration(client)
    sign_in(client,'org')
    assert client.post(f'/api/v1/organizacion/inscripciones/{id}/aceptar').status_code == 200
    assert client.put(f'/api/v1/organizacion/inscripciones/{id}/asistencia',json={'asistio':True}).status_code == 409
    sql("UPDATE actividad SET fecha_inicio=CURRENT_TIMESTAMP-interval '2 days',fecha_fin=CURRENT_TIMESTAMP-interval '1 day' WHERE id_actividad=1")
    assert client.post('/api/v1/organizacion/actividades/1/finalizar').status_code == 409
    assert client.put(f'/api/v1/organizacion/inscripciones/{id}/asistencia',json={'asistio':False}).status_code == 200
    assert client.put(f'/api/v1/organizacion/inscripciones/{id}/asistencia',json={'asistio':True}).status_code == 200
    assert client.post('/api/v1/organizacion/actividades/1/finalizar').status_code == 200
    assert client.post('/api/v1/organizacion/actividades/1/finalizar').status_code == 409
    assert client.put(f'/api/v1/organizacion/inscripciones/{id}/asistencia',json={'asistio':False}).status_code == 409
    issued = client.post(f'/api/v1/organizacion/inscripciones/{id}/certificado')
    assert issued.status_code == 200, issued.text
    cert = issued.json()
    assert client.post(f'/api/v1/organizacion/inscripciones/{id}/certificado').json() == cert
    summary = client.get('/api/v1/organizacion/resumen').json()
    assert summary['asistencias'] == 1 and summary['certificados'] == 1 and summary['finalizadas'] == 1
    public = client.get('/api/v1/certificados/verificar/'+cert['codigo_verificacion']).json()
    assert public['valido'] and 'nombre' not in public and 'apellidos' not in public
    sign_in(client,'vol2')
    assert client.get('/api/v1/voluntario/certificados/'+str(cert['id_certificado'])).status_code == 404
    sign_in(client,'vol')
    assert len(client.get('/api/v1/voluntario/certificados').json()) == 1


def test_cancel_activity_and_org_suspension(client):
    id = registration(client)
    sign_in(client,'org')
    assert client.post(f'/api/v1/organizacion/inscripciones/{id}/aceptar').status_code == 200
    assert client.post('/api/v1/organizacion/actividades/1/cancelar').status_code == 200
    with engine.connect() as conn:
        assert one(conn,'SELECT estado FROM inscripcion WHERE id_inscripcion=1')['estado'] == 'cancelada'
        assert one(conn,'SELECT fn_cupos_disponibles(1) AS n')['n'] == 1
    sql("UPDATE organizacion SET estado='suspendida' WHERE id_organizacion=1")
    assert client.get('/api/v1/actividades').json() == []
    assert client.post('/api/v1/organizacion/actividades/1/publicar').status_code == 403


@pytest.mark.parametrize('mode',['ok','timeout','invalid','status'])
def test_weather_provider(mode):
    start = datetime.now(timezone.utc) + timedelta(days=1)
    from zoneinfo import ZoneInfo
    key = start.astimezone(ZoneInfo('America/Lima')).date().isoformat()
    def handler(request):
        assert request.url.params['timezone'] == 'America/Lima'
        if mode == 'timeout':
            raise httpx.ReadTimeout('Timeout')
        if mode == 'status':
            return httpx.Response(503)
        if mode == 'invalid':
            return httpx.Response(200,json={'daily':{}})
        return httpx.Response(200,json={'daily':{'time':[key],'temperature_2m_max':[20.0],'temperature_2m_min':[8.0],'precipitation_probability_max':[30],'weather_code':[3]}})
    result = forecast({'fecha_inicio':start,'aire_libre':True,'estado':'publicada'},httpx.MockTransport(handler))
    assert result['disponible'] == (mode == 'ok')


def test_readiness_and_schema(client):
    assert client.get('/api/ready').status_code == 200
    with engine.connect() as conn:
        assert one(conn,"SELECT count(*) AS n FROM information_schema.tables WHERE table_schema='public' AND table_name<>'alembic_version'")['n'] == 10


def test_admin_provisioning_and_filters(client):
    sign_in(client,'admin')
    assert client.get('/api/v1/admin/usuarios').status_code == 200
    assert client.get('/api/v1/admin/actividades').status_code == 200
    assert client.get('/api/v1/admin/estadisticas').json()['usuarios_activos'] == 5
    account = {'username':'nuevo','nombre':'Nuevo','apellidos':'Prueba','password':'Testing123456','password_confirmation':'Testing123456','dni':f'{77:08d}'}
    result = client.post('/api/v1/admin/usuarios',json=account)
    assert result.status_code == 201 and result.json()['rol']=='voluntario'
    assert client.post('/api/v1/admin/usuarios',json=account).status_code == 409
    assert len(client.get('/api/v1/admin/usuarios?q=nuevo&rol=voluntario').json()) == 1
    account = {'username':'nuevaorg','nombre':'Nombre','apellidos':'Prueba','password':'Testing1234','nombre_organizacion':'Nueva organización','descripcion':'Ficticia'}
    result=client.post('/api/v1/admin/organizaciones',json=account)
    assert result.status_code == 201 and result.json()['estado']=='pendiente'
    id=result.json()['id_organizacion']
    assert client.patch(f'/api/v1/admin/organizaciones/{id}/estado',json={'estado':'aprobada'}).status_code==200
    # Un conflicto en la cuenta no deja una organización huérfana.
    assert client.post('/api/v1/admin/organizaciones',json=account).status_code==409
    assert len(client.get('/api/v1/admin/organizaciones').json())==3


def test_draft_publish_immutable_and_profile(client):
    sign_in(client,'org')
    start=datetime.now(timezone.utc)+timedelta(days=3)
    body={'titulo':'Nueva actividad','descripcion':'Descripción','lugar':'Huancayo','id_categoria':1,'fecha_inicio':start.isoformat(),'fecha_fin':(start+timedelta(hours=2)).isoformat(),'cupo_maximo':3,'aire_libre':True}
    result=client.post('/api/v1/organizacion/actividades',json=body)
    assert result.status_code==201,result.text
    id=result.json()['id_actividad']
    body['titulo']='Título corregido'
    assert client.put(f'/api/v1/organizacion/actividades/{id}',json=body).status_code==200
    assert client.post(f'/api/v1/organizacion/actividades/{id}/publicar').status_code==200
    assert client.put(f'/api/v1/organizacion/actividades/{id}',json=body).status_code==409
    assert len(client.get('/api/v1/actividades?categoria=1&disponibles=true&q=corregido').json())==1
    sign_in(client,'vol')
    # La regla autorizada en fase 1.5 exige 60 días para cambiar nombre.
    sql("UPDATE perfil_voluntario SET fecha_creacion=CURRENT_TIMESTAMP-interval '61 days' WHERE id_usuario=4")
    result=client.put('/api/v1/voluntario/perfil',json={'nombre':'Ana','apellidos':'Prueba'})
    assert result.status_code==200 and result.json()['nombre']=='Ana'
    assert client.get('/api/v1/auth/me').json()['nombre']=='Ana'


def test_inactive_owner_hidden_and_no_seat(client):
    id=registration(client)
    sign_in(client,'org')
    assert client.post(f'/api/v1/organizacion/inscripciones/{id}/aceptar').status_code==200
    sign_in(client,'vol2')
    assert client.post('/api/v1/actividades/1/inscripciones').status_code==409
    assert client.get('/api/v1/actividades?disponibles=true').json()==[]
    sql('UPDATE usuario SET activo=false WHERE id_usuario=2')
    assert client.get('/api/v1/actividades').json()==[]
    assert client.get('/api/v1/actividades/1').status_code==404


def test_absent_no_certificate_and_pending_rejected(client):
    id=registration(client)
    with TestClient(app) as other:
        registration(other,'vol2')
    sign_in(client,'org')
    assert client.post(f'/api/v1/organizacion/inscripciones/{id}/aceptar').status_code==200
    sql("UPDATE actividad SET fecha_inicio=CURRENT_TIMESTAMP-interval '2 days',fecha_fin=CURRENT_TIMESTAMP-interval '1 day' WHERE id_actividad=1")
    assert client.put(f'/api/v1/organizacion/inscripciones/{id}/asistencia',json={'asistio':False}).status_code==200
    assert client.post('/api/v1/organizacion/actividades/1/finalizar').status_code==200
    assert client.post(f'/api/v1/organizacion/inscripciones/{id}/certificado').status_code==409
    with engine.connect() as conn:
        assert one(conn,'SELECT estado FROM inscripcion WHERE id_usuario=5')['estado']=='rechazada'
