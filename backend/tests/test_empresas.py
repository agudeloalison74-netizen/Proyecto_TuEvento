
from tests.test_autenticacion import datos_usuario
from tests.conftest import admin_headers, crear_usuario_empresa_test

from app.models.departamento import Departamento
from app.models.ciudad import Ciudad
from app.models.empresa import Empresa
from app.models.servicio import Servicio
from app.models.usuario import Usuario


def preparar_datos_empresa(client, db, rol="Cliente"):
    if str(rol).lower() == "empresa":
        from app.utils.security import hash_password

        usuario = datos_usuario()
        usuario["correo_usuario"] = "laura.qa@test.com"
        existente = db.query(Usuario).filter(
            Usuario.correo_usuario == usuario["correo_usuario"]
        ).first()
        if existente:
            existente.rol = "empresa"
            db.commit()
            db.refresh(existente)
        else:
            existente = Usuario(
                nombre_usuario=usuario["nombre_usuario"],
                apellido_usuario=usuario["apellido_usuario"],
                correo_usuario=usuario["correo_usuario"],
                telefono_usuario=usuario["telefono_usuario"],
                contrasena_usuario=hash_password(usuario["contrasena_usuario"]),
                rol="empresa",
                estado="ACTIVA"
            )
            db.add(existente)
            db.commit()
            db.refresh(existente)
        id_usuario = existente.id_usuario
    else:
        usuario = datos_usuario()
        usuario["rol"] = rol
        respuesta = client.post(
            "/api/v1/usuarios/auth/registro",
            json=usuario
        )
        assert respuesta.status_code == 201
        id_usuario = respuesta.json()["id_usuario"]

    # Crear departamento
    departamento = Departamento(
        id_departamento=1,
        nombre_departamento="Cundinamarca"
    )

    db.add(departamento)
    db.commit()

    # Crear ciudad
    ciudad = Ciudad(
        id_ciudad=1,
        nombre_ciudad="Bogota",
        id_departamento=1
    )

    db.add(ciudad)
    db.commit()

    return {
        "id_empresa": "900123456",
        "nombre_empresa": "Eventos Prueba",
        "descripcion_empresa": "Empresa de prueba",
        "contacto_empresa": "3001234567",
        "direccion_empresa": "Calle 10",
        "id_ciudad": 1,
        "id_usuario": id_usuario
    }


# CP-EMP-01: Listar empresas
def test_listar_empresas(client):
    respuesta = client.get("/api/v1/empresas/")

    assert respuesta.status_code == 200
    assert respuesta.json() == []


# CP-EMP-02: Registrar empresa
def test_registrar_empresa_exitoso(client, db):
    empresa = preparar_datos_empresa(client, db)

    respuesta = client.post(
        "/api/v1/empresas/",
        json=empresa,
        headers=admin_headers(client)
    )

    assert respuesta.status_code == 201
    assert respuesta.json()["nombre_empresa"] == "Eventos Prueba"


def test_registro_publico_empresa_crea_cuenta_y_empresa(client, db):
    datos = preparar_datos_empresa(client, db)
    datos.pop("id_usuario")
    datos.update({
        "correo_usuario": "nuevo-negocio@test.com",
        "contrasena_usuario": "Empresa#2026"
    })

    respuesta = client.post(
        "/api/v1/empresas/registro",
        json=datos
    )

    assert respuesta.status_code == 201
    assert respuesta.json()["id_empresa"] == datos["id_empresa"]
    usuario = db.query(Usuario).filter(
        Usuario.correo_usuario == datos["correo_usuario"]
    ).one()
    assert usuario.rol == "empresa"
    assert usuario.contrasena_usuario.startswith("$2")

    login = client.post(
        "/api/v1/usuarios/auth/login",
        json={
            "correo_usuario": datos["correo_usuario"],
            "contrasena_usuario": datos["contrasena_usuario"]
        }
    )
    assert login.status_code == 200


def test_registro_publico_empresa_rechaza_nit_existente(client, db):
    datos = preparar_datos_empresa(client, db)
    datos.pop("id_usuario")
    datos.update({
        "correo_usuario": "otro-negocio@test.com",
        "contrasena_usuario": "Empresa#2026"
    })

    primera = client.post("/api/v1/empresas/registro", json=datos)
    segunda = client.post(
        "/api/v1/empresas/registro",
        json={**datos, "correo_usuario": "tercer-negocio@test.com"}
    )

    assert primera.status_code == 201
    assert segunda.status_code == 409
    assert db.query(Usuario).filter(
        Usuario.correo_usuario == "tercer-negocio@test.com"
    ).first() is None


def test_registrar_empresa_requiere_autenticacion_y_rol_admitido(client, db):
    empresa = preparar_datos_empresa(client, db)

    anonimo = client.post(
        "/api/v1/empresas/",
        json=empresa
    )
    assert anonimo.status_code == 401

    login = client.post(
        "/api/v1/usuarios/auth/login",
        json={
            "correo_usuario": "laura.qa@test.com",
            "contrasena_usuario": "Evento#2026"
        }
    )
    cliente = client.post(
        "/api/v1/empresas/",
        json=empresa,
        headers={
            "Authorization": f"Bearer {login.json()['access_token']}"
        }
    )
    assert cliente.status_code == 403


