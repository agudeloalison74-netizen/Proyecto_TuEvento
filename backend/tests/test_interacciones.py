from datetime import datetime, timedelta
from decimal import Decimal

from app.models.ciudad import Ciudad
from app.models.departamento import Departamento
from app.models.empresa import Empresa
from app.models.reserva import Reserva
from app.models.servicio import Servicio
from app.models.disponibilidad import Disponibilidad
from app.models.notificacion import Notificacion
from tests.conftest import (
    TestingSessionLocal,
    admin_headers,
    crear_usuario_empresa_test
)


def crear_usuario_y_headers(client, correo, rol):
    if rol.lower() == "empresa":
        with TestingSessionLocal() as db:
            return crear_usuario_empresa_test(db, correo)

    datos = {
        "nombre_usuario": "Usuario",
        "apellido_usuario": "Prueba",
        "correo_usuario": correo,
        "telefono_usuario": "3001234567",
        "contrasena_usuario": "Prueba#2026",
        "rol": rol
    }
    registro = client.post(
        "/api/v1/usuarios/auth/registro",
        json=datos
    )
    assert registro.status_code == 201

    login = client.post(
        "/api/v1/usuarios/auth/login",
        json={
            "correo_usuario": correo,
            "contrasena_usuario": datos["contrasena_usuario"]
        }
    )
    assert login.status_code == 200
    return (
        registro.json()["id_usuario"],
        {"Authorization": f"Bearer {login.json()['access_token']}"}
    )


def crear_empresa_con_servicio(db, id_usuario, nit="900123456", id_servicio=1):
    db.add(Departamento(
        id_departamento=1,
        nombre_departamento="Cundinamarca"
    ))
    db.commit()
    db.add(Ciudad(
        id_ciudad=1,
        nombre_ciudad="Bogota",
        id_departamento=1
    ))
    db.commit()
    db.add(Empresa(
        id_empresa=nit,
        nombre_empresa="Eventos Prueba",
        descripcion_empresa="Servicios para eventos",
        contacto_empresa="3007654321",
        direccion_empresa="Calle 10",
        id_ciudad=1,
        id_usuario=id_usuario
    ))
    db.commit()
    db.add(Servicio(
        id_servicio=id_servicio,
        nombre_servicio="Decoración",
        descripcion_servicio="Decoración para eventos",
        precio_referencia=Decimal("250000"),
        id_empresa=nit
    ))
    db.commit()


def crear_reserva(db, id_usuario, id_servicio=1, estado="PENDIENTE", fecha=None):
    reserva = Reserva(
        id_usuario=id_usuario,
        id_servicio=id_servicio,
        fecha_hora=fecha or datetime.now() + timedelta(days=4),
        estado=estado,
        precio_total=Decimal("250000"),
        tipo_evento="Cumpleaños",
        cantidad_personas=30,
        mensaje="Preferimos decoración lavanda."
    )
    db.add(reserva)
    db.commit()
    db.refresh(reserva)
    return reserva


def test_admin_lista_reservas_pasadas_y_nuevas_reservas_siguen_validandose(
    client,
    db
):
    id_cliente, headers_cliente = crear_usuario_y_headers(
        client,
        "cliente-reserva-historica@test.com",
        "cliente"
    )
    id_empresa_usuario, _headers_empresa = crear_usuario_y_headers(
        client,
        "empresa-reserva-historica@test.com",
        "empresa"
    )
    crear_empresa_con_servicio(db, id_empresa_usuario)
    fecha_pasada = datetime.now() - timedelta(days=1)
    crear_reserva(db, id_cliente, fecha=fecha_pasada)

    reservas = client.get(
        "/api/v1/reservas/",
        headers=admin_headers(client)
    )
    assert reservas.status_code == 200
    assert len(reservas.json()) == 1
    assert reservas.json()[0]["id_reserva"]

    solicitud_pasada = client.post(
        "/api/v1/reservas/",
        headers=headers_cliente,
        json={
            "id_usuario": id_cliente,
            "id_servicio": 1,
            "fecha_hora": fecha_pasada.isoformat(),
            "estado": "PENDIENTE",
            "precio_total": "250000",
            "tipo_evento": "Cumpleaños"
        }
    )
    assert solicitud_pasada.status_code == 422


