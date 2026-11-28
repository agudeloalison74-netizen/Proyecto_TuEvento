from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class FavoritoResponse(BaseModel):
    id_favorito: int
    id_empresa: str
    model_config = ConfigDict(from_attributes=True)


class NotificacionResponse(BaseModel):
    id_notificacion: int
    titulo: str
    mensaje: str
    leida: bool
    creada_en: datetime
    model_config = ConfigDict(from_attributes=True)


class MensajeCreate(BaseModel):
    id_destinatario: int | None = None
    id_empresa: str | None = None
    contenido: str = Field(min_length=1, max_length=2000)


class MensajeResponse(BaseModel):
    id_mensaje: int
    id_remitente: int
    id_destinatario: int
    id_empresa: str | None = None
    contenido: str
    creado_en: datetime
    model_config = ConfigDict(from_attributes=True)


class SuscripcionResponse(BaseModel):
    id_suscripcion: int
    id_empresa: str
    estado: str
    fecha_inicio: date | None = None
    fecha_vencimiento: date | None = None
    model_config = ConfigDict(from_attributes=True)
