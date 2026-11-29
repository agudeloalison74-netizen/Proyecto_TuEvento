from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ReservaBase(BaseModel):
    id_usuario: int
    id_servicio: int
    fecha_hora: datetime
    estado: str
    precio_total: Decimal
    tipo_evento: str | None = None
    cantidad_personas: int | None = Field(default=None, ge=1)
    mensaje: str | None = None

    @field_validator("fecha_hora")
    @classmethod
    def fecha_hora_futura(cls, value: datetime) -> datetime:
        ahora = datetime.now(value.tzinfo) if value.tzinfo else datetime.now()
        if value <= ahora:
            raise ValueError("La fecha y hora del evento deben ser futuras.")
        return value


class ReservaCreate(ReservaBase):
    estado: Literal["PENDIENTE"] = "PENDIENTE"


class ReservaEstadoUpdate(BaseModel):
    estado: Literal["ACEPTADA", "RECHAZADA", "FINALIZADA"]


class ReservaResponse(ReservaBase):
    id_reserva: int

    model_config = ConfigDict(from_attributes=True)


class ReservaDetalleResponse(ReservaResponse):
    nombre_servicio: str
    descripcion_servicio: str
    nombre_empresa: str
    id_resena: int | None = None
    calificacion: int | None = None
    nombre_cliente: str | None = None
    correo_cliente: str | None = None


class ReservaEventoCreate(BaseModel):
    id_usuario: int
    id_servicios: list[int] = Field(min_length=1)
    fecha_hora: datetime
    tipo_evento: str | None = None
    cantidad_personas: int | None = Field(default=None, ge=1)
    mensaje: str | None = None

    @field_validator("fecha_hora")
    @classmethod
    def fecha_hora_futura(cls, value: datetime) -> datetime:
        ahora = datetime.now(value.tzinfo) if value.tzinfo else datetime.now()
        if value <= ahora:
            raise ValueError("La fecha y hora del evento deben ser futuras.")
        return value
