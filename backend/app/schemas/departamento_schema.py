from pydantic import BaseModel, ConfigDict, field_validator


class DepartamentoBase(BaseModel):
    nombre_departamento: str

    @field_validator("nombre_departamento")
    @classmethod
    def nombre_no_vacio(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("El nombre del departamento es obligatorio.")
        return value


class DepartamentoCreate(DepartamentoBase):
    pass


class DepartamentoResponse(DepartamentoBase):
    id_departamento: int

    model_config = ConfigDict(from_attributes=True)
