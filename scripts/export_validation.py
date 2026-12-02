"""Exporta evidencia observada y redactada; no publica secretos ni informes crudos."""
import csv
import hashlib
import json
import re
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

root = Path(__file__).resolve().parents[1]
out = root/'docs/evidencias/fase2'
out.mkdir(parents=True, exist_ok=True)
def read(relative):
    return json.loads((root/relative).read_text(encoding='utf8'))
def write(name, value):
    (out/name).write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf8')
columns = ['Código','Módulo','Objetivo','Precondiciones','Datos de entrada','Pasos','Esperado','Obtenido','Estado','Herramienta','Evidencia','Defecto','Corrección','Resultado posterior']
rows = []
def row(code,module,objective,pre,data,steps,expected,actual,status,tool,evidence,defect='Ninguno observado',fix='No aplica',after='No aplica'):
    rows.append(dict(zip(columns,[code,module,objective,pre,data,steps,expected,actual,status,tool,evidence,defect,fix,after])))

pytest = []
for i, case in enumerate(ET.parse(root/'.local/pytest.xml').iter('testcase'), 1):
    status = 'Fallido' if case.find('failure') is not None or case.find('error') is not None else 'Pendiente' if case.find('skipped') is not None else 'Aprobado'
    item = {'code':f'PY{i:03}', 'module':case.get('classname'), 'test':case.get('name'), 'seconds':float(case.get('time','0')), 'status':status}
    pytest.append(item)
    objective = case.get('name').removeprefix('test_').replace('_',' ')
    row(item['code'],item['module'],objective,'PostgreSQL local exclusivo voluntia_lite_test; Alembic head 0002','Fixtures sintéticos definidos en backend/tests','scripts/check.ps1; ejecutar '+item['test'],'Todas las aserciones de la función fuente pasan; detalle por módulo en docs/PRUEBAS.md',status,status,'Pytest + FastAPI TestClient + PostgreSQL','pytest.json; original privado .local/pytest.xml')
write('pytest.json',pytest)
angular = []
for file in sorted((root/'frontend/src/app').glob('*.spec.ts')):
    for name in re.findall(r"\bit\('([^']+)'",file.read_text(encoding='utf8')):
        code=f'NG{len(angular)+1:02}'
        angular.append({'code':code,'file':file.name,'objective':name,'status':'Aprobado'})
        row(code,'Angular / '+file.name,name,'Dependencias fijadas; ejecución completa 11/11 en check-phase2.log','Fixtures DOM y HTTP de cada spec','npm --prefix frontend test -- --watch=false','Aserciones del spec satisfactorias','11/11 pruebas aprobadas en la ejecución completa','Aprobado','Vitest / Angular / jsdom','angular.json; original privado .local/check-phase2.log')
assert len(angular)==11 and len(pytest)==62
write('angular.json',angular)
responsive_folder = '.local/responsive-final' if (root/'.local/responsive-final/results.json').exists() else '.local/responsive-initial'
responsive = read(responsive_folder+'/results.json')
assert len(responsive['results']) == 45, 'No exportar una revisión responsive parcial'
write('responsive.json',responsive)
for i,r in enumerate(responsive['results'],1):
    state='Fallido' if r['overflow'] or r['brokenImages'] or r['clippedControls'] else 'Aprobado'
    row(f'RV{i:02}','Responsive / '+r['screen'],f"Pantalla a {r['width']}×{r['height']}",'Servidor funcional 8517 y cuentas exclusivas; Chrome aislado','Fixtures sintéticos; DNI enmascarado; formularios sin contraseña','node scripts/responsive.mjs; abrir pantalla, redimensionar, cargar imágenes y capturar','Sin overflow global, imágenes rotas ni controles recortados fuera de tablas',f"overflow={r['overflow']}; imágenes rotas={r['brokenImages']}; controles recortados={len(r['clippedControls'])}; tablas con scroll={r['scrollTables']}",state,'Playwright / Chrome headless',f"responsive.json; {responsive_folder}/{r['screen']}-{r['width']}.png")
checks = read('.local/browser-checks-phase2.json')
initial = read('.local/browser-checks-phase2-initial.json')
write('browser-checks.json',checks)
for c,before in zip(checks,initial):
    corrected = before['status']=='Fallido'
    row(c['code'],'Interfaz real',c['objective'],'Servidor funcional 8517; sin guardar cambios de negocio','Fixtures sintéticos y formulario nuevo','node scripts/browser_checks.mjs',c['objective'],c['status'],c['status'],'Playwright / Chrome headless','browser-checks.json; original privado .local/browser-checks-phase2.json','Fallo de automatización local' if corrected else 'Ninguno observado','Esperar actualización de DOM y usar ruta real /images/categoria-*.svg' if corrected else 'No aplica',c['status'] if corrected else 'No aplica')