# CP-EMP-03: Buscar empresa existente
def test_buscar_empresa_existente(client, db):
    empresa = preparar_datos_empresa(client, db)

    client.post(
        "/api/v1/empresas/",
        json=empresa,
        headers=admin_headers(client)
    )

    respuesta = client.get(
        f"/api/v1/empresas/{empresa['id_empresa']}"
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["id_empresa"] == empresa["id_empresa"]


# CP-EMP-04: Buscar empresa inexistente
def test_buscar_empresa_inexistente(client):
    respuesta = client.get("/api/v1/empresas/999999999")

    assert respuesta.status_code == 404


def test_empresa_sube_logo_y_lo_muestra_publicamente(
    client,
    db,
    monkeypatch,
    tmp_path
):
    from app.routes import empresa_routes

    datos_empresa = preparar_datos_empresa(client, db, rol="Empresa")
    db.add(Empresa(**datos_empresa))
    db.commit()
    _, headers_empresa = crear_usuario_empresa_test(
        db,
        "laura.qa@test.com"
    )
    monkeypatch.setattr(empresa_routes, "UPLOAD_DIR", tmp_path)

    subida = client.post(
        "/api/v1/empresas/mi-logo",
        headers=headers_empresa,
        files={
            "imagen": (
                "logo.png",
                b"\x89PNG\r\n\x1a\ncontenido",
                "image/png"
            )
        }
    )

    assert subida.status_code == 200
    assert subida.json()["logo_url"] == (
        "/api/v1/empresas/900123456/logo"
    )

    imagen = client.get(subida.json()["logo_url"])
    assert imagen.status_code == 200
    assert imagen.headers["content-type"] == "image/png"
    assert imagen.content.startswith(b"\x89PNG\r\n\x1a\n")


# CP-EMP-05: Registrar empresa con NIT duplicado
def test_registrar_empresa_nit_duplicado(client, db):
    empresa = preparar_datos_empresa(client, db)

    headers = admin_headers(client)
    primera = client.post(
        "/api/v1/empresas/",
        json=empresa,
        headers=headers
    )
    segunda = client.post(
        "/api/v1/empresas/",
        json=empresa,
        headers=headers
    )

    assert primera.status_code == 201
    assert segunda.status_code == 400


# CP-EMP-06: Registrar empresa con ciudad inexistente
def test_registrar_empresa_ciudad_inexistente(client, db):
    empresa = preparar_datos_empresa(client, db)
    empresa["id_ciudad"] = 999

    respuesta = client.post(
        "/api/v1/empresas/",
        json=empresa,
        headers=admin_headers(client)
    )

    assert respuesta.status_code == 400
    assert respuesta.json()["detail"] == "La ciudad indicada no existe"


# CP-EMP-07: Registrar empresa con usuario inexistente
def test_registrar_empresa_usuario_inexistente(client, db):
    empresa = preparar_datos_empresa(client, db)
    empresa["id_usuario"] = 999

    respuesta = client.post(
        "/api/v1/empresas/",
        json=empresa,
        headers=admin_headers(client)
    )

    assert respuesta.status_code == 400
    assert respuesta.json()["detail"] == "El usuario indicado no existe"


# CP-EMP-08: Eliminar empresa existente
def test_eliminar_empresa_existente(client, db):
    empresa = preparar_datos_empresa(client, db)

    headers = admin_headers(client)
    client.post(
        "/api/v1/empresas/",
        json=empresa,
        headers=headers
    )

    respuesta = client.delete(
        f"/api/v1/empresas/{empresa['id_empresa']}",
        headers=headers
    )

    assert respuesta.status_code == 204

    busqueda = client.get(
        f"/api/v1/empresas/{empresa['id_empresa']}"
    )

    assert busqueda.status_code == 404


# CP-EMP-09: Eliminar empresa inexistente
def test_eliminar_empresa_inexistente(client):
    respuesta = client.delete(
        "/api/v1/empresas/999999999",
        headers=admin_headers(client)
    )

    assert respuesta.status_code == 404


def test_eliminar_empresa_requiere_administrador(client, db):
    empresa = preparar_datos_empresa(client, db)
    client.post(
        "/api/v1/empresas/",
        json=empresa,
        headers=admin_headers(client)
    )

    respuesta = client.delete(
        f"/api/v1/empresas/{empresa['id_empresa']}"
    )

    assert respuesta.status_code == 401


def test_empresa_solo_ve_sus_servicios(client, db):
    id_usuario, headers = crear_usuario_empresa_test(
        db,
        "empresa@test.com"
    )

    db.add(
        Departamento(
            id_departamento=1,
            nombre_departamento="Cundinamarca"
        )
    )
    db.commit()
    db.add(
        Ciudad(
            id_ciudad=1,
            nombre_ciudad="Bogota",
            id_departamento=1
        )
    )
    db.commit()

    empresa_propia = {
        "id_empresa": "901000001",
        "nombre_empresa": "Empresa propia",
        "descripcion_empresa": "Descripción",
        "contacto_empresa": "3001234567",
        "direccion_empresa": "Calle 10",
        "id_ciudad": 1,
        "id_usuario": id_usuario
    }
    assert client.post(
        "/api/v1/empresas/",
        json=empresa_propia,
        headers=headers
    ).status_code == 201

    usuario_ajeno = Usuario(
        nombre_usuario="Otra empresa",
        apellido_usuario="Empresa",
        correo_usuario="otra-empresa@test.com",
        telefono_usuario="3007654321",
        contrasena_usuario="clave",
        rol="empresa"
    )
    db.add(usuario_ajeno)
    db.commit()
    db.refresh(usuario_ajeno)

    db.add(
        Empresa(
            id_empresa="901000002",
            nombre_empresa="Empresa ajena",
            descripcion_empresa="Descripción",
            contacto_empresa="3007654321",
            direccion_empresa="Carrera 20",
            id_ciudad=1,
            id_usuario=usuario_ajeno.id_usuario
        )
    )
    db.add_all(
        [
            Servicio(
                id_servicio=1,
                nombre_servicio="Servicio propio",
                descripcion_servicio="Publicado por la cuenta",
                id_empresa=empresa_propia["id_empresa"]
            ),
            Servicio(
                id_servicio=2,
                nombre_servicio="Servicio ajeno",
                descripcion_servicio="Publicado por otra cuenta",
                id_empresa="901000002"
            )
        ]
    )
    db.commit()

    respuesta = client.get(
        "/api/v1/empresas/mis-servicios",
        headers=headers
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["empresa"]["id_empresa"] == "901000001"
    assert [
        servicio["nombre_servicio"]
        for servicio in respuesta.json()["servicios"]
    ] == ["Servicio propio"]


def test_empresa_solo_edita_servicios_propios(client, db):
    id_usuario, headers = crear_usuario_empresa_test(
        db,
        "empresa-crud@test.com"
    )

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
        id_empresa="901000010",
        nombre_empresa="Empresa CRUD",
        descripcion_empresa="Descripción",
        contacto_empresa="3001112233",
        direccion_empresa="Calle 10",
        id_ciudad=1,
        id_usuario=id_usuario
    ))
    db.add(Servicio(
        id_servicio=10,
        nombre_servicio="Servicio propio",
        descripcion_servicio="Original",
        precio_referencia=100000,
        id_empresa="901000010"
    ))
    db.add(Servicio(
        id_servicio=11,
        nombre_servicio="Servicio ajeno",
        descripcion_servicio="Ajeno",
        precio_referencia=150000,
        id_empresa="999999999"
    ))
    db.commit()

    actualizado = client.put(
        "/api/v1/servicios/10",
        headers=headers,
        json={
            "nombre_servicio": "Servicio actualizado",
            "descripcion_servicio": "Nueva descripción",
            "precio_referencia": 125000
        }
    )
    assert actualizado.status_code == 200

    ajeno = client.put(
        "/api/v1/servicios/11",
        headers=headers,
        json={
            "nombre_servicio": "Intento ajeno",
            "descripcion_servicio": "No permitido",
            "precio_referencia": 1
        }
    )
    assert ajeno.status_code == 404

    eliminado = client.delete(
        "/api/v1/servicios/10",
        headers=headers
    )
    assert eliminado.status_code == 204


def test_administrador_puede_editar_empresa(client, db):
    empresa = preparar_datos_empresa(client, db)
    headers = admin_headers(client)
    creada = client.post(
        "/api/v1/empresas/",
        json=empresa,
        headers=headers
    )
    assert creada.status_code == 201

    respuesta = client.put(
        f"/api/v1/empresas/{empresa['id_empresa']}",
        headers=headers,
        json={
            "nombre_empresa": "Eventos Actualizados",
            "descripcion_empresa": "Nueva descripción",
            "contacto_empresa": "3009998877",
            "direccion_empresa": "Carrera 50",
            "id_ciudad": 1
        }
    )
    assert respuesta.status_code == 200
    assert respuesta.json()["nombre_empresa"] == "Eventos Actualizados"


def test_administrador_suspende_empresa(client, db):
    empresa = preparar_datos_empresa(client, db)
    headers = admin_headers(client)
    creada = client.post(
        "/api/v1/empresas/",
        json=empresa,
        headers=headers
    )
    assert creada.status_code == 201

    respuesta = client.patch(
        f"/api/v1/empresas/{empresa['id_empresa']}/estado",
        headers=headers,
        json={"estado": "SUSPENDIDA"}
    )
    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "SUSPENDIDA"
