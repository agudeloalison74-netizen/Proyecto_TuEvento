BEGIN;

CREATE OR REPLACE FUNCTION impedir_modificacion_auditoria()
RETURNS TRIGGER AS $$
BEGIN
    RAISE EXCEPTION 'La bitacora de auditoria es inmutable';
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