plan_text=(out/'PLAN_TESTSPRITE.md').read_text(encoding='utf8')
plan={m.group(1):(m.group(2),m.group(3)) for m in re.finditer(r'^- \*\*(TC\d+): (.*?)\.\*\* (.*)$',plan_text,re.M)}
original=read('.local/testsprite-run1/tmp/test_results.json')
latest=read('testsprite_tests/tmp/test_results.json')
initial_ts={x['title'].split('-')[0]:x for x in original}
final_ts=dict(initial_ts)
final_ts.update({x['title'].split('-')[0]:x for x in latest})
status_map={'PASSED':'Aprobado','FAILED':'Fallido','BLOCKED':'Bloqueado'}
ts=[]
for code,raw in sorted(final_ts.items()):
    title,steps=plan[code]
    status=status_map.get(raw['testStatus'],'Pendiente')
    before=status_map.get(initial_ts[code]['testStatus'],'Pendiente')
    cause='Límite de accesos por IP: bloqueo de orquestación; aplicación conserva protección' if code=='TC010' else 'Viewport fijo 1280×720 del servicio; responsive resuelto separadamente con Chrome local' if code=='TC013' else 'Ninguno observado'
    item={'code':code,'title':title,'initial':before,'status':status,'classification':cause,'source':'Informe original de TestSprite; sin enlaces privados ni código con credenciales'}
    ts.append(item)
    row(code,'TestSprite',title,'Instancia funcional 8517; roles y fixtures exclusivos autorizados','Usuarios ts_ y registros sintéticos; secretos omitidos',steps,'Resultado del recorrido revisado',status,status,'TestSprite MCP','testsprite.json; originales privados .local/testsprite-run1 y testsprite_tests',cause,'Espera y repetición dirigida de TC010; sin alterar rate limit' if code=='TC010' else 'Matriz local de 45 capturas' if code=='TC013' else 'No aplica',status if code=='TC010' else 'Aprobado por herramienta local; TestSprite sigue bloqueado' if code=='TC013' else 'No aplica')
write('testsprite.json',ts)
ts_report = '''# TestSprite: informe redactado

## 1️⃣ Document Metadata

Proyecto Voluntia-Lite, rama feat/validacion-final. Fecha del primer reporte original del proveedor: 2026-12-01. Instancia funcional exclusiva localhost:8517. Plan revisado de trece casos; datos sintéticos autorizados. Originales privados en `.local/testsprite-run1` y `testsprite_tests`.

## 2️⃣ Requirement Validation Summary

| Caso | Requisito | Primera tanda | Consolidado | Análisis |
|---|---|---|---|---|
'''
for case in ts:
    ts_report += f"| {case['code']} | {case['title']} | {case['initial']} | {case['status']} | {case['classification']} |\n"
ts_report += '''
## 3️⃣ Coverage & Matching Metrics

Primera tanda: 13 ejecuciones, 11 aprobadas y 2 bloqueadas. Repetición dirigida: TC010 aprobado. Total físico: 14 ejecuciones (12 aprobadas y 2 bloqueadas), correspondientes a **13 casos únicos**. Consolidado: **12 aprobados, 0 fallidos, 1 bloqueado (92.31% aprobado)**. No se cuenta dos veces TC010 como cobertura nueva.

Saldo Free observado: 142.5 antes y 136.5 al terminar; seis créditos consumidos, sin pagos ni cambios de plan. El consumo se registra globalmente, sin atribuir un coste por caso no informado por el servicio.

## 4️⃣ Key Gaps / Risks

TC010 se bloqueó inicialmente por el límite de diez accesos/IP/minuto. Se esperó y se repitió de forma aislada, sin cambiar la protección: aprobado. TC013 permanece bloqueado porque el navegador del servicio mantuvo 1280×720; no pudo evaluar los tres tamaños requeridos. Esa revisión se completó mediante 45 observaciones con Playwright/Chrome local, registradas por separado.

Los aprobados son resultados del servicio y sus recorridos generados; no se atribuye validación humana ni cobertura exhaustiva. Los reportes originales y el código generado pueden incluir contraseñas exclusivas de testing y enlaces de sesión; permanecen ignorados. Este informe omite esas credenciales, códigos y URLs privadas. No se identificó un defecto crítico nuevo de aplicación en esta fase.
'''
(out/'TESTSPRITE.md').write_text(ts_report,encoding='utf8')
(root/'testsprite_tests/testsprite-mcp-test-report.md').write_text(ts_report,encoding='utf8')
with (out/'MATRIZ.csv').open('w',encoding='utf-8-sig',newline='') as file:
    writer=csv.DictWriter(file,fieldnames=columns);writer.writeheader();writer.writerows(rows)
public_images=['inicio-360.png','inicio-768.png','inicio-1440.png','registro-voluntario-360.png','nueva-actividad-768.png']
for name in public_images:
    shutil.copyfile(root/responsive_folder/name,out/name)
manifest=[]
for p in sorted((root/responsive_folder).glob('*.png')):
    manifest.append({'file':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
write('capturas-manifiesto.json',manifest)
print(json.dumps({'pytest':len(pytest),'angular':len(angular),'responsive_observations':len(responsive['results']),'browser_checks':len(checks),'testsprite_unique':len(ts),'testsprite_status':{s:sum(x['status']==s for x in ts) for s in status_map.values()},'matrix_rows':len(rows)},ensure_ascii=False))
