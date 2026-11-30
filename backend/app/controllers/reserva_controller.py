from fastapi import HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.empresa import Empresa
from app.models.resena import Resena
from app.models.reserva import Reserva
from app.models.usuario import Usuario
from app.models.servicio import Servicio
from app.models.notificacion import Notificacion
from datetime import datetime, timezone

from app.schemas.reserva_schema import ReservaCreate, ReservaEventoCreate


def validar_fecha_futura(fecha_hora: datetime) -> str | None:
    ahora = datetime.now(timezone.utc).replace(tzinfo=None)
    if fecha_hora.date() <= ahora.date():
        return "La fecha del evento debe ser posterior al día actual"
    return None


def _servicios_ocupados_en_fecha(
    db: Session,
    ids_servicios: list[int],
    fecha_hora: datetime
) -> set[int]:
    filas = (
        db.query(Reserva.id_servicio)
        .filter(
            Reserva.id_servicio.in_(ids_servicios),
            func.date(Reserva.fecha_hora) == fecha_hora.date(),
            func.upper(Reserva.estado).in_(("PENDIENTE", "ACEPTADA"))
        )
        .distinct()
        .all()
    )
    return {fila[0] for fila in filas}


def obtener_fechas_ocupadas(
    db: Session,
    ids_servicios: list[int]
) -> list[dict]:
    filas = (
        db.query(Reserva.id_servicio, func.date(Reserva.fecha_hora))
        .filter(
            Reserva.id_servicio.in_(ids_servicios),
            func.date(Reserva.fecha_hora) >= datetime.now().date(),
            func.upper(Reserva.estado).in_(("PENDIENTE", "ACEPTADA"))
        )
        .distinct()
        .order_by(Reserva.id_servicio, func.date(Reserva.fecha_hora))
        .all()
    )
    return [
        {"id_servicio": id_servicio, "fecha": str(fecha)}
        for id_servicio, fecha in filas
    ]


def obtener_reservas(db: Session):

    return db.query(Reserva).all()


def _detalle_reserva(
    reserva: Reserva,
    servicio: Servicio,
    empresa: Empresa,
    resena: Resena | None,
    usuario: Usuario | None = None
) -> dict:
    return {
        "id_reserva": reserva.id_reserva,
        "id_usuario": reserva.id_usuario,
        "id_servicio": servicio.id_servicio,
        "fecha_hora": reserva.fecha_hora,
        "estado": reserva.estado,
        "precio_total": reserva.precio_total,
        "tipo_evento": reserva.tipo_evento,
        "cantidad_personas": reserva.cantidad_personas,
        "mensaje": reserva.mensaje,
        "nombre_servicio": servicio.nombre_servicio,
        "descripcion_servicio": servicio.descripcion_servicio,
        "nombre_empresa": empresa.nombre_empresa,
        "id_resena": resena.id_resena if resena else None,
        "calificacion": resena.calificacion if resena else None,
        "nombre_cliente": (
            f"{usuario.nombre_usuario} {usuario.apellido_usuario}"
            if usuario else None
        ),
        "correo_cliente": usuario.correo_usuario if usuario else None
    }


def obtener_reservas_cliente(
    db: Session,
    id_usuario: int
) -> list[dict]:
    filas = (
        db.query(Reserva, Servicio, Empresa, Resena)
        .join(Servicio, Servicio.id_servicio == Reserva.id_servicio)
        .join(Empresa, Empresa.id_empresa == Servicio.id_empresa)
        .outerjoin(Resena, Resena.id_reserva == Reserva.id_reserva)
        .filter(Reserva.id_usuario == id_usuario)
        .order_by(Reserva.fecha_hora.desc(), Reserva.id_reserva.desc())
        .all()
    )

    return [
        _detalle_reserva(reserva, servicio, empresa, resena)
        for reserva, servicio, empresa, resena in filas
    ]


