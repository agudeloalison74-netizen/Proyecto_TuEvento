from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    func
)

from app.config.database import Base


class Muestra(Base):

    __tablename__ = "muestra"

    id_muestra = Column(
        Integer,
        primary_key=True,
        nullable=False
    )

    descripcion_muestra = Column(
        Text,
        nullable=True
    )

    url = Column(
        String,
        nullable=True
    )

    id_servicio = Column(
        Integer,
        ForeignKey("servicio.id_servicio"),
        nullable=False
    )

    id_evento = Column(
        Integer,
        ForeignKey("evento.id_evento", ondelete="SET NULL"),
        nullable=True
    )

    estado_moderacion = Column(
        String(30),
        nullable=False,
        default="PENDIENTE"
    )

    motivo_rechazo = Column(
        Text,
        nullable=True
    )

    creado_en = Column(
        DateTime,
        nullable=False,
        server_default=func.now()
    )
