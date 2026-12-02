"""Inspección local de blobs Git; nunca imprime valores privados."""
import json
import re
import subprocess
from pathlib import Path
from dotenv import dotenv_values

root = Path(__file__).resolve().parents[1]
git = ['git', '-c', f'safe.directory={root.as_posix()}']
def run(*args):
    return subprocess.check_output(git + list(args), cwd=root)

known = set()
for file in (root/'.env', root/'.local/test.env', root/'.local/functional.env'):
    if file.exists():
        values = dotenv_values(file)
        for key in ('JWT_SECRET', 'DNI_ENCRYPTION_KEY', 'DNI_HMAC_KEY', 'DATABASE_URL'):
            if values.get(key):
                known.add(values[key].encode())
manifest = root/'.local/phase2-credentials.json'
if manifest.exists():
    for account in json.loads(manifest.read_text())['accounts'].values():
        known.add(account['password'].encode())
for manifest in (root/'.local/fase25').glob('fixtures*.json'):
    data=json.loads(manifest.read_text(encoding='utf8'))
    for group in ('accounts','users'):
        for account in data.get(group,{}).values():
            if account.get('password'):
                known.add(account['password'].encode())
    for group in ('register','admin_create'):
        for key in ('password','dni'):
            if data.get(group,{}).get(key):
                known.add(data[group][key].encode())
for config in (root/'testsprite_tests/tmp/config.json',root/'.local/testsprite-run1/tmp/config.json'):
    if config.exists():
        data=json.loads(config.read_text(encoding='utf8'))
        for key in ('loginPassword','projectKey'):
            value=data.get(key)
            if isinstance(value,str) and len(value)>=12:
                known.add(value.encode())
objects = run('rev-list', '--objects', '--all').decode().splitlines()
process = subprocess.Popen(git+['cat-file','--batch'], cwd=root, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
hits = []
patterns = {
    'private-key': rb'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',
    'github-token': rb'\b(?:ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{50,})\b',
    'jwt-token': rb'\beyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\b',
}
blobs = 0
for line in objects:
    oid, _, name = line.partition(' ')
    process.stdin.write((oid+'\n').encode()); process.stdin.flush()
    header = process.stdout.readline().decode().split()
    content = process.stdout.read(int(header[2])); process.stdout.read(1)
    if header[1] != 'blob':
        continue
    blobs += 1
    kinds = [kind for kind, pattern in patterns.items() if re.search(pattern, content)]
    if any(value in content for value in known):
        kinds.append('valor-privado-conocido')
    if kinds:
        hits.append({'path': name, 'blob': oid, 'kinds': kinds})
process.stdin.close(); process.wait()
tracked = run('ls-files').decode().splitlines()
worktree_hits = []
untracked = run('ls-files', '--others', '--exclude-standard').decode().splitlines()
for name in tracked + untracked:
    file = root/name
    if not file.is_file():
        continue
    content = file.read_bytes()
    kinds = [kind for kind, pattern in patterns.items() if re.search(pattern, content)]
    if any(value in content for value in known):
        kinds.append('valor-privado-conocido')
    if kinds:
        worktree_hits.append({'path': name, 'kinds': kinds})
private_tracked = [p for p in tracked if p.startswith(('.local/', '.runtime/', 'testsprite_tests/')) or p == '.env']
report = {'blobs': blobs, 'commits': int(run('rev-list','--count','--all')), 'known_private_values_checked': len(known), 'findings': hits, 'worktree_files_checked':len(tracked+untracked), 'worktree_findings': worktree_hits, 'private_tracked': private_tracked,
          'limitations': 'Búsqueda por valores conocidos y patrones específicos; no garantiza ausencia de todo secreto desconocido.'}
out = root/'.local/history-audit-phase2.json'
out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
print(json.dumps(report, ensure_ascii=False, indent=2))
raise SystemExit(bool(hits or private_tracked or worktree_hits))
