"""Siete tablas y tres funciones de negocio."""
from alembic import op

revision = '0001'
down_revision = None

DDL = r"""
CREATE TABLE usuario (
 id_usuario bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 username varchar(40) NOT NULL UNIQUE CHECK (username ~ '^[a-z0-9_]{3,40}$'),
 nombre varchar(100) NOT NULL CHECK (length(trim(nombre)) > 0),
 apellidos varchar(100) NOT NULL CHECK (length(trim(apellidos)) > 0),
 clave_hash text NOT NULL CHECK (clave_hash LIKE '$argon2id$%'),
 rol varchar(20) NOT NULL CHECK (rol IN ('administrador','organizacion','voluntario')),
 activo boolean NOT NULL DEFAULT true
);
CREATE TABLE organizacion (
 id_organizacion bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 id_responsable bigint NOT NULL UNIQUE REFERENCES usuario,
 nombre varchar(150) NOT NULL CHECK (length(trim(nombre)) > 0),
 descripcion text NOT NULL,
 estado varchar(20) NOT NULL DEFAULT 'pendiente' CHECK (estado IN ('pendiente','aprobada','rechazada','suspendida'))
);
CREATE TABLE categoria (
 id_categoria bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 nombre varchar(100) NOT NULL UNIQUE CHECK (length(trim(nombre)) > 0),
 descripcion varchar(300)
);
CREATE TABLE actividad (
 id_actividad bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 id_organizacion bigint NOT NULL REFERENCES organizacion,
 id_categoria bigint NOT NULL REFERENCES categoria,
 titulo varchar(150) NOT NULL CHECK (length(trim(titulo)) > 0),
 descripcion text NOT NULL CHECK (length(trim(descripcion)) > 0),
 lugar varchar(250) NOT NULL CHECK (length(trim(lugar)) > 0),
 fecha_inicio timestamptz NOT NULL,
 fecha_fin timestamptz NOT NULL CHECK (fecha_fin > fecha_inicio),
 cupo_maximo integer NOT NULL CHECK (cupo_maximo > 0),
 aire_libre boolean NOT NULL DEFAULT false,
 estado varchar(20) NOT NULL DEFAULT 'borrador' CHECK (estado IN ('borrador','publicada','finalizada','cancelada'))
);
CREATE TABLE inscripcion (
 id_inscripcion bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 id_usuario bigint NOT NULL REFERENCES usuario,
 id_actividad bigint NOT NULL REFERENCES actividad,
 estado varchar(20) NOT NULL DEFAULT 'pendiente' CHECK (estado IN ('pendiente','aceptada','rechazada','cancelada')),
 fecha_inscripcion timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
 UNIQUE (id_usuario,id_actividad)
);
CREATE TABLE asistencia (
 id_asistencia bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 id_inscripcion bigint NOT NULL UNIQUE REFERENCES inscripcion,
 asistio boolean NOT NULL,
 fecha_registro timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE certificado (
 id_certificado bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 id_asistencia bigint NOT NULL UNIQUE REFERENCES asistencia,
 codigo_verificacion varchar(64) NOT NULL UNIQUE,
 fecha_emision timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX ix_actividad_catalogo ON actividad (estado,fecha_inicio);
CREATE INDEX ix_actividad_organizacion ON actividad (id_organizacion);
CREATE INDEX ix_inscripcion_actividad ON inscripcion (id_actividad,estado);
INSERT INTO categoria (nombre,descripcion) VALUES
 ('Medio ambiente','Cuidado de espacios naturales'),('Educación','Aprendizaje comunitario'),
 ('Solidaridad','Apoyo social'),('Bienestar comunitario','Participación comunitaria');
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
"""


def upgrade():
    # Driver psycopg admite múltiples sentencias sin parámetros.
    op.get_bind().exec_driver_sql(DDL, execution_options={'no_parameters': True})


def downgrade():
    op.execute('DROP FUNCTION fn_estadisticas_organizacion(bigint)')
    op.execute('DROP FUNCTION fn_aceptar_inscripcion(bigint,bigint)')
    op.execute('DROP FUNCTION fn_cupos_disponibles(bigint)')
    for table in ('certificado','asistencia','inscripcion','actividad','categoria','organizacion','usuario'):
        op.execute(f'DROP TABLE {table}')
