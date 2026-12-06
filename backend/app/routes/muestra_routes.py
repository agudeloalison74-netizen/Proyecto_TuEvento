import logging
import os
import re
import uuid
from pathlib import Path

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile
)
from fastapi.responses import FileResponse, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.utils.security import get_current_user, get_empresa_user
from app.models.empresa import Empresa
from app.models.evento import Evento
from app.models.muestra import Muestra
from app.models.servicio import Servicio
from app.utils.object_storage import (
    StorageError,
    delete_object,
    download_object,
    storage_configured,
    upload_object,
)

from app.controllers.muestra_controller import (
    obtener_muestras,
    obtener_muestras_empresa,
    obtener_muestra,
    crear_muestra,
    eliminar_muestra
)

from app.schemas.muestra_schema import (
    MuestraCreate,
    MuestraResponse
)


router = APIRouter(
    prefix="/muestras",
    tags=["Muestras"]
)

logger = logging.getLogger(__name__)
UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads" / "muestras"
MAX_IMAGE_SIZE = 4 * 1024 * 1024
IMAGE_TYPES = {
    ".jpg": ("image/jpeg", lambda data: data.startswith(b"\xff\xd8\xff")),
    ".jpeg": ("image/jpeg", lambda data: data.startswith(b"\xff\xd8\xff")),
    ".png": ("image/png", lambda data: data.startswith(b"\x89PNG\r\n\x1a\n")),
    ".webp": (
        "image/webp",
        lambda data: (
            len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP"
        )
    )
}
optional_bearer = HTTPBearer(auto_error=False)


def _obtener_servicio_empresa(
    db: Session,
    id_usuario: int,
    id_servicio: int
) -> Servicio:
    empresa = db.query(Empresa).filter(
        Empresa.id_usuario == id_usuario
    ).first()
    servicio = db.query(Servicio).filter(
        Servicio.id_servicio == id_servicio
    ).first()
    if not servicio:
        raise HTTPException(
            status_code=400,
            detail="El servicio indicado no existe"
        )
    if not empresa or servicio.id_empresa != empresa.id_empresa:
        raise HTTPException(
            status_code=403,
            detail="Solo puedes agregar muestras a tus propios servicios"
        )
    return servicio


def _validar_evento_empresa(
    db: Session,
    id_evento: int | None,
    id_empresa: str
) -> None:
    if id_evento is None:
        return
    evento = db.query(Evento).filter(
        Evento.id_evento == id_evento
    ).first()
    if not evento or evento.id_empresa != id_empresa:
        raise HTTPException(
            status_code=400,
            detail="El evento seleccionado no pertenece a tu empresa."
        )


@router.get(
    "/",
    response_model=list[MuestraResponse]
)
def listar_muestras(
    db: Session = Depends(get_db)
):

    return obtener_muestras(db)


@router.get(
    "/mi-empresa",
    response_model=list[MuestraResponse]
)
def listar_muestras_empresa(
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_empresa_user)
):
    try:
        id_usuario = int(usuario_actual["sub"])
    except (KeyError, TypeError, ValueError) as error:
        raise HTTPException(
            status_code=401,
            detail="La sesión no identifica una cuenta válida."
        ) from error

    return obtener_muestras_empresa(db, id_usuario)


@router.get(
    "/{id_muestra}",
    response_model=MuestraResponse
)
def buscar_muestra(
    id_muestra: int,
    db: Session = Depends(get_db)
):

    muestra = obtener_muestra(
        db,
        id_muestra
    )

    if not muestra:

        raise HTTPException(
            status_code=404,
            detail="Muestra no encontrada"
        )

    return muestra


@router.post(
    "/",
    response_model=MuestraResponse,
    status_code=201
)
def registrar_muestra(
    muestra: MuestraCreate,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_empresa_user)
):
    try:
        id_usuario = int(usuario_actual["sub"])
    except (KeyError, TypeError, ValueError) as error:
        raise HTTPException(
            status_code=401,
            detail="La sesión no identifica una cuenta válida."
        ) from error

    servicio = _obtener_servicio_empresa(
        db,
        id_usuario,
        muestra.id_servicio
    )
    _validar_evento_empresa(
        db,
        muestra.id_evento,
        servicio.id_empresa
    )

    nueva_muestra, error = crear_muestra(
        db,
        muestra
    )

    if error:

        raise HTTPException(
            status_code=400,
            detail=error
        )

    return nueva_muestra