def test_calendario_oculta_solo_servicios_con_reservas_activas(client, db):
    id_cliente, headers_cliente = crear_usuario_y_headers(
        client,
        "cliente-calendario@test.com",
        "cliente"
    )
    id_empresa_usuario, _headers_empresa = crear_usuario_y_headers(
        client,
        "empresa-calendario@test.com",
        "empresa"
    )
    crear_empresa_con_servicio(db, id_empresa_usuario)
    db.add(Servicio(
        id_servicio=2,
        nombre_servicio="Catering",
        descripcion_servicio="Comida para eventos",
        precio_referencia=Decimal("100000"),
        id_empresa="900123456"
    ))
    db.commit()
    fecha = datetime.now() + timedelta(days=10)
    crear_reserva(
        db,
        id_cliente,
        id_servicio=1,
        estado="PENDIENTE",
        fecha=fecha
    )

    fechas = client.get(
        "/api/v1/reservas/fechas-ocupadas",
        params=[("id_servicio", 1), ("id_servicio", 2)]
    )
    assert fechas.status_code == 200
    assert fechas.json() == [
        {"id_servicio": 1, "fecha": fecha.date().isoformat()}
    ]

    servicio_ocupado = client.post(
        "/api/v1/reservas/",
        headers=headers_cliente,
        json={
            "id_usuario": id_cliente,
            "id_servicio": 1,
            "fecha_hora": fecha.isoformat(),
            "estado": "PENDIENTE",
            "precio_total": "250000"
        }
    )
    assert servicio_ocupado.status_code == 409

    otro_servicio = client.post(
        "/api/v1/reservas/",
        headers=headers_cliente,
        json={
            "id_usuario": id_cliente,
            "id_servicio": 2,
            "fecha_hora": fecha.isoformat(),
            "estado": "PENDIENTE",
            "precio_total": "100000"
        }
    )
    assert otro_servicio.status_code == 201


def test_fechas_ocupadas_incluyen_aceptadas_y_excluyen_rechazadas(client, db):
    id_cliente, _headers_cliente = crear_usuario_y_headers(
        client,
        "cliente-estados-calendario@test.com",
        "cliente"
    )
    id_empresa_usuario, _headers_empresa = crear_usuario_y_headers(
        client,
        "empresa-estados-calendario@test.com",
        "empresa"
    )
    crear_empresa_con_servicio(db, id_empresa_usuario)
    db.add(Servicio(
        id_servicio=2,
        nombre_servicio="Catering",
        descripcion_servicio="Comida para eventos",
        precio_referencia=Decimal("100000"),
        id_empresa="900123456"
    ))
    db.commit()
    fecha_pendiente = datetime.now() + timedelta(days=15)
    fecha_aceptada = datetime.now() + timedelta(days=16)
    crear_reserva(
        db,
        id_cliente,
        id_servicio=1,
        estado="PENDIENTE",
        fecha=fecha_pendiente
    )
    crear_reserva(
        db,
        id_cliente,
        id_servicio=2,
        estado="ACEPTADA",
        fecha=fecha_aceptada
    )

    fechas = client.get(
        "/api/v1/reservas/fechas-ocupadas",
        params=[("id_servicio", 1), ("id_servicio", 2)]
    )
    assert fechas.status_code == 200
    assert len(fechas.json()) == 2
    assert {item["fecha"] for item in fechas.json()} == {
        fecha_pendiente.date().isoformat(),
        fecha_aceptada.date().isoformat()
    }

    db.query(Reserva).filter(
        Reserva.id_servicio == 1
    ).one().estado = "RECHAZADA"
    db.commit()
    fechas_actualizadas = client.get(
        "/api/v1/reservas/fechas-ocupadas",
        params=[("id_servicio", 1), ("id_servicio", 2)]
    )
    assert fechas_actualizadas.status_code == 200
    assert fechas_actualizadas.json() == [
        {"id_servicio": 2, "fecha": fecha_aceptada.date().isoformat()}
    ]


