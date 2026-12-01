import secrets
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy import text
from .db import connection, one, rows
from .schemas import Login, ProfileUpdate, AdminVolunteer, Organization, Active, OrgState, Attendance, Activity
from .security import current_user, role, set_csrf, authenticate, hasher
from .services import ACTIVITY_SELECT, CERT_SELECT, VISIBLE, require, org, activity, enrollment, future, cancel
from .weather import forecast
from . import identity

router = APIRouter(prefix='/api/v1')
volunteer = role('voluntario')
organization = role('organizacion')
administrator = role('administrador')


@router.get('/auth/csrf', tags=['Autenticación'])
def csrf(request: Request, response: Response):
    response.headers['Cache-Control'] = 'no-store'
    return {'csrf_token': set_csrf(response, request.cookies.get('vl_session', ''))}


@router.post('/auth/login', tags=['Autenticación'])
def login(data: Login, request: Request, response: Response, conn=Depends(connection, scope='function')):
    return authenticate(conn, request, response, data)


@router.get('/auth/me', tags=['Autenticación'])
def me(user=Depends(current_user)):
    return user


@router.post('/auth/logout', tags=['Autenticación'])
def logout(response: Response):
    response.delete_cookie('vl_session', path='/')
    response.delete_cookie('vl_csrf', path='/')
    return {'mensaje': 'Sesión cerrada'}


@router.get('/categorias', tags=['Público'])
def categories(conn=Depends(connection, scope='function')):
    return rows(conn, 'SELECT * FROM categoria ORDER BY nombre')


def statistics(conn, admin=False):
    result = dict(one(conn, '''SELECT
    (SELECT count(*) FROM organizacion o JOIN usuario u ON u.id_usuario=o.id_responsable WHERE o.estado='aprobada' AND u.activo) AS organizaciones,
    (SELECT count(*) FROM actividad WHERE estado='finalizada') AS actividades_realizadas,
    (SELECT count(DISTINCT i.id_usuario) FROM asistencia s JOIN inscripcion i USING(id_inscripcion) WHERE s.asistio) AS voluntarios,
    (SELECT count(*) FROM asistencia WHERE asistio) AS participaciones'''))
    if admin:
        result.update(one(conn, '''SELECT (SELECT count(*) FROM usuario WHERE activo) AS usuarios_activos,
        (SELECT count(*) FROM actividad) AS actividades,(SELECT count(*) FROM inscripcion) AS inscripciones,
        (SELECT count(*) FROM certificado) AS certificados'''))
    return result


@router.get('/estadisticas', tags=['Público'])
def public_stats(conn=Depends(connection, scope='function')):
    return statistics(conn)


@router.get('/actividades', tags=['Público'])
def catalog(q: str = '', categoria: int | None = None, disponibles: bool = False, conn=Depends(connection, scope='function')):
    return rows(conn, ACTIVITY_SELECT + ' WHERE ' + VISIBLE + ''' AND (CAST(:cat AS bigint) IS NULL OR a.id_categoria=CAST(:cat AS bigint))
    AND (a.titulo ILIKE :q OR a.descripcion ILIKE :q) AND (NOT :disponibles OR fn_cupos_disponibles(a.id_actividad)>0)
    ORDER BY a.fecha_inicio LIMIT 100''', cat=categoria, q=f'%{q[:150]}%', disponibles=disponibles)


def public_activity(conn, id):
    value = one(conn, ACTIVITY_SELECT + ' WHERE a.id_actividad=:id AND ' + VISIBLE, id=id)
    if not value:
        raise HTTPException(404, 'Actividad no disponible')
    return value


@router.get('/actividades/{id}', tags=['Público'])
def detail(id: int, conn=Depends(connection, scope='function')):
    return public_activity(conn, id)


@router.get('/actividades/{id}/clima', tags=['Público'])
def weather(id: int, conn=Depends(connection, scope='function')):
    return forecast(public_activity(conn, id))


@router.get('/certificados/verificar/{codigo}', tags=['Público'])
def verify(codigo: str, conn=Depends(connection, scope='function')):
    value = one(conn, CERT_SELECT + ' WHERE c.codigo_verificacion=:code', code=codigo)
    if not value:
        raise HTTPException(404, 'Certificado no encontrado')
    return {'valido': True, **{k: value[k] for k in ('titulo','organizacion','fecha_emision')}}


@router.get('/voluntario/perfil', tags=['Voluntario'])
def profile(user=Depends(volunteer), conn=Depends(connection, scope='function')):
    return identity.profile_view(conn, user['id_usuario'])


