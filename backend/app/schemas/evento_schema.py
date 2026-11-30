from pydantic import BaseModel, ConfigDict
from pydantic import Field

from app.schemas.servicio_schema import ServicioResponse

class EventoBase(BaseModel):
    nombre_evento: str
    descripcion_evento: str | None = None
    id_empresa: str
    id_categoria: int


class EventoCreate(EventoBase):
    id_servicios: list[int] = Field(default_factory=list)


class EventoResponse(EventoBase):
    id_evento: int

    model_config = ConfigDict(from_attributes=True)


class EventoConServiciosResponse(EventoResponse):
    servicios: list[ServicioResponse] = Field(default_factory=list)


class EventoServiciosUpdate(BaseModel):
    id_servicios: list[int] = Field(min_length=1)
