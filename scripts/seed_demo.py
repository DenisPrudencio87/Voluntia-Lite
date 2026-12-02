"""Datos ficticios, únicamente en base local nueva. Nunca elimina datos."""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
from sqlalchemy.engine import make_url
from app.config import ROOT, settings
from app.db import engine, one
from app.security import hasher
from app.identity import create_profile
from types import SimpleNamespace


def seed():
    url = make_url(settings.database_url)
    local = settings.app_env == 'local' and url.database == 'voluntia_lite'
    functional = settings.app_env == 'test' and url.database == 'voluntia_lite_functional_test'
    if url.host not in ('localhost','127.0.0.1','db','functional-db') or not (local or functional):
        raise SystemExit('Seed permitido solo en bases locales explícitas de demostración o pruebas funcionales')
    manifest_path = ROOT / '.local' / ('demo-credentials-test.json' if functional else 'demo-credentials-local.json')
    if manifest_path.exists():
        raise SystemExit('Ya existe manifiesto privado; no se sobrescribe')
    credentials = {}
    ids = {}
    with engine.begin() as conn:
        if one(conn, 'SELECT 1 FROM usuario LIMIT 1'):
            raise SystemExit('La base contiene usuarios; seed rechazado sin modificarla')
        people={'admin':('Miguel','Torres Ramírez'),'organizacion':('María','Fernández López'),'voluntario':('José','Pérez García'),'organizacion2':('Ana','Rodríguez Díaz'),'voluntario2':('Lucía','Mendoza Flores')}
        for username, role in [('admin','administrador'),('organizacion','organizacion'),('voluntario','voluntario'),('organizacion2','organizacion'),('voluntario2','voluntario')]:
            # Valores locales privados, nunca usados en demo remoto.
            password = username.capitalize() + '1234'
            credentials[username] = password
            ids[username] = one(conn, '''INSERT INTO usuario(username,nombre,apellidos,clave_hash,rol)
            VALUES(:name,:nombre,:apellidos,:hash,:role) RETURNING id_usuario''', name=username, nombre=people[username][0],apellidos=people[username][1], hash=hasher.hash(password), role=role)['id_usuario']
            if role=='voluntario':
                create_profile(conn,ids[username],SimpleNamespace(dni=f'{ids[username]:08d}',descripcion='Me interesa colaborar en mi comunidad.',habilidades=[1,10]),accepted=False)
        orgs = []
        for owner, name, state in [('organizacion','Manos Solidarias','aprobada'),('organizacion2','Comunidad en Acción','pendiente')]:
            orgs.append(one(conn, "INSERT INTO organizacion(id_responsable,nombre,descripcion,estado) VALUES(:id,:name,'Iniciativas de participación y apoyo comunitario en Huancayo.',:state) RETURNING id_organizacion", id=ids[owner], name=name, state=state)['id_organizacion'])
        now = datetime.now(timezone.utc)
        activities = []
        for title, days, state, outdoor in [('Limpieza del parque',2,'publicada',True),('Tutoría comunitaria',4,'borrador',False),('Reforestación comunitaria',5,'publicada',True),('Jornada solidaria',-2,'publicada',False),('Taller de apoyo escolar',-7,'finalizada',False)]:
            a = one(conn, '''INSERT INTO actividad(id_organizacion,id_categoria,titulo,descripcion,lugar,fecha_inicio,fecha_fin,cupo_maximo,aire_libre,estado)
            VALUES(:org,1,:title,'Participa en una jornada comunitaria y comparte tu tiempo para contribuir a Huancayo.','Huancayo, punto de encuentro comunitario',:start,:end,12,:outdoor,:state) RETURNING id_actividad''', org=orgs[0], title=title, start=now+timedelta(days=days), end=now+timedelta(days=days,hours=2), outdoor=outdoor, state=state)['id_actividad']
            activities.append(a)
        for index, state in [(2,'pendiente'),(3,'aceptada'),(4,'aceptada')]:
            i = one(conn, 'INSERT INTO inscripcion(id_usuario,id_actividad,estado) VALUES(:u,:a,:s) RETURNING id_inscripcion', u=ids['voluntario'], a=activities[index], s=state)['id_inscripcion']
            if index == 4:
                import secrets
                s = one(conn, 'INSERT INTO asistencia(id_inscripcion,asistio) VALUES(:id,true) RETURNING id_asistencia', id=i)['id_asistencia']
                one(conn, 'INSERT INTO certificado(id_asistencia,codigo_verificacion) VALUES(:id,:code) RETURNING id_certificado', id=s, code=secrets.token_urlsafe(24))
        manifest = {'aviso':'Datos ficticios, solo local', 'cuentas':credentials,'usuarios':ids,'organizaciones':orgs,'actividades':activities}
        manifest_path.parent.mkdir(exist_ok=True)
        # Modo exclusivo evita sobreescritura accidental.
        with manifest_path.open('x', encoding='utf-8') as file:
            json.dump(manifest, file, ensure_ascii=False, indent=2)
    print(f'Seed completado en {url.database}. Accesos privados: .local/{manifest_path.name}')


if __name__ == '__main__':
    seed()
