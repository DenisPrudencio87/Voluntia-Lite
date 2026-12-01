import logging
from pathlib import Path
from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError, IntegrityError, OperationalError
from .config import ROOT
from .db import engine
from .security import check_csrf
from .routers import router
from .profile_routes import router as profile_router

app = FastAPI(title='Voluntia-Lite', version='1.5.0', dependencies=[Depends(check_csrf)])
app.include_router(router)
app.include_router(profile_router)


@app.exception_handler(RequestValidationError)
async def validation_error(request, error):
    # Pydantic incluye valores de entrada por defecto. Nunca reflejar DNI/contraseñas.
    return JSONResponse(status_code=422, content={'detail':[
        {'loc':list(item['loc']), 'msg':item['msg'], 'type':item['type']} for item in error.errors()
    ]})


@app.middleware('http')
async def headers(request: Request, call_next):
    response = await call_next(request)
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['Referrer-Policy'] = 'same-origin'
    response.headers['X-Frame-Options'] = 'DENY'
    if request.url.path.startswith('/api/'):
        response.headers['Cache-Control'] = 'no-store'
    return response


@app.exception_handler(IntegrityError)
async def integrity(request, error):
    if request.url.path.startswith('/api/v1/auth/registro/'):
        return JSONResponse(status_code=409, content={'detail': 'No se pudo completar el registro con estos datos. Revise el formulario o contacte al administrador.'})
    return JSONResponse(status_code=409, content={'detail': 'El registro ya existe o incumple una restricción de datos.'})


@app.exception_handler(DBAPIError)
async def database_error(request, error):
    if getattr(error.orig, 'sqlstate', '') == 'P0001':
        return JSONResponse(status_code=409, content={'detail': 'No se puede aceptar: revise estado, fecha, cuentas habilitadas y cupos.'})
    logging.getLogger('voluntia').error('Fallo de base de datos (%s)', type(error).__name__)
    return JSONResponse(status_code=503, content={'detail': 'Base de datos temporalmente no disponible'})


@app.get('/api/health')
def health():
    return {'status': 'ok'}


@app.get('/api/ready')
def ready():
    with engine.connect() as conn:
        revision = conn.execute(text('SELECT version_num FROM alembic_version')).scalar()
        count = conn.execute(text("SELECT count(*) FROM information_schema.tables WHERE table_schema='public' AND table_type='BASE TABLE' AND table_name<>'alembic_version'")).scalar()
    if revision != '0002' or count != 10:
        return JSONResponse(status_code=503, content={'status': 'migraciones pendientes'})
    return {'status': 'ready', 'revision': revision, 'tablas':count}


dist = ROOT / 'frontend' / 'dist' / 'frontend' / 'browser'
if dist.is_dir():
    app.mount('/assets', StaticFiles(directory=dist), name='assets')

    @app.get('/{path:path}', include_in_schema=False)
    def spa(path: str):
        if path == 'api' or path.startswith('api/'):
            return JSONResponse(status_code=404, content={'detail': 'Endpoint no encontrado'})
        candidate = (dist / path).resolve()
        if candidate.is_relative_to(dist.resolve()) and candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(dist / 'index.html')
