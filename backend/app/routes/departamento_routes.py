from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.utils.security import get_admin_user
from app.models.departamento import Departamento

from app.controllers.departamento_controller import (
    obtener_departamentos,
    obtener_departamento,
    crear_departamento,
    eliminar_departamento
)

from app.schemas.departamento_schema import (
    DepartamentoCreate,
    DepartamentoResponse,
    DepartamentoBase
)


router = APIRouter(
    prefix="/departamentos",
    tags=["Departamentos"]
)


@router.get(
    "/",
    response_model=list[DepartamentoResponse]
)
def listar_departamentos(
    db: Session = Depends(get_db)
):

    return obtener_departamentos(db)


@router.get(
    "/{id_departamento}",
    response_model=DepartamentoResponse
)
def buscar_departamento(
    id_departamento: int,
    db: Session = Depends(get_db)
):

    departamento = obtener_departamento(
        db,
        id_departamento
    )

    if not departamento:

        raise HTTPException(
            status_code=404,
            detail="Departamento no encontrado"
        )

    return departamento


@router.post(
    "/",
    response_model=DepartamentoResponse,
    status_code=201
)
def registrar_departamento(
    departamento: DepartamentoCreate,
    db: Session = Depends(get_db),
    _usuario_actual: dict = Depends(get_admin_user)
):
    existente = db.query(Departamento).filter(
        Departamento.nombre_departamento.ilike(
            departamento.nombre_departamento.strip()
        )
    ).first()
    if existente:
        raise HTTPException(status_code=400, detail="El departamento ya existe")
    return crear_departamento(
        db,
        departamento
    )


@router.put(
    "/{id_departamento}",
    response_model=DepartamentoResponse
)
def actualizar_departamento(
    id_departamento: int,
    datos: DepartamentoBase,
    db: Session = Depends(get_db),
    _usuario_actual: dict = Depends(get_admin_user)
):
    departamento = obtener_departamento(db, id_departamento)
    if not departamento:
        raise HTTPException(status_code=404, detail="Departamento no encontrado")
    duplicado = db.query(departamento.__class__).filter(
        departamento.__class__.nombre_departamento.ilike(
            datos.nombre_departamento.strip()
        ),
        departamento.__class__.id_departamento != id_departamento
    ).first()
    if duplicado:
        raise HTTPException(status_code=400, detail="El departamento ya existe")
    departamento.nombre_departamento = datos.nombre_departamento
    db.commit()
    db.refresh(departamento)
    return departamento


@router.delete(
    "/{id_departamento}",
    status_code=204
)
def eliminar_departamento_route(
    id_departamento: int,
    db: Session = Depends(get_db),
    _usuario_actual: dict = Depends(get_admin_user)
):
    departamento = eliminar_departamento(
        db,
        id_departamento
    )

    if not departamento:
        raise HTTPException(
            status_code=404,
            detail="Departamento no encontrado"
        )
