"""Publica solo evidencia local redactada; no llama a TestSprite ni altera históricos."""
import ast
import csv
import hashlib
import json
import re
import shutil
import subprocess
from collections import Counter
from pathlib import Path
root=Path(__file__).resolve().parents[1]
private=root/'.local/fase25';out=root/'docs/evidencias/fase2.5'
for directory in ['reportes','capturas/original-testsprite','capturas/local','scripts-redactados/nuevos']:(out/directory).mkdir(parents=True,exist_ok=True)
def load(path):return json.loads(path.read_text(encoding='utf8'))
def write(path,value):path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
secrets=set()
def collect(value):
    if isinstance(value,dict):
        for k,v in value.items():
            if k in ('password','dni') and isinstance(v,str):secrets.add(v)
            else:collect(v)
    elif isinstance(value,list):
        for v in value:collect(v)
for p in [root/'.local/phase2-credentials.json',*private.glob('fixtures*.json')]:collect(load(p))
def redact(value):
    s=str(value)
    for token in secrets:s=s.replace(token,'[DATO PRIVADO OMITIDO]')
    s=re.sub(r'https?://[^\s<>\"\']+','[URL PRIVADA OMITIDA]',s)
    return re.sub(r'(?<!\d)\d{8}(?!\d)','[DNI OMITIDO]',s)
cases=load(root/'scripts/audit25_cases.json');by_code={x['id']:x for x in cases}
original=load(out/'auditoria-originales.json')
original_expected={
'TC001':'Acceso con las tres cuentas y panel correspondiente, navegación y salida sin error.',
'TC002':'Registro sintético de voluntario con DNI, contraseña confirmada y privacidad; mensaje uniforme de solicitud recibida.',
'TC003':'Registro incompleto/contraseñas distintas/DNI inválido/sin privacidad bloqueado con errores visibles.',
'TC004':'Registro de organización pendiente y acceso sin gestión hasta aprobación.',
'TC005':'Red Comunitaria del Centro cambia de pendiente a aprobada tras decisión administrativa.',
'TC006':'Imagen HTTPS y preview/fallback; fin igual/anterior bloquea Guardar; fechas corregidas permiten borrador y publicación.',
'TC007':'Filtros Limpieza, Medio ambiente y Con cupos devuelven coincidencias; imagen cargada y detalle/clima o indisponibilidad explicada.',
'TC008':'Nombres readonly durante 60 días; descripción editable, cinco habilidades y sexta deshabilitada; guardar y recargar conserva cambios.',
'TC009':'Solicitud de ts_voluntario a Limpieza de la ribera confirma y aparece pendiente en su panel.',
'TC010':'Ficha propia muestra descripción, habilidades, DNI enmascarado y certificado transversal de Aprendizaje Compartido; cierre limpia datos.',
'TC011':'Solicitud de Cuidado del jardín vecinal pasa pendiente a aceptada y actualiza cupos.',
'TC012':'Jornada histórica registra asistencia afirmativa, finaliza, emite certificado y verificación pública enviada devuelve validez sin nombres.',
'TC013':'Inicio, formularios y paneles sin overflow global en 360×800,768×1024,1440×900; imágenes y botones adaptados.'}
ts=[];video_index=[]
for folder in sorted(private.glob('batch[1-6]')):
    report=folder/'tmp/test_results.json'
    if not report.exists():continue
    for item in load(report):
        code=item['title'].split('-')[0]
        if code not in by_code:continue
        codefile=next(folder.glob(code+'_*.py'),None)
        checks=[];asserts=[];weak=False;script=None
        if codefile:
            source=codefile.read_text(encoding='utf8');tree=ast.parse(source)
            for n in ast.walk(tree):
                if isinstance(n,ast.Assert):
                    expression=ast.unparse(n);asserts.append(redact(expression));weak|='current_url' in expression
                if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr.startswith('to_'):checks.append({'line':n.lineno,'expression':redact(ast.unparse(n))})
            class Sanitize(ast.NodeTransformer):
                def visit_Constant(self,node):
                    if isinstance(node.value,str) and (node.value in secrets or re.fullmatch(r'\d{8}',node.value)):return ast.copy_location(ast.Constant('[DATO PRIVADO OMITIDO]'),node)
                    return node
                def visit_Call(self,node):
                    self.generic_visit(node)
                    if isinstance(node.func,ast.Attribute) and node.func.attr in ('fill','type','to_have_value') and node.args:
                        if not(isinstance(node.args[0],ast.Constant) and isinstance(node.args[0].value,str) and node.args[0].value.startswith(('ts_','a25_','l25_','e25_'))):node.args[0]=ast.Constant('[VALOR OMITIDO]')
                    return node
            sanitized=ast.unparse(Sanitize().visit(tree))
            script='scripts-redactados/nuevos/'+codefile.name
            (out/script).write_text('# Copia redactada de código generado; sin credenciales de ejecución.\n'+sanitized+'\n',encoding='utf8')
        error=redact(item.get('testError',''))
        classification={'TC103':'Timeout del servicio; causa funcional no recuperable','TC105':'Assertion incorrecta sobre URL y código HTTP no verificado','TC108':'Verificación incompleta de HTTP e identificador','TC114':'Falso positivo por mezclar recursos de dos fixtures','TC117':'Interferencia concurrente de otra prueba','TC119':'Expectativa incorrecta sobre el agregado y ambigüedad de etiqueta','TC121':'Supuesto incorrecto sobre dónde se renderiza la imagen'}.get(code,'Cobertura parcial o limitación del servicio; ver assertions y grabación')
        record={'code':code,'batch':folder.name,'role':by_code[code]['role'],'title':by_code[code]['title'],'provider_status':item['testStatus'],'provider_error':error,'expectations':checks,'asserts':asserts,'generic_url_assert':weak,'script':script,'audit_status':'Bloqueado' if item['testStatus']=='BLOCKED' else 'No verificable','classification':classification,'audit_scope':'Valoración del contrato completo por esta ejecución, no diagnóstico de fallo de la aplicación. El Failed/Pass bruto del proveedor se conserva; contraste local separado por el mismo código.'}
        ts.append(record)
    index=folder/'videos-index.json'
    if index.exists():
        for item in load(index):video_index.append({'source':'TestSprite original fase2.5','batch':folder.name,**item,'private_path':str((folder/item.get('file','')).relative_to(root)).replace('\\','/') if item.get('file') else None})
