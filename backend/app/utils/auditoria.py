from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.bitacora_auditoria import BitacoraAuditoria


def registrar_auditoria(
    db: Session,
    id_administrador: int,
    accion: str,
    recurso: str,
    detalle: str | None = None
):
    registro = BitacoraAuditoria(
        id_administrador=id_administrador,
        accion=accion,
        recurso=recurso,
        detalle=detalle,
        fecha_hora=datetime.now(timezone.utc).replace(tzinfo=None)
    )
    db.add(registro)
    db.commit()
    return registro
