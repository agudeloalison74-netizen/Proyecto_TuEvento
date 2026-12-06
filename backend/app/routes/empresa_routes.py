import logging
import os
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi import status
from fastapi.responses import FileResponse, Response
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.utils.rate_limit import limitar
from app.utils.security import (
    get_admin_user,
    get_current_user,
    get_empresa_user
)
from app.models.ciudad import Ciudad
from app.models.empresa import Empresa
from app.models.evento import Evento
from app.models.suscripcion import Suscripcion
from app.utils.auditoria import registrar_auditoria
from app.utils.object_storage import (
    StorageError,
    delete_object,
    download_object,
    storage_configured,
    upload_object,
)

from app.controllers.empresa_controller import (
    obtener_empresa,
    obtener_empresa_y_servicios,
    crear_empresa,
    registrar_empresa_publica,
    actualizar_empresa,
    eliminar_empresa
)

from app.schemas.empresa_schema import (
    EmpresaCreate,
    EmpresaResponse,
    EmpresaServiciosResponse,
    EmpresaUpdate,
    EmpresaEstadoUpdate,
    RegistroEmpresaRequest
)


router = APIRouter(
    prefix="/empresas",
    tags=["Empresas"]
)

logger = logging.getLogger(__name__)
UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads" / "logos"
MAX_LOGO_SIZE = 4 * 1024 * 1024
LOGO_TYPES = {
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


@router.get(
    "/",
    response_model=list[EmpresaResponse]
)
def listar_empresas(
    db: Session = Depends(get_db),
    q: str | None = None,
    id_ciudad: int | None = None,
    id_categoria: int | None = None,
    limit: int = 50,
    offset: int = 0
):
    limit = max(1, min(limit, 200))
    offset = max(0, offset)
    consulta = db.query(Empresa)
    consulta = consulta.filter(
        Empresa.estado == "ACTIVA",
        Empresa.aprobada.is_(True)
    )
    consulta = consulta.outerjoin(
        Suscripcion,
        Suscripcion.id_empresa == Empresa.id_empresa
    ).filter(
        (Suscripcion.estado.is_(None))
        | (~Suscripcion.estado.in_(["VENCIDA", "SUSPENDIDA"]))
    )
    if q and q.strip():
        termino = f"%{q.strip()}%"
        consulta = consulta.filter(
            Empresa.nombre_empresa.ilike(termino)
            | Empresa.descripcion_empresa.ilike(termino)
        )
    if id_ciudad is not None:
        consulta = consulta.filter(Empresa.id_ciudad == id_ciudad)
    if id_categoria is not None:
        consulta = consulta.join(
            Evento,
            Evento.id_empresa == Empresa.id_empresa
        ).filter(Evento.id_categoria == id_categoria).distinct()
    return (
        consulta
        .offset(offset)
        .limit(limit)
        .all()
    )


@router.post(
    "/mi-logo",
    response_model=EmpresaResponse
)
async def subir_logo_empresa(
    imagen: UploadFile = File(...),
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_empresa_user)
):
    try:
        id_usuario = int(usuario_actual["sub"])
    except (KeyError, TypeError, ValueError) as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="La sesión no identifica una cuenta válida."
        ) from error

    empresa = db.query(Empresa).filter(
        Empresa.id_usuario == id_usuario
    ).first()
    if not empresa:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No hay una empresa asociada a esta cuenta."
        )

    extension = Path(imagen.filename or "").suffix.lower()
    tipo_imagen = LOGO_TYPES.get(extension)
    if not tipo_imagen:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Solo se permiten logos JPG, PNG o WEBP."
        )
    if imagen.content_type and imagen.content_type != tipo_imagen[0]:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="El formato declarado no coincide con la imagen."
        )

    contenido = await imagen.read(MAX_LOGO_SIZE + 1)
    if len(contenido) > MAX_LOGO_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="El logo no puede superar los 4 MB."
        )
    if not tipo_imagen[1](contenido):
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="El archivo no contiene una imagen válida del formato indicado."
        )

    nombre_archivo = f"{uuid.uuid4().hex}{extension}"
    ruta_archivo = UPLOAD_DIR / nombre_archivo
    usa_storage = storage_configured()
    if usa_storage:
        try:
            upload_object(
                f"logos/{nombre_archivo}", contenido, tipo_imagen[0]
            )
        except StorageError as error:
            logger.exception("No se pudo subir el logo a Supabase Storage")
            raise HTTPException(
                status_code=502,
                detail="No se pudo guardar el logo en el almacenamiento."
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

    logo_anterior = empresa.logo_filename
    empresa.logo_filename = nombre_archivo
    try:
        db.commit()
        db.refresh(empresa)
    except SQLAlchemyError as error:
        db.rollback()
        if usa_storage:
            try:
                delete_object(f"logos/{nombre_archivo}")
            except StorageError:
                logger.exception("No se pudo limpiar el logo temporal")
        else:
            ruta_archivo.unlink(missing_ok=True)
        logger.exception("No se pudo guardar el logo empresarial")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="No se pudo guardar el logo."
        ) from error

    if logo_anterior:
        if usa_storage:
            try:
                delete_object(f"logos/{logo_anterior}")
            except StorageError:
                logger.exception("No se pudo borrar el logo anterior")
        else:
            ruta_anterior = UPLOAD_DIR / logo_anterior
            if ruta_anterior.parent == UPLOAD_DIR:
                ruta_anterior.unlink(missing_ok=True)

    return empresa


