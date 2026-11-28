from sqlalchemy.orm import Session

from app.models.servicio import Servicio
from app.models.empresa import Empresa

from app.schemas.servicio_schema import ServicioCreate, ServicioUpdate


def obtener_servicios(db: Session):

    return db.query(Servicio).all()


def obtener_servicio(
    db: Session,
    id_servicio: int
):

    return db.query(Servicio).filter(
        Servicio.id_servicio == id_servicio
    ).first()


def crear_servicio(
    db: Session,
    servicio: ServicioCreate
):

    empresa = db.query(Empresa).filter(
        Empresa.id_empresa == servicio.id_empresa
    ).first()

    if not empresa:
        return None, "La empresa indicada no existe"

    nuevo_servicio = Servicio(
        nombre_servicio=servicio.nombre_servicio,
        descripcion_servicio=servicio.descripcion_servicio,
        precio_referencia=servicio.precio_referencia,
        id_empresa=servicio.id_empresa
    )

    db.add(nuevo_servicio)
    db.commit()
    db.refresh(nuevo_servicio)

    return nuevo_servicio, None


def obtener_empresa_usuario(db: Session, id_usuario: int):
    return db.query(Empresa).filter(
        Empresa.id_usuario == id_usuario
    ).first()


def actualizar_servicio(
    db: Session,
    id_servicio: int,
    id_usuario: int,
    datos: ServicioUpdate
):
    empresa = obtener_empresa_usuario(db, id_usuario)
    if not empresa:
        return None, "No hay una empresa asociada a esta cuenta"

    servicio = db.query(Servicio).filter(
        Servicio.id_servicio == id_servicio,
        Servicio.id_empresa == empresa.id_empresa
    ).first()
    if not servicio:
        return None, "El servicio no existe o no pertenece a tu empresa"

    servicio.nombre_servicio = datos.nombre_servicio
    servicio.descripcion_servicio = datos.descripcion_servicio
    servicio.precio_referencia = datos.precio_referencia
    db.commit()
    db.refresh(servicio)
    return servicio, None


def eliminar_servicio_empresa(
    db: Session,
    id_servicio: int,
    id_usuario: int
):
    empresa = obtener_empresa_usuario(db, id_usuario)
    if not empresa:
        return None

    servicio = db.query(Servicio).filter(
        Servicio.id_servicio == id_servicio,
        Servicio.id_empresa == empresa.id_empresa
    ).first()
    if not servicio:
        return None

    db.delete(servicio)
    db.commit()
    return servicio


def eliminar_servicio(
    db: Session,
    id_servicio: int
):
    servicio = (
        db.query(Servicio)
        .filter(
            Servicio.id_servicio == id_servicio
        )
        .first()
    )

    if not servicio:
        return None

    db.delete(servicio)
    db.commit()

    return servicio