@router.put('/voluntario/perfil', tags=['Voluntario'])
def update_profile(data: ProfileUpdate, user=Depends(volunteer), conn=Depends(connection, scope='function')):
    return identity.update_profile(conn, user, data)


@router.get('/voluntario/inscripciones', tags=['Voluntario'])
def my_enrollments(user=Depends(volunteer), conn=Depends(connection, scope='function')):
    return rows(conn, '''SELECT i.*,a.titulo,a.fecha_inicio,a.fecha_fin,a.estado AS estado_actividad,o.nombre AS organizacion,
    s.asistio,c.id_certificado FROM inscripcion i JOIN actividad a USING(id_actividad) JOIN organizacion o USING(id_organizacion)
    LEFT JOIN asistencia s USING(id_inscripcion) LEFT JOIN certificado c USING(id_asistencia)
    WHERE i.id_usuario=:id ORDER BY a.fecha_inicio DESC''', id=user['id_usuario'])


@router.post('/actividades/{id}/inscripciones', status_code=201, tags=['Voluntario'])
def enroll(id: int, user=Depends(volunteer), conn=Depends(connection, scope='function')):
    a = activity(conn, id, lock=True)
    public_activity(conn, id)
    profile = identity.lock_profile(conn, user['id_usuario'])
    require(profile['dni_cifrado'] and profile['fecha_aceptacion_privacidad'], 'Complete su perfil y acepte el aviso de privacidad antes de inscribirse')
    require(one(conn, 'SELECT fn_cupos_disponibles(:id) AS n', id=id)['n'] > 0, 'Sin cupos disponibles')
    return one(conn, 'INSERT INTO inscripcion(id_usuario,id_actividad) VALUES (:u,:a) RETURNING *', u=user['id_usuario'], a=id)


@router.post('/voluntario/inscripciones/{id}/cancelar', tags=['Voluntario'])
def cancel_enrollment(id: int, user=Depends(volunteer), conn=Depends(connection, scope='function')):
    a, i = enrollment(conn, id, user)
    require(i['estado'] in ('pendiente','aceptada') and future(a) and a['estado'] == 'publicada')
    return one(conn, "UPDATE inscripcion SET estado='cancelada' WHERE id_inscripcion=:id RETURNING *", id=id)


@router.get('/voluntario/certificados', tags=['Voluntario'])
def my_certificates(user=Depends(volunteer), conn=Depends(connection, scope='function')):
    return rows(conn, CERT_SELECT + ' WHERE i.id_usuario=:id ORDER BY c.fecha_emision DESC', id=user['id_usuario'])


@router.get('/voluntario/certificados/{id}', tags=['Voluntario'])
def certificate(id: int, user=Depends(volunteer), conn=Depends(connection, scope='function')):
    value = one(conn, CERT_SELECT + ' WHERE i.id_usuario=:u AND c.id_certificado=:id', u=user['id_usuario'], id=id)
    if not value:
        raise HTTPException(404, 'Certificado no encontrado')
    return value


@router.get('/organizacion/resumen', tags=['Organización'])
def org_summary(user=Depends(organization), conn=Depends(connection, scope='function')):
    value = org(conn, user, enabled=False)
    return {**value, **one(conn, 'SELECT * FROM fn_estadisticas_organizacion(:id)', id=value['id_organizacion'])}


@router.get('/organizacion/actividades', tags=['Organización'])
def org_activities(user=Depends(organization), conn=Depends(connection, scope='function')):
    value = org(conn, user, enabled=False)
    return rows(conn, ACTIVITY_SELECT + ' WHERE a.id_organizacion=:id ORDER BY a.fecha_inicio DESC', id=value['id_organizacion'])


def validate_activity(conn, data):
    require(data.fecha_inicio > datetime.now(timezone.utc), 'La fecha de inicio debe ser futura')
    if not one(conn, 'SELECT 1 FROM categoria WHERE id_categoria=:id', id=data.id_categoria):
        raise HTTPException(422, 'Categoría inválida')


@router.post('/organizacion/actividades', status_code=201, tags=['Organización'])
def create_activity(data: Activity, user=Depends(organization), conn=Depends(connection, scope='function')):
    value = org(conn, user)
    validate_activity(conn, data)
    params = data.model_dump()
    return one(conn, f"INSERT INTO actividad ({','.join(params)},id_organizacion) VALUES ({','.join(':'+k for k in params)},:org) RETURNING *", **params, org=value['id_organizacion'])


@router.get('/organizacion/actividades/{id}', tags=['Organización'])
def org_detail(id: int, user=Depends(organization), conn=Depends(connection, scope='function')):
    activity(conn, id, user, enabled=False)
    return one(conn, ACTIVITY_SELECT + ' WHERE a.id_actividad=:id', id=id)


