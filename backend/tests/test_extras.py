from datetime import datetime, timezone

from tests.test_autenticacion import datos_usuario
from app.models.departamento import Departamento
from app.models.ciudad import Ciudad
from app.models.empresa import Empresa
from app.models.notificacion import Notificacion
from tests.conftest import crear_usuario_empresa_test


def crear_cliente_y_headers(client, correo="extra@test.com"):
    datos = datos_usuario()
    datos["correo_usuario"] = correo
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
    return (
        registro.json()["id_usuario"],
        {"Authorization": f"Bearer {login.json()['access_token']}"}
    )


def crear_empresa_basica(
    client,
    db,
    correo="empresa-extra@test.com",
    id_empresa="900-EXTRA"
):
    id_usuario, headers = crear_usuario_empresa_test(db, correo)

    if not db.query(Departamento).filter(
        Departamento.id_departamento == 1
    ).first():
        db.add(Departamento(
            id_departamento=1,
            nombre_departamento="Cundinamarca"
        ))
        db.commit()
    if not db.query(Ciudad).filter(Ciudad.id_ciudad == 1).first():
        db.add(Ciudad(
            id_ciudad=1,
            nombre_ciudad="Bogota",
            id_departamento=1
        ))
        db.commit()
    db.add(Empresa(
        id_empresa=id_empresa,
        nombre_empresa=f"Empresa {id_empresa}",
        descripcion_empresa="Prueba",
        contacto_empresa="3000000000",
        direccion_empresa="Calle 1",
        id_ciudad=1,
        id_usuario=id_usuario
    ))
    db.commit()
    return id_usuario, headers


def test_favoritos_mensajes_suscripcion_y_notificaciones(client, db):
    id_cliente, headers_cliente = crear_cliente_y_headers(client)
    id_empresa, headers_empresa = crear_empresa_basica(client, db)

    favorito = client.post(
        "/api/v1/favoritos/900-EXTRA",
        headers=headers_cliente
    )
    assert favorito.status_code == 200

    favoritos = client.get(
        "/api/v1/favoritos/",
        headers=headers_cliente
    )
    assert favoritos.status_code == 200
    assert favoritos.json()[0]["id_empresa"] == "900-EXTRA"

    eliminado = client.delete(
        "/api/v1/favoritos/900-EXTRA",
        headers=headers_cliente
    )
    assert eliminado.status_code == 204

    mensaje = client.post(
        "/api/v1/mensajes/",
        headers=headers_cliente,
        json={
            "id_empresa": "900-EXTRA",
            "contenido": "Hola, necesito información."
        }
    )
    assert mensaje.status_code == 201

    destinatario_incorrecto = client.post(
        "/api/v1/mensajes/",
        headers=headers_cliente,
        json={
            "id_empresa": "900-EXTRA",
            "id_destinatario": id_empresa + 999999,
            "contenido": "No se puede suplantar el destinatario."
        }
    )
    assert destinatario_incorrecto.status_code == 403

    respuesta = client.post(
        "/api/v1/mensajes/",
        headers=headers_empresa,
        json={
            "id_empresa": "900-EXTRA",
            "id_destinatario": id_cliente,
            "contenido": "Claro, con gusto te ayudamos."
        }
    )
    assert respuesta.status_code == 201

    sin_conversacion = client.post(
        "/api/v1/mensajes/",
        headers=headers_empresa,
        json={
            "id_empresa": "900-EXTRA",
            "id_destinatario": 999999,
            "contenido": "Mensaje sin conversación."
        }
    )
    assert sin_conversacion.status_code == 403

    mensajes = client.get(
        "/api/v1/mensajes/",
        headers=headers_empresa
    )
    assert mensajes.status_code == 200
    assert mensajes.json()[0]["contenido"] == "Hola, necesito información."

    mensajes_empresa = client.get(
        "/api/v1/mensajes/empresa",
        headers=headers_empresa
    )
    assert mensajes_empresa.status_code == 200
    assert mensajes_empresa.json()[0]["id_empresa"] == "900-EXTRA"

    suscripcion = client.get(
        "/api/v1/suscripciones/mi-suscripcion",
        headers=headers_empresa
    )
    assert suscripcion.status_code == 200
    assert suscripcion.json()["estado"] == "PENDIENTE"

    notificaciones = client.get(
        "/api/v1/notificaciones/",
        headers=headers_cliente
    )
    assert notificaciones.status_code == 200


