import math
import time
from datetime import datetime
from zoneinfo import ZoneInfo
import httpx
from .config import settings

cache = {}
UNAVAILABLE = {'disponible': False, 'mensaje': 'Pronóstico meteorológico no disponible para esta actividad.'}


def forecast(activity, transport=None):
    date = activity['fecha_inicio'].astimezone(ZoneInfo(settings.weather_timezone)).date()
    today = datetime.now(ZoneInfo(settings.weather_timezone)).date()
    if not settings.weather_enabled or not activity['aire_libre'] or activity['estado'] != 'publicada' or not 0 <= (date - today).days < settings.weather_forecast_days:
        return UNAVAILABLE
    key = date.isoformat()
    if transport is None and key in cache and cache[key][0] > time.monotonic():
        return cache[key][1]
    try:
        with httpx.Client(timeout=5.0, transport=transport) as client:
            response = client.get('https://api.open-meteo.com/v1/forecast', params={
                'latitude': settings.weather_latitude, 'longitude': settings.weather_longitude,
                'daily': 'temperature_2m_max,temperature_2m_min,precipitation_probability_max,weather_code',
                'timezone': settings.weather_timezone, 'forecast_days': settings.weather_forecast_days,
            })
            response.raise_for_status()
            daily = response.json()['daily']
            index = daily['time'].index(key)
            fields = ['temperature_2m_max','temperature_2m_min','precipitation_probability_max','weather_code']
            values = {field: daily[field][index] for field in fields}
            if not all(isinstance(v, (float,int)) and not isinstance(v,bool) and math.isfinite(v) for v in values.values()):
                return UNAVAILABLE
            if not 0 <= values['precipitation_probability_max'] <= 100 or values['temperature_2m_min'] > values['temperature_2m_max']:
                return UNAVAILABLE
            result = {'disponible': True, 'fecha': key, **values, 'fuente': 'Open-Meteo', 'url': 'https://open-meteo.com/', 'mensaje': 'Pronóstico aproximado de Huancayo; no de la ubicación exacta.'}
            if transport is None:
                cache.clear()
                cache[key] = (time.monotonic() + 900, result)
            return result
    except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError):
        return UNAVAILABLE
