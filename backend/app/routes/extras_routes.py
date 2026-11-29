from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.models.empresa import Empresa
from app.models.favorito import Favorito
from app.models.mensaje import Mensaje
from app.models.notificacion import Notificacion
from app.models.suscripcion import Suscripcion
from app.models.usuario import Usuario
from app.models.pago import Pago
from app.utils.auditoria import registrar_auditoria
from pydantic import BaseModel, Field
from app.schemas.extras_schema import (
    FavoritoResponse,
    MensajeCreate,
    MensajeResponse,
    NotificacionResponse,
    SuscripcionResponse
)
from app.utils.security import get_current_user, get_empresa_user


router = APIRouter(tags=["Extras"])


class PagoEmpresaRequest(BaseModel):
    monto: float = Field(gt=0)
    metodo_pago: str = Field(min_length=1)
    simular_fallo: bool = False


def id_usuario_actual(usuario_actual: dict) -> int:
    try:
        return int(usuario_actual["sub"])
    except (KeyError, TypeError, ValueError) as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="La sesión no identifica una cuenta válida."
        ) from error


@router.get("/favoritos/", response_model=list[FavoritoResponse])
def listar_favoritos(
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_current_user)
):
    id_usuario = id_usuario_actual(usuario_actual)
    return db.query(Favorito).filter(
        Favorito.id_usuario == id_usuario
    ).all()


@router.post("/favoritos/{id_empresa}", response_model=FavoritoResponse)
def agregar_favorito(
    id_empresa: str,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_current_user)
):
    id_usuario = id_usuario_actual(usuario_actual)
    empresa = db.query(Empresa).filter(
        Empresa.id_empresa == id_empresa
    ).first()
    if not empresa:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    existente = db.query(Favorito).filter(
        Favorito.id_usuario == id_usuario,
        Favorito.id_empresa == id_empresa
    ).first()
    if existente:
        return existente

    favorito = Favorito(
        id_usuario=id_usuario,
        id_empresa=id_empresa
    )
    db.add(favorito)
    db.commit()
    db.refresh(favorito)
    return favorito


@router.delete("/favoritos/{id_empresa}", status_code=204)
def quitar_favorito(
    id_empresa: str,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_current_user)
):
    favorito = db.query(Favorito).filter(
        Favorito.id_usuario == id_usuario_actual(usuario_actual),
        Favorito.id_empresa == id_empresa
    ).first()
    if not favorito:
        raise HTTPException(status_code=404, detail="Favorito no encontrado")
    db.delete(favorito)
    db.commit()


@router.get("/notificaciones/", response_model=list[NotificacionResponse])
def listar_notificaciones(
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_current_user)
):
    return db.query(Notificacion).filter(
        Notificacion.id_usuario == id_usuario_actual(usuario_actual)
    ).order_by(Notificacion.creada_en.desc()).all()


@router.patch("/notificaciones/{id_notificacion}/leer")
def marcar_notificacion_leida(
    id_notificacion: int,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_current_user)
):
    notificacion = db.query(Notificacion).filter(
        Notificacion.id_notificacion == id_notificacion,
        Notificacion.id_usuario == id_usuario_actual(usuario_actual)
    ).first()
    if not notificacion:
        raise HTTPException(status_code=404, detail="Notificación no encontrada")
    notificacion.leida = True
    db.commit()
    db.refresh(notificacion)
    return notificacion


@router.get("/mensajes/", response_model=list[MensajeResponse])
def listar_mensajes(
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_current_user)
):
    id_usuario = id_usuario_actual(usuario_actual)
    return db.query(Mensaje).filter(
        (Mensaje.id_remitente == id_usuario)
        | (Mensaje.id_destinatario == id_usuario)
    ).order_by(Mensaje.creado_en.asc()).all()


@router.get("/mensajes/empresa", response_model=list[MensajeResponse])
def listar_mensajes_empresa(
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_empresa_user)
):
    id_usuario = id_usuario_actual(usuario_actual)
    empresa = db.query(Empresa).filter(
        Empresa.id_usuario == id_usuario
    ).first()
    if not empresa:
        raise HTTPException(
            status_code=404,
            detail="Empresa no encontrada"
        )
    return db.query(Mensaje).filter(
        Mensaje.id_empresa == empresa.id_empresa
    ).order_by(Mensaje.creado_en.asc()).all()


