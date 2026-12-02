"""Actualiza únicamente fixtures conocidos sin alterar accesos ni participaciones."""
import sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'backend'))
from sqlalchemy import text
from sqlalchemy.engine import make_url
from app.config import settings
from app.db import engine, one
from app.identity import protect_dni, set_skills

url=make_url(settings.database_url)
if settings.app_env not in ('local','test') or url.host not in ('localhost','127.0.0.1','db','functional-db') or url.database not in ('voluntia_lite','voluntia_lite_functional_test'):
    raise SystemExit('Solo bases locales explícitas de demostración. Sin bases remotas ni Pytest.')
people={'admin':('Miguel','Torres Ramírez'),'organizacion':('María','Fernández López'),'voluntario':('José','Pérez García'),'voluntario2':('Lucía','Mendoza Flores'),'organizacion2':('Ana','Rodríguez Díaz')}
with engine.begin() as conn:
    for username,(name,surname) in people.items():
        u=one(conn,'SELECT id_usuario,nombre,apellidos,rol FROM usuario WHERE username=:username FOR UPDATE',username=username)
        if not u:
            continue
        known=(u['apellidos']=='Demostración' and u['nombre']==username.capitalize()) or (u['nombre'],u['apellidos'])==(name,surname)
        if not known:
            continue
        if u['apellidos']=='Demostración' and u['nombre']==username.capitalize():
            conn.execute(text('UPDATE usuario SET nombre=:name,apellidos=:surname WHERE id_usuario=:id'),{'name':name,'surname':surname,'id':u['id_usuario']})
        if u['rol']=='voluntario' and username in ('voluntario','voluntario2'):
            p=one(conn,'SELECT * FROM perfil_voluntario WHERE id_usuario=:id FOR UPDATE',id=u['id_usuario'])
            if p and p['dni_cifrado'] is None:
                cipher,fingerprint=protect_dni(f"{u['id_usuario']:08d}")
                conn.execute(text('UPDATE perfil_voluntario SET dni_cifrado=:c,dni_huella=:h,descripcion=:d WHERE id_usuario=:id'),{'c':cipher,'h':fingerprint,'d':'Me interesa colaborar en iniciativas de mi comunidad.','id':u['id_usuario']})
                set_skills(conn,u['id_usuario'],[1,10])
                # Identificador sintético, sin atribución real ni consentimiento inferido.
    conn.execute(text("UPDATE organizacion SET descripcion='Iniciativas de participación y apoyo comunitario en Huancayo.' WHERE descripcion='Organización ficticia para pruebas académicas'"))
    conn.execute(text("UPDATE actividad SET descripcion='Participa en una jornada comunitaria y comparte tu tiempo para contribuir a Huancayo.' WHERE descripcion='Actividad ficticia de participación comunitaria. Cada acción cuenta.'"))
print('Fixtures actualizados. IDs, contraseñas, fechas y participaciones conservados; sin aceptación automática de privacidad.')
