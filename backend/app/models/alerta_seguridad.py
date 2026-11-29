from sqlalchemy import Column, DateTime, Integer, String

from app.config.database import Base


class AlertaSeguridad(Base):
    __tablename__ = "alerta_seguridad"

    id_alerta = Column(Integer, primary_key=True)
    tipo = Column(String(100), nullable=False)
    descripcion = Column(String(500), nullable=False)
    usuario = Column(String(200), nullable=True)
    fecha_hora = Column(DateTime, nullable=False)
