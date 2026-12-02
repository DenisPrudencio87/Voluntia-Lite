"""Carga entorno test explícito, migra y ejecuta Pytest."""
import os
import sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'backend'))
from dotenv import load_dotenv
from sqlalchemy.engine import make_url
load_dotenv(root / '.local' / 'test.env', override=True)
url = make_url(os.environ.get('DATABASE_URL', ''))
if os.environ.get('APP_ENV') != 'test' or url.database != 'voluntia_lite_test' or url.host not in ('localhost','127.0.0.1','test-db'):
    raise SystemExit('Pruebas requieren APP_ENV=test y base local terminada en _test')
from alembic.config import Config
from alembic import command
command.upgrade(Config(str(root / 'backend' / 'alembic.ini')), 'head')
import pytest
(root/'.local').mkdir(exist_ok=True)
raise SystemExit(pytest.main([str(root / 'backend' / 'tests'), '-q', '--junitxml=' + str(root / '.local' / 'pytest.xml')]))
