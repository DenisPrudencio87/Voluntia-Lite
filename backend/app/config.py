from pathlib import Path
from typing import Literal
from pydantic import SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / '.env', extra='ignore')
    app_env: Literal['local', 'test', 'demo'] = 'local'
    database_url: str
    jwt_secret: str
    dni_encryption_key: SecretStr
    dni_hmac_key: SecretStr
    public_registration_enabled: bool | None = None
    image_allowed_hosts: str = 'images.unsplash.com,images.pexels.com'
    public_base_url: str = 'http://localhost:8000'
    weather_enabled: bool = True
    weather_latitude: float = -12.06866
    weather_longitude: float = -75.21027
    weather_timezone: str = 'America/Lima'
    weather_forecast_days: int = 7

    @model_validator(mode='after')
    def secure_config(self):
        if len(self.jwt_secret) < 32:
            raise ValueError('JWT_SECRET debe tener al menos 32 caracteres')
        import base64
        try:
            encryption = base64.urlsafe_b64decode(self.dni_encryption_key.get_secret_value())
            fingerprint = bytes.fromhex(self.dni_hmac_key.get_secret_value())
            if len(encryption) != 32 or len(fingerprint) < 32 or encryption == fingerprint:
                raise ValueError()
            if self.jwt_secret in (self.dni_encryption_key.get_secret_value(), self.dni_hmac_key.get_secret_value()):
                raise ValueError()
        except (ValueError, TypeError):
            raise ValueError('Configure claves DNI válidas e independientes; consulte la guía privada de configuración')
        if self.public_registration_enabled is None:
            self.public_registration_enabled = self.app_env in ('local', 'test')
        if self.app_env == 'demo' and (not self.public_base_url.startswith('https://') or 'sslmode=require' not in self.database_url):
            raise ValueError('Demo requiere HTTPS y PostgreSQL con sslmode=require')
        return self


settings = Settings()
