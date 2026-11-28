BEGIN;

ALTER TABLE disponibilidad
    ADD COLUMN IF NOT EXISTS id_servicio INT;

UPDATE disponibilidad
SET estado = CASE
    WHEN UPPER(TRIM(estado)) IN ('DISPONIBLE', 'LIBRE', 'AVAILABLE')
        THEN 'DISPONIBLE'
    WHEN UPPER(TRIM(estado)) IN ('OCUPADO', 'AGOTADO', 'NO DISPONIBLE')
        THEN 'OCUPADO'
    ELSE 'DISPONIBLE'
END;

ALTER TABLE mensaje
    ADD COLUMN IF NOT EXISTS id_empresa VARCHAR(20);

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_constraint
        WHERE conname = 'fk_mensaje_empresa'
          AND conrelid = 'mensaje'::regclass
    ) THEN
        ALTER TABLE mensaje
            ADD CONSTRAINT fk_mensaje_empresa
            FOREIGN KEY (id_empresa)
            REFERENCES empresa(id_empresa)
            ON DELETE CASCADE
            ON UPDATE CASCADE;
    END IF;
END
$$;

ALTER TABLE disponibilidad
    DROP CONSTRAINT IF EXISTS ck_disponibilidad_estado;

ALTER TABLE disponibilidad
    ADD CONSTRAINT ck_disponibilidad_estado
    CHECK (estado IN ('DISPONIBLE', 'OCUPADO'));

CREATE UNIQUE INDEX IF NOT EXISTS uq_disponibilidad_servicio_fecha
    ON disponibilidad (id_servicio, fecha_hora)
    WHERE id_servicio IS NOT NULL;

CREATE INDEX IF NOT EXISTS idx_mensaje_empresa
    ON mensaje (id_empresa);

CREATE INDEX IF NOT EXISTS idx_mensaje_destinatario
    ON mensaje (id_destinatario);

CREATE INDEX IF NOT EXISTS idx_notificacion_usuario_leida
    ON notificacion (id_usuario, leida);

COMMIT;
