from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.config.database import get_db

from pydantic import BaseModel, EmailStr

from app.controllers.usuario_controller import (
    obtener_usuarios,
    obtener_usuario,
    crear_usuario,
    registrar_usuario as registrar_usuario_controller,
    autenticar_usuario,
    eliminar_usuario,
    solicitar_recuperacion_contrasena,
    verificar_codigo_recuperacion,
    cambiar_contrasena,
    actualizar_perfil_usuario,
    restablecer_contrasena,
    restablecer_contrasena_administrador,
    actualizar_estado_usuario
)

from app.schemas.usuario_schema import (
    UsuarioCreate,
    UsuarioResponse,
    UsuarioPerfilUpdate,
    UsuarioEstadoUpdate
)

from app.schemas.auth_schema import (
    RegistroRequest,
    LoginRequest,
    TokenResponse,
    RecuperarContrasenaRequest,
    CambioContrasenaRequest,
    RestablecerContrasenaRequest
)

from app.utils.security import get_admin_user, get_current_user
from app.models.usuario import Usuario
from app.utils.auditoria import registrar_auditoria
from app.utils.rate_limit import limitar


# =========================================================
# ROUTER
# =========================================================

router = APIRouter(
    prefix="/usuarios",
    tags=["Usuarios"]
)


class VerificarCodigoRequest(BaseModel):
    correo_usuario: EmailStr
    codigo: str


@router.post(
    "/auth/verificar-codigo",
    dependencies=[Depends(limitar("verificar_codigo", 10, 600))]
)
def verificar_codigo_route(
    datos: VerificarCodigoRequest,
    db: Session = Depends(get_db)
):
    return verificar_codigo_recuperacion(db, str(datos.correo_usuario), datos.codigo)


# =========================================================
# LISTAR USUARIOS
# =========================================================

@router.get(
    "/",
    response_model=list[UsuarioResponse]
)
def listar_usuarios(
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):

    return obtener_usuarios(db)


# =========================================================
# BUSCAR USUARIO
# =========================================================

@router.get(
    "/me",
    response_model=UsuarioResponse
)
def obtener_mi_perfil(
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_current_user)
):
    try:
        id_usuario = int(usuario_actual["sub"])
    except (KeyError, TypeError, ValueError) as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="La sesión no identifica una cuenta válida."
        ) from error

    usuario = obtener_usuario(db, id_usuario)
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado"
        )

    return usuario


@router.put(
    "/me",
    response_model=UsuarioResponse
)
def actualizar_mi_perfil(
    datos: UsuarioPerfilUpdate,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_current_user)
):
    try:
        id_usuario = int(usuario_actual["sub"])
    except (KeyError, TypeError, ValueError) as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="La sesión no identifica una cuenta válida."
        ) from error

    return actualizar_perfil_usuario(db, id_usuario, datos)


@router.put(
    "/{id_usuario}",
    response_model=UsuarioResponse
)
def actualizar_usuario(
    id_usuario: int,
    datos: UsuarioPerfilUpdate,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):
    return actualizar_perfil_usuario(db, id_usuario, datos)


@router.patch(
    "/{id_usuario}/estado",
    response_model=UsuarioResponse
)
def actualizar_estado_usuario_route(
    id_usuario: int,
    datos: UsuarioEstadoUpdate,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):
    usuario, error = actualizar_estado_usuario(
        db,
        id_usuario,
        datos.estado
    )
    if not usuario:
        raise HTTPException(status_code=400, detail=error)

    registrar_auditoria(
        db,
        int(usuario_actual["sub"]),
        "CAMBIAR_ESTADO_USUARIO",
        f"usuario/{id_usuario}",
        datos.estado
    )
    return usuario


@router.post(
    "/auth/restablecer-contrasena",
    dependencies=[Depends(limitar("restablecer", 10, 600))]
)
def restablecer_contrasena_route(
    datos: RestablecerContrasenaRequest,
    db: Session = Depends(get_db)
):
    return restablecer_contrasena(db, datos)