@router.post("/mensajes/", response_model=MensajeResponse, status_code=201)
def enviar_mensaje(
    datos: MensajeCreate,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_current_user)
):
    id_remitente = id_usuario_actual(usuario_actual)
    id_empresa = datos.id_empresa
    id_destinatario = datos.id_destinatario

    rol = (usuario_actual.get("rol") or "").lower()

    if id_empresa:
        empresa = db.query(Empresa).filter(
            Empresa.id_empresa == id_empresa
        ).first()
        if not empresa:
            raise HTTPException(
                status_code=404,
                detail="Empresa no encontrada"
            )
        if rol == "empresa" and empresa.id_usuario != id_remitente:
            raise HTTPException(
                status_code=403,
                detail="Solo puedes responder desde tu propia empresa"
            )
        if rol == "cliente":
            if id_destinatario not in {None, empresa.id_usuario}:
                raise HTTPException(
                    status_code=403,
                    detail="Solo puedes contactar al usuario de la empresa."
                )
            id_destinatario = empresa.id_usuario

        if rol == "empresa":
            conversacion_existente = db.query(Mensaje.id_mensaje).filter(
                Mensaje.id_empresa == id_empresa,
                (
                    (Mensaje.id_remitente == id_destinatario)
                    | (Mensaje.id_destinatario == id_destinatario)
                )
            ).first()
            if not conversacion_existente:
                raise HTTPException(
                    status_code=403,
                    detail="Solo puedes responder conversaciones existentes."
                )

    elif rol in {"cliente", "empresa"}:
        raise HTTPException(
            status_code=422,
            detail="Debes indicar la empresa de la conversación."
        )

    if not id_destinatario:
        raise HTTPException(
            status_code=422,
            detail="Debes indicar una empresa o destinatario"
        )

    destinatario = db.query(Usuario).filter(
        Usuario.id_usuario == id_destinatario
    ).first()
    if not destinatario:
        raise HTTPException(status_code=404, detail="Destinatario no encontrado")

    mensaje = Mensaje(
        id_remitente=id_remitente,
        id_destinatario=id_destinatario,
        id_empresa=id_empresa,
        contenido=datos.contenido,
        creado_en=datetime.now(timezone.utc).replace(tzinfo=None)
    )
    db.add(mensaje)
    db.commit()
    db.refresh(mensaje)
    return mensaje


@router.get("/suscripciones/mi-suscripcion", response_model=SuscripcionResponse)
def consultar_mi_suscripcion(
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_current_user)
):
    empresa = db.query(Empresa).filter(
        Empresa.id_usuario == id_usuario_actual(usuario_actual)
    ).first()
    if not empresa:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")
    suscripcion = db.query(Suscripcion).filter(
        Suscripcion.id_empresa == empresa.id_empresa
    ).first()
    if not suscripcion:
        suscripcion = Suscripcion(
            id_empresa=empresa.id_empresa,
            estado="PENDIENTE"
        )
        db.add(suscripcion)
        db.commit()
        db.refresh(suscripcion)
    return suscripcion


@router.post("/suscripciones/pagar")
def pagar_mi_suscripcion(
    datos: PagoEmpresaRequest,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_empresa_user)
):
    empresa = db.query(Empresa).filter(
        Empresa.id_usuario == id_usuario_actual(usuario_actual)
    ).first()
    if not empresa:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    if datos.simular_fallo:
        pago = Pago(
            id_empresa=empresa.id_empresa,
            monto=datos.monto,
            estado="RECHAZADO",
            proveedor=datos.metodo_pago,
            creado_en=datetime.now(timezone.utc).replace(tzinfo=None)
        )
        db.add(pago)
        db.commit()
        raise HTTPException(
            status_code=402,
            detail="El pago fue rechazado por simulación. Puedes reintentar."
        )

    pago = Pago(
        id_empresa=empresa.id_empresa,
        monto=datos.monto,
        estado="CONFIRMADO",
        proveedor=datos.metodo_pago,
        referencia_externa=f"SIM-{datetime.now().strftime('%Y%m%d%H%M%S')}",
        creado_en=datetime.now(timezone.utc).replace(tzinfo=None)
    )
    suscripcion = db.query(Suscripcion).filter(
        Suscripcion.id_empresa == empresa.id_empresa
    ).first()
    if not suscripcion:
        suscripcion = Suscripcion(
            id_empresa=empresa.id_empresa,
            estado="ACTIVA",
            fecha_inicio=datetime.now().date(),
            fecha_vencimiento=datetime.now().date() + timedelta(days=30),
            precio_mensual=datos.monto
        )
        db.add(suscripcion)
    else:
        suscripcion.estado = "ACTIVA"
        suscripcion.fecha_inicio = datetime.now().date()
        suscripcion.precio_mensual = datos.monto
        suscripcion.fecha_vencimiento = (
            datetime.now().date() + timedelta(days=30)
        )
    empresa.estado = "ACTIVA"
    db.add(pago)
    db.commit()
    db.refresh(pago)
    registrar_auditoria(
        db,
        id_usuario_actual(usuario_actual),
        "PAGO_SUSCRIPCION_EMPRESA",
        f"pago/{pago.id_pago}",
        datos.metodo_pago
    )
    return {
        "id_pago": pago.id_pago,
        "id_empresa": pago.id_empresa,
        "monto": pago.monto,
        "estado": pago.estado,
        "metodo_pago": pago.proveedor,
        "referencia_externa": pago.referencia_externa
    }
