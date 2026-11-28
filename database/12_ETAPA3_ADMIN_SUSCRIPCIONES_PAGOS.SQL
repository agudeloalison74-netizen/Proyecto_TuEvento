BEGIN;

ALTER TABLE muestra
    ADD COLUMN IF NOT EXISTS estado_moderacion VARCHAR(30) NOT NULL DEFAULT 'PENDIENTE';

ALTER TABLE resena
    ADD COLUMN IF NOT EXISTS estado_moderacion VARCHAR(30) NOT NULL DEFAULT 'PENDIENTE';

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'ck_muestra_moderacion_estado'
    ) THEN
        ALTER TABLE muestra
            ADD CONSTRAINT ck_muestra_moderacion_estado
            CHECK (estado_moderacion IN ('PENDIENTE', 'APROBADO', 'RECHAZADO'));
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'ck_resena_moderacion_estado'
    ) THEN
        ALTER TABLE resena
            ADD CONSTRAINT ck_resena_moderacion_estado
            CHECK (estado_moderacion IN ('PENDIENTE', 'APROBADO', 'RECHAZADO'));
    END IF;
END
$$;

ALTER TABLE suscripcion
    ADD COLUMN IF NOT EXISTS plan VARCHAR(50) NOT NULL DEFAULT 'MENSUAL',
    ADD COLUMN IF NOT EXISTS precio_mensual DECIMAL(12,2) NOT NULL DEFAULT 0;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'ck_suscripcion_estado'
    ) THEN
        ALTER TABLE suscripcion
            ADD CONSTRAINT ck_suscripcion_estado
            CHECK (estado IN ('ACTIVA', 'PENDIENTE', 'VENCIDA', 'SUSPENDIDA'));
    END IF;
END
$$;

CREATE TABLE IF NOT EXISTS permiso (
    id_permiso SERIAL PRIMARY KEY,
    rol VARCHAR(30) NOT NULL,
    codigo VARCHAR(100) NOT NULL,
    CONSTRAINT uq_permiso_rol_codigo UNIQUE (rol, codigo)
);

CREATE TABLE IF NOT EXISTS pago (
    id_pago SERIAL PRIMARY KEY,
    id_empresa VARCHAR(20) NOT NULL REFERENCES empresa(id_empresa) ON DELETE RESTRICT,
    monto DECIMAL(12,2) NOT NULL CHECK (monto > 0),
    estado VARCHAR(30) NOT NULL DEFAULT 'PENDIENTE',
    proveedor VARCHAR(50),
    referencia_externa VARCHAR(150),
    creado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT ck_pago_estado
        CHECK (estado IN ('PENDIENTE', 'CONFIRMADO', 'RECHAZADO', 'REEMBOLSADO'))
);

CREATE INDEX IF NOT EXISTS idx_pago_empresa
    ON pago (id_empresa);

CREATE INDEX IF NOT EXISTS idx_pago_estado
    ON pago (estado);

CREATE INDEX IF NOT EXISTS idx_suscripcion_estado
    ON suscripcion (estado);

COMMIT;
