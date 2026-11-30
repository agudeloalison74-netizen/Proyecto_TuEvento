from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.utils.security import get_current_user, get_empresa_user
from app.models.empresa import Empresa

from app.controllers.evento_controller import (
    obtener_eventos,
    obtener_eventos_con_servicios,
    obtener_eventos_empresa,
    obtener_evento,
    crear_evento,
    actualizar_servicios_evento,
    eliminar_evento
)

from app.schemas.evento_schema import (
    EventoCreate,
    EventoResponse,
    EventoConServiciosResponse,
    EventoServiciosUpdate
)


router = APIRouter(
    prefix="/eventos",
    tags=["Eventos"]
)


@router.get(
    "/",
    response_model=list[EventoConServiciosResponse]
)
def listar_eventos(
    db: Session = Depends(get_db)
):
    return obtener_eventos_con_servicios(
        db,
        obtener_eventos(db)
    )


@router.get(
    "/mi-empresa",
    response_model=list[EventoConServiciosResponse]
)
def listar_eventos_empresa(
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_empresa_user)
):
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
    if not empresa:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    return obtener_eventos_con_servicios(
        db,
        obtener_eventos_empresa(db, empresa.id_empresa)
    )


@router.get(
    "/{id_evento}",
    response_model=EventoResponse
)
def buscar_evento(
    id_evento: int,
    db: Session = Depends(get_db)
):

    evento = obtener_evento(
        db,
        id_evento
    )

    if not evento:

        raise HTTPException(
            status_code=404,
            detail="Evento no encontrado"
        )

    return evento


@router.post(
    "/",
    response_model=EventoResponse,
    status_code=201
)
def registrar_evento(
    evento: EventoCreate,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_current_user)
):
    rol = (usuario_actual.get("rol") or "").lower()
    if rol not in {"admin", "administrador"}:
        if rol != "empresa":
            raise HTTPException(
                status_code=403,
                detail="Solo la empresa propietaria o un administrador puede registrar eventos."
            )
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
        if not empresa or empresa.id_empresa != evento.id_empresa:
            raise HTTPException(
                status_code=403,
                detail="Solo puedes registrar eventos para tu propia empresa."
            )

    nuevo_evento, error = crear_evento(
        db,
        evento
    )

    if error:

        raise HTTPException(
            status_code=400,
            detail=error
        )

    return nuevo_evento


@router.put(
    "/{id_evento}/servicios",
    response_model=EventoConServiciosResponse
)
def actualizar_servicios_evento_route(
    id_evento: int,
    datos: EventoServiciosUpdate,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_current_user)
):
    evento = obtener_evento(db, id_evento)
    if not evento:
        raise HTTPException(status_code=404, detail="Evento no encontrado")

    rol = (usuario_actual.get("rol") or "").lower()
    if rol not in {"admin", "administrador"}:
        if rol != "empresa":
            raise HTTPException(
                status_code=403,
                detail="Solo la empresa propietaria o un administrador puede actualizar el evento."
            )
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
        if not empresa or empresa.id_empresa != evento.id_empresa:
            raise HTTPException(
                status_code=403,
                detail="Solo puedes actualizar los servicios de tus propios eventos."
            )

    actualizado, error = actualizar_servicios_evento(db, evento, datos)
    if error:
        raise HTTPException(status_code=400, detail=error)
    return obtener_eventos_con_servicios(db, [actualizado])[0]


@router.delete(
    "/{id_evento}",
    status_code=204
)
def eliminar_evento_route(
    id_evento: int,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_current_user)
):
    evento = obtener_evento(db, id_evento)
    if not evento:
        raise HTTPException(status_code=404, detail="Evento no encontrado")

    rol = (usuario_actual.get("rol") or "").lower()
    if rol not in {"admin", "administrador"}:
        if rol != "empresa":
            raise HTTPException(
                status_code=403,
                detail="Solo la empresa propietaria o un administrador puede eliminar eventos."
            )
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
        if not empresa or empresa.id_empresa != evento.id_empresa:
            raise HTTPException(
                status_code=403,
                detail="Solo puedes eliminar eventos de tu propia empresa."
            )

    evento = eliminar_evento(
        db,
        id_evento
    )

    if not evento:
        raise HTTPException(
            status_code=404,
            detail="Evento no encontrado"
        )