@router.post(
    "/upload",
    response_model=MuestraResponse,
    status_code=201
)
async def registrar_muestra_con_imagen(
    id_servicio: int = Form(...),
    descripcion_muestra: str = Form(""),
    id_evento: int | None = Form(None),
    imagen: UploadFile = File(...),
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_empresa_user)
):
    try:
        id_usuario = int(usuario_actual["sub"])
    except (KeyError, TypeError, ValueError) as error:
        raise HTTPException(
            status_code=401,
            detail="La sesión no identifica una cuenta válida."
        ) from error

    servicio = _obtener_servicio_empresa(db, id_usuario, id_servicio)
    _validar_evento_empresa(db, id_evento, servicio.id_empresa)
    extension = Path(imagen.filename or "").suffix.lower()
    tipo_imagen = IMAGE_TYPES.get(extension)
    if not tipo_imagen:
        raise HTTPException(
            status_code=415,
            detail="Solo se permiten imágenes JPG, PNG o WEBP."
        )
    if imagen.content_type and imagen.content_type != tipo_imagen[0]:
        raise HTTPException(
            status_code=415,
            detail="El formato declarado no coincide con la imagen."
        )

    contenido = await imagen.read(MAX_IMAGE_SIZE + 1)
    if len(contenido) > MAX_IMAGE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="La imagen no puede superar los 4 MB."
        )
    if not tipo_imagen[1](contenido):
        raise HTTPException(
            status_code=415,
            detail=(
                "El archivo no contiene una imagen válida "
                "del formato indicado."
            )
        )

    nombre_archivo = f"{uuid.uuid4().hex}{extension}"
    ruta_archivo = UPLOAD_DIR / nombre_archivo
    usa_storage = storage_configured()
    if usa_storage:
        try:
            upload_object(
                f"muestras/{nombre_archivo}", contenido, tipo_imagen[0]
            )
        except StorageError as error:
            logger.exception("No se pudo subir la muestra a Supabase Storage")
            raise HTTPException(
                status_code=502,
                detail="No se pudo guardar la fotografía."
            ) from error
    elif os.getenv("VERCEL"):
        raise HTTPException(
            status_code=503,
            detail="El almacenamiento persistente no está configurado."
        )
    else:
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        with ruta_archivo.open("xb") as archivo:
            archivo.write(contenido)

    nueva_muestra = Muestra(
        descripcion_muestra=descripcion_muestra.strip() or None,
        url=f"/muestras/media/{nombre_archivo}",
        id_servicio=servicio.id_servicio,
        id_evento=id_evento,
        estado_moderacion="PENDIENTE"
    )
    try:
        db.add(nueva_muestra)
        db.commit()
        db.refresh(nueva_muestra)
    except SQLAlchemyError as error:
        db.rollback()
        if usa_storage:
            try:
                delete_object(f"muestras/{nombre_archivo}")
            except StorageError:
                logger.exception("No se pudo limpiar la muestra temporal")
        else:
            ruta_archivo.unlink(missing_ok=True)
        logger.exception("No se pudo guardar la muestra con imagen")
        raise HTTPException(
            status_code=500,
            detail="No se pudo guardar la fotografía."
        ) from error

    return nueva_muestra


@router.get("/media/{filename}", response_class=Response)
def servir_imagen_muestra(
    filename: str,
    db: Session = Depends(get_db),
    credentials: HTTPAuthorizationCredentials | None = Depends(optional_bearer)
):
    if not re.fullmatch(r"[a-f0-9]{32}\.(jpg|jpeg|png|webp)", filename):
        raise HTTPException(status_code=404, detail="Imagen no encontrada")

    muestra = db.query(Muestra).filter(
        Muestra.url == f"/muestras/media/{filename}"
    ).first()
    if not muestra:
        raise HTTPException(status_code=404, detail="Imagen no encontrada")

    usuario_actual = None
    if credentials:
        usuario_actual = get_current_user(credentials, db)

    if muestra.estado_moderacion != "APROBADO":
        if not usuario_actual:
            raise HTTPException(status_code=404, detail="Imagen no encontrada")
        rol = usuario_actual.get("rol", "").lower()
        if rol not in {"admin", "administrador"}:
            try:
                id_usuario = int(usuario_actual["sub"])
            except (KeyError, TypeError, ValueError) as error:
                raise HTTPException(
                    status_code=401,
                    detail="La sesión no identifica una cuenta válida."
                ) from error
            empresa = db.query(Empresa).filter(
                Empresa.id_usuario == id_usuario
            ).first()
            servicio = db.query(Servicio).filter(
                Servicio.id_servicio == muestra.id_servicio
            ).first()
            if (
                not empresa
                or not servicio
                or servicio.id_empresa != empresa.id_empresa
            ):
                raise HTTPException(
                    status_code=403,
                    detail="Acceso denegado"
                )

    if storage_configured():
        try:
            contenido = download_object(f"muestras/{filename}")
        except StorageError as error:
            logger.exception("No se pudo obtener la muestra de Supabase Storage")
            raise HTTPException(
                status_code=502,
                detail="Imagen no disponible"
            ) from error
        return Response(
            content=contenido,
            media_type=IMAGE_TYPES[Path(filename).suffix.lower()][0]
        )

    if os.getenv("VERCEL"):
        raise HTTPException(
            status_code=503,
            detail="El almacenamiento persistente no está configurado."
        )

    ruta_archivo = UPLOAD_DIR / filename
    if not ruta_archivo.is_file():
        raise HTTPException(status_code=404, detail="Imagen no encontrada")
    return FileResponse(
        ruta_archivo,
        media_type=IMAGE_TYPES[Path(filename).suffix.lower()][0]
    )


@router.delete(
    "/{id_muestra}",
    status_code=204
)
def eliminar_muestra_route(
    id_muestra: int,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_empresa_user)
):
    try:
        id_usuario = int(usuario_actual["sub"])
    except (KeyError, TypeError, ValueError) as error:
        raise HTTPException(
            status_code=401,
            detail="La sesión no identifica una cuenta válida."
        ) from error

    muestra = eliminar_muestra(
        db,
        id_muestra,
        id_usuario
    )

    if not muestra:
        raise HTTPException(
            status_code=404,
            detail="Muestra no encontrada"
        )

    nombre_archivo = Path(muestra.url or "").name
    if re.fullmatch(r"[a-f0-9]{32}\.(jpg|jpeg|png|webp)", nombre_archivo):
        if storage_configured():
            try:
                delete_object(f"muestras/{nombre_archivo}")
            except StorageError:
                logger.exception(
                    "No se pudo borrar la muestra de Supabase Storage"
                )
        elif not os.getenv("VERCEL"):
            (UPLOAD_DIR / nombre_archivo).unlink(missing_ok=True)
