from sqlalchemy import Boolean, Column, String, Text, Integer, ForeignKey, DateTime

from app.config.database import Base


class Empresa(Base):

    __tablename__ = "empresa"

    id_empresa = Column(
        String,
        primary_key=True
    )

    nombre_empresa = Column(
        String,
        nullable=False
    )

    descripcion_empresa = Column(
        Text,
        nullable=True
    )

    contacto_empresa = Column(
        String,
        nullable=True
    )

    direccion_empresa = Column(
        String,
        nullable=True
    )

    logo_filename = Column(
        String(100),
        nullable=True
    )

    id_ciudad = Column(
        Integer,
        ForeignKey("ciudad.id_ciudad"),
        nullable=False
    )

    id_usuario = Column(
        Integer,
        ForeignKey("usuario.id_usuario"),
        nullable=False
    )

    estado = Column(
        String(30),
        nullable=False,
        default="ACTIVA"
    )

    suspendida_hasta = Column(
        DateTime,
        nullable=True
    )

    aprobada = Column(Boolean, nullable=False, default=True)

    @property
    def logo_url(self) -> str | None:
        if not self.logo_filename:
            return None
        return f"/api/v1/empresas/{self.id_empresa}/logo"
