# Base de datos

Siete tablas: usuario, organizacion, categoria, actividad, inscripcion, asistencia, certificado. Alembic añade su tabla técnica de versión.
PK bigint identidad; siete FK sin borrado en cascada. CHECK de roles, estados, textos no vacíos, username normalizado, fechas y cupos.

## Normalización por tabla
Todos los atributos son atómicos (1FN). No hay grupos repetidos. Cada atributo no clave depende de toda clave candidata (2FN), sin dependencias transitivas entre atributos no clave (3FN).

|Tabla|Claves candidatas|Dependencias funcionales y razón 3FN|
|---|---|---|
|usuario|id_usuario; username|Cada clave determina nombre, apellidos, hash, rol, activo; no datos organizacionales|
|organizacion|id_organizacion; id_responsable|Determinan nombre, descripción y estado; responsable referencia usuario sin copiar sus datos|
|categoria|id_categoria; nombre|Determinan descripción; catálogo independiente|
|actividad|id_actividad|Determina organización/categoría por FK y datos propios; sin nombres relacionados ni contadores|
|inscripcion|id_inscripcion; (id_usuario,id_actividad)|Determinan estado y fecha; sin nombres de usuario/actividad|
|asistencia|id_asistencia; id_inscripcion|Determinan asistio y fecha; no replica actividad/usuario|
|certificado|id_certificado; id_asistencia; codigo_verificacion|Determinan emisión y relación; nombres se obtienen por JOIN|

fn_cupos_disponibles calcula máximo menos aceptadas. fn_aceptar_inscripcion bloquea actividad y después inscripción, valida responsable/voluntario/estado/fecha/cupos. fn_estadisticas_organizacion usa agregados separados para evitar multiplicación de conteos.
Los estados temporales se deducen de fechas; asistencia afirmativa significa participación efectiva. No se guardan estadísticas ni horas individuales.
