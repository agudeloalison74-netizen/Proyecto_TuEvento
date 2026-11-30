from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.models.empresa import Empresa
from app.models.evento import Evento
from app.models.reserva import Reserva
from app.models.servicio import Servicio
from app.models.servicio_reserva import ServicioReserva

from app.controllers.servicio_reserva_controller import (
    obtener_servicios_reservas,
    crear_servicio_reserva,
    eliminar_servicio_reserva
)

from app.schemas.servicio_reserva_schema import (
    ServicioReservaCreate,
    ServicioReservaResponse
)
from app.utils.security import get_current_user


router = APIRouter(
    prefix="/servicio-reserva",
    tags=["Servicio - Reserva"]
)


@router.get(
    "/",
    response_model=list[ServicioReservaResponse]
)
def listar_servicios_reservas(
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_current_user)
):
    rol = (usuario_actual.get("rol") or "").lower()
    if rol in {"admin", "administrador"}:
        return obtener_servicios_reservas(db)
    try:
        id_usuario = int(usuario_actual["sub"])
    except (KeyError, TypeError, ValueError) as error:
        raise HTTPException(
            status_code=401,
            detail="La sesión no identifica una cuenta válida."
        ) from error

    consulta = db.query(ServicioReserva)
    if rol == "cliente":
        return (
            consulta.join(
                Reserva,
                Reserva.id_reserva == ServicioReserva.id_reserva
            )
            .filter(Reserva.id_usuario == id_usuario)
            .all()
        )
    if rol == "empresa":
        return (
            consulta.join(
                Servicio,
                Servicio.id_servicio == ServicioReserva.id_servicio
            )
            .join(Empresa, Empresa.id_empresa == Servicio.id_empresa)
            .filter(Empresa.id_usuario == id_usuario)
            .all()
        )
    raise HTTPException(
        status_code=403,
        detail="No tienes permiso para consultar estas relaciones."
    )


@router.post(
    "/",
    response_model=ServicioReservaResponse,
    status_code=201
)
def registrar_servicio_reserva(
    relacion: ServicioReservaCreate,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_current_user)
):
    rol = (usuario_actual.get("rol") or "").lower()
    if rol not in {"admin", "administrador", "cliente"}:
        raise HTTPException(
            status_code=403,
            detail="Solo el cliente de la reserva o un administrador puede crear esta relación."
        )

    reserva = db.query(Reserva).filter(
        Reserva.id_reserva == relacion.id_reserva
    ).first()
    servicio = db.query(Servicio).filter(
        Servicio.id_servicio == relacion.id_servicio
    ).first()
    evento = None
    if relacion.id_evento is not None:
        evento = db.query(Evento).filter(
            Evento.id_evento == relacion.id_evento
        ).first()

    if reserva and servicio and reserva.id_servicio != servicio.id_servicio:
        raise HTTPException(
            status_code=400,
            detail="El servicio no corresponde a la reserva indicada."
        )
    if evento and servicio and evento.id_empresa != servicio.id_empresa:
        raise HTTPException(
            status_code=400,
            detail="El servicio y el evento deben pertenecer a la misma empresa."
        )

    if rol == "cliente" and reserva:
        try:
            id_usuario = int(usuario_actual["sub"])
        except (KeyError, TypeError, ValueError) as error:
            raise HTTPException(
                status_code=401,
                detail="La sesión no identifica una cuenta válida."
            ) from error
        if reserva.id_usuario != id_usuario:
            raise HTTPException(
                status_code=403,
                detail="Solo puedes vincular servicios a tus propias reservas."
            )

    nueva_relacion, error = crear_servicio_reserva(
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
    "/{id_reserva}/{id_evento}/{id_servicio}",
    status_code=204
)
def eliminar_servicio_reserva_route(
    id_reserva: int,
    id_evento: int,
    id_servicio: int,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_current_user)
):
    rol = (usuario_actual.get("rol") or "").lower()
    if rol not in {"admin", "administrador", "cliente"}:
        raise HTTPException(
            status_code=403,
            detail="Solo el cliente de la reserva o un administrador puede eliminar esta relación."
        )

    if rol == "cliente":
        try:
            id_usuario = int(usuario_actual["sub"])
        except (KeyError, TypeError, ValueError) as error:
            raise HTTPException(
                status_code=401,
                detail="La sesión no identifica una cuenta válida."
            ) from error
        reserva = db.query(Reserva).filter(
            Reserva.id_reserva == id_reserva
        ).first()
        if not reserva or reserva.id_usuario != id_usuario:
            raise HTTPException(
                status_code=404,
                detail="Relación servicio-reserva no encontrada"
            )

    relacion = eliminar_servicio_reserva(
        db,
        id_reserva,
        id_evento,
        id_servicio
    )

    if not relacion:
        raise HTTPException(
            status_code=404,
            detail="Relación servicio-reserva no encontrada"
        )
