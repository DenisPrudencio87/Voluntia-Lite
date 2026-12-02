"""Diagnóstico de solo lectura sin cadenas de conexión, claves ni valores personales."""
import json
import sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'backend'))
from sqlalchemy import text,create_engine
from dotenv import dotenv_values

result={}
for name,path in [('local',root/'.env'),('pytest',root/'.local/test.env'),('functional',root/'.local/functional.env')]:
    values=dotenv_values(path)
    engine=create_engine(values['DATABASE_URL'],hide_parameters=True)
    with engine.connect() as conn:
        result[name]={'database':conn.execute(text('SELECT current_database()')).scalar(),'postgresql':conn.execute(text('SHOW server_version')).scalar(),'revision':conn.execute(text('SELECT version_num FROM alembic_version')).scalar(),'business_tables':conn.execute(text("SELECT count(*) FROM information_schema.tables WHERE table_schema='public' AND table_type='BASE TABLE' AND table_name<>'alembic_version'")).scalar(),'functions':[r[0] for r in conn.execute(text("SELECT proname FROM pg_proc JOIN pg_namespace n ON n.oid=pronamespace WHERE n.nspname='public' AND proname LIKE 'fn_%' ORDER BY proname"))]}
    engine.dispose()
(root/'.local/phase2-initial-state.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