def test_reservas_de_evento_no_se_bloquean_entre_si(client, db):
    id_cliente, headers_cliente = crear_usuario_y_headers(
        client,
        "cliente-paquete-calendario@test.com",
        "cliente"
    )
    id_empresa_usuario, _headers_empresa = crear_usuario_y_headers(
        client,
        "empresa-paquete-calendario@test.com",
        "empresa"
    )
    crear_empresa_con_servicio(db, id_empresa_usuario)
    db.add(Servicio(
        id_servicio=2,
        nombre_servicio="Catering",
        descripcion_servicio="Comida para eventos",
        precio_referencia=Decimal("100000"),
        id_empresa="900123456"
    ))
    db.commit()
    fecha = datetime.now() + timedelta(days=12)

    respuesta = client.post(
        "/api/v1/reservas/evento",
        headers=headers_cliente,
        json={
            "id_usuario": id_cliente,
            "id_servicios": [1, 2],
            "fecha_hora": fecha.isoformat(),
            "tipo_evento": "Matrimonio",
            "cantidad_personas": 40
        }
    )

    assert respuesta.status_code == 201
    assert len(respuesta.json()) == 2
    assert {item["id_servicio"] for item in respuesta.json()} == {1, 2}


def test_cliente_y_empresa_consultan_y_responden_solicitudes(client, db):
    id_cliente, headers_cliente = crear_usuario_y_headers(
        client,
        "cliente-interacciones@test.com",
        "cliente"
    )
    _, headers_otro_cliente = crear_usuario_y_headers(
        client,
        "cliente-ajeno-interacciones@test.com",
        "cliente"
    )
    id_empresa_usuario, headers_empresa = crear_usuario_y_headers(
        client,
        "empresa-interacciones@test.com",
        "empresa"
    )
    crear_empresa_con_servicio(db, id_empresa_usuario)
    id_otra_empresa_usuario, headers_otra_empresa = crear_usuario_y_headers(
        client,
        "empresa-ajena-interacciones@test.com",
        "empresa"
    )
    db.add(Empresa(
        id_empresa="900123457",
        nombre_empresa="Otra empresa",
        descripcion_empresa="Otra empresa de eventos",
        contacto_empresa="3000000000",
        direccion_empresa="Carrera 10",
        id_ciudad=1,
        id_usuario=id_otra_empresa_usuario
    ))
    db.commit()
    reserva = crear_reserva(db, id_cliente)

    historial = client.get(
        "/api/v1/reservas/mis-reservas",
        headers=headers_cliente
    )
    assert historial.status_code == 200
    assert historial.json()[0]["id_reserva"] == reserva.id_reserva
    assert historial.json()[0]["nombre_servicio"] == "Decoración"
    assert historial.json()[0]["tipo_evento"] == "Cumpleaños"
    historial_ajeno = client.get(
        "/api/v1/reservas/mis-reservas",
        headers=headers_otro_cliente
    )
    assert historial_ajeno.json() == []

    solicitudes = client.get(
        "/api/v1/reservas/solicitudes-empresa",
        headers=headers_empresa
    )
    assert solicitudes.status_code == 200
    assert solicitudes.json()[0]["correo_cliente"] == "cliente-interacciones@test.com"
    assert solicitudes.json()[0]["mensaje"] == "Preferimos decoración lavanda."
    solicitudes_otra_empresa = client.get(
        "/api/v1/reservas/solicitudes-empresa",
        headers=headers_otra_empresa
    )
    assert solicitudes_otra_empresa.json() == []

    ajena_no_autorizada = client.patch(
        f"/api/v1/reservas/{reserva.id_reserva}/estado",
        headers=headers_otra_empresa,
        json={"estado": "ACEPTADA"}
    )
    assert ajena_no_autorizada.status_code == 404

    actualizada = client.patch(
        f"/api/v1/reservas/{reserva.id_reserva}/estado",
        headers=headers_empresa,
        json={"estado": "ACEPTADA"}
    )
    assert actualizada.status_code == 200
    assert actualizada.json()["estado"] == "ACEPTADA"

    repetida = client.patch(
        f"/api/v1/reservas/{reserva.id_reserva}/estado",
        headers=headers_empresa,
        json={"estado": "RECHAZADA"}
    )
    assert repetida.status_code == 409


