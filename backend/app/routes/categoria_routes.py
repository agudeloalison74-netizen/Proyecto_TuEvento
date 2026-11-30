from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.controllers.categoria_controller import (
    obtener_categorias,
    obtener_categoria,
    crear_categoria,
    actualizar_categoria,
    eliminar_categoria
)
from app.utils.security import get_admin_user
from app.schemas.categoria_schema import (
    CategoriaCreate,
    CategoriaResponse
)


router = APIRouter(
    prefix="/categorias",
    tags=["Categorías"]
)


@router.get(
    "/",
    response_model=list[CategoriaResponse]
)
def listar_categorias(
    db: Session = Depends(get_db)
):

    return obtener_categorias(db)


@router.get(
    "/{id_categoria}",
    response_model=CategoriaResponse
)
def buscar_categoria(
    id_categoria: int,
    db: Session = Depends(get_db)
):
    categoria = obtener_categoria(
        db,
        id_categoria
    )

    if not categoria:
        raise HTTPException(
            status_code=404,
            detail="Categoría no encontrada"
        )

    return categoria


@router.post(
    "/",
    response_model=CategoriaResponse
)
def registrar_categoria(
    categoria: CategoriaCreate,
    db: Session = Depends(get_db),
    _usuario_actual: dict = Depends(get_admin_user)
):
    categoria_creada = crear_categoria(
        db,
        categoria
    )
    if categoria_creada is None:
        raise HTTPException(
            status_code=400,
            detail="La categoría ya existe"
        )
    return categoria_creada


@router.put(
    "/{id_categoria}",
    response_model=CategoriaResponse
)
def actualizar_categoria_route(
    id_categoria: int,
    datos: CategoriaCreate,
    db: Session = Depends(get_db),
    _usuario_actual: dict = Depends(get_admin_user)
):
    categoria, error = actualizar_categoria(db, id_categoria, datos)
    if error:
        raise HTTPException(
            status_code=404 if error == "Categoría no encontrada" else 400,
            detail=error
        )
    return categoria

# =========================================================
# ELIMINAR CATEGORÍA
# =========================================================


@router.delete(
    "/{id_categoria}",
    status_code=204
)
def eliminar_categoria_route(
    id_categoria: int,
    db: Session = Depends(get_db),
    _usuario_actual: dict = Depends(get_admin_user)
):

    categoria = eliminar_categoria(
        db,
        id_categoria
    )

    if not categoria:

        raise HTTPException(
            status_code=404,
            detail="Categoría no encontrada"
        )
