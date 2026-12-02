"""Identidad protegida y operaciones de perfil serializadas por voluntario."""
import hashlib
import hmac
from datetime import datetime, timedelta, timezone
from cryptography.fernet import Fernet, InvalidToken
from fastapi import HTTPException
from sqlalchemy import text
from .config import settings
from .db import one, rows
from .services import activity, CERT_SELECT

PRIVACY_VERSION = 'local-1.5'


def now_utc():
    return datetime.now(timezone.utc)


def protect_dni(dni):
    cipher = Fernet(settings.dni_encryption_key.get_secret_value()).encrypt(dni.encode('ascii')).decode('ascii')
    fingerprint = hmac.new(bytes.fromhex(settings.dni_hmac_key.get_secret_value()), dni.encode('ascii'), hashlib.sha256).hexdigest()
    return cipher, fingerprint


def reveal_dni(cipher):
    if cipher is None:
        return None
    try:
        return Fernet(settings.dni_encryption_key.get_secret_value()).decrypt(cipher.encode('ascii')).decode('ascii')
    except (InvalidToken, ValueError, UnicodeError):
        raise HTTPException(503, 'Identidad temporalmente no disponible. Contacte al administrador.')


def lock_profile(conn, user_id):
    p = one(conn, 'SELECT * FROM perfil_voluntario WHERE id_usuario=:id FOR UPDATE', id=user_id)
    if not p:
        raise HTTPException(409, 'Perfil pendiente de habilitación')
    return p


def set_skills(conn, user_id, selected):
    # Todos los escritores toman primero este bloqueo, incluso al reemplazar la selección completa.
    lock_profile(conn, user_id)
    validate_skills(conn, selected)
    conn.execute(text('DELETE FROM voluntario_habilidad WHERE id_usuario=:id'), {'id': user_id})
    for skill in selected:
        conn.execute(text('INSERT INTO voluntario_habilidad(id_usuario,id_habilidad) VALUES(:u,:s)'), {'u':user_id, 's':skill})


def validate_skills(conn, selected):
    if len(selected) > 5 or len(set(selected)) != len(selected):
        raise HTTPException(422, 'Seleccione hasta cinco habilidades diferentes')
    valid = {row['id_habilidad'] for row in rows(conn, 'SELECT id_habilidad FROM habilidad WHERE activo')}
    if not set(selected) <= valid:
        raise HTTPException(422, 'Habilidades no disponibles')


def create_profile(conn, user_id, data, accepted=False):
    cipher, fingerprint = protect_dni(data.dni)
    one(conn, '''INSERT INTO perfil_voluntario(id_usuario,dni_cifrado,dni_huella,descripcion,fecha_creacion,
    fecha_aceptacion_privacidad,version_aviso_privacidad) VALUES(:id,:cipher,:fingerprint,:description,:created,:accepted,:version) RETURNING id_usuario''',
    id=user_id, cipher=cipher, fingerprint=fingerprint, description=data.descripcion, created=now_utc(),
    accepted=now_utc() if accepted else None, version=PRIVACY_VERSION if accepted else None)
    set_skills(conn, user_id, data.habilidades)


def profile_view(conn, user_id):
    p = one(conn, 'SELECT * FROM perfil_voluntario WHERE id_usuario=:id', id=user_id)
    user = one(conn, 'SELECT id_usuario,username,nombre,apellidos,rol,activo FROM usuario WHERE id_usuario=:id', id=user_id)
    if not p:
        raise HTTPException(409, 'Perfil pendiente de habilitación')
    dni = reveal_dni(p['dni_cifrado'])
    available = (p['fecha_ultimo_cambio_nombre'] or p['fecha_creacion']) + timedelta(days=60)
    return {**user, 'descripcion':p['descripcion'], 'dni_enmascarado': '****'+dni[-4:] if dni else None,
    'tiene_dni':bool(dni), 'perfil_completo': bool(dni and p['fecha_aceptacion_privacidad']),
    'fecha_creacion':p['fecha_creacion'], 'proximo_cambio_nombre':available,
    'puede_cambiar_nombre': now_utc() >= available,
    'habilidades':rows(conn, '''SELECT h.id_habilidad,h.nombre,h.activo FROM habilidad h JOIN voluntario_habilidad v USING(id_habilidad) WHERE v.id_usuario=:id ORDER BY h.id_habilidad''', id=user_id)}


