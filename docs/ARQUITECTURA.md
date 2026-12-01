# Arquitectura y navegación

```mermaid
flowchart LR
 N[Navegador] --> A[Angular standalone + Bootstrap]
 A -->|HTTP JSON /api/v1| F[FastAPI: sesión, CSRF, roles y propiedad]
 F -->|SQL parametrizado y transacciones| P[(PostgreSQL 17: 10 tablas y 3 funciones)]
 F -->|HTTPX 5s + caché 15 min| W[Open-Meteo]
 F -->|archivos compilados y fallback SPA| A
```

Router Angular: `/`, `/actividades`, `/actividades/:id`, `/acceso`, `/registro`, `/privacidad`, `/verificar-certificado`, `/panel/voluntario`, `/panel/organizacion`, `/panel/organizacion/actividad/:id`, `/panel/admin`. `/panel` redirige a acceso y rutas desconocidas a inicio. Perfil/ficha se integran en los paneles existentes; NAVEGACION.md detalla el mapa vigente.
Los guards ayudan a navegar; la autorización real permanece en FastAPI. Se restaura la sesión antes de activar rutas.
Servicios: Api Angular usa HttpClient, interfaz por entidad y señales; formularios reactivos. FastAPI divide seguridad, esquemas, rutas, reglas y clima sin agregar capas empresariales.

```mermaid
flowchart LR
 A[Organización aprobada] --> B[Borrador] --> C[Publicar] --> D[Inscripción pendiente]
 D --> E[Aceptación transaccional] --> F[Después del fin: asistencia]
 F --> G[Finalizar y rechazar pendientes] --> H[Certificado de asistentes]
 H --> I[Consulta privada y verificación pública mínima]
```

## API
La lista exacta de métodos, parámetros, validadores y cuerpos está en `/docs` y `/openapi.json`, generada por FastAPI. Cookie JWT de una hora; ninguna petición acepta id de responsable o voluntario en lugar de la sesión. CSRF HMAC ligado a cookie de sesión, cookie separada SameSite strict y cabecera en mutaciones. Inicio y cierre de sesión también requieren CSRF. Login tiene límite en memoria de 10 intentos/minuto/IP; alcance: un proceso local, sin rate limit distribuido.
No hay revocación centralizada de JWT ni refresh; logout borra cookies, expiración limita la sesión y suspensión se verifica en cada petición.
La cuenta de PostgreSQL local es propietaria para simplificar instalación; antes de demo remoto crear usuario web limitado y mantener credenciales de migración fuera del servicio. No usar este acceso propietario en la universidad con una base remota.

## Open-Meteo
Documentación oficial consultada: https://open-meteo.com/en/docs. Siete días por defecto, `daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max,weather_code`, `timezone=America/Lima` y endpoint forecast fijo.
Coordenadas verificadas mediante consulta real al geocodificador Open-Meteo para Huancayo: -12.06866, -75.21027. No hay geolocalización del navegador ni geocodificación de direcciones de participantes.
Una consulta real al endpoint de la aplicación devolvió pronóstico disponible. Las pruebas de fallos usan HTTPX MockTransport y se identifican como simuladas. Fuente enlazada en interfaz; pronóstico aproximado, sin garantía de disponibilidad. El fallo solo devuelve un mensaje y no afecta operaciones del sistema.