@router.get(
    "/{id_empresa}/logo",
    response_class=Response
)
def obtener_logo_empresa(
    id_empresa: str,
    db: Session = Depends(get_db)
):
    empresa = db.query(Empresa).filter(
        Empresa.id_empresa == id_empresa
    ).first()
    if not empresa or not empresa.logo_filename:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="La empresa no tiene un logo publicado."
        )

    nombre_archivo = Path(empresa.logo_filename)
    tipo_imagen = LOGO_TYPES.get(nombre_archivo.suffix.lower())
    if nombre_archivo.name != empresa.logo_filename or not tipo_imagen:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El logo empresarial no está disponible."
        )

    if storage_configured():
        try:
            contenido = download_object(f"logos/{nombre_archivo.name}")
        except StorageError as error:
            logger.exception("No se pudo obtener el logo de Supabase Storage")
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="El archivo del logo empresarial no está disponible."
            ) from error
        return Response(
            content=contenido,
            media_type=tipo_imagen[0],
            headers={"Content-Disposition": "inline"}
        )

    if os.getenv("VERCEL"):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="El almacenamiento persistente no está configurado."
        )

    ruta_archivo = UPLOAD_DIR / nombre_archivo.name
    if not ruta_archivo.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El archivo del logo empresarial no está disponible."
        )

    return FileResponse(
        ruta_archivo,
        media_type=tipo_imagen[0],
        content_disposition_type="inline"
    )


@router.get(
    "/mis-servicios",
    response_model=EmpresaServiciosResponse
)
def listar_mis_servicios(
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_current_user)
):
    if usuario_actual.get("rol", "").lower() != "empresa":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Esta ruta es exclusiva para cuentas empresariales."
        )

    try:
        id_usuario = int(usuario_actual["sub"])
    except (KeyError, TypeError, ValueError) as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="La sesión no identifica una cuenta válida."
        ) from error

    datos_empresa = obtener_empresa_y_servicios(db, id_usuario)
    if not datos_empresa:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No hay una empresa asociada a esta cuenta."
        )

    return datos_empresa


@router.post(
    "/registro",
    response_model=EmpresaResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(limitar("registro_empresa", 10, 600))]
)
def registrar_empresa_publica_route(
    datos: RegistroEmpresaRequest,
    db: Session = Depends(get_db)
):
    empresa, error = registrar_empresa_publica(db, datos)
    if error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT
            if "registrado" in error
            else status.HTTP_400_BAD_REQUEST,
            detail=error
        )
    return empresa


@router.get(
    "/{id_empresa}",
    response_model=EmpresaResponse
)
def buscar_empresa(
    id_empresa: str,
    db: Session = Depends(get_db)
):

    empresa = obtener_empresa(
        db,
        id_empresa
    )

    if not empresa:

        raise HTTPException(
            status_code=404,
            detail="Empresa no encontrada"
        )

    return empresa


