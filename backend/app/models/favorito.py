from sqlalchemy import Column, ForeignKey, Integer, String

from app.config.database import Base


class Favorito(Base):
    __tablename__ = "favorito"

    id_favorito = Column(Integer, primary_key=True)
    id_usuario = Column(
        Integer,
        ForeignKey("usuario.id_usuario"),
        nullable=False
    )
    id_empresa = Column(
        String,
        ForeignKey("empresa.id_empresa"),
        nullable=False
    )
