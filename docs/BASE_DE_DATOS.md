# Base de datos

Diez tablas: usuario, organizacion, categoria, actividad, inscripcion, asistencia, certificado, perfil_voluntario, habilidad, voluntario_habilidad. Alembic añade su tabla técnica de versión (no negocio).
PK bigint identidad en entidades originales/habilidad; perfil comparte PK/FK con usuario y voluntario_habilidad usa PK compuesta. Diez FK sin borrado en cascada. CHECK de roles, estados, textos, username, fechas, cupos y coherencia de campos privados.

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
|perfil_voluntario|id_usuario; dni_huella solo en el subconjunto completo no nulo|La PK determina cifrado, huella, descripción y fechas. La huella identifica el DNI mediante HMAC privado; sin copia de nombre, username ni estadísticas. Cifrado/huella son dos representaciones necesarias para confidencialidad/unicidad, no tablas personales duplicadas|
|habilidad|id_habilidad; nombre|Cada clave determina activo; sin niveles ni acreditaciones|
|voluntario_habilidad|(id_usuario,id_habilidad)|Relación M:N sin atributos no clave: no hay dependencias parciales ni transitivas. FKs evitan habilidades/perfiles inexistentes|

fn_cupos_disponibles calcula máximo menos aceptadas. fn_aceptar_inscripcion bloquea actividad y después inscripción, valida responsable/voluntario/estado/fecha/cupos. fn_estadisticas_organizacion usa agregados separados para evitar multiplicación de conteos.
Los estados temporales se deducen de fechas; asistencia afirmativa significa participación efectiva. No se guardan estadísticas ni horas individuales.

## Cardinalidades y concurrencia
Usuario 1 → 0..1 perfil; cada perfil pertenece a un voluntario (validación de servidor), obligatorio para nuevos registros. Perfil 1 → 0..5 relaciones de habilidades; habilidad 1 → 0..N relaciones. Relación PK compuesta impide duplicados.
Todo reemplazo de habilidades toma FOR UPDATE del perfil, valida ≤5/distintas/activas y reemplaza selección dentro de la transacción. El cambio de nombre usa el mismo bloqueo; la segunda solicitud concurrente relee el nombre y el timestamp ya confirmado.
Aceptación/cancelación conservan orden actividad → inscripción. Consulta ampliada: actividad → inscripción → perfil. Estadísticas obtenidas mediante JOIN/agregación, no columnas redundantes.

## Migraciones e identidad
0001 permanece intacta. 0002 comprueba fechas existentes y CHECK, añade las tres tablas y actividad.imagen_url; crea perfiles incompletos sin inventar DNI ni consentimiento. Procedimiento separado prepare_demo_profiles.py solo completa identificadores sintéticos de fixtures conocidos; no acepta privacidad. Ningún dato de inscripción/asistencia/certificado se elimina o reemplaza.
La comparación de migración local verificó filas, IDs y valores originales de las siete tablas antes/después. La prueba transaccional adicional ejecuta ambas migraciones en esquema aislado de la base test. Downgrade 0002 bloqueado para evitar pérdida de identidades.
Esquema/diccionario/ER se generan desde metadatos reales; los SQL de referencia no contienen claves ni valores personales. Nunca ejecutar exportaciones SELECT * sobre perfiles para la exposición; usar database/queries.sql de lectura sin datos privados.
