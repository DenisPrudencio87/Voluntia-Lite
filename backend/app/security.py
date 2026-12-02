import hashlib
import hmac
import secrets
import time
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone
from fastapi import Depends, HTTPException, Request, Response
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, InvalidHashError
import jwt
from .config import settings
from .db import connection, one

hasher = PasswordHasher()
DUMMY_HASH = hasher.hash(secrets.token_urlsafe(24))
attempts = defaultdict(deque)


def csrf_value(session=''):
    value = f'{int(time.time())}.{secrets.token_urlsafe(24)}'
    signature = hmac.new(settings.jwt_secret.encode(), f'{session}:{value}'.encode(), hashlib.sha256).hexdigest()
    return f'{value}.{signature}'


def set_csrf(response, session=''):
    token = csrf_value(session)
    response.set_cookie('vl_csrf', token, httponly=False, secure=settings.app_env == 'demo', samesite='strict', max_age=3600, path='/')
    return token


def check_csrf(request: Request):
    if request.method in ('GET', 'HEAD', 'OPTIONS'):
        return
    origin = request.headers.get('origin')
    if origin and origin != settings.public_base_url:
        raise HTTPException(403, 'Origen no permitido')
    cookie = request.cookies.get('vl_csrf', '')
    header = request.headers.get('x-csrf-token', '')
    try:
        stamp, nonce, signature = cookie.split('.')
        age = time.time() - int(stamp)
        if not 0 <= age <= 3600 or not hmac.compare_digest(cookie, header):
            raise ValueError()
        session = request.cookies.get('vl_session', '')
        expected = hmac.new(settings.jwt_secret.encode(), f'{session}:{stamp}.{nonce}'.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(signature, expected):
            raise ValueError()
    except (ValueError, TypeError):
        raise HTTPException(403, 'Sesión de formulario inválida. Recargue e intente nuevamente.')


def current_user(request: Request, conn=Depends(connection, scope='function')):
    try:
        token = jwt.decode(request.cookies.get('vl_session', ''), settings.jwt_secret, algorithms=['HS256'], issuer='voluntia-lite', options={'require': ['exp','iat','sub','iss','jti']})
        user_id = int(token['sub'])
    except (jwt.PyJWTError, ValueError, KeyError):
        raise HTTPException(401, 'Inicie sesión para continuar')
    user = one(conn, 'SELECT id_usuario, username,nombre,apellidos,rol,activo FROM usuario WHERE id_usuario=:id', id=user_id)
    if not user or not user['activo']:
        raise HTTPException(401, 'Cuenta no disponible')
    return dict(user)


def role(name):
    def dependency(user=Depends(current_user)):
        if user['rol'] != name:
            raise HTTPException(403, 'Su rol no permite esta operación')
        return user
    return dependency


def authenticate(conn, request, response, data):
    # Límite por IP real del socket; no confiar en X-Forwarded-For del cliente.
    key = request.client.host if request.client else 'unknown'
    now = time.monotonic()
    bucket = attempts[key]
    while bucket and bucket[0] < now - 60:
        bucket.popleft()
    if len(bucket) >= 10:
        raise HTTPException(429, 'Demasiados intentos. Espere un minuto.')
    bucket.append(now)
    user = one(conn, 'SELECT * FROM usuario WHERE username=:name', name=data.username.lower())
    try:
        valid = hasher.verify(user['clave_hash'] if user else DUMMY_HASH, data.password)
    except (VerificationError, InvalidHashError):
        valid = False
    if not user or not valid or not user['activo']:
        raise HTTPException(401, 'Usuario o contraseña incorrectos')
    issued = datetime.now(timezone.utc)
    token = jwt.encode({'sub': str(user['id_usuario']), 'iat': issued, 'exp': issued + timedelta(hours=1), 'iss': 'voluntia-lite', 'jti': secrets.token_hex(16)}, settings.jwt_secret, algorithm='HS256')
    response.set_cookie('vl_session', token, httponly=True, secure=settings.app_env == 'demo', samesite='strict', max_age=3600, path='/')
    set_csrf(response, token)
    return {k: v for k, v in user.items() if k != 'clave_hash'}
