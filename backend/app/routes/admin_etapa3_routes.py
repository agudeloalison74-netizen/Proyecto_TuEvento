from datetime import datetime, timezone
from io import StringIO
import csv

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.models.empresa import Empresa
from app.models.muestra import Muestra
from app.models.pago import Pago
from app.models.resena import Resena
from app.models.reserva import Reserva
from app.models.suscripcion import Suscripcion
from app.models.usuario import Usuario
from app.schemas.admin_etapa3_schema import (
    ModeracionUpdate,
    PagoCreate,
    PagoResponse,
    SuscripcionAdminUpdate
)
from app.utils.auditoria import registrar_auditoria
from app.utils.security import get_admin_user


router = APIRouter(tags=["Administración avanzada"])


def id_admin(usuario_actual: dict) -> int:
    try:
        return int(usuario_actual["sub"])
    except (KeyError, TypeError, ValueError) as error:
        raise HTTPException(
            status_code=401,
            detail="La sesión no identifica un administrador."
        ) from error


@router.get("/moderacion/muestras")
def listar_muestras_moderacion(
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):
    return db.query(Muestra).all()


@router.patch("/moderacion/muestras/{id_muestra}")
def moderar_muestra(
    id_muestra: int,
    datos: ModeracionUpdate,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):
    muestra = db.query(Muestra).filter(
        Muestra.id_muestra == id_muestra
    ).first()
    if not muestra:
        raise HTTPException(status_code=404, detail="Muestra no encontrada")
    muestra.estado_moderacion = datos.estado
    db.commit()
    db.refresh(muestra)
    registrar_auditoria(
        db,
        id_admin(usuario_actual),
        "MODERAR_MUESTRA",
        f"muestra/{id_muestra}",
        datos.motivo or datos.estado
    )
    return {
        "id_muestra": muestra.id_muestra,
        "descripcion_muestra": muestra.descripcion_muestra,
        "url": muestra.url,
        "id_servicio": muestra.id_servicio,
        "estado_moderacion": muestra.estado_moderacion
    }


@router.get("/moderacion/resenas")
def listar_resenas_moderacion(
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):
    return db.query(Resena).all()


@router.patch("/moderacion/resenas/{id_resena}")
def moderar_resena(
    id_resena: int,
    datos: ModeracionUpdate,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):
    resena = db.query(Resena).filter(
        Resena.id_resena == id_resena
    ).first()
    if not resena:
        raise HTTPException(status_code=404, detail="Reseña no encontrada")
    resena.estado_moderacion = datos.estado
    db.commit()
    db.refresh(resena)
    registrar_auditoria(
        db,
        id_admin(usuario_actual),
        "MODERAR_RESENA",
        f"resena/{id_resena}",
        datos.motivo or datos.estado
    )
    return {
        "id_resena": resena.id_resena,
        "descripcion_resena": resena.descripcion_resena,
        "calificacion": resena.calificacion,
        "estado_moderacion": resena.estado_moderacion
    }


@router.get("/suscripciones/")
def listar_suscripciones(
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):
    return db.query(Suscripcion).all()


@router.patch("/suscripciones/{id_empresa}")
def actualizar_suscripcion(
    id_empresa: str,
    datos: SuscripcionAdminUpdate,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):
    empresa = db.query(Empresa).filter(
        Empresa.id_empresa == id_empresa
    ).first()
    if not empresa:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    suscripcion = db.query(Suscripcion).filter(
        Suscripcion.id_empresa == id_empresa
    ).first()
    if not suscripcion:
        suscripcion = Suscripcion(id_empresa=id_empresa)
        db.add(suscripcion)

    suscripcion.estado = datos.estado
    suscripcion.fecha_inicio = datos.fecha_inicio
    suscripcion.fecha_vencimiento = datos.fecha_vencimiento
    suscripcion.precio_mensual = datos.precio_mensual
    suscripcion.plan = datos.plan

    if datos.estado == "ACTIVA":
        empresa.estado = "ACTIVA"
    elif datos.estado in {"VENCIDA", "SUSPENDIDA"}:
        empresa.estado = "SUSPENDIDA"

    db.commit()
    db.refresh(suscripcion)
    registrar_auditoria(
        db,
        id_admin(usuario_actual),
        "ACTUALIZAR_SUSCRIPCIÓN",
        f"empresa/{id_empresa}",
        datos.estado
    )
    return {
        "id_suscripcion": suscripcion.id_suscripcion,
        "id_empresa": suscripcion.id_empresa,
        "estado": suscripcion.estado,
        "fecha_inicio": suscripcion.fecha_inicio,
        "fecha_vencimiento": suscripcion.fecha_vencimiento,
        "plan": suscripcion.plan,
        "precio_mensual": suscripcion.precio_mensual
    }


