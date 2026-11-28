BEGIN;

ALTER TABLE usuario
    ADD COLUMN IF NOT EXISTS estado VARCHAR(30) NOT NULL DEFAULT 'ACTIVA',
    ADD COLUMN IF NOT EXISTS intentos_login INTEGER NOT NULL DEFAULT 0,
    ADD COLUMN IF NOT EXISTS bloqueado_hasta TIMESTAMP,
    ADD COLUMN IF NOT EXISTS version_sesion INTEGER NOT NULL DEFAULT 1;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'ck_usuario_estado'
    ) THEN
        ALTER TABLE usuario
            ADD CONSTRAINT ck_usuario_estado
            CHECK (estado IN ('ACTIVA', 'BLOQUEADA', 'SUSPENDIDA'));
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'ck_usuario_intentos_login'
    ) THEN
        ALTER TABLE usuario
            ADD CONSTRAINT ck_usuario_intentos_login
            CHECK (intentos_login BETWEEN 0 AND 5);
    END IF;
END
$$;

ALTER TABLE empresa
    ADD COLUMN IF NOT EXISTS estado VARCHAR(30) NOT NULL DEFAULT 'ACTIVA',
    ADD COLUMN IF NOT EXISTS suspendida_hasta TIMESTAMP;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'ck_empresa_estado'
    ) THEN
        ALTER TABLE empresa
            ADD CONSTRAINT ck_empresa_estado
            CHECK (estado IN ('ACTIVA', 'BLOQUEADA', 'SUSPENDIDA'));
    END IF;
END
$$;

CREATE UNIQUE INDEX IF NOT EXISTS uq_usuario_correo_lower
    ON usuario (LOWER(correo_usuario));

CREATE UNIQUE INDEX IF NOT EXISTS uq_categoria_nombre_lower
    ON categoria (LOWER(nombre_categoria));

CREATE UNIQUE INDEX IF NOT EXISTS uq_departamento_nombre_lower
    ON departamento (LOWER(nombre_departamento));

CREATE UNIQUE INDEX IF NOT EXISTS uq_ciudad_departamento_lower
    ON ciudad (LOWER(nombre_ciudad), id_departamento);

CREATE INDEX IF NOT EXISTS idx_reserva_usuario
    ON reserva (id_usuario);

CREATE INDEX IF NOT EXISTS idx_reserva_servicio
    ON reserva (id_servicio);

CREATE INDEX IF NOT EXISTS idx_reserva_estado
    ON reserva (estado);

CREATE INDEX IF NOT EXISTS idx_servicio_empresa
    ON servicio (id_empresa);

CREATE INDEX IF NOT EXISTS idx_disponibilidad_servicio
    ON disponibilidad (id_servicio);

ALTER TABLE servicio
    DROP COLUMN IF EXISTS id_disponibilidad;

CREATE TABLE IF NOT EXISTS bitacora_auditoria (
    id_auditoria SERIAL PRIMARY KEY,
    id_administrador INTEGER NOT NULL REFERENCES usuario(id_usuario),
    accion VARCHAR(100) NOT NULL,
    recurso VARCHAR(200) NOT NULL,
    detalle VARCHAR(500),
    fecha_hora TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE OR REPLACE FUNCTION impedir_modificacion_auditoria()
RETURNS TRIGGER AS $$
BEGIN
    RAISE EXCEPTION 'La bitácora de auditoría es inmutable';
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_bitacora_solo_lectura_update
    ON bitacora_auditoria;

CREATE TRIGGER trg_bitacora_solo_lectura_update
BEFORE UPDATE ON bitacora_auditoria
FOR EACH ROW EXECUTE FUNCTION impedir_modificacion_auditoria();

DROP TRIGGER IF EXISTS trg_bitacora_solo_lectura_delete
    ON bitacora_auditoria;

CREATE TRIGGER trg_bitacora_solo_lectura_delete
BEFORE DELETE ON bitacora_auditoria
FOR EACH ROW EXECUTE FUNCTION impedir_modificacion_auditoria();

COMMIT;
