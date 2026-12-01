"""Exporta documentación desde PostgreSQL real; DDL procede de Alembic."""
import importlib.util
import sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'backend'))
from sqlalchemy import inspect
from app.db import engine

directory = root / 'docs' / 'diagramas'
directory.mkdir(exist_ok=True, parents=True)
database = root / 'database'
database.mkdir(exist_ok=True)
inspector = inspect(engine)
tables = ['usuario','organizacion','categoria','actividad','inscripcion','asistencia','certificado','perfil_voluntario','habilidad','voluntario_habilidad']
lines = ['erDiagram']
dictionary = ['# Diccionario de datos','', 'Generado desde PostgreSQL mediante scripts/export_database.py. Fuente de cambios: Alembic.','']
columns_by_table = {}
for table in tables:
    pk = set(inspector.get_pk_constraint(table)['constrained_columns'])
    unique = {col for constraint in inspector.get_unique_constraints(table) for col in constraint['column_names'] if len(constraint['column_names']) == 1}
    foreign = {col for fk in inspector.get_foreign_keys(table) for col in fk['constrained_columns']}
    columns = inspector.get_columns(table)
    lines.append(f'    {table.upper()} {{')
    dictionary += [f'## {table}', '', '|Campo|Tipo|Nulo|Clave / valor por defecto|','|---|---|---|---|']
    rendered = []
    for col in columns:
        name = col['name']
        keys = [tag for tag, keys in [('PK',pk),('FK',foreign),('UK',unique)] if name in keys]
        datatype = 'TIMESTAMPTZ' if getattr(col['type'], 'timezone', False) else str(col['type'])
        lines.append(f"        {datatype.split('(')[0].replace(' ', '_').lower()} {name}" + (' '+','.join(keys) if keys else ''))
        default = 'IDENTITY' if col.get('identity') else str(col.get('default') or '')
        dictionary.append(f"|{name}|{datatype}|{'sí' if col['nullable'] else 'no'}|{', '.join(keys)} {default}|")
        rendered.append(f"{name}: {datatype} {' '.join(keys)}")
    lines.append('    }')
    columns_by_table[table] = rendered
    dictionary += ['', 'Restricciones CHECK:', '']
    for check in inspector.get_check_constraints(table):
        dictionary.append(f"- `{check['sqltext']}`")
    uniques = '; '.join(', '.join(c['column_names']) for c in inspector.get_unique_constraints(table)) or 'ninguna adicional a PK'
    dictionary += ['','UNIQUE: '+uniques, '']
relationships = [
 'USUARIO ||--o| ORGANIZACION : administra',
 'ORGANIZACION ||--o{ ACTIVIDAD : organiza',
 'CATEGORIA ||--o{ ACTIVIDAD : clasifica',
 'USUARIO ||--o{ INSCRIPCION : solicita',
 'ACTIVIDAD ||--o{ INSCRIPCION : recibe',
 'INSCRIPCION ||--o| ASISTENCIA : registra',
 'ASISTENCIA ||--o| CERTIFICADO : acredita',
 'USUARIO ||--o| PERFIL_VOLUNTARIO : tiene',
 'PERFIL_VOLUNTARIO ||--o{ VOLUNTARIO_HABILIDAD : declara',
 'HABILIDAD ||--o{ VOLUNTARIO_HABILIDAD : integra',
]
lines += ['    '+line for line in relationships]
(directory / 'entidad-relacion.mmd').write_text('\n'.join(lines)+'\n', encoding='utf-8')
(root / 'docs' / 'DICCIONARIO_DATOS.md').write_text('\n'.join(dictionary),encoding='utf-8')
spec = importlib.util.spec_from_file_location('migration', root / 'backend/migrations/versions/0001_initial.py')
migration = importlib.util.module_from_spec(spec)
spec.loader.exec_module(migration)
schema, functions = migration.DDL.split('CREATE FUNCTION',1)
spec2 = importlib.util.spec_from_file_location('profiles',root/'backend/migrations/versions/0002_volunteer_profiles.py')
profiles=importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(profiles)
(database/'schema.sql').write_text('-- GENERADO, NO EDITAR: fuentes Alembic 0001 + 0002.\n'+schema+profiles.DDL,encoding='utf-8')
(database/'functions.sql').write_text('-- GENERADO, NO EDITAR: fuente Alembic 0001.\nCREATE FUNCTION'+functions,encoding='utf-8')

