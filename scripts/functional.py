"""Entorno persistente exclusivo de TestSprite; separado de Pytest y demo."""
import argparse
import os
import sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'backend'))
sys.path.insert(0, str(root / 'scripts'))
from dotenv import load_dotenv
from sqlalchemy.engine import make_url
load_dotenv(root / '.local' / 'functional.env', override=True)
url = make_url(os.environ.get('DATABASE_URL', ''))
if os.environ.get('APP_ENV') != 'test' or url.database != 'voluntia_lite_functional_test' or url.host not in ('127.0.0.1','localhost','functional-db'):
    raise SystemExit('Se requiere .local/functional.env apuntando a la base local voluntia_lite_functional_test')
parser = argparse.ArgumentParser()
parser.add_argument('--prepare', action='store_true')
parser.add_argument('--migrate', action='store_true')
parser.add_argument('--port', type=int, default=8517)
args = parser.parse_args()
if args.prepare or args.migrate:
    from alembic.config import Config
    from alembic import command
    command.upgrade(Config(str(root / 'backend' / 'alembic.ini')), 'head')
    if args.prepare:
        from seed_demo import seed
        seed()
else:
    if not 1024 <= args.port <= 65535:
        raise SystemExit('Puerto permitido: 1024 a 65535')
    os.environ['PUBLIC_BASE_URL'] = f'http://localhost:{args.port}'
    import uvicorn
    uvicorn.run('app.main:app', host='127.0.0.1', port=args.port, proxy_headers=False)