def test_pago_simulado_suscripcion_empresa(client, db):
    _id_usuario, headers_empresa = crear_empresa_basica(
        client,
        db,
        correo="suscripcion-pago@test.com",
        id_empresa="900-PAGO"
    )

    rechazo = client.post(
        "/api/v1/suscripciones/pagar",
        headers=headers_empresa,
        json={
            "monto": 50000,
            "metodo_pago": "PSE",
            "simular_fallo": True
        }
    )
    assert rechazo.status_code == 402

    confirmado = client.post(
        "/api/v1/suscripciones/pagar",
        headers=headers_empresa,
        json={
            "monto": 50000,
            "metodo_pago": "PSE",
            "simular_fallo": False
        }
    )
    assert confirmado.status_code == 200
    assert confirmado.json()["estado"] == "CONFIRMADO"

    suscripcion = client.get(
        "/api/v1/suscripciones/mi-suscripcion",
        headers=headers_empresa
    )
    assert suscripcion.status_code == 200
    assert suscripcion.json()["estado"] == "ACTIVA"
    assert suscripcion.json()["fecha_vencimiento"]


def test_mensajes_y_notificaciones_solo_son_visibles_a_sus_participantes(
    client,
    db
):
    id_cliente, headers_cliente = crear_cliente_y_headers(
        client,
        correo="privacidad-cliente@test.com"
    )
    _, headers_otro_cliente = crear_cliente_y_headers(
        client,
        correo="privacidad-otro@test.com"
    )
    _, headers_empresa = crear_empresa_basica(
        client,
        db,
        correo="privacidad-empresa@test.com"
    )
    _, headers_otra_empresa = crear_empresa_basica(
        client,
        db,
        correo="privacidad-otra-empresa@test.com",
        id_empresa="900-OTRA"
    )

    enviado = client.post(
        "/api/v1/mensajes/",
        headers=headers_cliente,
        json={
            "id_empresa": "900-EXTRA",
            "contenido": "Consulta privada"
        }
    )
    assert enviado.status_code == 201
    notificacion = Notificacion(
        id_usuario=id_cliente,
        titulo="Solicitud actualizada",
        mensaje="La empresa actualizó tu solicitud",
        leida=False,
        creada_en=datetime.now(timezone.utc).replace(tzinfo=None)
    )
    db.add(notificacion)
    db.flush()
    id_notificacion = notificacion.id_notificacion
    db.commit()

    mensajes_cliente = client.get(
        "/api/v1/mensajes/",
        headers=headers_cliente
    )
    mensajes_otro_cliente = client.get(
        "/api/v1/mensajes/",
        headers=headers_otro_cliente
    )
    mensajes_empresa = client.get(
        "/api/v1/mensajes/empresa",
        headers=headers_empresa
    )
    mensajes_otra_empresa = client.get(
        "/api/v1/mensajes/empresa",
        headers=headers_otra_empresa
    )
    assert len(mensajes_cliente.json()) == 1
    assert mensajes_otro_cliente.json() == []
    assert len(mensajes_empresa.json()) == 1
    assert mensajes_otra_empresa.json() == []

    notificaciones_cliente = client.get(
        "/api/v1/notificaciones/",
        headers=headers_cliente
    )
    notificaciones_otro_cliente = client.get(
        "/api/v1/notificaciones/",
        headers=headers_otro_cliente
    )
    ids_notificaciones = [
        item["id_notificacion"]
        for item in notificaciones_cliente.json()
    ]
    assert ids_notificaciones == [id_notificacion]
    assert notificaciones_otro_cliente.json() == []

    no_autorizada = client.patch(
        f"/api/v1/notificaciones/{id_notificacion}/leer",
        headers=headers_otro_cliente
    )
    assert no_autorizada.status_code == 404


def test_empresa_consulta_su_propia_suscripcion(client, db):
    _, headers_empresa = crear_empresa_basica(
        client,
        db,
        correo="suscripcion-uno@test.com"
    )
    _, headers_otra_empresa = crear_empresa_basica(
        client,
        db,
        correo="suscripcion-dos@test.com",
        id_empresa="900-SUSCRIPCION"
    )

    propia = client.get(
        "/api/v1/suscripciones/mi-suscripcion",
        headers=headers_empresa
    )
    ajena = client.get(
        "/api/v1/suscripciones/mi-suscripcion",
        headers=headers_otra_empresa
    )

    assert propia.status_code == 200
    assert propia.json()["id_empresa"] == "900-EXTRA"
    assert ajena.status_code == 200
    assert ajena.json()["id_empresa"] == "900-SUSCRIPCION"
