from fastapi import APIRouter, Depends, HTTPException, status  # noqa: F401
from sqlalchemy.orm import Session

from app.models.categoria import Categoria
from app.schemas.categoria_schema import CategoriaCreate


# =========================================================
# OBTENER TODAS LAS CATEGORÍAS
# =========================================================

def obtener_categorias(
    db: Session
):

    return (
        db.query(Categoria)
        .all()
    )


# =========================================================
# OBTENER UNA CATEGORÍA
# =========================================================

def obtener_categoria(
    db: Session,
    id_categoria: int
):

    return (
        db.query(Categoria)
        .filter(
            Categoria.id_categoria == id_categoria
        )
        .first()
    )


# =========================================================
# CREAR CATEGORÍA
# =========================================================

def crear_categoria(
    db: Session,
    categoria: CategoriaCreate
):
    existente = db.query(Categoria).filter(
        Categoria.nombre_categoria.ilike(
            categoria.nombre_categoria.strip()
        )
    ).first()
    if existente:
        return None

    nueva_categoria = Categoria(
        nombre_categoria=categoria.nombre_categoria.strip(),
        descripcion_categoria=categoria.descripcion_categoria
    )

    db.add(nueva_categoria)

    db.commit()

    db.refresh(nueva_categoria)

    return nueva_categoria


def actualizar_categoria(
    db: Session,
    id_categoria: int,
    datos: CategoriaCreate
):
    categoria = obtener_categoria(db, id_categoria)
    if not categoria:
        return None, "Categoría no encontrada"

    existente = db.query(Categoria).filter(
        Categoria.nombre_categoria.ilike(datos.nombre_categoria),
        Categoria.id_categoria != id_categoria
    ).first()
    if existente:
        return None, "La categoría ya existe"

    categoria.nombre_categoria = datos.nombre_categoria
    categoria.descripcion_categoria = datos.descripcion_categoria
    db.commit()
    db.refresh(categoria)
    return categoria, None


# =========================================================
# ELIMINAR CATEGORÍA
# =========================================================

def eliminar_categoria(
    db: Session,
    id_categoria: int
):

    categoria = (
        db.query(Categoria)
        .filter(
            Categoria.id_categoria == id_categoria
        )
        .first()
    )

    if not categoria:
        return None

    db.delete(categoria)

    db.commit()

    return categoria
