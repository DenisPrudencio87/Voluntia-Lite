-- GENERADO, NO EDITAR: fuente Alembic 0001.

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
