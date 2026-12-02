"""Fixtures aditivos y credenciales exclusivas para validación funcional. Nunca resetea datos."""
import json
import os
import secrets
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'backend'))
from dotenv import load_dotenv, dotenv_values
load_dotenv(root/'.local/functional.env',override=True)
from sqlalchemy import inspect, text
from sqlalchemy.engine import make_url
from app.config import settings
from app.db import engine, one
from app.security import hasher
from app.identity import create_profile

url=make_url(settings.database_url)
if settings.app_env!='test' or url.database!='voluntia_lite_functional_test' or url.host not in ('localhost','127.0.0.1','functional-db'):
    raise SystemExit('Destino no permitido: requiere base funcional local exclusiva')
local=dotenv_values(root/'.env')
for key in ('JWT_SECRET','DNI_ENCRYPTION_KEY','DNI_HMAC_KEY'):
    if os.environ.get(key)==local.get(key):
        raise SystemExit('Claves de testing deben ser independientes de local')
manifest_path=root/'.local/phase2-credentials.json'
if manifest_path.exists():
    print('Fixtures de fase 2 ya preparados. No se sobrescriben credenciales ni datos.')
    raise SystemExit(0)
accounts={}
ids={}
with engine.begin() as conn:
    if one(conn,"SELECT 1 FROM usuario WHERE username LIKE 'ts_%' LIMIT 1"):
        raise SystemExit('Ya hay cuentas ts_ sin manifiesto. Revisar sin sobrescribir.')
    for username,role,name in [('ts_admin','administrador','Miguel'),('ts_organizacion','organizacion','María'),('ts_voluntario','voluntario','José'),('ts_pendiente','organizacion','Ana'),('ts_otra_org','organizacion','Lucía')]:
        password=secrets.token_urlsafe(18)
        accounts[role if username in ('ts_admin','ts_organizacion','ts_voluntario') else username]={'username':username,'password':password}
        id=one(conn,"INSERT INTO usuario(username,nombre,apellidos,clave_hash,rol) VALUES(:username,:name,'Comunidad',:hash,:role) RETURNING id_usuario",username=username,name=name,hash=hasher.hash(password),role=role)['id_usuario']
        ids[username]=id
        if role=='voluntario':
            create_profile(conn,id,SimpleNamespace(dni=f'{secrets.randbelow(1000000):08d}',descripcion='Me interesa contribuir a mi comunidad.',habilidades=[1,10]),accepted=True)
    orgs={}
    for username,name,state in [('ts_organizacion','Iniciativa del Valle','aprobada'),('ts_pendiente','Red Comunitaria del Centro','pendiente'),('ts_otra_org','Aprendizaje Compartido','aprobada')]:
        orgs[username]=one(conn,"INSERT INTO organizacion(id_responsable,nombre,descripcion,estado) VALUES(:id,:name,'Participación social en Huancayo.',:state) RETURNING id_organizacion",id=ids[username],name=name,state=state)['id_organizacion']
    now=datetime.now(timezone.utc)
    activities={}
    fixtures=[('draft','Taller de aprendizaje comunitario',5,'borrador'),('enroll','Limpieza de la ribera',3,'publicada'),('applicant','Encuentro de apoyo comunitario',4,'publicada'),('accept','Cuidado del jardín vecinal',6,'publicada'),('attendance','Jornada de recuperación del parque',-2,'publicada'),('experience','Apoyo escolar en comunidad',-7,'finalizada')]
    for key,title,days,state in fixtures:
        activities[key]=one(conn,"""INSERT INTO actividad(id_organizacion,id_categoria,titulo,descripcion,lugar,fecha_inicio,fecha_fin,cupo_maximo,aire_libre,estado)
        VALUES(:org,1,:title,'Participa y comparte tu tiempo con la comunidad.','Huancayo, punto de encuentro comunitario',:start,:end,5,true,:state) RETURNING id_actividad""",org=orgs['ts_otra_org' if key=='experience' else 'ts_organizacion'],title=title,start=now+timedelta(days=days),end=now+timedelta(days=days,hours=2),state=state)['id_actividad']
    enrollments={}
    for key,state in [('applicant','pendiente'),('accept','pendiente'),('attendance','aceptada'),('experience','aceptada')]:
        enrollments[key]=one(conn,'INSERT INTO inscripcion(id_usuario,id_actividad,estado) VALUES(:u,:a,:s) RETURNING id_inscripcion',u=ids['ts_voluntario'],a=activities[key],s=state)['id_inscripcion']
    attendance=one(conn,'INSERT INTO asistencia(id_inscripcion,asistio) VALUES(:id,true) RETURNING id_asistencia',id=enrollments['experience'])['id_asistencia']
    code=secrets.token_urlsafe(24)
    cert=one(conn,'INSERT INTO certificado(id_asistencia,codigo_verificacion) VALUES(:id,:code) RETURNING id_certificado',id=attendance,code=code)['id_certificado']
    manifest={'environment':'functional test only','base_url':'http://localhost:8517','accounts':accounts,'users':ids,'organizations':orgs,'activities':activities,'enrollments':enrollments,'certificate':{'id':cert,'code':code},'notice':'Synthetic fixtures and consent for automated testing, not human research evidence'}
    manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
report={'environment':'APP_ENV=test','database':'voluntia_lite_functional_test','origin':'http://localhost:8517','exclusive_keys':True,'accounts_created':len(accounts),'activities_created':len(activities),'business_tables':len([t for t in inspect(engine).get_table_names() if t!='alembic_version'])}
(root/'.local/phase2-environment.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('Entorno funcional verificado y fixtures aditivos preparados; credenciales solo en .local/phase2-credentials.json')
