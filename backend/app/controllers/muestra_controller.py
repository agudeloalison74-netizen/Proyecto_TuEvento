from sqlalchemy.orm import Session

from app.models.empresa import Empresa
from app.models.muestra import Muestra
from app.models.servicio import Servicio

from app.schemas.muestra_schema import MuestraCreate


def obtener_muestras(db: Session):

    return db.query(Muestra).filter(
        Muestra.estado_moderacion == "APROBADO"
    ).all()


def obtener_muestras_empresa(
    db: Session,
    id_usuario: int
):
    return (
        db.query(Muestra)
        .join(Servicio, Muestra.id_servicio == Servicio.id_servicio)
        .join(Empresa, Servicio.id_empresa == Empresa.id_empresa)
        .filter(Empresa.id_usuario == id_usuario)
        .all()
    )


def obtener_muestra(
    db: Session,
    id_muestra: int
):

    return db.query(Muestra).filter(
        Muestra.id_muestra == id_muestra,
        Muestra.estado_moderacion == "APROBADO"
    ).first()


def crear_muestra(
    db: Session,
    muestra: MuestraCreate
):

    servicio = db.query(Servicio).filter(
        Servicio.id_servicio == muestra.id_servicio
    ).first()

    if not servicio:

        return None, "El servicio indicado no existe"

    nueva_muestra = Muestra(
        descripcion_muestra=muestra.descripcion_muestra,
        url=muestra.url,
        id_servicio=muestra.id_servicio,
        id_evento=muestra.id_evento
    )

    db.add(nueva_muestra)
    db.commit()
    db.refresh(nueva_muestra)

    return nueva_muestra, None


def eliminar_muestra(
    db: Session,
    id_muestra: int,
    id_usuario: int
):
    muestra = (
        db.query(Muestra)
        .join(Servicio, Muestra.id_servicio == Servicio.id_servicio)
        .join(Empresa, Servicio.id_empresa == Empresa.id_empresa)
        .filter(
            Muestra.id_muestra == id_muestra,
            Empresa.id_usuario == id_usuario
        )
        .first()
    )

    if not muestra:
        return None

    db.delete(muestra)
    db.commit()

    return muestra