def test_empresa_finaliza_solicitud_y_genera_notificacion(client, db):
    id_cliente, headers_cliente = crear_usuario_y_headers(
        client,
        "cliente-finalizar@test.com",
        "cliente"
    )
    id_empresa_usuario, headers_empresa = crear_usuario_y_headers(
        client,
        "empresa-finalizar@test.com",
        "empresa"
    )
    crear_empresa_con_servicio(db, id_empresa_usuario)
    reserva = crear_reserva(
        db,
        id_cliente,
        estado="PENDIENTE"
    )

    aceptada = client.patch(
        f"/api/v1/reservas/{reserva.id_reserva}/estado",
        headers=headers_empresa,
        json={"estado": "ACEPTADA"}
    )
    assert aceptada.status_code == 200

    finalizada = client.patch(
        f"/api/v1/reservas/{reserva.id_reserva}/estado",
        headers=headers_empresa,
        json={"estado": "FINALIZADA"}
    )
    assert finalizada.status_code == 200
    assert finalizada.json()["estado"] == "FINALIZADA"

    notificaciones = client.get(
        "/api/v1/notificaciones/",
        headers=headers_cliente
    )
    assert notificaciones.status_code == 200
    assert any(
        "finalizada" in item["mensaje"].lower()
        for item in notificaciones.json()
    )


def test_reservas_bloquean_solo_la_fecha_del_servicio(client, db):
    id_cliente, headers_cliente = crear_usuario_y_headers(
        client,
        "cliente-disponibilidad@test.com",
        "cliente"
    )
    id_empresa_usuario, _headers_empresa = crear_usuario_y_headers(
        client,
        "empresa-disponibilidad@test.com",
        "empresa"
    )
    crear_empresa_con_servicio(db, id_empresa_usuario)

    fecha_reserva = datetime.now() + timedelta(days=5)
    db.add(Disponibilidad(
        fecha_hora=fecha_reserva,
        estado="DISPONIBLE",
        id_servicio=1
    ))
    db.commit()

    payload = {
        "id_usuario": id_cliente,
        "id_servicio": 1,
        "fecha_hora": fecha_reserva.isoformat(),
        "estado": "PENDIENTE",
        "precio_total": "250000",
        "tipo_evento": "Boda",
        "cantidad_personas": 100,
        "mensaje": "Servicio para el evento."
    }

    primera = client.post(
        "/api/v1/reservas/",
        headers=headers_cliente,
        json=payload
    )
    assert primera.status_code == 201

    segunda = client.post(
        "/api/v1/reservas/",
        headers=headers_cliente,
        json=payload
    )
    assert segunda.status_code == 409

    disponibilidad = db.query(Disponibilidad).filter(
        Disponibilidad.id_servicio == 1
    ).first()
    disponibilidad.estado = "Agotado"
    db.commit()

    otra_fecha = datetime.now() + timedelta(days=8)
    reserva_otra_fecha = client.post(
        "/api/v1/reservas/",
        headers=headers_cliente,
        json={
            **payload,
            "fecha_hora": otra_fecha.isoformat()
        }
    )
    assert reserva_otra_fecha.status_code == 201


def test_crear_evento_con_varias_reservas_es_atomico(client, db):
    id_cliente, headers_cliente = crear_usuario_y_headers(
        client,
        "cliente-evento-batch@test.com",
        "cliente"
    )
    id_empresa_usuario, _headers_empresa = crear_usuario_y_headers(
        client,
        "empresa-evento-batch@test.com",
        "empresa"
    )
    crear_empresa_con_servicio(db, id_empresa_usuario)

    db.add(Servicio(
        id_servicio=2,
        nombre_servicio="Sonido",
        descripcion_servicio="Sonido profesional",
        precio_referencia=Decimal("180000"),
        id_empresa="900123456"
    ))
    db.commit()
    fecha_evento = datetime.now() + timedelta(days=7)
    db.add_all([
        Disponibilidad(
            fecha_hora=fecha_evento,
            estado="DISPONIBLE",
            id_servicio=1
        ),
        Disponibilidad(
            fecha_hora=fecha_evento,
            estado="DISPONIBLE",
            id_servicio=2
        )
    ])
    db.commit()

    payload = {
        "id_usuario": id_cliente,
        "id_servicios": [1, 2],
        "fecha_hora": fecha_evento.isoformat(),
        "tipo_evento": "Conferencia",
        "cantidad_personas": 80,
        "mensaje": "Servicios para el evento."
    }

    creada = client.post(
        "/api/v1/reservas/evento",
        headers=headers_cliente,
        json=payload
    )
    assert creada.status_code == 201
    assert len(creada.json()) == 2
    assert {item["id_servicio"] for item in creada.json()} == {1, 2}

    fecha_bloqueada = datetime.now() + timedelta(days=14)
    crear_reserva(
        db,
        id_cliente,
        id_servicio=2,
        estado="PENDIENTE",
        fecha=fecha_bloqueada
    )

    reservas_antes = db.query(Reserva).count()
    rechazada = client.post(
        "/api/v1/reservas/evento",
        headers=headers_cliente,
        json={
            **payload,
            "fecha_hora": fecha_bloqueada.isoformat()
        }
    )
    assert rechazada.status_code == 409
    assert db.query(Reserva).count() == reservas_antes