@router.put('/organizacion/actividades/{id}', tags=['Organización'])
def edit_activity(id: int, data: Activity, user=Depends(organization), conn=Depends(connection, scope='function')):
    value = activity(conn, id, user, lock=True)
    require(value['estado'] == 'borrador')
    validate_activity(conn, data)
    params = data.model_dump()
    return one(conn, f"UPDATE actividad SET {','.join(k+'=:'+k for k in params)} WHERE id_actividad=:id RETURNING *", **params, id=id)


@router.post('/organizacion/actividades/{id}/publicar', tags=['Organización'])
def publish(id: int, user=Depends(organization), conn=Depends(connection, scope='function')):
    a = activity(conn, id, user, lock=True)
    require(a['estado'] == 'borrador' and future(a))
    return one(conn, "UPDATE actividad SET estado='publicada' WHERE id_actividad=:id RETURNING *", id=id)


@router.post('/organizacion/actividades/{id}/cancelar', tags=['Organización'])
def org_cancel(id: int, user=Depends(organization), conn=Depends(connection, scope='function')):
    return cancel(conn, id, user)


@router.post('/organizacion/actividades/{id}/finalizar', tags=['Organización'])
def finish(id: int, user=Depends(organization), conn=Depends(connection, scope='function')):
    a = activity(conn, id, user, lock=True)
    require(a['estado'] == 'publicada' and a['fecha_fin'] <= datetime.now(timezone.utc))
    require(not one(conn, "SELECT 1 FROM inscripcion i LEFT JOIN asistencia s USING(id_inscripcion) WHERE i.id_actividad=:id AND i.estado='aceptada' AND s.id_asistencia IS NULL", id=id), 'Registre la asistencia de todos los aceptados')
    conn.execute(text("UPDATE inscripcion SET estado='rechazada' WHERE id_actividad=:id AND estado='pendiente'"), {'id': id})
    return one(conn, "UPDATE actividad SET estado='finalizada' WHERE id_actividad=:id RETURNING *", id=id)


@router.get('/organizacion/actividades/{id}/inscripciones', tags=['Organización'])
def participants(id: int, user=Depends(organization), conn=Depends(connection, scope='function')):
    activity(conn, id, user, enabled=False)
    return rows(conn, '''SELECT i.*,u.nombre,u.apellidos,u.activo,s.asistio,s.fecha_registro,c.codigo_verificacion,c.id_certificado,c.fecha_emision
    FROM inscripcion i JOIN usuario u USING(id_usuario) LEFT JOIN asistencia s USING(id_inscripcion)
    LEFT JOIN certificado c USING(id_asistencia) WHERE i.id_actividad=:id ORDER BY i.id_inscripcion''', id=id)


@router.post('/organizacion/inscripciones/{id}/aceptar', tags=['Organización'])
def accept(id: int, user=Depends(organization), conn=Depends(connection, scope='function')):
    enrollment(conn, id, user)
    return one(conn, 'SELECT fn_aceptar_inscripcion(:id,:u) AS id_inscripcion', id=id, u=user['id_usuario'])


@router.post('/organizacion/inscripciones/{id}/rechazar', tags=['Organización'])
def reject(id: int, user=Depends(organization), conn=Depends(connection, scope='function')):
    a, i = enrollment(conn, id, user)
    require(i['estado'] == 'pendiente' and a['estado'] == 'publicada' and future(a))
    return one(conn, "UPDATE inscripcion SET estado='rechazada' WHERE id_inscripcion=:id RETURNING *", id=id)


@router.put('/organizacion/inscripciones/{id}/asistencia', tags=['Organización'])
def attendance(id: int, data: Attendance, user=Depends(organization), conn=Depends(connection, scope='function')):
    a, i = enrollment(conn, id, user)
    require(i['estado'] == 'aceptada' and a['estado'] == 'publicada' and a['fecha_fin'] <= datetime.now(timezone.utc))
    return one(conn, '''INSERT INTO asistencia(id_inscripcion,asistio) VALUES (:id,:yes)
    ON CONFLICT(id_inscripcion) DO UPDATE SET asistio=excluded.asistio,fecha_registro=CURRENT_TIMESTAMP RETURNING *''', id=id, yes=data.asistio)


