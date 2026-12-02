"""Conteos independientes de solo lectura sobre la base funcional propia."""
import json
from pathlib import Path
from dotenv import dotenv_values
from sqlalchemy import create_engine,text
from sqlalchemy.engine import make_url
root=Path(__file__).resolve().parents[1]
settings=dotenv_values(root/'.local/functional.env')
url=make_url(settings['DATABASE_URL'])
if settings.get('APP_ENV')!='test' or url.database!='voluntia_lite_functional_test' or url.host not in ('localhost','127.0.0.1'):
    raise SystemExit('Solo base funcional local exclusiva')
engine=create_engine(url,hide_parameters=True)
with engine.connect() as conn:
    active={r.id_usuario:r.activo for r in conn.execute(text('SELECT id_usuario,activo FROM usuario'))}
    orgs=list(conn.execute(text('SELECT id_responsable,estado FROM organizacion')))
    activities=[r.estado for r in conn.execute(text('SELECT estado FROM actividad'))]
    enrollments={r.id_inscripcion:r.id_usuario for r in conn.execute(text('SELECT id_inscripcion,id_usuario FROM inscripcion'))}
    attended=[r.id_inscripcion for r in conn.execute(text('SELECT id_inscripcion,asistio FROM asistencia')) if r.asistio]
    certificates=list(conn.execute(text('SELECT id_certificado FROM certificado')))
engine.dispose()
counts={'organizaciones':sum(r.estado=='aprobada' and active.get(r.id_responsable,False) for r in orgs),'actividades_realizadas':activities.count('finalizada'),'voluntarios':len({enrollments[i] for i in attended}),'participaciones':len(attended),'usuarios_activos':sum(active.values()),'actividades':len(activities),'inscripciones':len(enrollments),'certificados':len(certificates)}
report={'database':url.database,'method':'Filas mínimas de seis tablas; conteos Python independientes, sin funciones SQL de la aplicación ni mutaciones','counts':counts}
(root/'.local/fase25/stats-independent.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(report,ensure_ascii=False))