write(out/'reportes/resultados-testsprite.json',ts)
old_videos=load(private/'provider-original/index.json')
for v in old_videos:video_index.append({'source':'TestSprite original fase2','private_path':'.local/fase25/provider-original/'+v.get('file',''),**v})
write(out/'reportes/indice-grabaciones.json',video_index)
local_path=private/'local/results.json'
local=load(local_path) if local_path.exists() else []
write(out/'reportes/resultados-locales.json',local)
if (private/'stats-independent.json').exists():shutil.copyfile(private/'stats-independent.json',out/'reportes/indicadores-independientes.json')
http=[]
for folder in ['local-recheck','local-resume','local-label','local-counts','local-counts-verified']:
    p=private/folder/'requests.json'
    if p.exists():
        for event in load(p):http.append({'source':folder,**event})
write(out/'reportes/http-local-redactado.json',http)
for p in (private/'local').glob('*.png'):shutil.copyfile(p,out/'capturas/local'/p.name)
capture_index=[]
for p in sorted((out/'capturas/local').glob('*.png')):
    capture_index.append({'file':'capturas/local/'+p.name,'source':'Playwright local, no TestSprite','sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
write(out/'reportes/indice-capturas-locales.json',capture_index)
frames=['TC001-25.png','TC001-55.png','TC001-92.png','TC005-96.png','TC006-96.png','TC010-85.png','TC011-96.png','TC012-96.png']
for name in frames:
    p=private/'provider-frames'/name
    if p.exists():shutil.copyfile(p,out/'capturas/original-testsprite'/name)
resource_audit=private/'TC114-resource-audit.json'
if resource_audit.exists():shutil.copyfile(resource_audit,out/'reportes/TC114-recursos.json')
fields=['Código','Técnica','Rol','Objetivo','Precondiciones','Entrada','Pasos','Esperado','Obtenido','Persistencia','Estado proveedor','Estado auditoría','Evidencia','Defecto o limitación','Corrección']
rows=[]
for x in original:
    rows.append([x['code'],'TestSprite histórico',' / '.join(sorted({m['account'] for m in x['credential_matches']})) or 'Público/nueva cuenta según script',original_expected[x['code']],'Fixtures fase2; código y grabación recuperados','Datos sintéticos; valores privados omitidos','Acciones reales en script redactado',original_expected[x['code']],json.dumps(x['expectations']+x['asserts'],ensure_ascii=False)+'; '+x['limitations'],'No comprobada mediante recarga por el script','Bloqueado' if x['code']=='TC013' else 'Pass histórico consolidado','Bloqueado' if x['code']=='TC013' else 'No verificable',x['public_script']+'; reportes/indice-grabaciones.json',x['limitations'],'Contraste nuevo por objetivos; histórico sin sobrescribir'])
for x in ts:
    c=by_code[x['code']]
    observed=x['provider_error'] or 'Proveedor informa Pass; assertions recuperadas: '+json.dumps(x['expectations']+x['asserts'],ensure_ascii=False)
    rows.append([x['code'],'TestSprite fase2.5',c['role'],c['title'],'8517; fixtures a25; sesión según rol','Cuenta de testing; secretos y DNI omitidos',c['steps'],c['expected'],observed,'Solo si lo sustenta vídeo/código; no inferir del Pass',x['provider_status'],x['audit_status'],x['script'] or 'Sin script recuperado','Limitaciones detalladas en resultados-testsprite.json','Contraste local independiente; no relajar controles'])
for x in local:
    c=by_code[x['code']]
    observed=x.get('detail',{'error':x.get('error')})
    if x['code']=='TC119':observed={'initial':observed,'after_label':x.get('labelClarificationValidation',{}).get('detail'),'independent_counts':x.get('independentCountsValidation',{}).get('detail')}
    rows.append([x['code'],'Playwright local fase2.5',c['role'],c['title'],'8517; fixtures e25 independientes; cookies de sesión real','Sintéticos; sin claves de infraestructura',c['steps'],c['expected'],json.dumps(observed,ensure_ascii=False),x.get('persistence','No comprobada'),'No aplica',x['status'],'reportes/resultados-locales.json; capturas/local/'+x['code']+'-*.png',x.get('initialError',x.get('error','Ninguno observado')),x.get('correction','Ver assertions reproducibles en scripts/audit25_local.mjs')])
with (out/'MATRIZ_CASOS_PRUEBA.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f);writer.writerow(fields);writer.writerows(rows)
with (out/'MATRIZ_COBERTURA.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f);writer.writerow(['Objetivo','Código','Rol','Tipo','Resultado proveedor','Contraste local','Evidencia'])
    for c in cases:
        service=next((x for x in ts if x['code']==c['id']),None);l=next((x for x in local if x['code']==c['id']),None)
        writer.writerow([c['title'],c['id'],c['role'],'Repetición dirigida de objetivo histórico' if c['id'] in ['TC121','TC122','TC123'] else 'Ampliación/separación de cobertura',service['provider_status'] if service else 'No ejecutado',l['status'] if l else 'No ejecutado','MATRIZ_CASOS_PRUEBA.csv; reportes/indice-grabaciones.json'])
previous=subprocess.check_output(['git','-c',f'safe.directory={root.as_posix()}','show','e1454e2:docs/evidencias/fase2/MATRIZ.csv'],cwd=root)
historical=(root/'docs/evidencias/fase2/MATRIZ.csv').read_bytes()
# Git usa LF en blobs; el checkout Windows puede usar CRLF sin alterar contenido.
intact=previous.replace(b'\r\n',b'\n')==historical.replace(b'\r\n',b'\n')
local_runs={name:len(load(private/name/'results.json')) for name in ['local-auth','local-business','local-recheck','local-resume','local-weather','local-withdraw','local-label','local-counts','local-counts-verified'] if (private/name/'results.json').exists()}
summary={'historical_matrix_intact':intact,'historical_provider':{'unique':13,'passed':12,'failed':0,'blocked':1,'physical_executions':14},'new_unique_codes':len(ts),'new_provider_status':dict(Counter(x['provider_status'] for x in ts)),'new_local_status':dict(Counter(x['status'] for x in local)),'local_count':len(local),'recordings_recovered':sum(v.get('status')==200 for v in video_index),'local_captures':len(capture_index),'new_matrix_rows':len(rows),'new_provider_repetitions':0,'local_physical_checks_by_run':local_runs,'local_physical_checks_total':sum(local_runs.values())}
write(out/'reportes/resumen.json',summary)
credit_file=private/'credits.json'
credits=load(credit_file) if credit_file.exists() else {'initial':136.5,'final':None,'consumed':None,'limit':25}
write(out/'reportes/creditos.json',credits)
classifications={
'TC101':'Pass con assertion genérica de URL; identidad en exploración, contraste local exige JSON y recarga.',
'TC102':'Verificación inicial de identidad/panel; recarga y segunda identidad no completadas por el proveedor.',
'TC103':'Timeout/fallo del servicio sin script ni grabación recuperables; contraste local independiente.',
'TC104':'Rechazo visible y ausencia de sesión; proveedor no confirmó código HTTP.',
'TC105':'Assertion errónea espera 403 en URL; rechazo por rol visible, sin códigos HTTP confirmados por servicio.',
'TC106':'Registro y login observados; códigos HTTP no confirmados por servicio.',
'TC107':'Duplicado rechazado y fila pendiente visible; proveedor no verificó id/código HTTP.',
'TC108':'Cancelación persistente y reinscripción rechazada observadas; falta comparar id/código HTTP.',
'TC109':'Pass con assertion genérica de URL; no garantiza comparación completa de certificados propios.',
'TC110':'Pass cuyo código exige botón de revelación visible, sin exigir toda la revelación/limpieza.',
'TC111':'Assertion concreta de 404 en Swagger; no basta para todos los estados e identidad del plan.',
'TC112':'Rechazo visible; códigos y conservación mediante propietario no verificados por servicio.',
'TC113':'GET ajeno rechazado; PUT no enviado y estado del propietario no contrastado por servicio.',
'TC114':'Falso positivo por mezclar actividad cancelada 29/inscripción24 con consulta de inscripción16 aún abierta; control fresco 404 correcto.',
'TC115':'Assertions concretas rol voluntario/Activo; privacidad y resto de garantías requieren contraste local.',
'TC116':'Acciones de suspensión/reactivación observadas; assertion final solo URL de panel.',
'TC117':'Otra prueba suspendía otra organización simultáneamente; comparación global produce interferencia.',
'TC118':'Pass con assertion de URL no nula; no garantiza ambas transiciones persistentes.',
'TC119':'Compara incorrectamente habilitadas con total de organizaciones; regla real aprobada+responsable activo. Etiqueta aclarada y contraste local correcto.',
'TC120':'Enlace Open-Meteo comprobado; consumo exitoso se contrasta localmente con disponible true y valores numéricos.',
'TC121':'Actividad publicada persiste; proveedor buscó imagen en gestor que no la renderiza, en lugar de GET/detalle.',
'TC122':'Assertion concreta de aceptada; decremento exacto y persistencia se contrastan localmente.',
'TC123':'Pass con assertion genérica de URL; ciclo completo y verificación enviada requieren contraste local.'}
md='''# Resultados TestSprite: ampliación y auditoría

## 1️⃣ Document Metadata

Voluntia-Lite, fase 2.5, instancia exclusiva localhost:8517 y proyecto MCP existente. Cuentas de testing suministradas por additionalInstruction, sin claves de infraestructura. Matriz histórica conservada íntegra.

## 2️⃣ Requirement Validation Summary

| Caso | Rol | Resultado bruto proveedor | Valoración de evidencia |
|---|---|---|---|
'''
for x in sorted(ts,key=lambda x:x['code']):md+=f"| {x['code']} | {x['role']} | {x['provider_status']} | {classifications[x['code']]} |\n"
md+='\nEl resultado bruto y la suficiencia de la prueba son columnas distintas. Los Pass no se convierten automáticamente en cobertura integral; sus assertions reales están en reportes/resultados-testsprite.json y scripts-redactados/nuevos.\n'
md+='\n## 3️⃣ Coverage & Matching Metrics\n\n'
md+=f"Histórico: 13 códigos únicos, 14 ejecuciones, 12 Pass consolidados y un bloqueado. Ampliación: {len(ts)} códigos ejecutados en seis tandas; distribución bruta {dict(Counter(x['provider_status'] for x in ts))}. TC121–123 son tres repeticiones deliberadas de objetivos históricos. No se repitió TC013.\n\n"
md+=f"Contraste local por los mismos objetivos: {dict(Counter(x['status'] for x in local))}, {len(local)} códigos. No se suma otra funcionalidad por repetir un código mediante otra técnica. Grabaciones originales recuperadas: {summary['recordings_recovered']}, entre histórico y ampliación. Matriz nueva: {len(rows)} filas de evidencia; histórico de 137 filas intacto: {intact}.\n\n"
md+=f"Créditos Free observados: inicio {credits['initial']}, final {credits['final']}, consumidos {credits['consumed']}, límite autorizado {credits['limit']}. Sin pagos ni cambios de plan.\n"
md+='''
## 4️⃣ Key Gaps / Risks

El servicio limita el detalle de ciertas respuestas HTTP y genera scripts menos rigurosos que la exploración grabada. Hay selectores por posición, assertions de URL no vacía, un falso positivo por recurso equivocado y una interferencia entre pruebas administrativas. Se conservan los estados Failed/Blocked del proveedor; el contraste local muestra qué exige y obtiene realmente cada objetivo.

Los vídeos completos y archivos con credenciales permanecen privados en .local/fase25. Las capturas públicas identifican su origen. TC103 no proporcionó código/grabación recuperables en su ejecución fallida; no se inventa su detalle. El portal puede ser View only; las ejecuciones se solicitaron mediante el MCP existente.

Open-Meteo se comprobó por la aplicación local elegible; fallback no cuenta como éxito. La consulta directa complementaria al proveedor fue rechazada por revisión automática y no se ejecutó. No se eliminó CSRF, rate limit, permisos ni estados para obtener aprobados.
'''
(out/'RESULTADOS_TESTSPRITE.md').write_text(md,encoding='utf8')
# Informe completado para la última ejecución: originales crudos permanecen intactos.
(root/'testsprite_tests/testsprite-mcp-test-report.md').write_text(md,encoding='utf8')
print(json.dumps(summary,ensure_ascii=False))
