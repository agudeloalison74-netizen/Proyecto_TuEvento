from pydantic import BaseModel, ConfigDict, field_validator


class CiudadBase(BaseModel):
    nombre_ciudad: str
    id_departamento: int

    @field_validator("nombre_ciudad")
    @classmethod
    def nombre_no_vacio(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("El nombre de la ciudad es obligatorio.")
        return value


class CiudadCreate(CiudadBase):
    pass


class CiudadResponse(CiudadBase):
    id_ciudad: int

    model_config = ConfigDict(from_attributes=True)
