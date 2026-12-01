-- GENERADO, NO EDITAR: fuente Alembic 0001.
CREATE FUNCTION fn_cupos_disponibles(p_actividad bigint) RETURNS integer
LANGUAGE sql STABLE AS $$
 SELECT a.cupo_maximo - (SELECT count(*)::integer FROM inscripcion i WHERE i.id_actividad=a.id_actividad AND i.estado='aceptada')
 FROM actividad a WHERE a.id_actividad=p_actividad
$$;
CREATE FUNCTION fn_aceptar_inscripcion(p_inscripcion bigint,p_responsable bigint) RETURNS bigint
LANGUAGE plpgsql AS $$
DECLARE a actividad%ROWTYPE; i inscripcion%ROWTYPE; o organizacion%ROWTYPE;
BEGIN
 SELECT ac.* INTO a FROM actividad ac JOIN inscripcion ic USING (id_actividad)
 WHERE ic.id_inscripcion=p_inscripcion FOR UPDATE OF ac;
 IF NOT FOUND THEN RAISE EXCEPTION 'Inscripción inexistente' USING ERRCODE='P0001'; END IF;
 SELECT * INTO i FROM inscripcion WHERE id_inscripcion=p_inscripcion FOR UPDATE;
 SELECT * INTO o FROM organizacion WHERE id_organizacion=a.id_organizacion;
 IF o.id_responsable<>p_responsable OR NOT EXISTS
 (SELECT 1 FROM usuario WHERE id_usuario=p_responsable AND activo AND rol='organizacion')
 THEN RAISE EXCEPTION 'Acceso prohibido' USING ERRCODE='P0001'; END IF;
 IF o.estado<>'aprobada' OR NOT EXISTS
 (SELECT 1 FROM usuario WHERE id_usuario=i.id_usuario AND activo AND rol='voluntario')
 THEN RAISE EXCEPTION 'Cuenta u organización inhabilitada' USING ERRCODE='P0001'; END IF;
 IF i.estado<>'pendiente' OR a.estado<>'publicada' OR a.fecha_inicio<=CURRENT_TIMESTAMP
 THEN RAISE EXCEPTION 'Estado o fecha no permite aceptación' USING ERRCODE='P0001'; END IF;
 IF fn_cupos_disponibles(a.id_actividad)<=0 THEN RAISE EXCEPTION 'Sin cupos disponibles' USING ERRCODE='P0001'; END IF;
 UPDATE inscripcion SET estado='aceptada' WHERE id_inscripcion=p_inscripcion;
 RETURN p_inscripcion;
END $$;
CREATE FUNCTION fn_estadisticas_organizacion(p_organizacion bigint)
RETURNS TABLE (actividades bigint,finalizadas bigint,aceptadas bigint,asistencias bigint,certificados bigint)
LANGUAGE sql STABLE AS $$
 SELECT
 (SELECT count(*) FROM actividad WHERE id_organizacion=p_organizacion),
 (SELECT count(*) FROM actividad WHERE id_organizacion=p_organizacion AND estado='finalizada'),
 (SELECT count(*) FROM inscripcion i JOIN actividad a USING(id_actividad) WHERE a.id_organizacion=p_organizacion AND i.estado='aceptada'),
 (SELECT count(*) FROM asistencia s JOIN inscripcion i USING(id_inscripcion) JOIN actividad a USING(id_actividad) WHERE a.id_organizacion=p_organizacion AND s.asistio),
 (SELECT count(*) FROM certificado c JOIN asistencia s USING(id_asistencia) JOIN inscripcion i USING(id_inscripcion) JOIN actividad a USING(id_actividad) WHERE a.id_organizacion=p_organizacion)
$$;
