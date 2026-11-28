from sqlalchemy import Column, DateTime, ForeignKey, Integer, Numeric, String

from app.config.database import Base


class Pago(Base):
    __tablename__ = "pago"

    id_pago = Column(Integer, primary_key=True)
    id_empresa = Column(
        String,
        ForeignKey("empresa.id_empresa"),
        nullable=False
    )
    monto = Column(Numeric(12, 2), nullable=False)
    estado = Column(String(30), nullable=False, default="PENDIENTE")
    proveedor = Column(String(50), nullable=True)
    referencia_externa = Column(String(150), nullable=True)
    creado_en = Column(DateTime, nullable=False)
