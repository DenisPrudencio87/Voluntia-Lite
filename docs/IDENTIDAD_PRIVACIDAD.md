# Identidad y privacidad — entorno académico

Se usan exclusivamente identidades ficticias. No se afirma verificación de identidad, acreditación de habilidades ni certificación legal. Antes de un registro público real se requiere una política apropiada, justificación del DNI, responsable/contacto, conservación, medidas y procedimientos para derechos. Sin despliegue ni habilitación remota en esta fase.

Las respuestas directas de registro de voluntarios son uniformes (202 y mensaje genérico) para altas y duplicidades; no existe endpoint de disponibilidad de DNI. Esto reduce enumeración directa y se complementa con límite IP y errores sin eco de datos. No representa una garantía absoluta frente a inferencias indirectas combinando registro e inicio de sesión; esa evaluación y controles adicionales corresponden a la etapa previa a un uso público real.

## Configuración de claves
Dependencia mantenida cryptography, Fernet autenticado. Documentación: https://cryptography.io/en/latest/fernet/.
DNI_ENCRYPTION_KEY: clave Fernet de 32 bytes codificada base64 URL-safe. DNI_HMAC_KEY: al menos 32 bytes aleatorios expresados en hexadecimal. HMAC-SHA256 determinista aporta unicidad; cifrado Fernet aleatorio aporta confidencialidad/integridad. No reutilizar JWT ni la misma clave entre mecanismos/entornos.
Tras instalar requirements-dev.txt, ejecutar `python scripts/configure_identity_keys.py` con el Python del proyecto. Añade claves faltantes a archivos privados existentes (.env, test.env, functional.env, test-docker.env), nunca sobrescribe ni imprime valores. Setup lo ejecuta antes de Alembic. Las claves no deben generarse cada arranque ni perderse: conservar copia privada junto al respaldo cifrado correspondiente.
La aplicación valida las claves al configurar. Si faltan o son inválidas, no arranca. CI genera claves efímeras propias sin publicarlas. Las claves remotas deberán provisionarse en etapa autorizada, sin copiar las locales.

## Rotación
No reemplazar una clave en .env sobre datos cifrados. Rotación de Fernet exige respaldo y operación controlada que descifre con clave anterior y vuelva a cifrar con nueva (MultiFernet es la alternativa documentada por el proveedor). Rotar HMAC exige recalcular todas las huellas con acceso privado al DNI y restricción única durante la transacción. Ambas operaciones requieren procedimiento explícito; no hay endpoint abierto ni rotación automática.

## Rectificación excepcional autorizada
1. Titular solicita corrección por canal privado acordado, sin DNI en tickets públicos, URL, logs o commits. Verificar cuenta, motivo y evidencia mínima; el sistema no hace verificación oficial.
2. Responsable del entorno revisa y registra autorización privada, alcance, identificador permanente y fecha; no habilitar lectura masiva ni conceder al administrador un acceso rutinario al DNI.
3. Crear respaldo privado y detener escrituras de identidad del entorno propio. Usar herramienta administrativa puntual en sesión local autorizada, sin argumentos CLI que contengan DNI ni SQL plano: recibirlo de forma privada en memoria, validarlo y usar protect_dni.
4. Transacción: bloquear perfil y usuario, comprobar unicidad mediante HMAC, corregir únicamente los campos autorizados. Para nombres actualizar fecha_ultimo_cambio_nombre al tiempo real de servidor si hubo cambio. No reiniciar IDs, roles, contraseñas, participaciones ni consentimiento.
5. Confirmar resultado al titular mediante máscara, conservar constancia mínima privada y retirar datos de soporte innecesarios conforme a la política del entorno. No dejar scripts con valores personales en el repositorio.

Es una guía operativa excepcional; esta fase no implementa un bypass público del plazo ni edición directa del DNI/username.
