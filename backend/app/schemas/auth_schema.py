from typing import Literal

from pydantic import BaseModel, EmailStr, Field


# =========================================================
# REGISTRO
# =========================================================

class RegistroRequest(BaseModel):

    nombre_usuario: str

    apellido_usuario: str

    correo_usuario: EmailStr

    telefono_usuario: str

    contrasena_usuario: str = Field(min_length=8)

    rol: Literal["cliente", "Cliente"] = "cliente"


# =========================================================
# LOGIN
# =========================================================

class LoginRequest(BaseModel):

    correo_usuario: EmailStr

    contrasena_usuario: str


class RecuperarContrasenaRequest(BaseModel):

    correo_usuario: EmailStr


class RestablecerContrasenaRequest(BaseModel):
    correo_usuario: EmailStr
    codigo: str = Field(pattern=r"^\d{6}$")
    contrasena_nueva: str = Field(min_length=8)


class CambioContrasenaRequest(BaseModel):

    contrasena_actual: str

    contrasena_nueva: str = Field(min_length=8)


# =========================================================
# RESPUESTA LOGIN
# =========================================================

class TokenResponse(BaseModel):

    access_token: str

    token_type: str


# =========================================================
# RESPUESTA USUARIO AUTENTICADO
# =========================================================

class UsuarioAuthResponse(BaseModel):

    id_usuario: int

    nombre_usuario: str

    apellido_usuario: str

    correo_usuario: EmailStr

    telefono_usuario: str

    rol: str
