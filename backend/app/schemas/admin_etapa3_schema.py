from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ModeracionUpdate(BaseModel):
    estado: str = Field(pattern="^(PENDIENTE|APROBADO|RECHAZADO)$")
    motivo: str | None = None


class SuscripcionAdminUpdate(BaseModel):
    estado: str = Field(pattern="^(ACTIVA|PENDIENTE|VENCIDA|SUSPENDIDA)$")
    fecha_inicio: date | None = None
    fecha_vencimiento: date | None = None
    precio_mensual: Decimal = Field(default=Decimal("0"), ge=0)
    plan: str = "MENSUAL"


class PagoCreate(BaseModel):
    id_empresa: str
    monto: Decimal = Field(gt=0)
    proveedor: str | None = None
    referencia_externa: str | None = None


class PagoResponse(BaseModel):
    id_pago: int
    id_empresa: str
    monto: Decimal
    estado: str
    proveedor: str | None = None
    referencia_externa: str | None = None
    creado_en: datetime
    model_config = ConfigDict(from_attributes=True)
