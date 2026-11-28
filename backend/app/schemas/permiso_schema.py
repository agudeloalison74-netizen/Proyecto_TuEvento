from pydantic import BaseModel, ConfigDict, Field


class PermisoCreate(BaseModel):
    rol: str = Field(pattern="^(cliente|empresa|administrador|admin)$")
    codigo: str = Field(min_length=1, max_length=100)


class PermisoResponse(BaseModel):
    id_permiso: int
    rol: str
    codigo: str
    model_config = ConfigDict(from_attributes=True)
