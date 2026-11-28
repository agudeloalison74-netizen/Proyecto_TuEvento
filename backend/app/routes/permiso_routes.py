from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.models.permiso import Permiso
from app.schemas.permiso_schema import PermisoCreate, PermisoResponse
from app.utils.auditoria import registrar_auditoria
from app.utils.security import get_admin_user


router = APIRouter(
    prefix="/permisos",
    tags=["Permisos"]
)


@router.get("/", response_model=list[PermisoResponse])
def listar_permisos(
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):
    return db.query(Permiso).order_by(Permiso.rol, Permiso.codigo).all()


@router.post("/", response_model=PermisoResponse, status_code=201)
def crear_permiso(
    datos: PermisoCreate,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):
    existente = db.query(Permiso).filter(
        Permiso.rol == datos.rol.lower(),
        Permiso.codigo == datos.codigo.strip()
    ).first()
    if existente:
        raise HTTPException(status_code=400, detail="El permiso ya existe")

    permiso = Permiso(
        rol=datos.rol.lower(),
        codigo=datos.codigo.strip()
    )
    db.add(permiso)
    db.commit()
    db.refresh(permiso)
    registrar_auditoria(
        db,
        int(usuario_actual["sub"]),
        "CREAR_PERMISO",
        f"permiso/{permiso.id_permiso}",
        f"{permiso.rol}:{permiso.codigo}"
    )
    return permiso


@router.delete("/{id_permiso}", status_code=204)
def eliminar_permiso(
    id_permiso: int,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):
    permiso = db.query(Permiso).filter(
        Permiso.id_permiso == id_permiso
    ).first()
    if not permiso:
        raise HTTPException(status_code=404, detail="Permiso no encontrado")
    db.delete(permiso)
    db.commit()
    registrar_auditoria(
        db,
        int(usuario_actual["sub"]),
        "ELIMINAR_PERMISO",
        f"permiso/{id_permiso}",
        f"{permiso.rol}:{permiso.codigo}"
    )
