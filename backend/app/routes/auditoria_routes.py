from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.models.bitacora_auditoria import BitacoraAuditoria
from app.utils.security import get_admin_user
from app.models.alerta_seguridad import AlertaSeguridad


router = APIRouter(
    prefix="/auditoria",
    tags=["Auditoría"]
)


@router.get("/")
def listar_auditoria(
    usuario: str | None = None,
    accion: str | None = None,
    desde: datetime | None = None,
    hasta: datetime | None = None,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user),
    limit: int = 100,
    offset: int = 0
):
    limit = max(1, min(limit, 500))
    offset = max(0, offset)
    consulta = db.query(BitacoraAuditoria)
    if usuario:
        try:
            id_usuario = int(usuario)
        except ValueError as error:
            raise HTTPException(
                status_code=422,
                detail="El usuario debe ser un identificador numérico."
            ) from error
        consulta = consulta.filter(
            BitacoraAuditoria.id_administrador == id_usuario
        )
    if accion:
        consulta = consulta.filter(
            BitacoraAuditoria.accion.ilike(f"%{accion}%")
        )
    if desde:
        consulta = consulta.filter(
            BitacoraAuditoria.fecha_hora >= desde
        )
    if hasta:
        consulta = consulta.filter(
            BitacoraAuditoria.fecha_hora <= hasta
        )
    if desde and hasta and desde > hasta:
        raise HTTPException(
            status_code=422,
            detail="La fecha inicial no puede ser posterior a la fecha final."
        )
    return consulta.order_by(
        BitacoraAuditoria.fecha_hora.desc()
    ).offset(offset).limit(limit).all()


@router.get("/alertas")
def listar_alertas(
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user),
    limit: int = 100,
    offset: int = 0
):
    limit = max(1, min(limit, 500))
    offset = max(0, offset)
    return db.query(AlertaSeguridad).order_by(
        AlertaSeguridad.fecha_hora.desc()
    ).offset(offset).limit(limit).all()
