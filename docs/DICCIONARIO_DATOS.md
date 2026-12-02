# Diccionario de datos

Generado desde PostgreSQL mediante scripts/export_database.py. Fuente de cambios: Alembic.

## usuario

|Campo|Tipo|Nulo|Clave / valor por defecto|
|---|---|---|---|
|id_usuario|BIGINT|no|PK IDENTITY|
|username|VARCHAR(40)|no|UK |
|nombre|VARCHAR(100)|no| |
|apellidos|VARCHAR(100)|no| |
|clave_hash|TEXT|no| |
|rol|VARCHAR(20)|no| |
|activo|BOOLEAN|no| true|

Restricciones CHECK:

- `length(TRIM(BOTH FROM apellidos)) > 0`
- `clave_hash ~~ '$argon2id$%'::text`
- `length(TRIM(BOTH FROM nombre)) > 0`
- `rol::text = ANY (ARRAY['administrador'::character varying, 'organizacion'::character varying, 'voluntario'::character varying]::text[])`
- `username::text ~ '^[a-z0-9_]{3,40}$'::text`

UNIQUE: username

## organizacion

|Campo|Tipo|Nulo|Clave / valor por defecto|
|---|---|---|---|
|id_organizacion|BIGINT|no|PK IDENTITY|
|id_responsable|BIGINT|no|FK, UK |
|nombre|VARCHAR(150)|no| |
|descripcion|TEXT|no| |
|estado|VARCHAR(20)|no| 'pendiente'::character varying|

Restricciones CHECK:

- `estado::text = ANY (ARRAY['pendiente'::character varying, 'aprobada'::character varying, 'rechazada'::character varying, 'suspendida'::character varying]::text[])`
- `length(TRIM(BOTH FROM nombre)) > 0`

UNIQUE: id_responsable

## categoria

|Campo|Tipo|Nulo|Clave / valor por defecto|
|---|---|---|---|
|id_categoria|BIGINT|no|PK IDENTITY|
|nombre|VARCHAR(100)|no|UK |
|descripcion|VARCHAR(300)|sí| |

Restricciones CHECK:

- `length(TRIM(BOTH FROM nombre)) > 0`

UNIQUE: nombre

## actividad

|Campo|Tipo|Nulo|Clave / valor por defecto|
|---|---|---|---|
|id_actividad|BIGINT|no|PK IDENTITY|
|id_organizacion|BIGINT|no|FK |
|id_categoria|BIGINT|no|FK |
|titulo|VARCHAR(150)|no| |
|descripcion|TEXT|no| |
|lugar|VARCHAR(250)|no| |
|fecha_inicio|TIMESTAMPTZ|no| |
|fecha_fin|TIMESTAMPTZ|no| |
|cupo_maximo|INTEGER|no| |
|aire_libre|BOOLEAN|no| false|
|estado|VARCHAR(20)|no| 'borrador'::character varying|

Restricciones CHECK:

- `fecha_fin > fecha_inicio`
- `cupo_maximo > 0`
- `length(TRIM(BOTH FROM descripcion)) > 0`
- `estado::text = ANY (ARRAY['borrador'::character varying, 'publicada'::character varying, 'finalizada'::character varying, 'cancelada'::character varying]::text[])`
- `length(TRIM(BOTH FROM lugar)) > 0`
- `length(TRIM(BOTH FROM titulo)) > 0`

UNIQUE: ninguna adicional a PK

## inscripcion

|Campo|Tipo|Nulo|Clave / valor por defecto|
|---|---|---|---|
|id_inscripcion|BIGINT|no|PK IDENTITY|
|id_usuario|BIGINT|no|FK |
|id_actividad|BIGINT|no|FK |
|estado|VARCHAR(20)|no| 'pendiente'::character varying|
|fecha_inscripcion|TIMESTAMPTZ|no| CURRENT_TIMESTAMP|

Restricciones CHECK:

- `estado::text = ANY (ARRAY['pendiente'::character varying, 'aceptada'::character varying, 'rechazada'::character varying, 'cancelada'::character varying]::text[])`

UNIQUE: id_usuario, id_actividad

## asistencia

|Campo|Tipo|Nulo|Clave / valor por defecto|
|---|---|---|---|
|id_asistencia|BIGINT|no|PK IDENTITY|
|id_inscripcion|BIGINT|no|FK, UK |
|asistio|BOOLEAN|no| |
|fecha_registro|TIMESTAMPTZ|no| CURRENT_TIMESTAMP|

Restricciones CHECK:


UNIQUE: id_inscripcion

## certificado

|Campo|Tipo|Nulo|Clave / valor por defecto|
|---|---|---|---|
|id_certificado|BIGINT|no|PK IDENTITY|
|id_asistencia|BIGINT|no|FK, UK |
|codigo_verificacion|VARCHAR(64)|no|UK |
|fecha_emision|TIMESTAMPTZ|no| CURRENT_TIMESTAMP|

Restricciones CHECK:


UNIQUE: codigo_verificacion; id_asistencia
