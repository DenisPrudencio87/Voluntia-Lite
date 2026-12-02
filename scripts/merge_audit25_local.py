"""Combina evidencias de los mismos objetivos sin duplicar casos ni ocultar fallos."""
import hashlib
import json
import shutil
from pathlib import Path
root=Path(__file__).resolve().parents[1]
private=root/'.local/fase25'
dest=private/'local';dest.mkdir(exist_ok=True)
rows=[];captures=[]
for name in ('local-auth','local-business'):
    folder=private/name
    rows.extend(json.loads((folder/'results.json').read_text(encoding='utf8')))
    for image in folder.glob('*.png'):
        shutil.copyfile(image,dest/image.name)
        captures.append({'file':image.name,'source':name,'sha256':hashlib.sha256(image.read_bytes()).hexdigest()})
ids=[r['code'] for r in rows]
assert len(ids)==len(set(ids))==23,'Deben existir 23 objetivos únicos, sin duplicados ni resultados omitidos'
by_code={r['code']:r for r in rows}
followup_count=0
for name in ('local-recheck','local-resume'):
    folder=private/name
    for after in json.loads((folder/'results.json').read_text(encoding='utf8')):
        before=by_code[after['code']]
        assert before['status']=='Fallido','Solo sustituir por contraste un objetivo inicialmente fallido'
        after={**before,**after,'initialStatus':before['status'],'initialError':before.get('error'),'initialEvidence':'local-business/results.json','followupEvidence':name+'/results.json','correction':'Observador de URL/espera DOM/estado de error corregido; continuación explícita de estados alcanzados, sin reset SQL'}
        after.pop('error',None)
        by_code[after['code']]=after
        followup_count+=1
    for image in folder.glob('*.png'):
        shutil.copyfile(image,dest/image.name)
        captures.append({'file':image.name,'source':name,'sha256':hashlib.sha256(image.read_bytes()).hexdigest()})
rows=list(by_code.values())
label_folder=private/'local-label'
if (label_folder/'results.json').exists():
    label=json.loads((label_folder/'results.json').read_text(encoding='utf8'))[0]
    assert label['code']=='TC119' and label['status']=='Aprobado'
    by_code['TC119']['labelClarificationValidation']=label
    for image in label_folder.glob('*.png'):
        shutil.copyfile(image,dest/image.name)
        captures.append({'file':image.name,'source':'local-label','sha256':hashlib.sha256(image.read_bytes()).hexdigest()})
counts_folder=private/'local-counts-verified'
if (counts_folder/'results.json').exists():
    verification=json.loads((counts_folder/'results.json').read_text(encoding='utf8'))[0]
    assert verification['status']=='Aprobado' and verification['detail']['dbCountsVerified']
    by_code['TC119']['independentCountsValidation']=verification
    for image in counts_folder.glob('*.png'):
        shutil.copyfile(image,dest/image.name)
        captures.append({'file':image.name,'source':'local-counts-verified','sha256':hashlib.sha256(image.read_bytes()).hexdigest()})
rows.sort(key=lambda r:r['code'])
(dest/'results.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
(dest/'captures-index.json').write_text(json.dumps(captures,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'objectives':len(rows),'states':{s:sum(r['status']==s for r in rows) for s in sorted({r['status'] for r in rows})},'followups':followup_count,'captures':len(captures)},ensure_ascii=False))
