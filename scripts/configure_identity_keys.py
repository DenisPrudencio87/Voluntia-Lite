"""Añade claves privadas independientes sin reemplazar claves ni credenciales existentes."""
import secrets
from pathlib import Path
from cryptography.fernet import Fernet
from dotenv import dotenv_values

root = Path(__file__).resolve().parents[1]
for name in ('.env','.local/test.env','.local/functional.env','.local/test-docker.env'):
    path = root / name
    if not path.exists():
        continue
    values = dotenv_values(path)
    missing = []
    if not values.get('DNI_ENCRYPTION_KEY'):
        missing.append('DNI_ENCRYPTION_KEY='+Fernet.generate_key().decode())
    if not values.get('DNI_HMAC_KEY'):
        missing.append('DNI_HMAC_KEY='+secrets.token_hex(32))
    if missing:
        with path.open('a',encoding='utf-8') as file:
            file.write('\n'+'\n'.join(missing)+'\n')
        print(f'Claves privadas añadidas a {name}; no se imprimen ni sobrescriben.')
