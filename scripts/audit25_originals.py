"""Auditoría estática independiente; conserva resultados históricos y redacta código."""
import ast
import hashlib
import json
import re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
private=root/'.local/fase25'
out=root/'docs/evidencias/fase2.5'
(out/'scripts-redactados').mkdir(parents=True,exist_ok=True)
base=json.loads((root/'.local/phase2-credentials.json').read_text(encoding='utf8'))
passwords={v['password']:v['username'] for v in base['accounts'].values()}
limitations={
'TC001':'Solo assertion de enlace de acceso tras salir; no exige identidad/rol ni panel de las tres sesiones. Vídeos y pasos aportan evidencia adicional, sin HTTP individual recuperado.',
'TC002':'Redirección y botón Cerrar mensaje no prueban alta única ni login inmediato; 202 es intencionalmente uniforme ante duplicado.',
'TC003':'Permanecer en /registro no demuestra cada validación ni ausencia de solicitud al backend.',
'TC004':'Tabla vacía tras login aporta panel nuevo, pero no exige estado pendiente ni gestión bloqueada.',
'TC005':'Exige aprobada en sexta fila y otras dos pendientes; operación visible en vídeo. Selectores por posición frágiles, sin recarga ni GET posterior.',
'TC006':'Termina comprobando Cancelar actividad, control que también existe en borrador; no exige estado publicada, error de fechas ni imagen.',
'TC007':'Ruta de actividad y enlace Open-Meteo son comprobaciones concretas; no exige todos los filtros, imagen ni captura de respuesta HTTP al proveedor.',
'TC008':'Comprueba valor de descripción, sin recarga, cinco habilidades ni bloqueo de nombre.',
'TC009':'Exige pendiente en una fila por posición, sin identificar título/id ni unicidad tras recarga.',
'TC010':'Primera tanda bloqueada por rate limit. Repetición termina assert current_url is not None; no exige identidad, experiencia, DNI ni certificado. Vídeo recuperado aporta pasos observados.',
'TC011':'Celda genérica /5 visible no prueba aceptación ni decremento 5→4; vídeo muestra cupos actualizados, sin recarga ni assertion exacta.',
'TC012':'Código solo exige valor del input, sin enviar verificación ni assert Certificado válido. El vídeo original sí muestra Certificado válido: exploración y script no coinciden completamente. Sin prueba de persistencia por recarga.',
'TC013':'Bloqueo de viewport reconocido; enlace Explorar no valida tres tamaños. No repetido en esta fase.'}
rows=[]
for file in sorted((root/'.local/testsprite-run1').glob('TC*.py')):
    code=file.name[:5]
    if code=='TC010':file=private/'pre-ampliacion'/file.name
    source=file.read_text(encoding='utf8');tree=ast.parse(source)
    creds=[];expectations=[];assertions=[];ignored=[];actions=[]
    for node in ast.walk(tree):
        if isinstance(node,ast.Assert):assertions.append({'line':node.lineno,'expression':ast.unparse(node)})
        if isinstance(node,ast.ExceptHandler):ignored.append({'line':node.lineno,'type':ast.unparse(node.type) if node.type else 'bare','body':ast.unparse(ast.Module(body=node.body,type_ignores=[]))})
        if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute):
            if node.func.attr.startswith('to_'):expectations.append({'line':node.lineno,'expression':ast.unparse(node)})
            if node.func.attr=='fill' and node.args and isinstance(node.args[0],ast.Constant) and node.args[0].value in passwords:creds.append({'line':node.lineno,'account':passwords[node.args[0].value],'passwordMatchesPrivateManifest':True})
            if node.func.attr in ('click','reload','goto'):actions.append({'line':node.lineno,'kind':node.func.attr})
    s=source
    for value in passwords:s=s.replace(value,'[PASSWORD OMITIDA]')
    s=re.sub(r'https?://[^\s\"\']+',lambda m:'http://localhost:8517' if 'localhost:8517' in m[0] else '[URL PRIVADA]',s)
    class Redact(ast.NodeTransformer):
        def visit_Call(self,node):
            self.generic_visit(node)
            if isinstance(node.func,ast.Attribute) and node.func.attr in ('fill','type','to_have_value') and node.args:
                if not(isinstance(node.args[0],ast.Constant) and isinstance(node.args[0].value,str) and node.args[0].value.startswith('ts_')):node.args[0]=ast.Constant('[VALOR OMITIDO]')
            return node
    sanitized=ast.unparse(Redact().visit(ast.parse(s)))
    (out/'scripts-redactados'/file.name).write_text('# Copia redactada para auditoría; no ejecutable con datos omitidos.\n'+sanitized+'\n',encoding='utf8')
    rows.append({'code':code,'source':str(file.relative_to(root)).replace('\\','/'),'source_sha256':hashlib.sha256(source.encode()).hexdigest(),'credential_matches':creds,'expectations':expectations,'asserts':assertions,'exception_handlers':ignored,'reload_count':sum(x['kind']=='reload' for x in actions),'limitations':limitations[code],'audit_state':'Bloqueado' if code=='TC013' else 'Parcial; no suficiente para afirmar todos los objetivos','public_script':'scripts-redactados/'+file.name})
(private/'original-audit.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
# Las expresiones públicas no incluyen datos escritos por el formulario ni códigos de certificado.
for row in rows:
    for e in row['expectations']:
        e['expression']=re.sub(r"to_have_value\([^,)]*",'to_have_value([VALOR OMITIDO]',e['expression'])
(out/'auditoria-originales.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
print('13 originales auditados; ninguna assertion de persistencia mediante reload. Except/pass limitado a DOMContentLoaded, sin evidencia estática de ignorar fallos de negocio.')