def test_cliente_puede_puntuar_servicio_realizado_y_empresa_responder(client, db):
    id_cliente, headers_cliente = crear_usuario_y_headers(
        client,
        "cliente-resena@test.com",
        "cliente"
    )
    _, headers_otro_cliente = crear_usuario_y_headers(
        client,
        "cliente-ajeno-resena@test.com",
        "cliente"
    )
    id_empresa_usuario, headers_empresa = crear_usuario_y_headers(
        client,
        "empresa-resena@test.com",
        "empresa"
    )
    crear_empresa_con_servicio(db, id_empresa_usuario)
    id_otra_empresa_usuario, headers_otra_empresa = crear_usuario_y_headers(
        client,
        "empresa-ajena-resena@test.com",
        "empresa"
    )
    db.add(Empresa(
        id_empresa="900123457",
        nombre_empresa="Otra empresa",
        descripcion_empresa="Otra empresa de eventos",
        contacto_empresa="3000000000",
        direccion_empresa="Carrera 10",
        id_ciudad=1,
        id_usuario=id_otra_empresa_usuario
    ))
    db.commit()
    reserva = crear_reserva(
        db,
        id_cliente,
        estado="FINALIZADA",
        fecha=datetime.now() - timedelta(days=1)
    )

    creada = client.post(
        "/api/v1/resenas/",
        headers=headers_cliente,
        json={
            "id_reserva": reserva.id_reserva,
            "descripcion_resena": "El servicio quedó muy bien.",
            "calificacion": 5
        }
    )
    assert creada.status_code == 201
    assert creada.json()["calificacion"] == 5

    resena_id = creada.json()["id_resena"]
    edicion_ajena = client.put(
        f"/api/v1/resenas/{resena_id}",
        headers=headers_otro_cliente,
        json={
            "descripcion_resena": "Comentario ajeno.",
            "calificacion": 1
        }
    )
    assert edicion_ajena.status_code == 404

    editada = client.put(
        f"/api/v1/resenas/{resena_id}",
        headers=headers_cliente,
        json={
            "descripcion_resena": "Actualicé mi opinión.",
            "calificacion": 4
        }
    )
    assert editada.status_code == 200
    assert editada.json()["descripcion_resena"] == "Actualicé mi opinión."
    assert editada.json()["calificacion"] == 4

    resenas_no_aprobadas = client.get(
        "/api/v1/resenas/publicas",
        params={"id_empresa": "900123456"}
    )
    assert resenas_no_aprobadas.status_code == 200
    assert resenas_no_aprobadas.json() == []

    from tests.conftest import admin_headers
    headers_admin = admin_headers(client)
    aprobada = client.patch(
        f"/api/v1/admin/moderacion/resenas/{resena_id}",
        headers=headers_admin,
        json={"estado": "APROBADO"}
    )
    assert aprobada.status_code == 200

    resenas_publicas = client.get(
        "/api/v1/resenas/publicas",
        params={"id_empresa": "900123456"}
    )
    assert len(resenas_publicas.json()) == 1
    assert resenas_publicas.json()[0]["calificacion"] == 4

    comentarios_cliente = client.get(
        "/api/v1/resenas/mis-resenas",
        headers=headers_cliente
    )
    assert comentarios_cliente.status_code == 200
    assert comentarios_cliente.json()[0]["nombre_servicio"] == "Decoración"
    comentarios_ajenos = client.get(
        "/api/v1/resenas/mis-resenas",
        headers=headers_otro_cliente
    )
    assert comentarios_ajenos.json() == []

    comentarios_empresa = client.get(
        "/api/v1/resenas/empresa",
        headers=headers_empresa
    )
    assert comentarios_empresa.status_code == 200
    assert comentarios_empresa.json()[0]["nombre_cliente"] == "Usuario Prueba"
    comentarios_otra_empresa = client.get(
        "/api/v1/resenas/empresa",
        headers=headers_otra_empresa
    )
    assert comentarios_otra_empresa.json() == []

    respuesta_no_autorizada = client.put(
        f"/api/v1/resenas/{creada.json()['id_resena']}/respuesta",
        headers=headers_otra_empresa,
        json={"respuesta_empresa": "Comentario ajeno."}
    )
    assert respuesta_no_autorizada.status_code == 404

    respuesta = client.put(
        f"/api/v1/resenas/{creada.json()['id_resena']}/respuesta",
        headers=headers_empresa,
        json={"respuesta_empresa": "Gracias por elegirnos."}
    )
    assert respuesta.status_code == 200
    assert respuesta.json()["respuesta_empresa"] == "Gracias por elegirnos."

    comentarios_actualizados = client.get(
        "/api/v1/resenas/mis-resenas",
        headers=headers_cliente
    )
    assert comentarios_actualizados.json()[0]["respuesta_empresa"] == "Gracias por elegirnos."


