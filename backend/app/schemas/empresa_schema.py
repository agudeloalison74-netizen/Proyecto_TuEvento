from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.schemas.servicio_schema import ServicioResponse


class EmpresaBase(BaseModel):

    id_empresa: str
    nombre_empresa: str
    descripcion_empresa: str | None = None
    contacto_empresa: str | None = None
    direccion_empresa: str | None = None
    id_ciudad: int
    id_usuario: int


class EmpresaCreate(EmpresaBase):
    pass


class RegistroEmpresaRequest(BaseModel):
    id_empresa: str = Field(min_length=1)
    nombre_empresa: str = Field(min_length=1)
    descripcion_empresa: str | None = None
    contacto_empresa: str = Field(min_length=1)
    direccion_empresa: str | None = None
    id_ciudad: int
    correo_usuario: EmailStr
    contrasena_usuario: str = Field(min_length=8)


class EmpresaUpdate(BaseModel):
    nombre_empresa: str
    descripcion_empresa: str | None = None
    contacto_empresa: str | None = None
    direccion_empresa: str | None = None
    id_ciudad: int


class EmpresaResponse(EmpresaBase):
    estado: str = "ACTIVA"
    aprobada: bool = True
    logo_url: str | None = None

    model_config = ConfigDict(
        from_attributes=True
    )


class EmpresaServiciosResponse(BaseModel):

    empresa: EmpresaResponse
    servicios: list[ServicioResponse]


class EmpresaEstadoUpdate(BaseModel):
    estado: str
