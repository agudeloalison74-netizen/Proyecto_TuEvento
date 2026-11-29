from types import SimpleNamespace
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from jose import JWTError
import pytest

from app.utils.auth import get_current_user
from app.utils.email import enviar_correo
from app.utils.security import create_access_token
from tests.conftest import admin_headers
from tests.conftest import crear_usuario_empresa_test


class _FakeQuery:
    def __init__(self, resultado):
        self._resultado = resultado

    def filter(self, *_args, **_kwargs):
        return self

    def first(self):
        return self._resultado


class _FakeDB:
    def __init__(self, usuario):
        self._usuario = usuario

    def query(self, _modelo):
        return _FakeQuery(self._usuario)


def test_get_current_user_token_valido():
    token = create_access_token(
        {"sub": "1", "rol": "Administrador", "correo": "admin@tuevento.com"}
    )
    creds = HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)
    usuario_simulado = SimpleNamespace(
        id_usuario=1,
        rol="Administrador",
        correo_usuario="admin@tuevento.com"
    )
    resultado = get_current_user(creds, db=_FakeDB(usuario_simulado))
    assert resultado.id_usuario == 1


def test_get_current_user_token_invalido():
    creds = HTTPAuthorizationCredentials(scheme="Bearer", credentials="token_invalido")
    with pytest.raises((HTTPException, JWTError)):
        get_current_user(creds, db=_FakeDB(None))


def test_enviar_correo_sin_configuracion_lanza_runtime_error(monkeypatch):
    monkeypatch.setattr("app.utils.email.SMTP_HOST", "", raising=False)
    monkeypatch.setattr("app.utils.email.SMTP_USER", "", raising=False)
    with pytest.raises(RuntimeError):
        enviar_correo("destino@test.com", "Asunto", "Cuerpo")


def test_endpoints_basicos_catalogos(client):
    assert client.get("/api/v1/departamentos/").status_code in (200, 404)
    assert client.get("/api/v1/ciudades/").status_code in (200, 404)
    assert client.get("/api/v1/servicios/").status_code in (200, 404)
    assert client.get("/api/v1/disponibilidades/").status_code in (200, 404)
    assert client.get("/api/v1/muestras/").status_code in (200, 404)
    assert client.get("/api/v1/departamentos/999999").status_code in (400, 404)
    assert client.get("/api/v1/ciudades/999999").status_code in (400, 404)
    assert client.get("/api/v1/servicios/999999").status_code in (400, 404)
    assert client.get("/api/v1/disponibilidades/999999").status_code in (400, 404)
    assert client.get("/api/v1/muestras/999999").status_code in (400, 404)

class _FakeSMTP:
    def __init__(self, *_args, **_kwargs):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def starttls(self):
        pass

    def login(self, *_args, **_kwargs):
        pass

    def send_message(self, *_args, **_kwargs):
        pass


def test_enviar_correo_exitoso_con_smtp_simulado(monkeypatch):
    monkeypatch.setattr("app.utils.email.SMTP_HOST", "smtp.test.local", raising=False)
    monkeypatch.setattr("app.utils.email.SMTP_PORT", 587, raising=False)
    monkeypatch.setattr("app.utils.email.SMTP_USER", "qa@test.local", raising=False)
    monkeypatch.setattr("app.utils.email.SMTP_PASSWORD", "clave123", raising=False)
    monkeypatch.setattr("app.utils.email.smtplib.SMTP", _FakeSMTP)

    enviar_correo("destino@test.com", "Prueba SQA", "Cuerpo de prueba")


