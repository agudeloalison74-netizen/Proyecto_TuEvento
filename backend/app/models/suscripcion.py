from sqlalchemy import Column, Date, ForeignKey, Integer, String, Numeric

from app.config.database import Base


class Suscripcion(Base):
    __tablename__ = "suscripcion"

    id_suscripcion = Column(Integer, primary_key=True)
    id_empresa = Column(
        String,
        ForeignKey("empresa.id_empresa"),
        nullable=False,
        unique=True
    )
    estado = Column(String(30), nullable=False, default="PENDIENTE")
    fecha_inicio = Column(Date, nullable=True)
    fecha_vencimiento = Column(Date, nullable=True)
    plan = Column(String(50), nullable=False, default="MENSUAL")
    precio_mensual = Column(Numeric(12, 2), nullable=False, default=0)
