from datetime import datetime, timezone
from fastapi import HTTPException
from .db import one

ACTIVITY_SELECT = '''SELECT a.*,o.nombre AS organizacion,c.nombre AS categoria,
 fn_cupos_disponibles(a.id_actividad) AS cupos_disponibles
 FROM actividad a JOIN organizacion o USING(id_organizacion) JOIN categoria c USING(id_categoria)'''
VISIBLE = "a.estado='publicada' AND a.fecha_inicio>CURRENT_TIMESTAMP AND o.estado='aprobada' AND EXISTS (SELECT 1 FROM usuario u WHERE u.id_usuario=o.id_responsable AND u.activo)"
CERT_SELECT = '''SELECT c.*, u.nombre,u.apellidos,a.titulo,a.fecha_inicio,o.nombre AS organizacion,
 i.id_usuario,o.id_responsable FROM certificado c JOIN asistencia s USING(id_asistencia)
 JOIN inscripcion i USING(id_inscripcion) JOIN usuario u USING(id_usuario)
 JOIN actividad a USING(id_actividad) JOIN organizacion o USING(id_organizacion)'''


def require(value, detail='Operación no permitida en este estado'):
    if not value:
        raise HTTPException(409, detail)


def org(conn, user, enabled=True):
    value = one(conn, 'SELECT * FROM organizacion WHERE id_responsable=:id', id=user['id_usuario'])
    if not value:
        raise HTTPException(404, 'Organización no encontrada')
    if enabled and value['estado'] != 'aprobada':
        raise HTTPException(403, 'Organización no aprobada')
    return value


def activity(conn, id, user=None, lock=False, enabled=True):
    value = one(conn, 'SELECT * FROM actividad WHERE id_actividad=:id' + (' FOR UPDATE' if lock else ''), id=id)
    if not value:
        raise HTTPException(404, 'Actividad no encontrada')
    if user and user['rol'] == 'organizacion':
        organization = org(conn, user, enabled)
        if value['id_organizacion'] != organization['id_organizacion']:
            raise HTTPException(404, 'Actividad no encontrada')
    return value


def enrollment(conn, id, user):
    initial = one(conn, 'SELECT id_actividad FROM inscripcion WHERE id_inscripcion=:id', id=id)
    if not initial:
        raise HTTPException(404, 'Inscripción no encontrada')
    a = activity(conn, initial['id_actividad'], user, lock=True)
    i = one(conn, 'SELECT * FROM inscripcion WHERE id_inscripcion=:id FOR UPDATE', id=id)
    if user['rol'] == 'voluntario' and i['id_usuario'] != user['id_usuario']:
        raise HTTPException(404, 'Inscripción no encontrada')
    return a, i


def future(a):
    return a['fecha_inicio'] > datetime.now(timezone.utc)


def cancel(conn, id, user):
    a = activity(conn, id, user, lock=True)
    allowed = ('publicada',) if user['rol'] == 'administrador' else ('borrador', 'publicada')
    require(a['estado'] in allowed and future(a))
    conn.exec_driver_sql('SELECT id_inscripcion FROM inscripcion WHERE id_actividad=%s ORDER BY id_inscripcion FOR UPDATE', (id,))
    conn.exec_driver_sql("UPDATE inscripcion SET estado='cancelada' WHERE id_actividad=%s AND estado IN ('pendiente','aceptada')", (id,))
    conn.exec_driver_sql("UPDATE actividad SET estado='cancelada' WHERE id_actividad=%s", (id,))
    return {'estado': 'cancelada'}
