from sqlalchemy import Column, Integer, String, UniqueConstraint

from app.config.database import Base


class Permiso(Base):
    __tablename__ = "permiso"
    __table_args__ = (
        UniqueConstraint("rol", "codigo", name="uq_permiso_rol_codigo"),
    )

    id_permiso = Column(Integer, primary_key=True)
    rol = Column(String(30), nullable=False)
    codigo = Column(String(100), nullable=False)
