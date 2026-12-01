"""Aplica nuevas migraciones locales y prueba conservación exacta de filas previas."""
import hashlib
import json
import sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/'backend'))
from sqlalchemy import inspect, text
from sqlalchemy.engine import make_url
from app.db import engine
from app.config import settings
from alembic import command
from alembic.config import Config

url = make_url(settings.database_url)
if settings.app_env != 'local' or url.host not in ('127.0.0.1','localhost') or url.database != 'voluntia_lite':
    raise SystemExit('Verificación de preservación exclusiva de la base local voluntia_lite')
tables = ['usuario','organizacion','categoria','actividad','inscripcion','asistencia','certificado']
columns = {table:[col['name'] for col in inspect(engine).get_columns(table)] for table in tables}


def snapshot():
    result = {}
    with engine.connect() as conn:
        for table in tables:
            records = [dict(row) for row in conn.execute(text(f"SELECT {','.join(columns[table])} FROM {table} ORDER BY 1")).mappings()]
            result[table] = {'filas':len(records), 'sha256':hashlib.sha256(json.dumps(records,default=str,sort_keys=True).encode()).hexdigest()}
    return result


before = snapshot()
command.upgrade(Config(str(root/'backend/alembic.ini')), 'head')
after = snapshot()
if before != after:
    raise SystemExit('Diferencias detectadas en registros preexistentes. Revisar sin borrar ni corregir automáticamente.')
report={'preservacion_exacta':True,'tablas_previas':{key:value['filas'] for key,value in after.items()},'revision':'0002'}
(root/'.local/migracion-0002.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('Migración aplicada: filas, identificadores y valores originales conservados en las siete tablas. Sin DNI ni consentimientos inventados.')
