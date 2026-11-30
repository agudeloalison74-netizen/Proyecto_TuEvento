from datetime import date, datetime, time, timezone
from io import BytesIO, StringIO
import csv

from openpyxl import Workbook

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.models.empresa import Empresa
from app.models.evento import Evento
from app.models.categoria import Categoria
from app.models.muestra import Muestra
from app.models.pago import Pago
from app.models.resena import Resena
from app.models.reserva import Reserva
from app.models.servicio import Servicio
from app.models.suscripcion import Suscripcion
from app.models.usuario import Usuario
from app.schemas.admin_etapa3_schema import (
    ModeracionUpdate,
    PagoCreate,
    PagoResponse,
    SuscripcionAdminUpdate
)
from app.schemas.empresa_schema import EmpresaResponse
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


@router.get("/empresas", response_model=list[EmpresaResponse])
def listar_empresas_administracion(
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):
    return db.query(Empresa).order_by(Empresa.nombre_empresa.asc()).all()


@router.get("/eventos")
def listar_eventos_administracion(
    q: str | None = None,
    id_categoria: int | None = None,
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):
    consulta = (
        db.query(Evento, Empresa.nombre_empresa, Categoria.nombre_categoria)
        .join(Empresa, Empresa.id_empresa == Evento.id_empresa)
        .join(Categoria, Categoria.id_categoria == Evento.id_categoria)
    )
    if q and q.strip():
        termino = f"%{q.strip()}%"
        consulta = consulta.filter(
            Evento.nombre_evento.ilike(termino)
            | Evento.descripcion_evento.ilike(termino)
            | Empresa.nombre_empresa.ilike(termino)
        )
    if id_categoria is not None:
        consulta = consulta.filter(Evento.id_categoria == id_categoria)

    resultados = (
        consulta.order_by(Evento.id_evento.desc())
        .offset(max(0, offset))
        .limit(max(1, min(limit, 200)))
        .all()
    )
    return [
        {
            "id_evento": evento.id_evento,
            "nombre_evento": evento.nombre_evento,
            "descripcion_evento": evento.descripcion_evento,
            "id_empresa": evento.id_empresa,
            "empresa_nombre": nombre_empresa,
            "id_categoria": evento.id_categoria,
            "categoria_nombre": nombre_categoria,
            "estado": "PUBLICADO"
        }
        for evento, nombre_empresa, nombre_categoria in resultados
    ]


@router.get("/moderacion/muestras")
def listar_muestras_moderacion(
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):
    resultados = (
        db.query(
            Muestra,
            Servicio.nombre_servicio,
            Empresa.nombre_empresa,
            Evento.nombre_evento
        )
        .join(Servicio, Muestra.id_servicio == Servicio.id_servicio)
        .join(Empresa, Servicio.id_empresa == Empresa.id_empresa)
        .outerjoin(Evento, Muestra.id_evento == Evento.id_evento)
        .order_by(Muestra.creado_en.desc(), Muestra.id_muestra.desc())
        .all()
    )
    return [
        {
            "id_muestra": muestra.id_muestra,
            "descripcion_muestra": muestra.descripcion_muestra,
            "url": muestra.url,
            "id_servicio": muestra.id_servicio,
            "estado_moderacion": muestra.estado_moderacion,
            "motivo_rechazo": muestra.motivo_rechazo,
            "creado_en": muestra.creado_en,
            "servicio_nombre": nombre_servicio,
            "empresa_nombre": nombre_empresa,
            "evento_nombre": nombre_evento
        }
        for (
            muestra,
            nombre_servicio,
            nombre_empresa,
            nombre_evento
        ) in resultados
    ]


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
    motivo = (datos.motivo or "").strip()
    if datos.estado == "RECHAZADO" and not motivo:
        raise HTTPException(
            status_code=422,
            detail="Indica un motivo para rechazar la fotografía."
        )
    muestra.estado_moderacion = datos.estado
    muestra.motivo_rechazo = motivo if datos.estado == "RECHAZADO" else None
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
        "id_evento": muestra.id_evento,
        "estado_moderacion": muestra.estado_moderacion,
        "motivo_rechazo": muestra.motivo_rechazo,
        "creado_en": muestra.creado_en
    }


