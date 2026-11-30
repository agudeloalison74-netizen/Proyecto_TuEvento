-- Migración aditiva para bases creadas antes de habilitar logos empresariales.
BEGIN;

ALTER TABLE empresa
    ADD COLUMN IF NOT EXISTS logo_filename VARCHAR(100);

COMMIT;