def test_crear_y_eliminar_departamento_y_ciudad(client):
    headers = admin_headers(client)
    resp_dep = client.post(
        "/api/v1/departamentos/",
        headers=headers,
        json={"nombre_departamento": "Cundinamarca QA"}
    )
    assert resp_dep.status_code == 201
    dep_id = resp_dep.json()["id_departamento"]

    resp_ciu = client.post(
        "/api/v1/ciudades/",
        headers=headers,
        json={
            "nombre_ciudad": "Bogota QA",
            "id_departamento": dep_id
        }
    )
    assert resp_ciu.status_code == 201
    ciu_id = resp_ciu.json()["id_ciudad"]

    assert client.get(
        f"/api/v1/departamentos/{dep_id}"
    ).status_code == 200
    assert client.get(
        f"/api/v1/ciudades/{ciu_id}"
    ).status_code == 200

    assert client.delete(
        f"/api/v1/ciudades/{ciu_id}",
        headers=headers
    ).status_code == 204
    assert client.delete(
        f"/api/v1/departamentos/{dep_id}",
        headers=headers
    ).status_code == 204


def test_actualizar_y_validar_catalogos(client):
    headers = admin_headers(client)
    departamento = client.post(
        "/api/v1/departamentos/",
        headers=headers,
        json={"nombre_departamento": "Valle QA"}
    )
    assert departamento.status_code == 201
    dep_id = departamento.json()["id_departamento"]

    actualizado = client.put(
        f"/api/v1/departamentos/{dep_id}",
        headers=headers,
        json={"nombre_departamento": "Valle Actualizado"}
    )
    assert actualizado.status_code == 200
    assert actualizado.json()["nombre_departamento"] == "Valle Actualizado"

    duplicado = client.post(
        "/api/v1/departamentos/",
        headers=headers,
        json={"nombre_departamento": "   "}
    )
    assert duplicado.status_code == 422


def test_auditoria_permisos_y_alertas(client):
    headers = admin_headers(client)
    auditoria = client.get(
        "/api/v1/auditoria/",
        headers=headers,
        params={"limit": 10, "offset": 0}
    )
    assert auditoria.status_code == 200

    alertas = client.get(
        "/api/v1/auditoria/alertas",
        headers=headers
    )
    assert alertas.status_code == 200

    permisos = client.get(
        "/api/v1/permisos/",
        headers=headers
    )
    assert permisos.status_code == 200

    filtrada = client.get(
        "/api/v1/auditoria/",
        headers=headers,
        params={
            "usuario": "1",
            "accion": "LOGIN",
            "desde": "2026-01-01T00:00:00",
            "hasta": "2026-12-31T23:59:59"
        }
    )
    assert filtrada.status_code == 200

    invalida = client.get(
        "/api/v1/auditoria/",
        headers=headers,
        params={"usuario": "no-es-un-id"}
    )
    assert invalida.status_code == 422


def test_requerir_permiso_y_filtros_resenas(client):
    from app.models.permiso import Permiso
    from app.utils.security import require_permission

    class QueryPermiso:
        def filter(self, *_args, **_kwargs):
            return self

        def first(self):
            return Permiso(
                rol="cliente",
                codigo="resenas:leer"
            )

    class DbPermiso:
        def query(self, _model):
            return QueryPermiso()

    dependencia = require_permission("resenas:leer")
    resultado = dependencia(
        usuario_actual={"rol": "cliente", "sub": "1"},
        db=DbPermiso()
    )
    assert resultado["rol"] == "cliente"

    respuesta = client.get(
        "/api/v1/resenas/publicas",
        params={
            "calificacion": 5,
            "fecha_desde": "2026-01-01",
            "fecha_hasta": "2026-12-31",
            "con_respuesta": True
        }
    )
    assert respuesta.status_code == 200