@router.post("/pagos/", response_model=PagoResponse)
def registrar_pago(
    datos: PagoCreate,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):
    empresa = db.query(Empresa).filter(
        Empresa.id_empresa == datos.id_empresa
    ).first()
    if not empresa:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    pago = Pago(
        id_empresa=datos.id_empresa,
        monto=datos.monto,
        estado="PENDIENTE",
        proveedor=datos.proveedor,
        referencia_externa=datos.referencia_externa,
        creado_en=datetime.now(timezone.utc).replace(tzinfo=None)
    )
    db.add(pago)
    db.commit()
    db.refresh(pago)
    registrar_auditoria(
        db,
        id_admin(usuario_actual),
        "REGISTRAR_PAGO",
        f"pago/{pago.id_pago}",
        datos.referencia_externa
    )
    return pago


@router.patch("/pagos/{id_pago}/confirmar", response_model=PagoResponse)
def confirmar_pago(
    id_pago: int,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):
    pago = db.query(Pago).filter(Pago.id_pago == id_pago).first()
    if not pago:
        raise HTTPException(status_code=404, detail="Pago no encontrado")
    pago.estado = "CONFIRMADO"
    suscripcion = db.query(Suscripcion).filter(
        Suscripcion.id_empresa == pago.id_empresa
    ).first()
    if suscripcion:
        suscripcion.estado = "ACTIVA"
        suscripcion.precio_mensual = pago.monto
    empresa = db.query(Empresa).filter(
        Empresa.id_empresa == pago.id_empresa
    ).first()
    if empresa:
        empresa.estado = "ACTIVA"
    db.commit()
    db.refresh(pago)
    registrar_auditoria(
        db,
        id_admin(usuario_actual),
        "CONFIRMAR_PAGO",
        f"pago/{id_pago}"
    )
    return pago


@router.patch("/pagos/{id_pago}/reembolsar", response_model=PagoResponse)
def reembolsar_pago(
    id_pago: int,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):
    pago = db.query(Pago).filter(Pago.id_pago == id_pago).first()
    if not pago:
        raise HTTPException(status_code=404, detail="Pago no encontrado")
    if pago.estado != "CONFIRMADO":
        raise HTTPException(
            status_code=409,
            detail="Solo se puede reembolsar un pago confirmado."
        )
    pago.estado = "REEMBOLSADO"
    db.commit()
    db.refresh(pago)
    registrar_auditoria(
        db,
        id_admin(usuario_actual),
        "REEMBOLSAR_PAGO",
        f"pago/{id_pago}"
    )
    return pago


@router.get("/estadisticas")
def obtener_estadisticas(
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):
    return {
        "usuarios": db.query(Usuario).count(),
        "empresas": db.query(Empresa).count(),
        "reservas": db.query(Reserva).count(),
        "pagos_confirmados": db.query(Pago).filter(
            Pago.estado == "CONFIRMADO"
        ).count(),
        "suscripciones_activas": db.query(Suscripcion).filter(
            Suscripcion.estado == "ACTIVA"
        ).count()
    }


@router.get("/reportes/usuarios.csv")
def exportar_usuarios(
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):
    salida = StringIO()
    escritor = csv.writer(salida)
    escritor.writerow([
        "id_usuario",
        "nombre_usuario",
        "correo_usuario",
        "rol",
        "estado"
    ])
    for usuario in db.query(Usuario).all():
        escritor.writerow([
            usuario.id_usuario,
            f"{usuario.nombre_usuario} {usuario.apellido_usuario}",
            usuario.correo_usuario,
            usuario.rol,
            usuario.estado
        ])
    salida.seek(0)
    return StreamingResponse(
        iter([salida.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition":
                "attachment; filename=usuarios_tuevento.csv"
        }
    )
