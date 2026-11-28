from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.utils.security import get_empresa_user
from app.models.empresa import Empresa
from app.models.servicio import Servicio

from app.controllers.muestra_controller import (
    obtener_muestras,
    obtener_muestras_empresa,
    obtener_muestra,
    crear_muestra,
    eliminar_muestra
)

from app.schemas.muestra_schema import (
    MuestraCreate,
    MuestraResponse
)


router = APIRouter(
    prefix="/muestras",
    tags=["Muestras"]
)


@router.get(
    "/",
    response_model=list[MuestraResponse]
)
def listar_muestras(
    db: Session = Depends(get_db)
):

    return obtener_muestras(db)

@router.get(
    "/mi-empresa",
    response_model=list[MuestraResponse]
)
def listar_muestras_empresa(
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

    return obtener_muestras_empresa(db, id_usuario)


@router.get(
    "/{id_muestra}",
    response_model=MuestraResponse
)
def buscar_muestra(
    id_muestra: int,
    db: Session = Depends(get_db)
):

    muestra = obtener_muestra(
        db,
        id_muestra
    )

    if not muestra:

        raise HTTPException(
            status_code=404,
            detail="Muestra no encontrada"
        )

    return muestra


@router.post(
    "/",
    response_model=MuestraResponse,
    status_code=201
)
def registrar_muestra(
    muestra: MuestraCreate,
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
    servicio = db.query(Servicio).filter(
        Servicio.id_servicio == muestra.id_servicio
    ).first()
    if not servicio:
        raise HTTPException(
            status_code=400,
            detail="El servicio indicado no existe"
        )
    if not empresa or servicio.id_empresa != empresa.id_empresa:
        raise HTTPException(
            status_code=403,
            detail="Solo puedes agregar muestras a tus propios servicios"
        )

    nueva_muestra, error = crear_muestra(
        db,
        muestra
    )

    if error:

        raise HTTPException(
            status_code=400,
            detail=error
        )

    return nueva_muestra


@router.delete(
    "/{id_muestra}",
    status_code=204
)
def eliminar_muestra_route(
    id_muestra: int,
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

    muestra = eliminar_muestra(
        db,
        id_muestra,
        id_usuario
    )

    if not muestra:
        raise HTTPException(
            status_code=404,
            detail="Muestra no encontrada"
        )
