-- Solo lectura. No consultar clave_hash ni credenciales.
SELECT id_usuario,username,nombre,apellidos,rol,activo FROM usuario;
SELECT * FROM organizacion ORDER BY id_organizacion;
SELECT a.titulo,o.nombre AS organizacion,c.nombre AS categoria,a.estado,a.fecha_inicio,
 fn_cupos_disponibles(a.id_actividad) AS disponibles
FROM actividad a JOIN organizacion o USING(id_organizacion) JOIN categoria c USING(id_categoria);
SELECT u.username,a.titulo,i.estado,s.asistio
FROM inscripcion i JOIN usuario u USING(id_usuario) JOIN actividad a USING(id_actividad)
LEFT JOIN asistencia s USING(id_inscripcion);
SELECT c.codigo_verificacion,a.titulo,o.nombre,c.fecha_emision
FROM certificado c JOIN asistencia s USING(id_asistencia) JOIN inscripcion i USING(id_inscripcion)
JOIN actividad a USING(id_actividad) JOIN organizacion o USING(id_organizacion);
SELECT o.nombre,e.* FROM organizacion o CROSS JOIN LATERAL fn_estadisticas_organizacion(o.id_organizacion) e;
SELECT table_name,column_name,data_type,is_nullable FROM information_schema.columns WHERE table_schema='public';
SELECT table_name,constraint_name,constraint_type FROM information_schema.table_constraints WHERE table_schema='public';
SELECT routine_name FROM information_schema.routines WHERE routine_schema='public';
SELECT * FROM alembic_version;