@router.get("/moderacion/resenas")
def listar_resenas_moderacion(
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):
    resultados = (
        db.query(
            Resena,
            Servicio.nombre_servicio,
            Empresa.nombre_empresa,
            Usuario.nombre_usuario,
            Usuario.apellido_usuario
        )
        .join(Reserva, Reserva.id_reserva == Resena.id_reserva)
        .join(Servicio, Servicio.id_servicio == Reserva.id_servicio)
        .join(Empresa, Empresa.id_empresa == Servicio.id_empresa)
        .join(Usuario, Usuario.id_usuario == Reserva.id_usuario)
        .order_by(Resena.fecha_resena.desc(), Resena.id_resena.desc())
        .all()
    )
    return [
        {
            "id_resena": resena.id_resena,
            "descripcion_resena": resena.descripcion_resena,
            "calificacion": resena.calificacion,
            "fecha_resena": resena.fecha_resena,
            "estado_moderacion": resena.estado_moderacion,
            "servicio_nombre": nombre_servicio,
            "empresa_nombre": nombre_empresa,
            "cliente_nombre": f"{nombre_usuario} {apellido_usuario}"
        }
        for (
            resena,
            nombre_servicio,
            nombre_empresa,
            nombre_usuario,
            apellido_usuario
        ) in resultados
    ]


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
    motivo = (datos.motivo or "").strip()
    if datos.estado == "RECHAZADO" and not motivo:
        raise HTTPException(
            status_code=422,
            detail="Indica un motivo para rechazar la reseña."
        )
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
    fecha_inicio: date | None = None,
    fecha_fin: date | None = None,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):
    if fecha_inicio and fecha_fin and fecha_inicio > fecha_fin:
        raise HTTPException(
            status_code=422,
            detail="La fecha inicial no puede ser posterior a la fecha final."
        )

    consulta_reservas = db.query(Reserva)
    consulta_pagos = db.query(Pago).filter(Pago.estado == "CONFIRMADO")
    if fecha_inicio:
        inicio = datetime.combine(fecha_inicio, time.min)
        consulta_reservas = consulta_reservas.filter(
            Reserva.fecha_hora >= inicio
        )
        consulta_pagos = consulta_pagos.filter(Pago.creado_en >= inicio)
    if fecha_fin:
        fin = datetime.combine(fecha_fin, time.max)
        consulta_reservas = consulta_reservas.filter(
            Reserva.fecha_hora <= fin
        )
        consulta_pagos = consulta_pagos.filter(Pago.creado_en <= fin)

    return {
        "usuarios": db.query(Usuario).count(),
        "usuarios_activos": db.query(Usuario).filter(
            Usuario.estado == "ACTIVA"
        ).count(),
        "empresas": db.query(Empresa).count(),
        "reservas": consulta_reservas.count(),
        "pagos_confirmados": consulta_pagos.count(),
        "suscripciones_activas": db.query(Suscripcion).filter(
            Suscripcion.estado == "ACTIVA"
        ).count(),
        "fecha_inicio": fecha_inicio,
        "fecha_fin": fecha_fin
    }