def update_profile(conn, user, data):
    p = lock_profile(conn, user['id_usuario'])
    # Releer después del bloqueo evita usar nombres de una sesión leída antes de otro cambio concurrente.
    current = one(conn, 'SELECT nombre,apellidos FROM usuario WHERE id_usuario=:id', id=user['id_usuario'])
    changed = (data.nombre, data.apellidos) != (current['nombre'], current['apellidos'])
    stamp = now_utc()
    if changed and stamp < (p['fecha_ultimo_cambio_nombre'] or p['fecha_creacion']) + timedelta(days=60):
        raise HTTPException(409, 'El cambio de nombres se habilita cada 60 días. Consulte la fecha en su perfil.')
    if changed:
        conn.execute(text('UPDATE usuario SET nombre=:name,apellidos=:surname WHERE id_usuario=:id'), {'name':data.nombre,'surname':data.apellidos,'id':user['id_usuario']})
        conn.execute(text('UPDATE perfil_voluntario SET fecha_ultimo_cambio_nombre=:stamp WHERE id_usuario=:id'), {'stamp':stamp,'id':user['id_usuario']})
    conn.execute(text('UPDATE perfil_voluntario SET descripcion=:description WHERE id_usuario=:id'), {'description':data.descripcion,'id':user['id_usuario']})
    set_skills(conn, user['id_usuario'], data.habilidades)
    return profile_view(conn, user['id_usuario'])


def complete_profile(conn, user, data):
    p = lock_profile(conn, user['id_usuario'])
    if p['dni_cifrado']:
        if data.dni is not None:
            raise HTTPException(409, 'El DNI existente no se puede modificar por este formulario')
    else:
        if data.dni is None:
            raise HTTPException(422, 'Se requiere completar el DNI de ocho dígitos')
        cipher, fingerprint = protect_dni(data.dni)
        conn.execute(text('UPDATE perfil_voluntario SET dni_cifrado=:cipher,dni_huella=:fingerprint WHERE id_usuario=:id'), {'cipher':cipher,'fingerprint':fingerprint,'id':user['id_usuario']})
    if not p['fecha_aceptacion_privacidad']:
        conn.execute(text('UPDATE perfil_voluntario SET fecha_aceptacion_privacidad=:now,version_aviso_privacidad=:version WHERE id_usuario=:id'), {'now':now_utc(),'version':PRIVACY_VERSION,'id':user['id_usuario']})
    return profile_view(conn, user['id_usuario'])


def applicant(conn, enrollment_id, user):
    initial = one(conn, 'SELECT id_actividad FROM inscripcion WHERE id_inscripcion=:id', id=enrollment_id)
    if not initial:
        raise HTTPException(404, 'Postulante no disponible')
    # Mismo orden que aceptación/cancelación/finalización: actividad, inscripción, perfil.
    a = activity(conn, initial['id_actividad'], user, lock=True)
    i = one(conn, 'SELECT * FROM inscripcion WHERE id_inscripcion=:id FOR UPDATE', id=enrollment_id)
    if a['estado'] != 'publicada' or a['fecha_fin'] <= now_utc() or i['estado'] not in ('pendiente','aceptada'):
        raise HTTPException(404, 'El proceso ya no permite consultar el perfil ampliado')
    lock_profile(conn, i['id_usuario'])
    return a, i


def applicant_view(conn, i):
    p = profile_view(conn, i['id_usuario'])
    stats = one(conn, '''SELECT
    (SELECT count(*) FROM asistencia s JOIN inscripcion i USING(id_inscripcion) WHERE i.id_usuario=:id AND i.estado='aceptada' AND s.asistio) AS participaciones,
    (SELECT count(*) FROM certificado c JOIN asistencia s USING(id_asistencia) JOIN inscripcion i USING(id_inscripcion) WHERE i.id_usuario=:id) AS certificados,
    (SELECT count(*) FROM asistencia s JOIN inscripcion i USING(id_inscripcion) JOIN actividad a USING(id_actividad)
    WHERE i.id_usuario=:id AND i.estado='aceptada' AND NOT s.asistio AND a.estado IN ('publicada','finalizada') AND a.fecha_fin<=:now) AS inasistencias''', id=i['id_usuario'], now=now_utc())
    return {**{key:p[key] for key in ('id_usuario','username','nombre','apellidos','descripcion','dni_enmascarado','habilidades')},
    **stats, 'estado_inscripcion':i['estado'], 'certificados_obtenidos':rows(conn, CERT_SELECT+' WHERE i.id_usuario=:id ORDER BY c.fecha_emision DESC', id=i['id_usuario'])}