def test_crud_disponibilidad_y_muestra(
    client,
    db,
    tmp_path,
    monkeypatch
):
    from app.routes import muestra_routes
    from app.models.empresa import Empresa
    from app.models.ciudad import Ciudad
    from app.models.departamento import Departamento
    from app.models.categoria import Categoria
    from app.models.evento import Evento
    from app.models.servicio import Servicio
    from app.models.usuario import Usuario
    from tests.test_autenticacion import datos_usuario

    id_usuario, headers = crear_usuario_empresa_test(
        db,
        "catalogo-extra@test.com"
    )

    db.add(Departamento(
        id_departamento=1,
        nombre_departamento="Cundinamarca"
    ))
    db.commit()
    monkeypatch.setattr(muestra_routes, "UPLOAD_DIR", tmp_path)
    db.add(Ciudad(
        id_ciudad=1,
        nombre_ciudad="Bogota",
        id_departamento=1
    ))
    db.commit()
    db.add(Empresa(
        id_empresa="900-CATALOGO",
        nombre_empresa="Catalogo",
        descripcion_empresa="Prueba",
        contacto_empresa="3000000000",
        direccion_empresa="Calle 1",
        id_ciudad=1,
        id_usuario=id_usuario
    ))
    db.commit()
    db.add(Categoria(
        id_categoria=1,
        nombre_categoria="Celebraciones",
        descripcion_categoria="Eventos de prueba"
    ))
    db.commit()
    db.add(Servicio(
        id_servicio=1,
        nombre_servicio="Servicio",
        descripcion_servicio="Prueba",
        precio_referencia=100000,
        id_empresa="900-CATALOGO"
    ))
    db.commit()
    db.add(Evento(
        id_evento=1,
        nombre_evento="Boda de prueba",
        descripcion_evento="Evento de ejemplo",
        id_empresa="900-CATALOGO",
        id_categoria=1
    ))
    db.commit()

    disponibilidad = client.post(
        "/api/v1/disponibilidades/",
        headers=headers,
        json={
            "fecha_hora": "2027-01-15T10:00:00",
            "estado": "DISPONIBLE",
            "id_servicio": 1
        }
    )
    assert disponibilidad.status_code == 201
    disp_id = disponibilidad.json()["id_disponibilidad"]

    muestra = client.post(
        "/api/v1/muestras/",
        headers=headers,
        json={
            "descripcion_muestra": "Imagen de prueba",
            "url": "https://example.test/imagen.jpg",
            "id_servicio": 1
        }
    )
    assert muestra.status_code == 201
    muestra_id = muestra.json()["id_muestra"]

    assert client.get(
        f"/api/v1/disponibilidades/{disp_id}"
    ).status_code == 200
    assert client.get(
        f"/api/v1/muestras/{muestra_id}"
    ).status_code == 404
    assert client.get(
        "/api/v1/muestras/"
    ).json() == []
    muestras_empresa = client.get(
        "/api/v1/muestras/mi-empresa",
        headers=headers
    )
    assert muestras_empresa.status_code == 200
    assert muestras_empresa.json()[0]["id_muestra"] == muestra_id
    assert muestras_empresa.json()[0]["estado_moderacion"] == "PENDIENTE"

    usuario_ajeno = Usuario(
        nombre_usuario="Otra empresa",
        apellido_usuario="QA",
        correo_usuario="otra-muestra@test.com",
        telefono_usuario="3001112233",
        contrasena_usuario="clave",
        rol="empresa"
    )
    db.add(usuario_ajeno)
    db.commit()
    db.refresh(usuario_ajeno)
    db.add(Empresa(
        id_empresa="900-AJENA",
        nombre_empresa="Empresa ajena",
        descripcion_empresa="Otra empresa",
        contacto_empresa="3001112233",
        direccion_empresa="Calle 2",
        id_ciudad=1,
        id_usuario=usuario_ajeno.id_usuario
    ))
    db.add(Servicio(
        id_servicio=2,
        nombre_servicio="Servicio ajeno",
        descripcion_servicio="No pertenece al usuario actual",
        id_empresa="900-AJENA"
    ))
    db.add(Evento(
        id_evento=2,
        nombre_evento="Evento ajeno",
        descripcion_evento="No pertenece al usuario actual",
        id_empresa="900-AJENA",
        id_categoria=1
    ))
    db.commit()

    muestra_ajena = client.post(
        "/api/v1/muestras/",
        headers=headers,
        json={
            "descripcion_muestra": "No autorizada",
            "url": "https://example.test/ajena.jpg",
            "id_servicio": 2
        }
    )
    assert muestra_ajena.status_code == 403

    evento_ajeno = client.post(
        "/api/v1/muestras/upload",
        headers=headers,
        data={"id_servicio": "1", "id_evento": "2"},
        files={
            "imagen": (
                "montaje.png",
                b"\x89PNG\r\n\x1a\ncontenido",
                "image/png"
            )
        }
    )
    assert evento_ajeno.status_code == 400

    imagen = client.post(
        "/api/v1/muestras/upload",
        headers=headers,
        data={
            "id_servicio": "1",
            "descripcion_muestra": "Montaje de prueba",
            "id_evento": "1"
        },
        files={
            "imagen": (
                "montaje.png",
                b"\x89PNG\r\n\x1a\ncontenido",
                "image/png"
            )
        }
    )
    assert imagen.status_code == 201
    assert imagen.json()["estado_moderacion"] == "PENDIENTE"
    assert imagen.json()["creado_en"]
    assert imagen.json()["url"].startswith("/muestras/media/")
    assert imagen.json()["id_evento"] == 1

    url_imagen = f"/api/v1{imagen.json()['url']}"
    assert client.get(url_imagen).status_code == 404
    imagen_privada = client.get(url_imagen, headers=headers)
    assert imagen_privada.status_code == 200
    assert imagen_privada.headers["content-type"] == "image/png"
    assert imagen_privada.content == b"\x89PNG\r\n\x1a\ncontenido"

    aprobacion = client.patch(
        f"/api/v1/admin/moderacion/muestras/{imagen.json()['id_muestra']}",
        headers=admin_headers(client),
        json={"estado": "APROBADO"}
    )
    assert aprobacion.status_code == 200
    imagen_publica = client.get(url_imagen)
    assert imagen_publica.status_code == 200
    assert imagen_publica.content == b"\x89PNG\r\n\x1a\ncontenido"

    formato_invalido = client.post(
        "/api/v1/muestras/upload",
        headers=headers,
        data={"id_servicio": "1"},
        files={"imagen": ("documento.txt", b"texto", "text/plain")}
    )
    assert formato_invalido.status_code == 415

    imagen_grande = client.post(
        "/api/v1/muestras/upload",
        headers=headers,
        data={"id_servicio": "1"},
        files={
            "imagen": (
                "grande.jpg",
                b"\xff\xd8\xff" + b"x" * (5 * 1024 * 1024),
                "image/jpeg"
            )
        }
    )
    assert imagen_grande.status_code == 413

    eliminada = client.delete(
        f"/api/v1/muestras/{muestra_id}",
        headers=headers
    )
    assert eliminada.status_code == 204


