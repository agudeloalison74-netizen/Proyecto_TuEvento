from sqlalchemy import text
import logging

from fastapi import FastAPI, Request, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from app.routes.categoria_routes import router as categoria_router
from app.routes.usuario_routes import router as usuario_router
from app.routes.departamento_routes import (router as departamento_router)
from app.routes.ciudad_routes import (router as ciudad_router)
from app.routes.empresa_routes import (router as empresa_router)
from app.routes.servicio_routes import (router as servicio_router)
from app.routes.evento_routes import (router as evento_router)
from app.routes.disponibilidad_routes import (router as disponibilidad_router)
from app.routes.muestra_routes import (router as muestra_router)
from app.routes.reserva_routes import (router as reserva_router)
from app.routes.resena_routes import (router as resena_router)
from app.routes.servicio_evento_routes import (router as servicio_evento_router)
from app.routes.servicio_reserva_routes import (router as servicio_reserva_router)
from app.routes.extras_routes import router as extras_router
from app.routes.auditoria_routes import router as auditoria_router
from app.routes.admin_etapa3_routes import router as admin_etapa3_router
from app.routes.permiso_routes import router as permiso_router
from app.models.permiso import Permiso  # noqa: F401
from app.models.pago import Pago  # noqa: F401
from app.models.categoria import Categoria  # noqa: F401
from app.models.ciudad import Ciudad  # noqa: F401
from app.models.departamento import Departamento  # noqa: F401
from app.models.disponibilidad import Disponibilidad  # noqa: F401
from app.models.empresa import Empresa  # noqa: F401
from app.models.evento import Evento  # noqa: F401
from app.models.favorito import Favorito  # noqa: F401
from app.models.mensaje import Mensaje  # noqa: F401
from app.models.muestra import Muestra  # noqa: F401
from app.models.notificacion import Notificacion  # noqa: F401
from app.models.recuperacion_contrasena import RecuperacionContrasena  # noqa: F401
from app.models.resena import Resena  # noqa: F401
from app.models.reserva import Reserva  # noqa: F401
from app.models.servicio import Servicio  # noqa: F401
from app.models.servicio_evento import ServicioEvento  # noqa: F401
from app.models.servicio_reserva import ServicioReserva  # noqa: F401
from app.models.suscripcion import Suscripcion  # noqa: F401
from app.models.usuario import Usuario  # noqa: F401
from app.models.bitacora_auditoria import BitacoraAuditoria  # noqa: F401
from app.models.alerta_seguridad import AlertaSeguridad  # noqa: F401


from app.config.database import engine


# =========================================================
# PRUEBA DE CONEXIÓN A BASE DE DATOS
# =========================================================

try:

    with engine.connect() as connection:

        connection.execute(
            text("SELECT 1")
        )

    print("Conexion exitosa a PostgreSQL")

except Exception as error:

    print(
        f"Error de conexion: {error}"
    )


# =========================================================
# FASTAPI
# =========================================================

app = FastAPI(
    title="TuEvento API",
    description="API para gestión de eventos",
    version="1.0.0"
)

logger = logging.getLogger(__name__)


def respuesta_error(code: int, detail: str):
    return JSONResponse(
        status_code=code,
        content={
            "detail": detail,
            "error": detail,
            "code": code
        }
    )


@app.exception_handler(HTTPException)
async def manejar_http_exception(
    _request: Request,
    exc: HTTPException
):
    return respuesta_error(exc.status_code, str(exc.detail))


@app.exception_handler(RequestValidationError)
async def manejar_validacion(
    _request: Request,
    _exc: RequestValidationError
):
    return respuesta_error(
        422,
        "Los datos enviados no cumplen con los requisitos."
    )


@app.exception_handler(Exception)
async def manejar_error_interno(
    request: Request,
    exc: Exception
):
    logger.exception(
        "Error interno en %s %s",
        request.method,
        request.url.path
    )
    return respuesta_error(
        500,
        "Ocurrió un error interno en el servidor."
    )


# =========================================================
# CORS
# =========================================================

import os

origenes_configurados = os.getenv("CORS_ORIGINS")

if origenes_configurados:
    origenes_permitidos = [
        origen.strip()
        for origen in origenes_configurados.split(",")
        if origen.strip()
    ]
else:
    origenes_permitidos = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origenes_permitidos,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registro de rutas de la API
app.include_router(categoria_router, prefix="/api/v1")
app.include_router(usuario_router, prefix="/api/v1")
app.include_router(departamento_router, prefix="/api/v1")
app.include_router(ciudad_router, prefix="/api/v1")
app.include_router(empresa_router, prefix="/api/v1")
app.include_router(servicio_router, prefix="/api/v1")
app.include_router(evento_router, prefix="/api/v1")
app.include_router(disponibilidad_router, prefix="/api/v1")
app.include_router(muestra_router, prefix="/api/v1")
app.include_router(reserva_router, prefix="/api/v1")
app.include_router(resena_router, prefix="/api/v1")
app.include_router(servicio_evento_router, prefix="/api/v1")
app.include_router(servicio_reserva_router, prefix="/api/v1")
app.include_router(extras_router, prefix="/api/v1")
app.include_router(auditoria_router, prefix="/api/v1")
app.include_router(admin_etapa3_router, prefix="/api/v1/admin")
app.include_router(permiso_router, prefix="/api/v1")

# =========================================================
# RUTA PRINCIPAL
# =========================================================


@app.get("/")
def inicio():

    return {
        "status": True,
        "mensaje": "API TuEvento funcionando",
        "data": {
            "version": "v1"
        },
        "error": None,
        "code": 200
    }


@app.get("/api/v1/health")
def healthcheck():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {
            "status": "ok",
            "database": "ok",
            "code": 200
        }
    except Exception:
        logger.exception("Healthcheck falló")
        return respuesta_error(
            503,
            "Servicio temporalmente no disponible"
        )
