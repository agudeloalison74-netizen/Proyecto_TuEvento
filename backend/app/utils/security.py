from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Depends, HTTPException, status
import bcrypt

from datetime import datetime, timedelta, timezone

from jose import jwt
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.models.usuario import Usuario
from app.models.empresa import Empresa
from app.models.permiso import Permiso

from app.config.settings import SECRET_KEY


# =========================================================
# CONFIGURACIÓN JWT
# =========================================================

ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_MINUTES = 60

BCRYPT_COST = 12


# =========================================================
# MANEJO DE CONTRASEÑA
# =========================================================

def hash_password(password: str) -> str:
    password_bytes = password.encode("utf-8")
    return bcrypt.hashpw(
        password_bytes,
        bcrypt.gensalt(rounds=BCRYPT_COST)
    ).decode("utf-8")


# =========================================================
# VERIFICAR CONTRASEÑA
# =========================================================

def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    if not hashed_password.startswith(("$2a$", "$2b$", "$2y$")):
        return False

    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8")
        )
    except (TypeError, ValueError):
        return False


def password_needs_rehash(hashed_password: str) -> bool:
    if not hashed_password.startswith("$2"):
        return True

    try:
        parts = hashed_password.split("$")
        if len(parts) < 3:
            return True
        return int(parts[2]) < BCRYPT_COST
    except (TypeError, ValueError):
        return True


# =========================================================
# CREAR TOKEN JWT
# =========================================================

def create_access_token(
    data: dict,
    expires_delta: timedelta | None = None
):

    to_encode = data.copy()

    if expires_delta:

        expire = (
            datetime.now(timezone.utc)
            + expires_delta
        )

    else:

        expire = (
            datetime.now(timezone.utc)
            + timedelta(
                minutes=ACCESS_TOKEN_EXPIRE_MINUTES
            )
        )

    to_encode.update(
        {
            "exp": expire
        }
    )

    encoded_jwt = jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return encoded_jwt


# =========================================================
# DECODIFICAR TOKEN
# =========================================================

def decode_access_token(
    token: str
):

    return jwt.decode(
        token,
        SECRET_KEY,
        algorithms=[ALGORITHM]
    )


security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):

    token = credentials.credentials

    try:
        payload = decode_access_token(token)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado"
        )

    user_id = payload.get("sub")
    try:
        usuario = db.query(Usuario).filter(
            Usuario.id_usuario == int(user_id)
        ).first()
    except (TypeError, ValueError):
        usuario = None

    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado"
        )

    estado = (usuario.estado or "ACTIVA").upper()
    if estado in {"BLOQUEADA", "SUSPENDIDA"}:
        if usuario.bloqueado_hasta is not None:
            if (
                usuario.bloqueado_hasta
                > datetime.now(timezone.utc).replace(tzinfo=None)
            ):
                raise HTTPException(
                    status_code=status.HTTP_423_LOCKED,
                    detail="La cuenta está bloqueada temporalmente."
                )
        else:
            raise HTTPException(
                status_code=status.HTTP_423_LOCKED,
                detail="La cuenta está bloqueada temporalmente."
            )

    if usuario.rol.lower() == "empresa":
        empresa = db.query(Empresa).filter(
            Empresa.id_usuario == usuario.id_usuario
        ).first()
        if empresa and (
            empresa.estado or "ACTIVA"
        ).upper() in {"SUSPENDIDA", "BLOQUEADA"}:
            raise HTTPException(
                status_code=status.HTTP_423_LOCKED,
                detail="La cuenta empresarial está suspendida."
            )

    return payload


def get_admin_user(
    usuario_actual: dict = Depends(get_current_user)
):
    if usuario_actual.get("rol", "").lower() not in {
        "admin",
        "administrador"
    }:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Esta acción es exclusiva para administradores."
        )

    return usuario_actual


def get_cliente_user(
    usuario_actual: dict = Depends(get_current_user)
):
    if usuario_actual.get("rol", "").lower() != "cliente":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Esta acción es exclusiva para cuentas de cliente."
        )

    return usuario_actual


def get_empresa_user(
    usuario_actual: dict = Depends(get_current_user)
):
    if usuario_actual.get("rol", "").lower() != "empresa":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Esta acción es exclusiva para cuentas empresariales."
        )

    return usuario_actual


def require_permission(codigo: str):
    def dependencia(
        usuario_actual: dict = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        rol = (usuario_actual.get("rol") or "").lower()
        if rol in {"admin", "administrador"}:
            return usuario_actual
        permiso = db.query(Permiso).filter(
            Permiso.rol == rol,
            Permiso.codigo == codigo
        ).first()
        if not permiso:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tienes permiso para realizar esta acción."
            )
        return usuario_actual

    return dependencia
