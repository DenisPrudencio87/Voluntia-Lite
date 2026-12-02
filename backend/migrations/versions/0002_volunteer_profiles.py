"""Perfiles protegidos, habilidades e imágenes; conserva todos los datos anteriores."""
from alembic import op

revision = '0002'
down_revision = '0001'

DDL = r"""
DO $$
BEGIN
 IF EXISTS (SELECT 1 FROM actividad WHERE fecha_fin <= fecha_inicio) THEN
  RAISE EXCEPTION 'Existen fechas inválidas. Revisar antes de migrar; no se modificaron registros.';
 END IF;
 IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conrelid='actividad'::regclass AND contype='c'
 AND pg_get_constraintdef(oid) LIKE '%fecha_fin > fecha_inicio%') THEN
  ALTER TABLE actividad ADD CONSTRAINT ck_actividad_fechas CHECK(fecha_fin > fecha_inicio);
 END IF;
END $$;
CREATE TABLE perfil_voluntario (
 id_usuario bigint PRIMARY KEY REFERENCES usuario(id_usuario),
 dni_cifrado text,
 dni_huella varchar(64) UNIQUE CHECK (dni_huella ~ '^[a-f0-9]{64}$'),
 descripcion varchar(300) NOT NULL DEFAULT '',
 fecha_ultimo_cambio_nombre timestamptz,
 fecha_creacion timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
 fecha_aceptacion_privacidad timestamptz,
 version_aviso_privacidad varchar(30),
 CHECK ((dni_cifrado IS NULL) = (dni_huella IS NULL)),
 CHECK ((fecha_aceptacion_privacidad IS NULL) = (version_aviso_privacidad IS NULL))
);
CREATE TABLE habilidad (
 id_habilidad bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 nombre varchar(100) NOT NULL UNIQUE CHECK (length(trim(nombre)) > 0),
 activo boolean NOT NULL DEFAULT true
);
CREATE TABLE voluntario_habilidad (
 id_usuario bigint NOT NULL REFERENCES perfil_voluntario(id_usuario),
 id_habilidad bigint NOT NULL REFERENCES habilidad(id_habilidad),
 PRIMARY KEY(id_usuario,id_habilidad)
);
INSERT INTO habilidad(nombre) VALUES
 ('Trabajo en equipo'),('Comunicación'),('Liderazgo'),('Organización'),('Enseñanza'),('Primeros auxilios'),
 ('Informática'),('Fotografía'),('Logística'),('Cuidado ambiental'),('Actividades artísticas'),('Atención al público');
ALTER TABLE actividad ADD COLUMN imagen_url varchar(2048);
-- No inferir identidad ni consentimiento de cuentas antiguas.
INSERT INTO perfil_voluntario(id_usuario) SELECT id_usuario FROM usuario WHERE rol='voluntario';
"""


def upgrade():
    op.get_bind().exec_driver_sql(DDL, execution_options={'no_parameters': True})


def downgrade():
    # Un downgrade descartaría datos de identidad; se bloquea deliberadamente.
    raise RuntimeError('Downgrade destructivo no permitido. Restaurar respaldo mediante procedimiento autorizado.')