@router.post('/organizacion/inscripciones/{id}/certificado', tags=['Organización'])
def issue(id: int, user=Depends(organization), conn=Depends(connection, scope='function')):
    a, i = enrollment(conn, id, user)
    require(a['estado'] == 'finalizada' and i['estado'] == 'aceptada')
    s = one(conn, 'SELECT * FROM asistencia WHERE id_inscripcion=:id AND asistio', id=id)
    require(s is not None, 'Se requiere asistencia afirmativa')
    return one(conn, '''INSERT INTO certificado(id_asistencia,codigo_verificacion) VALUES(:s,:code)
    ON CONFLICT(id_asistencia) DO UPDATE SET id_asistencia=excluded.id_asistencia RETURNING *''', s=s['id_asistencia'], code=secrets.token_urlsafe(24))


@router.get('/admin/estadisticas', tags=['Administrador'])
def admin_stats(user=Depends(administrator), conn=Depends(connection, scope='function')):
    return statistics(conn, admin=True)


@router.get('/admin/usuarios', tags=['Administrador'])
def users(q: str = '', rol: str | None = None, user=Depends(administrator), conn=Depends(connection, scope='function')):
    return rows(conn, '''SELECT id_usuario,username,nombre,apellidos,rol,activo FROM usuario
    WHERE (username ILIKE :q OR nombre ILIKE :q OR apellidos ILIKE :q) AND (CAST(:rol AS text) IS NULL OR rol=CAST(:rol AS text)) ORDER BY id_usuario LIMIT 200''', q=f'%{q[:100]}%', rol=rol)


def create_account(conn, data, account_role):
    return one(conn, '''INSERT INTO usuario(username,nombre,apellidos,clave_hash,rol) VALUES(:username,:nombre,:apellidos,:hash,:rol)
    RETURNING id_usuario,username,nombre,apellidos,rol,activo''', username=data.username.lower(), nombre=data.nombre, apellidos=data.apellidos, hash=hasher.hash(data.password), rol=account_role)


@router.post('/admin/usuarios', status_code=201, tags=['Administrador'])
def new_user(data: AdminVolunteer, user=Depends(administrator), conn=Depends(connection, scope='function')):
    created = create_account(conn, data, 'voluntario')
    # El administrador no puede aceptar privacidad por el titular.
    identity.create_profile(conn, created['id_usuario'], data, accepted=False)
    return created


@router.patch('/admin/usuarios/{id}/estado', tags=['Administrador'])
def set_active(id: int, data: Active, user=Depends(administrator), conn=Depends(connection, scope='function')):
    require(id != user['id_usuario'] or data.activo, 'No puede suspender su propia cuenta')
    value = one(conn, 'UPDATE usuario SET activo=:active WHERE id_usuario=:id RETURNING id_usuario,activo', id=id, active=data.activo)
    if not value:
        raise HTTPException(404, 'Usuario no encontrado')
    return value


@router.get('/admin/organizaciones', tags=['Administrador'])
def organizations(user=Depends(administrator), conn=Depends(connection, scope='function')):
    return rows(conn, '''SELECT o.*,u.username,u.nombre AS responsable,u.apellidos,u.activo FROM organizacion o
    JOIN usuario u ON u.id_usuario=o.id_responsable ORDER BY o.id_organizacion''')


@router.post('/admin/organizaciones', status_code=201, tags=['Administrador'])
def new_org(data: Organization, user=Depends(administrator), conn=Depends(connection, scope='function')):
    owner = create_account(conn, data, 'organizacion')
    return one(conn, 'INSERT INTO organizacion(id_responsable,nombre,descripcion) VALUES (:id,:nombre,:descripcion) RETURNING *', id=owner['id_usuario'], nombre=data.nombre_organizacion, descripcion=data.descripcion)


@router.patch('/admin/organizaciones/{id}/estado', tags=['Administrador'])
def set_org_state(id: int, data: OrgState, user=Depends(administrator), conn=Depends(connection, scope='function')):
    value = one(conn, 'UPDATE organizacion SET estado=:state WHERE id_organizacion=:id RETURNING *', id=id, state=data.estado)
    if not value:
        raise HTTPException(404, 'Organización no encontrada')
    return value


@router.get('/admin/actividades', tags=['Administrador'])
def all_activities(estado: str | None = None, user=Depends(administrator), conn=Depends(connection, scope='function')):
    return rows(conn, ACTIVITY_SELECT + ' WHERE (CAST(:estado AS text) IS NULL OR a.estado=CAST(:estado AS text)) ORDER BY a.fecha_inicio DESC LIMIT 200', estado=estado)


@router.post('/admin/actividades/{id}/cancelar', tags=['Administrador'])
def admin_cancel(id: int, user=Depends(administrator), conn=Depends(connection, scope='function')):
    return cancel(conn, id, user)
