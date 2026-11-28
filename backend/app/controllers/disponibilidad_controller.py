from sqlalchemy.orm import Session
from datetime import datetime, timezone

from app.models.disponibilidad import Disponibilidad
from app.models.servicio import Servicio
from app.models.reserva import Reserva

from app.schemas.disponibilidad_schema import DisponibilidadCreate


def obtener_disponibilidades(db: Session):

    return db.query(Disponibilidad).all()


def obtener_disponibilidad(
    db: Session,
    id_disponibilidad: int
):

    return db.query(Disponibilidad).filter(
        Disponibilidad.id_disponibilidad == id_disponibilidad
    ).first()


def crear_disponibilidad(
    db: Session,
    disponibilidad: DisponibilidadCreate
):
    estado_normalizado = disponibilidad.estado.strip().upper()
    if estado_normalizado not in {"DISPONIBLE", "OCUPADO"}:
        return None, "Estado de disponibilidad no válido"
    disponibilidad.estado = estado_normalizado
    ahora = datetime.now(timezone.utc).replace(tzinfo=None)
    if disponibilidad.fecha_hora.date() <= ahora.date():
        return None, (
            "La disponibilidad debe registrarse "
            "para una fecha posterior al día actual"
        )

    if disponibilidad.id_servicio is not None:

        servicio = db.query(Servicio).filter(
            Servicio.id_servicio == disponibilidad.id_servicio
        ).first()

        if not servicio:

            return None, "El servicio indicado no existe"

        duplicada = db.query(Disponibilidad).filter(
            Disponibilidad.id_servicio == disponibilidad.id_servicio,
            Disponibilidad.fecha_hora == disponibilidad.fecha_hora
        ).first()
        if duplicada:
            return None, "Ya existe disponibilidad para esa fecha y hora"

    nueva_disponibilidad = Disponibilidad(
        fecha_hora=disponibilidad.fecha_hora,
        estado=disponibilidad.estado,
        id_servicio=disponibilidad.id_servicio
    )

    db.add(nueva_disponibilidad)
    db.commit()
    db.refresh(nueva_disponibilidad)

    return nueva_disponibilidad, None


def eliminar_disponibilidad(
    db: Session,
    id_disponibilidad: int
):
    disponibilidad = (
        db.query(Disponibilidad)
        .filter(
            Disponibilidad.id_disponibilidad
            == id_disponibilidad
        )
        .first()
    )

    if not disponibilidad:
        return None

    if disponibilidad.id_servicio is not None:
        reserva_aceptada = db.query(Reserva).filter(
            Reserva.id_servicio == disponibilidad.id_servicio,
            Reserva.fecha_hora == disponibilidad.fecha_hora,
            Reserva.estado == "ACEPTADA"
        ).first()
        if reserva_aceptada:
            return "BLOQUEADA"

    db.delete(disponibilidad)
    db.commit()

    return disponibilidad
