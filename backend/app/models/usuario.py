from sqlalchemy import Column, Integer, String, DateTime

from app.config.database import Base


class Usuario(Base):

    __tablename__ = "usuario"

    id_usuario = Column(
        Integer,
        primary_key=True,
        nullable=False
    )

    nombre_usuario = Column(
        String,
        nullable=False
    )

    apellido_usuario = Column(
        String,
        nullable=False
    )

    correo_usuario = Column(
        String,
        nullable=False
    )

    telefono_usuario = Column(
        String,
        nullable=False
    )

    contrasena_usuario = Column(
        String,
        nullable=True
    )

    rol = Column(
        String,
        nullable=False
    )

    estado = Column(
        String(30),
        nullable=False,
        default="ACTIVA"
    )

    intentos_login = Column(
        Integer,
        nullable=False,
        default=0
    )

    bloqueado_hasta = Column(
        DateTime,
        nullable=True
    )

    version_sesion = Column(
        Integer,
        nullable=False,
        default=1
    )
