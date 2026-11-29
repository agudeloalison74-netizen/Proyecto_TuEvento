from fastapi import APIRouter, Depends, HTTPException
from fastapi import status
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.utils.security import get_admin_user, get_current_user
from app.models.ciudad import Ciudad
from app.models.empresa import Empresa
from app.models.evento import Evento
from app.models.suscripcion import Suscripcion
from app.utils.auditoria import registrar_auditoria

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
    status_code=status.HTTP_201_CREATED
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