def test_resena_solo_se_permite_al_cliente_dueno_despues_del_evento(client, db):
    id_cliente, headers_cliente = crear_usuario_y_headers(
        client,
        "cliente-dueno@test.com",
        "cliente"
    )
    id_otro_cliente, headers_otro = crear_usuario_y_headers(
        client,
        "cliente-ajeno@test.com",
        "cliente"
    )
    id_empresa_usuario, _ = crear_usuario_y_headers(
        client,
        "empresa-validacion@test.com",
        "empresa"
    )
    crear_empresa_con_servicio(db, id_empresa_usuario)
    reserva = crear_reserva(db, id_cliente)

    payload = {
        "id_reserva": reserva.id_reserva,
        "descripcion_resena": "Buen servicio.",
        "calificacion": 4
    }
    ajeno = client.post(
        "/api/v1/resenas/",
        headers=headers_otro,
        json=payload
    )
    assert ajeno.status_code == 403

    pendiente = client.post(
        "/api/v1/resenas/",
        headers=headers_cliente,
        json=payload
    )
    assert pendiente.status_code == 400

    puntuacion_fuera_de_rango = client.post(
        "/api/v1/resenas/",
        headers=headers_cliente,
        json={**payload, "calificacion": 6}
    )
    assert puntuacion_fuera_de_rango.status_code == 422


def test_crear_reserva_guarda_datos_y_no_permite_suplantar_cliente(client, db):
    id_cliente, headers_cliente = crear_usuario_y_headers(
        client,
        "cliente-reserva@test.com",
        "cliente"
    )
    id_empresa_usuario, headers_empresa = crear_usuario_y_headers(
        client,
        "empresa-reserva@test.com",
        "empresa"
    )
    crear_empresa_con_servicio(db, id_empresa_usuario)
    fecha_reserva = datetime.now() + timedelta(days=3)
    db.add(Disponibilidad(
        fecha_hora=fecha_reserva,
        estado="DISPONIBLE",
        id_servicio=1
    ))
    db.commit()
    payload = {
        "id_usuario": id_cliente,
        "id_servicio": 1,
        "fecha_hora": fecha_reserva.isoformat(),
        "estado": "PENDIENTE",
        "precio_total": 250000,
        "tipo_evento": "Matrimonio",
        "cantidad_personas": 80,
        "mensaje": "Ceremonia al aire libre."
    }

    creada = client.post(
        "/api/v1/reservas/",
        headers=headers_cliente,
        json=payload
    )
    assert creada.status_code == 201
    assert creada.json()["tipo_evento"] == "Matrimonio"

    notificaciones_empresa = client.get(
        "/api/v1/notificaciones/",
        headers=headers_empresa
    )
    assert notificaciones_empresa.status_code == 200
    assert len(notificaciones_empresa.json()) == 1
    assert notificaciones_empresa.json()[0]["titulo"] == (
        "Nueva solicitud de servicio"
    )

    suplantada = client.post(
        "/api/v1/reservas/",
        headers=headers_empresa,
        json={**payload, "id_usuario": id_empresa_usuario}
    )
    assert suplantada.status_code == 403
