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
tables = ['usuario','organizacion','categoria','actividad','inscripcion','asistencia','certificado']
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
]
lines += ['    '+line for line in relationships]
(directory / 'entidad-relacion.mmd').write_text('\n'.join(lines)+'\n', encoding='utf-8')
(root / 'docs' / 'DICCIONARIO_DATOS.md').write_text('\n'.join(dictionary),encoding='utf-8')
spec = importlib.util.spec_from_file_location('migration', root / 'backend/migrations/versions/0001_initial.py')
migration = importlib.util.module_from_spec(spec)
spec.loader.exec_module(migration)
schema, functions = migration.DDL.split('CREATE FUNCTION',1)
(database/'schema.sql').write_text('-- GENERADO, NO EDITAR: fuente Alembic 0001.\n'+schema,encoding='utf-8')
(database/'functions.sql').write_text('-- GENERADO, NO EDITAR: fuente Alembic 0001.\nCREATE FUNCTION'+functions,encoding='utf-8')

# Exportación estática legible del mismo esquema; Mermaid conserva edición textual.
try:
    import pymupdf as fitz
except ImportError:
    raise SystemExit('Mermaid/diccionario/SQL generados. PNG/PDF requieren pymupdf, herramienta documental opcional.')
doc = fitz.open()
page = doc.new_page(width=1600,height=1050)
green = (0.086,0.396,0.204)
ink = (0.12,0.18,0.25)
page.insert_text((40,35),'VOLUNTIA-LITE | Modelo relacional definitivo',fontsize=25,color=green)
positions={'usuario':(40,85),'organizacion':(435,85),'actividad':(830,85),'categoria':(1225,85),'inscripcion':(40,620),'asistencia':(435,620),'certificado':(830,620)}
width=335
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

edge([(375,160),(435,160)],'1 : 0..1',(378,150))
edge([(770,180),(830,180)],'1 : 0..N',(773,170))
edge([(1225,200),(1165,200)],'1 : 0..N',(1168,190))
edge([(150,85+heights['usuario']),(150,620)],'1 : 0..N',(160,470))
edge([(980,85+heights['actividad']),(980,555),(250,555),(250,620)],'ACTIVIDAD 1 : 0..N INSCRIPCION',(460,545))
edge([(375,710),(435,710)],'1 : 0..1',(378,700))
edge([(770,710),(830,710)],'1 : 0..1',(773,700))
page.insert_text((1225,680),'PK = clave primaria',fontsize=15,color=ink)
page.insert_text((1225,710),'FK = clave foranea',fontsize=15,color=ink)
page.insert_text((1225,740),'UK = clave unica',fontsize=15,color=ink)
page.insert_text((40,970),'UNIQUE inscripcion(id_usuario, id_actividad). CHECK: roles, estados, username, textos, cupos y fechas.',fontsize=15,color=ink)
page.insert_text((40,1000),'Siete tablas de negocio. Campos, restricciones y tipos completos: docs/DICCIONARIO_DATOS.md. Fuente de verdad: Alembic.',fontsize=13,color=ink)
doc.save(directory/'entidad-relacion.pdf')
page.get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(directory/'entidad-relacion.png')
print('Exportados SQL, diccionario, Mermaid editable, PNG y PDF desde esquema real.')
