from collections import defaultdict, deque
import time
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.exc import IntegrityError
from .config import settings
from .db import connection, rows, one
from .images import allowed_hosts
from .schemas import VolunteerRegistration, OrganizationRegistration, ProfileUpdate, CompleteProfile
from .security import role
from .routers import create_account
from . import identity

router = APIRouter(prefix='/api/v1')
registration_attempts = defaultdict(deque)


def registration_limit(request: Request):
    if not settings.public_registration_enabled:
        raise HTTPException(403, 'Registro no habilitado en este entorno')
    key = request.client.host if request.client else 'unknown'
    now = time.monotonic()
    bucket = registration_attempts[key]
    while bucket and bucket[0] < now - 3600:
        bucket.popleft()
    if len(bucket) >= 10:
        raise HTTPException(429, 'Demasiadas solicitudes de registro. Intente más tarde.')
    bucket.append(now)


@router.get('/configuracion', tags=['Público'])
def public_config():
    return {'registro_habilitado':settings.public_registration_enabled, 'imagen_hosts':allowed_hosts(), 'version_privacidad':identity.PRIVACY_VERSION}


@router.get('/habilidades', tags=['Público'])
def skills(conn=Depends(connection, scope='function')):
    return rows(conn, 'SELECT id_habilidad,nombre FROM habilidad WHERE activo ORDER BY id_habilidad')


@router.post('/auth/registro/voluntario', status_code=202, tags=['Registro'], dependencies=[Depends(registration_limit)])
def register_volunteer(data: VolunteerRegistration, conn=Depends(connection, scope='function')):
    identity.validate_skills(conn, data.habilidades)
    try:
        with conn.begin_nested():
            user = create_account(conn, data, 'voluntario')
            identity.create_profile(conn, user['id_usuario'], data, accepted=True)
    except IntegrityError:
        # Respuesta idéntica incluso con username nuevo y DNI repetido: no ofrecer un oráculo de DNI.
        pass
    return {'mensaje':'Solicitud recibida. Continúe en acceso; si no puede ingresar, contacte al administrador.'}


@router.post('/auth/registro/organizacion', status_code=201, tags=['Registro'], dependencies=[Depends(registration_limit)])
def register_organization(data: OrganizationRegistration, conn=Depends(connection, scope='function')):
    owner = create_account(conn, data, 'organizacion')
    one(conn, "INSERT INTO organizacion(id_responsable,nombre,descripcion) VALUES(:id,:name,:description) RETURNING id_organizacion", id=owner['id_usuario'], name=data.nombre_organizacion, description=data.descripcion)
    return {'mensaje':'Solicitud creada. Inicie sesión para consultar la aprobación pendiente.'}


@router.post('/voluntario/perfil/completar', tags=['Voluntario'])
def complete(data: CompleteProfile, user=Depends(role('voluntario')), conn=Depends(connection, scope='function')):
    return identity.complete_profile(conn, user, data)


@router.get('/organizacion/inscripciones/{id}/postulante', tags=['Organización'])
def applicant_profile(id:int, user=Depends(role('organizacion')), conn=Depends(connection, scope='function')):
    _, i = identity.applicant(conn, id, user)
    return identity.applicant_view(conn, i)


@router.get('/organizacion/inscripciones/{id}/postulante/dni', tags=['Organización'])
def applicant_dni(id:int, user=Depends(role('organizacion')), conn=Depends(connection, scope='function')):
    _, i = identity.applicant(conn, id, user)
    p = identity.lock_profile(conn, i['id_usuario'])
    if not p['dni_cifrado']:
        raise HTTPException(404, 'Identidad pendiente de completar')
    return {'dni':identity.reveal_dni(p['dni_cifrado'])}


@router.get('/organizacion/inscripciones/{id}/postulante/certificados/{certificate_id}', tags=['Organización'])
def applicant_certificate(id:int, certificate_id:int, user=Depends(role('organizacion')), conn=Depends(connection, scope='function')):
    _, i = identity.applicant(conn, id, user)
    result = one(conn, identity.CERT_SELECT+' WHERE i.id_usuario=:u AND c.id_certificado=:id', u=i['id_usuario'], id=certificate_id)
    if not result:
        raise HTTPException(404, 'Certificado no disponible')
    return result