def obtener_solicitudes_empresa(
    db: Session,
    id_usuario: int
) -> list[dict]:
    filas = (
        db.query(Reserva, Servicio, Empresa, Resena, Usuario)
        .join(Servicio, Servicio.id_servicio == Reserva.id_servicio)
        .join(Empresa, Empresa.id_empresa == Servicio.id_empresa)
        .join(Usuario, Usuario.id_usuario == Reserva.id_usuario)
        .outerjoin(Resena, Resena.id_reserva == Reserva.id_reserva)
        .filter(Empresa.id_usuario == id_usuario)
        .order_by(Reserva.fecha_hora.desc(), Reserva.id_reserva.desc())
        .all()
    )

    return [
        _detalle_reserva(reserva, servicio, empresa, resena, usuario)
        for reserva, servicio, empresa, resena, usuario in filas
    ]


def obtener_reserva(
    db: Session,
    id_reserva: int
):

    return db.query(Reserva).filter(
        Reserva.id_reserva == id_reserva
    ).first()


def crear_reserva(
    db: Session,
    reserva: ReservaCreate
):

    # Verificar que el usuario exista
    usuario = db.query(Usuario).filter(
        Usuario.id_usuario == reserva.id_usuario
    ).first()

    if not usuario:
        return None, "El usuario indicado no existe"

    # Verificar que el servicio exista
    servicio = db.query(Servicio).filter(
        Servicio.id_servicio == reserva.id_servicio
    ).first()

    if not servicio:
        return None, "El servicio indicado no existe"

    error_fecha = validar_fecha_futura(reserva.fecha_hora)
    if error_fecha:
        return None, error_fecha

    empresa = db.query(Empresa).filter(
        Empresa.id_empresa == servicio.id_empresa
    ).with_for_update().first()
    if not empresa:
        return None, "La empresa asociada al servicio no existe"

    if _servicios_ocupados_en_fecha(
        db,
        [servicio.id_servicio],
        reserva.fecha_hora
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "La fecha seleccionada ya tiene una solicitud pendiente "
                "o aceptada para este servicio."
            )
        )

    nueva_reserva = Reserva(
        id_usuario=reserva.id_usuario,
        id_servicio=reserva.id_servicio,
        fecha_hora=reserva.fecha_hora,
        estado=reserva.estado,
        precio_total=reserva.precio_total,
        tipo_evento=reserva.tipo_evento,
        cantidad_personas=reserva.cantidad_personas,
        mensaje=reserva.mensaje
    )

    db.add(nueva_reserva)
    db.flush()
    db.add(Notificacion(
        id_usuario=empresa.id_usuario,
        titulo="Nueva solicitud de servicio",
        mensaje=(
            f"Recibiste la solicitud #{nueva_reserva.id_reserva} "
            f"para {servicio.nombre_servicio}."
        ),
        leida=False,
        creada_en=datetime.now(timezone.utc).replace(tzinfo=None)
    ))
    db.commit()
    db.refresh(nueva_reserva)

    return nueva_reserva, None


