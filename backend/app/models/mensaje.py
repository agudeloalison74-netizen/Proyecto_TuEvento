from sqlalchemy import Column, DateTime, ForeignKey, Integer, Text, String

from app.config.database import Base


class Mensaje(Base):
    __tablename__ = "mensaje"

    id_mensaje = Column(Integer, primary_key=True)
    id_remitente = Column(
        Integer,
        ForeignKey("usuario.id_usuario"),
        nullable=False
    )
    id_destinatario = Column(
        Integer,
        ForeignKey("usuario.id_usuario"),
        nullable=False
    )
    id_empresa = Column(
        String,
        ForeignKey("empresa.id_empresa"),
        nullable=True
    )
    contenido = Column(Text, nullable=False)
    creado_en = Column(DateTime, nullable=False)