@router.get("/reportes/reservas.csv")
def exportar_reservas(
    fecha_inicio: date | None = None,
    fecha_fin: date | None = None,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):
    if fecha_inicio and fecha_fin and fecha_inicio > fecha_fin:
        raise HTTPException(
            status_code=422,
            detail="La fecha inicial no puede ser posterior a la fecha final."
        )

    consulta = (
        db.query(Reserva, Servicio, Empresa, Usuario)
        .join(Servicio, Servicio.id_servicio == Reserva.id_servicio)
        .join(Empresa, Empresa.id_empresa == Servicio.id_empresa)
        .join(Usuario, Usuario.id_usuario == Reserva.id_usuario)
    )
    if fecha_inicio:
        consulta = consulta.filter(
            Reserva.fecha_hora >= datetime.combine(fecha_inicio, time.min)
        )
    if fecha_fin:
        consulta = consulta.filter(
            Reserva.fecha_hora <= datetime.combine(fecha_fin, time.max)
        )

    salida = StringIO()
    escritor = csv.writer(salida)
    escritor.writerow([
        "id_reserva",
        "fecha_hora",
        "estado",
        "cliente",
        "empresa",
        "servicio",
        "precio_total"
    ])
    for reserva, servicio, empresa, usuario in consulta.order_by(
        Reserva.fecha_hora.desc()
    ).all():
        escritor.writerow([
            reserva.id_reserva,
            reserva.fecha_hora.isoformat(),
            reserva.estado,
            f"{usuario.nombre_usuario} {usuario.apellido_usuario}",
            empresa.nombre_empresa,
            servicio.nombre_servicio,
            reserva.precio_total
        ])
    salida.seek(0)
    return StreamingResponse(
        iter([salida.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition":
                "attachment; filename=reservas_tuevento.csv"
        }
    )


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


def _filtrar_por_fecha(consulta, columna, fecha_inicio, fecha_fin):
    if fecha_inicio:
        consulta = consulta.filter(
            columna >= datetime.combine(fecha_inicio, time.min)
        )
    if fecha_fin:
        consulta = consulta.filter(
            columna <= datetime.combine(fecha_fin, time.max)
        )
    return consulta


@router.get("/reportes/{tipo}.{formato}")
def exportar_reporte(
    tipo: str,
    formato: str,
    fecha_inicio: date | None = None,
    fecha_fin: date | None = None,
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(get_admin_user)
):
    if formato not in {"csv", "xlsx"}:
        raise HTTPException(status_code=404, detail="Formato no soportado")
    if tipo not in {"empresas", "suscripciones", "eventos"}:
        raise HTTPException(status_code=404, detail="Reporte no encontrado")
    if fecha_inicio and fecha_fin and fecha_inicio > fecha_fin:
        raise HTTPException(
            status_code=422,
            detail="La fecha inicial no puede ser posterior a la fecha final."
        )

    if tipo == "empresas":
        filas = db.query(Empresa).all()
        encabezados = ["id_empresa", "nombre_empresa", "estado", "ciudad", "aprobada"]
        datos = [
            [fila.id_empresa, fila.nombre_empresa, fila.estado,
             fila.id_ciudad, getattr(fila, "aprobada", True)]
            for fila in filas
        ]
    elif tipo == "suscripciones":
        consulta = db.query(Suscripcion)
        filas = consulta.all()
        encabezados = [
            "id_empresa", "estado", "fecha_inicio",
            "fecha_vencimiento", "plan", "precio_mensual"
        ]
        datos = [
            [fila.id_empresa, fila.estado, str(fila.fecha_inicio or ""),
             str(fila.fecha_vencimiento or ""), fila.plan, fila.precio_mensual]
            for fila in filas
        ]
    else:
        consulta = db.query(Evento)
        filas = consulta.all()
        encabezados = [
            "id_evento", "nombre_evento", "descripcion", "id_empresa", "id_categoria"
        ]
        datos = [
            [fila.id_evento, fila.nombre_evento, fila.descripcion_evento,
             fila.id_empresa, fila.id_categoria]
            for fila in filas
        ]

    if formato == "csv":
        salida = StringIO()
        escritor = csv.writer(salida)
        escritor.writerow(encabezados)
        escritor.writerows(datos)
        salida.seek(0)
        return StreamingResponse(
            iter([salida.getvalue()]),
            media_type="text/csv",
            headers={
                "Content-Disposition":
                    f"attachment; filename={tipo}_tuevento.csv"
            }
        )

    libro = Workbook()
    hoja = libro.active
    hoja.title = tipo
    hoja.append(encabezados)
    for fila in datos:
        hoja.append(fila)
    contenido = BytesIO()
    libro.save(contenido)
    contenido.seek(0)
    return StreamingResponse(
        contenido,
        media_type=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        ),
        headers={
            "Content-Disposition":
                f"attachment; filename={tipo}_tuevento.xlsx"
        }
    )
