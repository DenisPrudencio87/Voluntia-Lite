"""Genera configuración privada local sin sobrescribirla."""
import json
import secrets
from pathlib import Path

root = Path(__file__).resolve().parents[1]
private = root / '.local'
private.mkdir(exist_ok=True)
env = root / '.env'
if env.exists():
    raise SystemExit('.env ya existe; no se sobrescribió')
password = secrets.token_hex(24)
env.write_text(f'APP_ENV=local\nPOSTGRES_PASSWORD={password}\nDATABASE_URL=postgresql+psycopg://voluntia_lite:{password}@127.0.0.1:55432/voluntia_lite\nJWT_SECRET={secrets.token_hex(32)}\nPUBLIC_BASE_URL=http://localhost:8000\nWEATHER_ENABLED=true\n', encoding='utf-8')
test = private / 'test.env'
test.write_text(f'APP_ENV=test\nDATABASE_URL=postgresql+psycopg://voluntia_lite:{password}@127.0.0.1:55433/voluntia_lite_test\nJWT_SECRET={secrets.token_hex(32)}\nPUBLIC_BASE_URL=http://testserver\nWEATHER_ENABLED=true\n', encoding='utf-8')
print('Configuración local/test creada; secretos guardados solo en archivos ignorados.')
functional = private / 'functional.env'
functional.write_text(f'APP_ENV=test\nDATABASE_URL=postgresql+psycopg://voluntia_lite:{password}@127.0.0.1:55434/voluntia_lite_functional_test\nJWT_SECRET={secrets.token_hex(32)}\nPUBLIC_BASE_URL=http://localhost:8002\nWEATHER_ENABLED=true\n', encoding='utf-8')
from configure_identity_keys import root as identity_configured_root
