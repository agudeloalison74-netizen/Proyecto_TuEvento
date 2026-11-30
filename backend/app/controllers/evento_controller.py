from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.models.evento import Evento
from app.models.empresa import Empresa
from app.models.categoria import Categoria
from app.models.servicio import Servicio
from app.models.servicio_evento import ServicioEvento

from app.schemas.evento_schema import EventoCreate, EventoServiciosUpdate


def obtener_eventos(db: Session):

    return db.query(Evento).all()


def obtener_eventos_empresa(
    db: Session,
    id_empresa: str
):
    return db.query(Evento).filter(
        Evento.id_empresa == id_empresa
    ).all()


def obtener_eventos_con_servicios(
    db: Session,
    eventos: list[Evento]
) -> list[dict]:
    if not eventos:
        return []

    ids_eventos = [evento.id_evento for evento in eventos]
    relaciones = (
        db.query(ServicioEvento.id_evento, Servicio)
        .join(Servicio, Servicio.id_servicio == ServicioEvento.id_servicio)
        .join(Evento, Evento.id_evento == ServicioEvento.id_evento)
        .filter(
            ServicioEvento.id_evento.in_(ids_eventos),
            Servicio.id_empresa == Evento.id_empresa
        )
        .all()
    )
    servicios_por_evento: dict[int, list[Servicio]] = {}
    for id_evento, servicio in relaciones:
        servicios_por_evento.setdefault(id_evento, []).append(servicio)

    return [
        {
            "id_evento": evento.id_evento,
            "nombre_evento": evento.nombre_evento,
            "descripcion_evento": evento.descripcion_evento,
            "id_empresa": evento.id_empresa,
            "id_categoria": evento.id_categoria,
            "servicios": servicios_por_evento.get(evento.id_evento, [])
        }
        for evento in eventos
    ]


def obtener_evento(
    db: Session,
    id_evento: int
):

    return db.query(Evento).filter(
        Evento.id_evento == id_evento
    ).first()


def crear_evento(
    db: Session,
    evento: EventoCreate
):

    empresa = db.query(Empresa).filter(
        Empresa.id_empresa == evento.id_empresa
    ).first()

    if not empresa:
        return None, "La empresa indicada no existe"

    categoria = db.query(Categoria).filter(
        Categoria.id_categoria == evento.id_categoria
    ).first()

    if not categoria:
        return None, "La categoría indicada no existe"

    ids_servicios = list(dict.fromkeys(evento.id_servicios))
    servicios = (
        db.query(Servicio)
        .filter(Servicio.id_servicio.in_(ids_servicios))
        .all()
        if ids_servicios
        else []
    )
    if len(servicios) != len(ids_servicios):
        return None, "Uno o más servicios indicados no existen"
    if any(servicio.id_empresa != evento.id_empresa for servicio in servicios):
        return None, "Los servicios del evento deben pertenecer a la misma empresa"

    nuevo_evento = Evento(
        nombre_evento=evento.nombre_evento,
        descripcion_evento=evento.descripcion_evento,
        id_empresa=evento.id_empresa,
        id_categoria=evento.id_categoria
    )

    try:
        db.add(nuevo_evento)
        db.flush()
        db.add_all(
            ServicioEvento(
                id_servicio=servicio.id_servicio,
                id_evento=nuevo_evento.id_evento
            )
            for servicio in servicios
        )
        db.commit()
        db.refresh(nuevo_evento)
    except SQLAlchemyError:
        db.rollback()
        raise

    return nuevo_evento, None


def actualizar_servicios_evento(
    db: Session,
    evento: Evento,
    datos: EventoServiciosUpdate
) -> tuple[Evento | None, str | None]:
    ids_servicios = list(dict.fromkeys(datos.id_servicios))
    servicios = (
        db.query(Servicio)
        .filter(Servicio.id_servicio.in_(ids_servicios))
        .all()
    )
    if len(servicios) != len(ids_servicios):
        return None, "Uno o más servicios indicados no existen"
    if any(servicio.id_empresa != evento.id_empresa for servicio in servicios):
        return None, "Los servicios del evento deben pertenecer a la misma empresa"

    try:
        db.query(ServicioEvento).filter(
            ServicioEvento.id_evento == evento.id_evento
        ).delete(synchronize_session=False)
        db.add_all(
            ServicioEvento(
                id_servicio=servicio.id_servicio,
                id_evento=evento.id_evento
            )
            for servicio in servicios
        )
        db.commit()
        db.refresh(evento)
    except SQLAlchemyError:
        db.rollback()
        raise

    return evento, None


def eliminar_evento(
    db: Session,
    id_evento: int
):
    evento = (
        db.query(Evento)
        .filter(
            Evento.id_evento == id_evento
        )
        .first()
    )

    if not evento:
        return None

    db.delete(evento)
    db.commit()

    return evento
