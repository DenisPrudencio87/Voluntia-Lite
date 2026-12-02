"""Prueba HTTP real aditiva solo en entorno funcional propio; no imprime identidades."""
import hashlib
import hmac
import json
import secrets
from datetime import datetime, timedelta, timezone
from pathlib import Path
import httpx

root=Path(__file__).resolve().parents[1]
base='http://localhost:8517'
suffix=secrets.token_hex(5)
vol_name='vol_'+suffix
org_name='org_'+suffix
password=secrets.token_urlsafe(24)
dni=f'{secrets.randbelow(1000000):08d}'
steps=0
with httpx.Client(base_url=base,timeout=10) as client:
    def request(method,path,body=None,status=200):
        global steps
        headers={'origin':base}
        if method!='GET':
            token=client.get('/api/v1/auth/csrf').json()['csrf_token']
            headers['x-csrf-token']=token
        result=client.request(method,path,json=body,headers=headers)
        assert result.status_code==status,f'{method} {path}: estado {result.status_code}'
        steps+=1
        return result
    def login(name,secret):
        request('POST','/api/v1/auth/login',{'username':name,'password':secret})
    assert request('GET','/api/ready').json()['tablas']==10
    config=request('GET','/api/v1/configuracion').json()
    assert config['registro_habilitado']
    assert len(request('GET','/api/v1/habilidades').json())==12
    common={'nombre':'Participante','apellidos':'Comunidad','password':password,'password_confirmation':password}
    request('POST','/api/v1/auth/registro/voluntario',{**common,'username':vol_name,'dni':dni,'descripcion':'Me interesa colaborar.','habilidades':[1,10],'acepta_privacidad':True},202)
    login(vol_name,password)
    p=request('GET','/api/v1/voluntario/perfil').json()
    assert p['perfil_completo'] and not p['puede_cambiar_nombre']
    request('PUT','/api/v1/voluntario/perfil',{'nombre':p['nombre'],'apellidos':p['apellidos'],'descripcion':'Descripción actualizada','habilidades':[1,2]})
    request('POST','/api/v1/auth/logout')
    request('POST','/api/v1/auth/registro/organizacion',{**common,'username':org_name,'nombre_organizacion':'Comunidad '+suffix,'descripcion':'Iniciativas comunitarias'},201)
    login(org_name,password)
    org=request('GET','/api/v1/organizacion/resumen').json()
    assert org['estado']=='pendiente'
    start=datetime.now(timezone.utc)+timedelta(days=3)
    activity={'titulo':'Jornada comunitaria '+suffix,'descripcion':'Participación organizada en Huancayo.','lugar':'Huancayo','id_categoria':1,'fecha_inicio':start.isoformat(),'fecha_fin':(start+timedelta(hours=2)).isoformat(),'cupo_maximo':5,'aire_libre':False,'imagen_url':None}
    request('POST','/api/v1/organizacion/actividades',activity,403)
    request('POST','/api/v1/auth/logout')
    # Credenciales únicamente de la base funcional propia; nunca se imprimen ni copian a reportes.
    credentials=json.loads((root/'.local/demo-credentials-test.json').read_text(encoding='utf-8'))
    login('admin',credentials['cuentas']['admin'])
    request('PATCH',f"/api/v1/admin/organizaciones/{org['id_organizacion']}/estado",{'estado':'aprobada'})
    request('POST','/api/v1/auth/logout')
    login(org_name,password)
    a=request('POST','/api/v1/organizacion/actividades',activity,201).json()
    request('POST',f"/api/v1/organizacion/actividades/{a['id_actividad']}/publicar")
    request('POST','/api/v1/auth/logout')
    login(vol_name,password)
    i=request('POST',f"/api/v1/actividades/{a['id_actividad']}/inscripciones",status=201).json()
    request('POST','/api/v1/auth/logout')
    login(org_name,password)
    url=f"/api/v1/organizacion/inscripciones/{i['id_inscripcion']}/postulante"
    data=request('GET',url).json()
    assert 'dni' not in data
    assert hmac.compare_digest(request('GET',url+'/dni').json()['dni'],dni)
    request('POST',f"/api/v1/organizacion/inscripciones/{i['id_inscripcion']}/rechazar")
    request('GET',url,status=404)
    request('GET',url+'/dni',status=404)
    request('POST','/api/v1/auth/logout')
    request('GET','/registro')
    request('GET','/privacidad')
    for category in range(1,5):
        image=request('GET',f'/images/categoria-{category}.svg')
        assert 'image/svg' in image.headers['content-type']
report={'pasos_http_correctos':steps,'entorno':'funcional local 8517','datos':'fixtures sintéticos añadidos, sin borrar registros','identidad':'no incluida en reporte'}
(root/'.local/smoke-phase15.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(f'Smoke fase 1.5: {steps} comprobaciones HTTP satisfactorias; sin identidad ni claves en salida.')
