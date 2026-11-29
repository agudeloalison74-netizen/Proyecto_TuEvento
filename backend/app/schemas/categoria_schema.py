from pydantic import BaseModel, ConfigDict, Field, field_validator


class CategoriaBase(BaseModel):
    nombre_categoria: str = Field(min_length=1, max_length=100)
    descripcion_categoria: str | None = None

    @field_validator("nombre_categoria")
    @classmethod
    def validar_nombre_no_vacio(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("El nombre de la categoría es obligatorio.")
        return value


class CategoriaCreate(CategoriaBase):
    pass


class CategoriaResponse(CategoriaBase):
    id_categoria: int

    model_config = ConfigDict(from_attributes=True)
