import ipaddress
from urllib.parse import urlsplit
from .config import settings


def allowed_hosts():
    return sorted({host.strip().lower() for host in settings.image_allowed_hosts.split(',') if host.strip()})


def validate_image_url(value):
    if value is None or value == '':
        return None
    try:
        if any(char.isspace() or ord(char) < 32 for char in value) or '\\' in value:
            raise ValueError()
        url = urlsplit(value)
        host = (url.hostname or '').lower()
        if url.scheme != 'https' or not host or url.username is not None or url.password is not None or url.port not in (None,443):
            raise ValueError()
        if host == 'localhost' or host.endswith('.localhost') or host not in allowed_hosts():
            raise ValueError()
        try:
            ipaddress.ip_address(host)
        except ValueError:
            return value
        raise ValueError()
    except (ValueError, TypeError):
        raise ValueError('Use una URL HTTPS sin credenciales de un proveedor autorizado')
