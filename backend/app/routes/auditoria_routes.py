from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.models.bitacora_auditoria import BitacoraAuditoria
from app.utils.security import get_admin_user


router = APIRouter(
    prefix="/auditoria",
    tags=["Auditoría"]
)


@router.get("/")
def listar_auditoria(
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user),
    limit: int = 100,
    offset: int = 0
):
    limit = max(1, min(limit, 500))
    offset = max(0, offset)
    return (
        db.query(BitacoraAuditoria)
        .order_by(BitacoraAuditoria.fecha_hora.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