# Exportación estática legible del mismo esquema; Mermaid conserva edición textual.
try:
    import pymupdf as fitz
except ImportError:
    raise SystemExit('Mermaid/diccionario/SQL generados. PNG/PDF requieren pymupdf, herramienta documental opcional.')
doc = fitz.open()
page = doc.new_page(width=2000,height=1450)
green = (0.086,0.396,0.204)
ink = (0.12,0.18,0.25)
page.insert_text((40,35),'VOLUNTIA-LITE | Modelo relacional definitivo',fontsize=25,color=green)
positions={'usuario':(40,85),'perfil_voluntario':(520,85),'voluntario_habilidad':(1000,85),'habilidad':(1480,85),'organizacion':(40,610),'actividad':(520,610),'inscripcion':(1000,610),'asistencia':(1480,610),'certificado':(1480,1060),'categoria':(520,1130)}
width=410
heights={}
for table,(x,y) in positions.items():
    fields=columns_by_table[table]
    height=60+len(fields)*27
    heights[table]=height
    page.draw_rect(fitz.Rect(x,y,x+width,y+height),color=green,fill=(.97,.99,.98),width=1)
    page.draw_rect(fitz.Rect(x,y,x+width,y+40),color=green,fill=green)
    page.insert_text((x+15,y+27),table.upper(),fontsize=17,color=(1,1,1))
    for index,line in enumerate(fields):
        page.insert_text((x+12,y+63+index*27),line,fontsize=11,color=ink)

def edge(points,label,where):
    for start,end in zip(points,points[1:]):
        page.draw_line(start,end,color=green,width=1.5)
    end=points[-1];start=points[-2]
    dx=end[0]-start[0];dy=end[1]-start[1]
    if abs(dx)>abs(dy):
        sign=1 if dx>0 else -1
        page.draw_line(end,(end[0]-8*sign,end[1]-5),color=green,width=1.5)
        page.draw_line(end,(end[0]-8*sign,end[1]+5),color=green,width=1.5)
    else:
        sign=1 if dy>0 else -1
        page.draw_line(end,(end[0]-5,end[1]-8*sign),color=green,width=1.5)
        page.draw_line(end,(end[0]+5,end[1]-8*sign),color=green,width=1.5)
    page.insert_text(where,label,fontsize=12,color=green)

edge([(450,180),(520,180)],'1 : 0..1',(455,170))
edge([(930,180),(1000,180)],'1 : 0..N',(935,170))
edge([(1480,165),(1410,165)],'1 : 0..N',(1415,155))
edge([(150,85+heights['usuario']),(150,610)],'1 : 0..1',(160,460))
edge([(450,700),(520,700)],'1 : 0..N',(455,690))
edge([(930,740),(1000,740)],'1 : 0..N',(935,730))
edge([(1410,700),(1480,700)],'1 : 0..1',(1415,690))
edge([(1680,610+heights['asistencia']),(1680,1060)],'1 : 0..1',(1690,940))
edge([(720,1130),(720,610+heights['actividad'])],'1 : 0..N',(730,1095))
edge([(300,85+heights['usuario']),(300,510),(1200,510),(1200,610)],'USUARIO 1 : 0..N INSCRIPCION',(800,500))
page.insert_text((40,1140),'PK = clave primaria | FK = clave foranea',fontsize=15,color=ink)
page.insert_text((40,1170),'UK = clave unica',fontsize=15,color=ink)
page.insert_text((40,1200),'Limite transaccional: 5 habilidades por perfil.',fontsize=14,color=ink)
page.insert_text((40,1230),'DNI cifrado + huella HMAC independiente.',fontsize=14,color=ink)
page.insert_text((40,1360),'UNIQUE inscripcion(id_usuario, id_actividad). PK voluntario_habilidad(id_usuario,id_habilidad). Sin datos personales en este diagrama.',fontsize=15,color=ink)
page.insert_text((40,1395),'Diez tablas de negocio. Tipos, restricciones y nulabilidad completos: docs/DICCIONARIO_DATOS.md. Fuente: Alembic 0001 + 0002.',fontsize=14,color=ink)
doc.save(directory/'entidad-relacion.pdf')
page.get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(directory/'entidad-relacion.png')
print('Exportados SQL, diccionario, Mermaid editable, PNG y PDF desde esquema real.')
