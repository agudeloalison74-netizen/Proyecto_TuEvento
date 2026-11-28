from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.utils.security import get_empresa_user
from app.models.empresa import Empresa
from app.models.servicio import Servicio
from app.models.disponibilidad import Disponibilidad

from app.controllers.disponibilidad_controller import (
    obtener_disponibilidades,
    obtener_disponibilidad,
    crear_disponibilidad,
    eliminar_disponibilidad
)

from app.schemas.disponibilidad_schema import (
    DisponibilidadCreate,
    DisponibilidadResponse
)


router = APIRouter(
    prefix="/disponibilidades",
    tags=["Disponibilidades"]
)


@router.get(
    "/",
    response_model=list[DisponibilidadResponse]
)
def listar_disponibilidades(
    db: Session = Depends(get_db)
):

    return obtener_disponibilidades(db)


@router.get(
    "/mi-empresa",
    response_model=list[DisponibilidadResponse]
)
def listar_disponibilidad_empresa(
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
        raise HTTPException(
            status_code=404,
            detail="Empresa no encontrada"
        )

    return (
        db.query(Disponibilidad)
        .join(Servicio, Servicio.id_servicio == Disponibilidad.id_servicio)
        .filter(Servicio.id_empresa == empresa.id_empresa)
        .all()
    )


@router.get(
    "/{id_disponibilidad}",
    response_model=DisponibilidadResponse
)
def buscar_disponibilidad(
    id_disponibilidad: int,
    db: Session = Depends(get_db)
):

    disponibilidad = obtener_disponibilidad(
        db,
        id_disponibilidad
    )

    if not disponibilidad:

        raise HTTPException(
            status_code=404,
            detail="Disponibilidad no encontrada"
        )

    return disponibilidad


@router.post(
    "/",
    response_model=DisponibilidadResponse,
    status_code=201
)
def registrar_disponibilidad(
    disponibilidad: DisponibilidadCreate,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_empresa_user)
):
    if disponibilidad.id_servicio is not None:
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
        servicio = db.query(Servicio).filter(
            Servicio.id_servicio == disponibilidad.id_servicio
        ).first()
        if not empresa or not servicio or servicio.id_empresa != empresa.id_empresa:
            raise HTTPException(
                status_code=403,
                detail="Solo puedes gestionar disponibilidad de tus propios servicios."
            )

    nueva_disponibilidad, error = crear_disponibilidad(
        db,
        disponibilidad
    )

    if error:

        raise HTTPException(
            status_code=400,
            detail=error
        )

    return nueva_disponibilidad


@router.delete(
    "/{id_disponibilidad}",
    status_code=204
)
def eliminar_disponibilidad_route(
    id_disponibilidad: int,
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

    disponibilidad = db.query(Disponibilidad).filter(
        Disponibilidad.id_disponibilidad == id_disponibilidad
    ).first()
    if disponibilidad:
        empresa = db.query(Empresa).filter(
            Empresa.id_usuario == id_usuario
        ).first()
        servicio = db.query(Servicio).filter(
            Servicio.id_servicio == disponibilidad.id_servicio
        ).first()
        if not empresa or not servicio or servicio.id_empresa != empresa.id_empresa:
            disponibilidad = None

    if disponibilidad:
        resultado = eliminar_disponibilidad(db, id_disponibilidad)
        if resultado == "BLOQUEADA":
            raise HTTPException(
                status_code=409,
                detail="No puedes eliminar disponibilidad con solicitudes aceptadas."
            )
        disponibilidad = resultado

    if not disponibilidad:
        raise HTTPException(
            status_code=404,
            detail="Disponibilidad no encontrada"
        )
