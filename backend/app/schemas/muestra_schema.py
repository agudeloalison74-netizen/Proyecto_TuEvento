from datetime import datetime

from pydantic import BaseModel, ConfigDict


class MuestraBase(BaseModel):
    descripcion_muestra: str | None = None
    url: str | None = None
    id_servicio: int
    id_evento: int | None = None


class MuestraCreate(MuestraBase):
    pass


class MuestraResponse(MuestraBase):
    id_muestra: int
    estado_moderacion: str
    motivo_rechazo: str | None = None
    creado_en: datetime

    model_config = ConfigDict(from_attributes=True)