def crear_reservas_evento(
    db: Session,
    solicitud: ReservaEventoCreate
):
    usuario = db.query(Usuario).filter(
        Usuario.id_usuario == solicitud.id_usuario
    ).first()

    if not usuario:
        return None, "El usuario indicado no existe"

    ids_servicios = list(dict.fromkeys(solicitud.id_servicios))
    if not ids_servicios:
        return None, "Debes seleccionar al menos un servicio"

    servicios = (
        db.query(Servicio)
        .filter(Servicio.id_servicio.in_(ids_servicios))
        .all()
    )

    servicios_por_id = {
        servicio.id_servicio: servicio
        for servicio in servicios
    }

    faltantes = [
        id_servicio
        for id_servicio in ids_servicios
        if id_servicio not in servicios_por_id
    ]
    if faltantes:
        return None, "Uno o más servicios indicados no existen"

    ids_empresas = sorted({
        servicio.id_empresa
        for servicio in servicios
    })
    empresas = (
        db.query(Empresa)
        .filter(Empresa.id_empresa.in_(ids_empresas))
        .order_by(Empresa.id_empresa)
        .with_for_update()
        .all()
    )
    empresas_por_id = {
        empresa.id_empresa: empresa
        for empresa in empresas
    }
    if len(empresas_por_id) != len(ids_empresas):
        return None, "La empresa asociada a uno de los servicios no existe"

    servicios_ocupados = _servicios_ocupados_en_fecha(
        db,
        ids_servicios,
        solicitud.fecha_hora
    )
    if servicios_ocupados:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "La fecha seleccionada ya tiene una solicitud pendiente "
                "o aceptada para uno de los servicios elegidos."
            )
        )

    nuevas_reservas = []
    for id_servicio in ids_servicios:
        servicio = servicios_por_id[id_servicio]
        error_fecha = validar_fecha_futura(solicitud.fecha_hora)
        if error_fecha:
            return None, error_fecha
        nueva_reserva = Reserva(
            id_usuario=solicitud.id_usuario,
            id_servicio=id_servicio,
            fecha_hora=solicitud.fecha_hora,
            estado="PENDIENTE",
            precio_total=servicio.precio_referencia or 0,
            tipo_evento=solicitud.tipo_evento,
            cantidad_personas=solicitud.cantidad_personas,
            mensaje=solicitud.mensaje
        )
        db.add(nueva_reserva)
        nuevas_reservas.append(nueva_reserva)
        empresa = empresas_por_id[servicio.id_empresa]
        db.add(Notificacion(
            id_usuario=empresa.id_usuario,
            titulo="Nueva solicitud de servicio",
            mensaje=(
                f"Recibiste una solicitud para "
                f"{servicio.nombre_servicio}."
            ),
            leida=False,
            creada_en=datetime.now(timezone.utc).replace(tzinfo=None)
        ))

    try:
        db.commit()
        for reserva in nuevas_reservas:
            db.refresh(reserva)
    except Exception:
        db.rollback()
        raise

    return nuevas_reservas, None


def actualizar_estado_reserva(
    db: Session,
    id_reserva: int,
    id_usuario_empresa: int,
    nuevo_estado: str
) -> Reserva:
    reserva = (
        db.query(Reserva)
        .join(Servicio, Servicio.id_servicio == Reserva.id_servicio)
        .join(Empresa, Empresa.id_empresa == Servicio.id_empresa)
        .filter(
            Reserva.id_reserva == id_reserva,
            Empresa.id_usuario == id_usuario_empresa
        )
        .first()
    )

    if not reserva:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró esta solicitud para tu empresa."
        )

    estado_actual = reserva.estado.upper()
    if nuevo_estado in {"ACEPTADA", "RECHAZADA"}:
        if estado_actual != "PENDIENTE":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Solo puedes responder solicitudes pendientes."
            )
    elif nuevo_estado == "FINALIZADA":
        if estado_actual != "ACEPTADA":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Solo puedes finalizar solicitudes aceptadas."
            )
    else:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Estado de solicitud no válido."
        )

    reserva.estado = nuevo_estado
    db.add(Notificacion(
        id_usuario=reserva.id_usuario,
        titulo="Actualización de solicitud",
        mensaje=(
            f"Tu solicitud #{reserva.id_reserva} fue "
            f"{nuevo_estado.lower()}."
        ),
        leida=False,
        creada_en=datetime.now(timezone.utc).replace(tzinfo=None)
    ))
    db.commit()
    db.refresh(reserva)
    return reserva


def eliminar_reserva(
    db: Session,
    id_reserva: int
):

    reserva = (
        db.query(Reserva)
        .filter(
            Reserva.id_reserva == id_reserva
        )
        .first()
    )

    if not reserva:
        return None

    db.delete(reserva)
    db.commit()

    return reserva
