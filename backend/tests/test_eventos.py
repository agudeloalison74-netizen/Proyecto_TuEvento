
from tests.test_empresas import preparar_datos_empresa
from tests.conftest import admin_headers, crear_usuario_empresa_test

from app.models.categoria import Categoria
from app.models.empresa import Empresa
from app.models.servicio import Servicio


def preparar_datos_evento(client, db, rol="Cliente"):
    # Crear una empresa de prueba
    empresa = preparar_datos_empresa(client, db, rol=rol)

    db.add(Empresa(**empresa))
    db.commit()

    # Crear categoría de prueba
    categoria = Categoria(
        id_categoria=1,
        nombre_categoria="Cumpleaños",
        descripcion_categoria="Eventos de cumpleaños"
    )

    db.add(categoria)
    db.commit()

    return {
        "nombre_evento": "Cumpleaños de prueba",
        "descripcion_evento": "Celebración de prueba",
        "id_empresa": empresa["id_empresa"],
        "id_categoria": 1
    }


# CP-EVE-01: Listar eventos
def test_listar_eventos(client):
    respuesta = client.get("/api/v1/eventos/")

    assert respuesta.status_code == 200
    assert respuesta.json() == []


# CP-EVE-02: Registrar evento exitosamente
def test_registrar_evento_exitoso(client, db):
    evento = preparar_datos_evento(client, db)

    respuesta = client.post(
        "/api/v1/eventos/",
        json=evento,
        headers=admin_headers(client)
    )

    assert respuesta.status_code == 201
    assert respuesta.json()["nombre_evento"] == "Cumpleaños de prueba"


# CP-EVE-03: Buscar evento existente
def test_buscar_evento_existente(client, db):
    evento = preparar_datos_evento(client, db)

    registro = client.post(
        "/api/v1/eventos/",
        json=evento,
        headers=admin_headers(client)
    )

    id_evento = registro.json()["id_evento"]

    respuesta = client.get(
        f"/api/v1/eventos/{id_evento}"
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["id_evento"] == id_evento


# CP-EVE-04: Buscar evento inexistente
def test_buscar_evento_inexistente(client):
    respuesta = client.get("/api/v1/eventos/9999")

    assert respuesta.status_code == 404


# CP-EVE-05: Registrar evento con empresa inexistente
def test_registrar_evento_empresa_inexistente(client, db):
    evento = preparar_datos_evento(client, db)
    evento["id_empresa"] = "999999999"

    respuesta = client.post(
        "/api/v1/eventos/",
        json=evento,
        headers=admin_headers(client)
    )

    assert respuesta.status_code == 400
    assert respuesta.json()["detail"] == "La empresa indicada no existe"


# CP-EVE-06: Registrar evento con categoría inexistente
def test_registrar_evento_categoria_inexistente(client, db):
    evento = preparar_datos_evento(client, db)
    evento["id_categoria"] = 999

    respuesta = client.post(
        "/api/v1/eventos/",
        json=evento,
        headers=admin_headers(client)
    )

    assert respuesta.status_code == 400
    assert respuesta.json()["detail"] == "La categoría indicada no existe"


# CP-EVE-07: Eliminar evento existente
def test_eliminar_evento_existente(client, db):
    evento = preparar_datos_evento(client, db)
    headers = admin_headers(client)

    registro = client.post(
        "/api/v1/eventos/",
        json=evento,
        headers=headers
    )

    id_evento = registro.json()["id_evento"]

    respuesta = client.delete(
        f"/api/v1/eventos/{id_evento}",
        headers=headers
    )

    assert respuesta.status_code == 204

    busqueda = client.get(
        f"/api/v1/eventos/{id_evento}"
    )

    assert busqueda.status_code == 404


# CP-EVE-08: Eliminar evento inexistente
def test_eliminar_evento_inexistente(client):
    respuesta = client.delete(
        "/api/v1/eventos/9999",
        headers=admin_headers(client)
    )

    assert respuesta.status_code == 404


def test_empresa_solo_gestiona_sus_eventos(client, db):
    evento = preparar_datos_evento(client, db, rol="Empresa")
    login = client.post(
        "/api/v1/usuarios/auth/login",
        json={
            "correo_usuario": "laura.qa@test.com",
            "contrasena_usuario": "Evento#2026"
        }
    )
    headers = {
        "Authorization": f"Bearer {login.json()['access_token']}"
    }

    creado = client.post(
        "/api/v1/eventos/",
        json=evento,
        headers=headers
    )
    assert creado.status_code == 201

    ajeno = dict(evento, id_empresa="999999999")
    rechazado = client.post(
        "/api/v1/eventos/",
        json=ajeno,
        headers=headers
    )
    assert rechazado.status_code == 403

    propios = client.get(
        "/api/v1/eventos/mi-empresa",
        headers=headers
    )
    assert propios.status_code == 200
    assert len(propios.json()) == 1

    eliminado = client.delete(
        f"/api/v1/eventos/{creado.json()['id_evento']}",
        headers=headers
    )
    assert eliminado.status_code == 204


def test_evento_publicado_muestra_solo_servicios_asociados(client, db):
    evento = preparar_datos_evento(client, db)
    db.add(Servicio(
        id_servicio=1,
        nombre_servicio="Decoración",
        descripcion_servicio="Decoración para eventos",
        precio_referencia=150000,
        id_empresa=evento["id_empresa"]
    ))
    db.commit()
    evento["id_servicios"] = [1]

    creado = client.post(
        "/api/v1/eventos/",
        json=evento,
        headers=admin_headers(client)
    )
    assert creado.status_code == 201

    publicados = client.get("/api/v1/eventos/")
    assert publicados.status_code == 200
    assert publicados.json()[0]["servicios"][0]["nombre_servicio"] == "Decoración"


def test_evento_rechaza_servicios_de_otra_empresa(client, db):
    evento = preparar_datos_evento(client, db)
    id_empresa_usuario, _headers = crear_usuario_empresa_test(
        db,
        "otra-empresa-eventos@test.com"
    )
    db.add(Empresa(
        id_empresa="900999999",
        nombre_empresa="Otra empresa",
        id_ciudad=1,
        id_usuario=id_empresa_usuario
    ))
    db.commit()
    db.add(Servicio(
        id_servicio=1,
        nombre_servicio="Decoración ajena",
        descripcion_servicio="Servicio de otra empresa",
        precio_referencia=150000,
        id_empresa="900999999"
    ))
    db.commit()
    evento["id_servicios"] = [1]

    respuesta = client.post(
        "/api/v1/eventos/",
        json=evento,
        headers=admin_headers(client)
    )

    assert respuesta.status_code == 400
    assert "misma empresa" in respuesta.json()["detail"]
