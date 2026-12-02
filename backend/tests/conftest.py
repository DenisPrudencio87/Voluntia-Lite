import os
import pytest
from sqlalchemy import text
from sqlalchemy.engine import make_url
from fastapi.testclient import TestClient
from app.main import app
from app.db import engine, one
from app.security import hasher, attempts
from app.profile_routes import registration_attempts
from app.identity import create_profile
from app.schemas import VolunteerRegistration


@pytest.fixture(autouse=True)
def isolated_db():
    url = make_url(str(engine.url))
    assert os.environ.get('APP_ENV') == 'test' and url.database == 'voluntia_lite_test' and url.host in ('localhost','127.0.0.1','test-db')
    with engine.begin() as conn:
        conn.execute(text('TRUNCATE certificado,asistencia,inscripcion,actividad,organizacion,usuario RESTART IDENTITY CASCADE'))
        for username, role in [('admin','administrador'),('org','organizacion'),('org2','organizacion'),('vol','voluntario'),('vol2','voluntario')]:
            one(conn, 'INSERT INTO usuario(username,nombre,apellidos,clave_hash,rol) VALUES(:n,:n,\'Prueba\',:h,:r) RETURNING id_usuario', n=username, h=hasher.hash('Testing1234'), r=role)
        conn.execute(text("INSERT INTO organizacion(id_responsable,nombre,descripcion,estado) VALUES(2,'Org','Prueba','aprobada'),(3,'Otra','Prueba','aprobada')"))
        for user_id in (4,5):
            data = VolunteerRegistration(username=f'vol{user_id}',nombre='Nombre',apellidos='Prueba',password='frase de prueba segura',password_confirmation='frase de prueba segura',dni=f'{user_id:08d}',acepta_privacidad=True)
            create_profile(conn,user_id,data,accepted=True)
        conn.execute(text("""INSERT INTO actividad(id_organizacion,id_categoria,titulo,descripcion,lugar,fecha_inicio,fecha_fin,cupo_maximo,aire_libre,estado)
        VALUES(1,1,'Prueba','Descripción','Huancayo',CURRENT_TIMESTAMP+interval '2 days',CURRENT_TIMESTAMP+interval '2 days 2 hours',1,true,'publicada')"""))
    attempts.clear()
    registration_attempts.clear()


@pytest.fixture
def client():
    with TestClient(app) as client:
        yield client


def sign_in(client, username):
    client.get('/api/v1/auth/csrf')
    response = client.post('/api/v1/auth/login', json={'username': username, 'password':'Testing1234'}, headers={'x-csrf-token':client.cookies.get('vl_csrf')})
    assert response.status_code == 200, response.text
    client.headers['x-csrf-token'] = client.cookies.get('vl_csrf')
    return response
