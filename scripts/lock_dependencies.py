"""Bloquea dependencias instaladas y transitivas sin incluir herramientas de PDF."""
from importlib.metadata import distribution
from pathlib import Path
from packaging.requirements import Requirement

root = Path(__file__).resolve().parents[1]


def closure(roots):
    found = {}
    def visit(name):
        dist = distribution(name)
        key = dist.metadata['Name'].lower().replace('_','-')
        if key in found:
            return
        found[key] = f"{dist.metadata['Name']}=={dist.version}"
        for line in dist.requires or []:
            req = Requirement(line)
            extras = ['', 'binary'] if key == 'psycopg' else ['']
            if req.marker is None or any(req.marker.evaluate({'extra':extra}) for extra in extras):
                visit(req.name)
    for name in roots:
        visit(name)
    return found


runtime = closure(['fastapi','uvicorn','pydantic-settings','sqlalchemy','psycopg','alembic','argon2-cffi','PyJWT','httpx','cryptography'])
dev = closure(['pytest'])
(root/'backend/requirements.txt').write_text('# Generado desde versiones instaladas; incluye transitivas.\n'+'\n'.join(runtime[k] for k in sorted(runtime))+'\n')
(root/'backend/requirements-dev.txt').write_text('-r requirements.txt\n'+'\n'.join(dev[k] for k in sorted(dev) if k not in runtime)+'\n')
print('Lockfiles Python generados')