def test_disponibilidad_rechaza_fecha_pasada_y_solapamiento(client, db):
    from app.models.empresa import Empresa
    from app.models.ciudad import Ciudad
    from app.models.departamento import Departamento
    from app.models.servicio import Servicio
    from tests.test_autenticacion import datos_usuario

    id_usuario, headers = crear_usuario_empresa_test(
        db,
        "disponibilidad-etapa2@test.com"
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
        id_empresa="900-DISP",
        nombre_empresa="Disponibilidad",
        descripcion_empresa="Prueba",
        contacto_empresa="3000000000",
        direccion_empresa="Calle 1",
        id_ciudad=1,
        id_usuario=id_usuario
    ))
    db.commit()
    db.add(Servicio(
        id_servicio=1,
        nombre_servicio="Servicio",
        descripcion_servicio="Prueba",
        precio_referencia=100000,
        id_empresa="900-DISP"
    ))
    db.commit()

    pasada = client.post(
        "/api/v1/disponibilidades/",
        headers=headers,
        json={
            "fecha_hora": "2020-01-01T10:00:00",
            "estado": "DISPONIBLE",
            "id_servicio": 1
        }
    )
    assert pasada.status_code == 400

    fecha = "2027-06-15T10:00:00"
    primera = client.post(
        "/api/v1/disponibilidades/",
        headers=headers,
        json={
            "fecha_hora": fecha,
            "estado": "DISPONIBLE",
            "id_servicio": 1
        }
    )
    assert primera.status_code == 201

    solapada = client.post(
        "/api/v1/disponibilidades/",
        headers=headers,
        json={
            "fecha_hora": fecha,
            "estado": "OCUPADO",
            "id_servicio": 1
        }
    )
    assert solapada.status_code == 400