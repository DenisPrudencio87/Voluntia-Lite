"""Fixtures aditivos independientes de auditoría; nunca representa acciones UI."""
import json
import argparse
import secrets
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'backend'))
from dotenv import load_dotenv
load_dotenv(root/'.local/functional.env',override=True)
from sqlalchemy.engine import make_url
from app.config import settings
from app.db import engine,one
from app.security import hasher
from app.identity import create_profile
url=make_url(settings.database_url)
if settings.app_env!='test' or url.database!='voluntia_lite_functional_test' or url.host not in ('127.0.0.1','localhost'):
    raise SystemExit('Solo base funcional local exclusiva')
folder=root/'.local/fase25';folder.mkdir(exist_ok=True)
parser=argparse.ArgumentParser()
parser.add_argument('--local-evidence',action='store_true')
parser.add_argument('--local-final',action='store_true')
args=parser.parse_args()
if args.local_final and args.local_evidence:
    raise SystemExit('Elegir una sola colección de fixtures')
prefix='e25' if args.local_final else 'l25' if args.local_evidence else 'a25'
title_prefix='EvidenciaLocal25 ' if args.local_final else 'Auditoria25 local ' if args.local_evidence else 'Auditoria25 '
manifest=folder/('fixtures-local-final.json' if args.local_final else 'fixtures-local.json' if args.local_evidence else 'fixtures.json')
if manifest.exists():
    print('Fixtures existentes conservados; sin sobrescritura.');raise SystemExit(0)
base=json.loads((root/'.local/phase2-credentials.json').read_text(encoding='utf8'))
data={'base_url':'http://localhost:8517','accounts':base['accounts'],'users':{},'organizations':{},'activities':{},'enrollments':{}}
with engine.begin() as conn:
    if one(conn,"SELECT 1 FROM usuario WHERE username LIKE :prefix LIMIT 1",prefix=prefix+'%'):
        raise SystemExit('Fixtures a25 existentes sin manifiesto; revisar sin borrar')
    def user(key,role):
        username=prefix+'_'+key;password=secrets.token_urlsafe(18)
        uid=one(conn,"INSERT INTO usuario(username,nombre,apellidos,clave_hash,rol) VALUES(:u,'Alex','Auditoria',:p,:r) RETURNING id_usuario",u=username,p=hasher.hash(password),r=role)['id_usuario']
        data['users'][key]={'id':uid,'username':username,'password':password,'role':role}
        if role=='voluntario':
            create_profile(conn,uid,SimpleNamespace(dni=f'{secrets.randbelow(1000000):08d}',descripcion='Participación comunitaria de auditoría.',habilidades=[1,10]),accepted=True)
        return uid
    for key,state in [('reject_org','pendiente'),('suspend_org','aprobada'),('approve_org','pendiente')]:
        name=('EvidenciaLocal25 ' if args.local_final else 'Auditoria ')+key
        uid=user(key,'organizacion'); oid=one(conn,"INSERT INTO organizacion(id_responsable,nombre,descripcion,estado) VALUES(:u,:n,'Organización de auditoría funcional.',:s) RETURNING id_organizacion",u=uid,n=name,s=state)['id_organizacion'];data['organizations'][key]={'id':oid,'name':name,'initial':state}
    user('suspend_vol','voluntario')
    now=datetime.now(timezone.utc);own=base['organizations']['ts_organizacion'];foreign=base['organizations']['ts_otra_org'];vol=base['users']['ts_voluntario']
    for key,days,org,ins in [('duplicate',3,own,'pendiente'),('cancel',3,own,'pendiente'),('dni',3,own,'pendiente'),('reject',3,own,'pendiente'),('foreign',3,foreign,'pendiente'),('withdraw',3,own,'pendiente'),('accept',3,own,'pendiente'),('certificate',-2,own,'aceptada'),('weather',1,own,None)]:
        title=title_prefix+key;aid=one(conn,"""INSERT INTO actividad(id_organizacion,id_categoria,titulo,descripcion,lugar,fecha_inicio,fecha_fin,cupo_maximo,aire_libre,estado)
        VALUES(:o,1,:t,'Actividad independiente de auditoría funcional.','Huancayo',:s,:e,5,true,'publicada') RETURNING id_actividad""",o=org,t=title,s=now+timedelta(days=days),e=now+timedelta(days=days,hours=2))['id_actividad'];data['activities'][key]={'id':aid,'title':title,'owner':org}
        if ins:
            iid=one(conn,'INSERT INTO inscripcion(id_usuario,id_actividad,estado) VALUES(:u,:a,:s) RETURNING id_inscripcion',u=vol,a=aid,s=ins)['id_inscripcion'];data['enrollments'][key]=iid
    for key in ['register','admin_create']:
        data[key]={'username':prefix+'_'+key+'_'+secrets.token_hex(3),'password':secrets.token_urlsafe(18),'dni':f'{secrets.randbelow(1000000):08d}','name':'Elena','surname':'Auditoria'}
manifest.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
print('Fixtures añadidos: 4 usuarios, 3 organizaciones, 9 actividades y 8 inscripciones. Sin borrar ni reemplazar registros existentes.')
