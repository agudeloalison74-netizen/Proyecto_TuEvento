from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.models.empresa import Empresa
from app.models.evento import Evento
from app.models.servicio import Servicio
from app.models.servicio_evento import ServicioEvento

from app.controllers.servicio_evento_controller import (
    obtener_servicios_eventos,
    crear_servicio_evento,
    eliminar_servicio_evento
)

from app.schemas.servicio_evento_schema import (
    ServicioEventoCreate,
    ServicioEventoResponse
)
from app.utils.security import get_current_user


router = APIRouter(
    prefix="/servicio-evento",
    tags=["Servicio - Evento"]
)


@router.get(
    "/",
    response_model=list[ServicioEventoResponse]
)
def listar_servicios_eventos(
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_current_user)
):
    rol = (usuario_actual.get("rol") or "").lower()
    if rol in {"admin", "administrador"}:
        return obtener_servicios_eventos(db)
    if rol != "empresa":
        raise HTTPException(
            status_code=403,
            detail="Esta ruta es exclusiva para empresas y administradores."
        )

    try:
        id_usuario = int(usuario_actual["sub"])
    except (KeyError, TypeError, ValueError) as error:
        raise HTTPException(
            status_code=401,
            detail="La sesión no identifica una cuenta válida."
        ) from error

    return (
        db.query(ServicioEvento)
        .join(Servicio, Servicio.id_servicio == ServicioEvento.id_servicio)
        .join(Empresa, Empresa.id_empresa == Servicio.id_empresa)
        .join(Evento, Evento.id_evento == ServicioEvento.id_evento)
        .filter(
            Empresa.id_usuario == id_usuario,
            Evento.id_empresa == Empresa.id_empresa
        )
        .all()
    )


@router.post(
    "/",
    response_model=ServicioEventoResponse,
    status_code=201
)
def registrar_servicio_evento(
    relacion: ServicioEventoCreate,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_current_user)
):
    rol = (usuario_actual.get("rol") or "").lower()
    if rol not in {"admin", "administrador", "empresa"}:
        raise HTTPException(
            status_code=403,
            detail="Esta acción es exclusiva para empresas y administradores."
        )

    servicio = db.query(Servicio).filter(
        Servicio.id_servicio == relacion.id_servicio
    ).first()
    evento = db.query(Evento).filter(
        Evento.id_evento == relacion.id_evento
    ).first()
    if servicio and evento and servicio.id_empresa != evento.id_empresa:
        raise HTTPException(
            status_code=400,
            detail="El servicio y el evento deben pertenecer a la misma empresa."
        )

    if rol == "empresa" and servicio and evento:
        try:
            id_usuario = int(usuario_actual["sub"])
        except (KeyError, TypeError, ValueError) as error:
            raise HTTPException(
                status_code=401,
                detail="La sesión no identifica una cuenta válida."
            ) from error
        empresa = db.query(Empresa).filter(
            Empresa.id_usuario == id_usuario
        ).first()
        if (
            not empresa
            or servicio.id_empresa != empresa.id_empresa
            or evento.id_empresa != empresa.id_empresa
        ):
            raise HTTPException(
                status_code=403,
                detail="Solo puedes vincular tus propios servicios y eventos."
            )

    nueva_relacion, error = crear_servicio_evento(
        db,
        relacion
    )

    if error:

        raise HTTPException(
            status_code=400,
            detail=error
        )

    return nueva_relacion


@router.delete(
    "/{id_servicio}/{id_evento}",
    status_code=204
)
def eliminar_servicio_evento_route(
    id_servicio: int,
    id_evento: int,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_current_user)
):
    rol = (usuario_actual.get("rol") or "").lower()
    if rol not in {"admin", "administrador", "empresa"}:
        raise HTTPException(
            status_code=403,
            detail="Esta acción es exclusiva para empresas y administradores."
        )

    if rol == "empresa":
        try:
            id_usuario = int(usuario_actual["sub"])
        except (KeyError, TypeError, ValueError) as error:
            raise HTTPException(
                status_code=401,
                detail="La sesión no identifica una cuenta válida."
            ) from error
        relacion = (
            db.query(ServicioEvento)
            .join(Servicio, Servicio.id_servicio == ServicioEvento.id_servicio)
            .join(Empresa, Empresa.id_empresa == Servicio.id_empresa)
            .join(Evento, Evento.id_evento == ServicioEvento.id_evento)
            .filter(
                ServicioEvento.id_servicio == id_servicio,
                ServicioEvento.id_evento == id_evento,
                Empresa.id_usuario == id_usuario,
                Evento.id_empresa == Empresa.id_empresa
            )
            .first()
        )
        if not relacion:
            raise HTTPException(
                status_code=404,
                detail="Relación servicio-evento no encontrada"
            )

    relacion = eliminar_servicio_evento(
        db,
        id_servicio,
        id_evento
    )

    if not relacion:
        raise HTTPException(
            status_code=404,
            detail="Relación servicio-evento no encontrada"
        )