@router.post(
    "/{id_usuario}/restablecer-contrasena",
    status_code=200
)
def restablecer_contrasena_usuario_administrador(
    id_usuario: int,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):
    usuario, error = restablecer_contrasena_administrador(
        db,
        id_usuario
    )
    if not usuario:
        raise HTTPException(status_code=404, detail=error)
    if error:
        raise HTTPException(
            status_code=503,
            detail="La contraseña se restableció, pero el correo no está configurado."
        )
    return {"mensaje": "Se envió una contraseña temporal al usuario."}


@router.get(
    "/{id_usuario}",
    response_model=UsuarioResponse
)
def buscar_usuario(
    id_usuario: int,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_current_user)
):
    rol = (usuario_actual.get("rol") or "").lower()
    if (
        rol not in {"admin", "administrador"}
        and str(usuario_actual.get("sub")) != str(id_usuario)
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para consultar esta cuenta."
        )

    usuario = obtener_usuario(
        db,
        id_usuario
    )

    if not usuario:

        raise HTTPException(
            status_code=404,
            detail="Usuario no encontrado"
        )

    return usuario


# =========================================================
# CREAR USUARIO
# =========================================================

@router.post(
    "/",
    response_model=UsuarioResponse,
    status_code=201
)
def crear_usuario_endpoint(
    usuario: UsuarioCreate,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):

    nuevo_usuario = crear_usuario(
        db,
        usuario
    )

    if nuevo_usuario is None:

        raise HTTPException(
            status_code=400,
            detail="El correo ya está registrado"
        )

    return nuevo_usuario


# =========================================================
# REGISTRO
# =========================================================

@router.post(
    "/auth/registro",
    response_model=UsuarioResponse,
    status_code=201,
    dependencies=[Depends(limitar("registro", 10, 600))]
)
def registro(

    datos: RegistroRequest,

    db: Session = Depends(get_db)

):

    return registrar_usuario_controller(
        db,
        datos
    )


# =========================================================
# LOGIN
# =========================================================

@router.post(
    "/auth/login",
    response_model=TokenResponse,
    dependencies=[Depends(limitar("login", 10, 60))]
)
def login(

    datos: LoginRequest,

    db: Session = Depends(get_db)

):

    return autenticar_usuario(
        db,
        datos
    )


@router.post(
    "/auth/recuperar-contrasena",
    dependencies=[Depends(limitar("recuperar", 5, 600))]
)
def recuperar_contrasena(
    datos: RecuperarContrasenaRequest,
    db: Session = Depends(get_db)
):
    return solicitar_recuperacion_contrasena(db, datos)


@router.put("/me/contrasena")
def actualizar_contrasena(
    datos: CambioContrasenaRequest,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_current_user)
):
    try:
        id_usuario = int(usuario_actual["sub"])
    except (KeyError, TypeError, ValueError) as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="La sesión no identifica una cuenta válida."
        ) from error

    return cambiar_contrasena(db, id_usuario, datos)


@router.delete(
    "/{id_usuario}",
    status_code=204
)
def eliminar_usuario_route(
    id_usuario: int,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):
    if str(usuario_actual.get("sub")) == str(id_usuario):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No puedes eliminar tu propia cuenta de administrador."
        )

    objetivo = db.query(Usuario).filter(
        Usuario.id_usuario == id_usuario
    ).first()
    if objetivo and objetivo.rol.lower() in {"admin", "administrador"}:
        administradores_activos = db.query(Usuario).filter(
            (Usuario.rol.ilike("admin"))
            | (Usuario.rol.ilike("administrador")),
            Usuario.estado == "ACTIVA",
            Usuario.id_usuario != id_usuario
        ).count()
        if administradores_activos == 0:
            raise HTTPException(
                status_code=400,
                detail="No puedes eliminar al último administrador"
            )

    usuario = eliminar_usuario(
        db,
        id_usuario
    )

    if not usuario:
        raise HTTPException(
            status_code=404,
            detail="Usuario no encontrado"
        )

    registrar_auditoria(
        db,
        int(usuario_actual["sub"]),
        "ELIMINAR_USUARIO",
        f"usuario/{id_usuario}"
    )