@router.post(
    "/",
    response_model=EmpresaResponse,
    status_code=201
)
def registrar_empresa(
    empresa: EmpresaCreate,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_current_user)
):
    rol = (usuario_actual.get("rol") or "").lower()
    if rol not in {"admin", "administrador", "empresa"}:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo una empresa o un administrador puede registrar empresas."
        )

    if rol == "empresa":
        try:
            id_usuario = int(usuario_actual["sub"])
        except (KeyError, TypeError, ValueError) as error:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="La sesión no identifica una cuenta válida."
            ) from error

        if empresa.id_usuario != id_usuario:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Solo puedes registrar tu propia empresa."
            )

        empresa_existente = db.query(Empresa).filter(
            Empresa.id_usuario == id_usuario
        ).first()
        if empresa_existente:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Esta cuenta ya tiene una empresa registrada."
            )

    nueva_empresa, error = crear_empresa(
        db,
        empresa
    )

    if error:

        raise HTTPException(
            status_code=400,
            detail=error
        )

    return nueva_empresa


@router.put(
    "/mi-perfil",
    response_model=EmpresaResponse
)
def actualizar_mi_perfil_empresarial(
    datos: EmpresaUpdate,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_current_user)
):
    if usuario_actual.get("rol", "").lower() != "empresa":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Esta ruta es exclusiva para cuentas empresariales."
        )

    try:
        id_usuario = int(usuario_actual["sub"])
    except (KeyError, TypeError, ValueError) as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="La sesión no identifica una cuenta válida."
        ) from error

    empresa, error = actualizar_empresa(db, id_usuario, datos)
    if error:
        raise HTTPException(status_code=400, detail=error)
    return empresa


@router.put(
    "/{id_empresa}",
    response_model=EmpresaResponse
)
def actualizar_empresa_administrador(
    id_empresa: str,
    datos: EmpresaUpdate,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):
    empresa = obtener_empresa(db, id_empresa)
    if not empresa:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    empresa.nombre_empresa = datos.nombre_empresa
    empresa.descripcion_empresa = datos.descripcion_empresa
    empresa.contacto_empresa = datos.contacto_empresa
    empresa.direccion_empresa = datos.direccion_empresa
    empresa.id_ciudad = datos.id_ciudad

    ciudad = db.query(Ciudad).filter(
        Ciudad.id_ciudad == datos.id_ciudad
    ).first()
    if not ciudad:
        raise HTTPException(status_code=400, detail="La ciudad indicada no existe")

    db.commit()
    db.refresh(empresa)
    return empresa


@router.patch(
    "/{id_empresa}/estado",
    response_model=EmpresaResponse
)
def actualizar_estado_empresa(
    id_empresa: str,
    datos: EmpresaEstadoUpdate,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):
    estado = datos.estado.upper()
    if estado not in {"ACTIVA", "SUSPENDIDA", "BLOQUEADA"}:
        raise HTTPException(
            status_code=422,
            detail="Estado empresarial no válido"
        )

    empresa = db.query(Empresa).filter(
        Empresa.id_empresa == id_empresa
    ).first()
    if not empresa:
        raise HTTPException(
            status_code=404,
            detail="Empresa no encontrada"
        )

    empresa.estado = estado
    db.commit()
    db.refresh(empresa)

    registrar_auditoria(
        db,
        int(usuario_actual["sub"]),
        "CAMBIAR_ESTADO_EMPRESA",
        f"empresa/{id_empresa}",
        estado
    )
    return empresa


@router.delete(
    "/{id_empresa}",
    status_code=204
)
def eliminar_empresa_route(
    id_empresa: str,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):
    empresa = eliminar_empresa(
        db,
        id_empresa
    )

    if not empresa:
        raise HTTPException(
            status_code=404,
            detail="Empresa no encontrada"
        )

    registrar_auditoria(
        db,
        int(usuario_actual["sub"]),
        "ELIMINAR_EMPRESA",
        f"empresa/{id_empresa}"
    )
