from sqlalchemy import Column, DateTime, Integer, String

from app.config.database import Base


class BitacoraAuditoria(Base):
    __tablename__ = "bitacora_auditoria"

    id_auditoria = Column(Integer, primary_key=True)
    id_administrador = Column(Integer, nullable=False)
    accion = Column(String(100), nullable=False)
    recurso = Column(String(200), nullable=False)
    detalle = Column(String(500), nullable=True)
    fecha_hora = Column(DateTime, nullable=False)
