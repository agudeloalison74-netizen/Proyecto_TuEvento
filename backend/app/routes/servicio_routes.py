from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.utils.security import get_empresa_user
from app.models.empresa import Empresa
from app.models.servicio import Servicio

from app.controllers.servicio_controller import (
    obtener_servicio,
    crear_servicio,
    actualizar_servicio,
    eliminar_servicio_empresa
)

from app.schemas.servicio_schema import (
    ServicioCreate,
    ServicioResponse,
    ServicioUpdate
)


router = APIRouter(
    prefix="/servicios",
    tags=["Servicios"]
)


@router.get(
    "/",
    response_model=list[ServicioResponse]
)
def listar_servicios(
    db: Session = Depends(get_db),
    limit: int = 50,
    offset: int = 0
):
    limit = max(1, min(limit, 200))
    offset = max(0, offset)
    return (
        db.query(Servicio)
        .offset(offset)
        .limit(limit)
        .all()
    )


@router.get(
    "/{id_servicio}",
    response_model=ServicioResponse
)
def buscar_servicio(
    id_servicio: int,
    db: Session = Depends(get_db)
):

    servicio = obtener_servicio(
        db,
        id_servicio
    )

    if not servicio:

        raise HTTPException(
            status_code=404,
            detail="Servicio no encontrado"
        )

    return servicio


@router.post(
    "/",
    response_model=ServicioResponse,
    status_code=201
)
def registrar_servicio(
    servicio: ServicioCreate,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_empresa_user)
):
    try:
        id_usuario = int(usuario_actual["sub"])
    except (KeyError, TypeError, ValueError) as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="La sesión no identifica una cuenta válida."
        ) from error

    empresa = db.query(Empresa).filter(
        Empresa.id_usuario == id_usuario
    ).first()
    if not empresa or empresa.id_empresa != servicio.id_empresa:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo puedes crear servicios para tu propia empresa."
        )

    nuevo_servicio, error = crear_servicio(
        db,
        servicio
    )

    if error:

        raise HTTPException(
            status_code=400,
            detail=error
        )

    return nuevo_servicio


@router.put(
    "/{id_servicio}",
    response_model=ServicioResponse
)
def actualizar_servicio_route(
    id_servicio: int,
    datos: ServicioUpdate,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_empresa_user)
):
    try:
        id_usuario = int(usuario_actual["sub"])
    except (KeyError, TypeError, ValueError) as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="La sesión no identifica una cuenta válida."
        ) from error

    servicio, error = actualizar_servicio(
        db,
        id_servicio,
        id_usuario,
        datos
    )
    if error:
        raise HTTPException(status_code=404, detail=error)
    return servicio


@router.delete(
    "/{id_servicio}",
    status_code=204
)
def eliminar_servicio_route(
    id_servicio: int,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_empresa_user)
):
    try:
        id_usuario = int(usuario_actual["sub"])
    except (KeyError, TypeError, ValueError) as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="La sesión no identifica una cuenta válida."
        ) from error

    servicio = eliminar_servicio_empresa(
        db,
        id_servicio,
        id_usuario
    )

    if not servicio:
        raise HTTPException(
            status_code=404,
            detail="Servicio no encontrado"
        )
