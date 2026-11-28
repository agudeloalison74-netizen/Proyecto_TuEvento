from types import SimpleNamespace
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from jose import JWTError
import pytest

from app.utils.auth import get_current_user
from app.utils.email import enviar_correo
from app.utils.security import create_access_token
from tests.conftest import admin_headers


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


def test_crud_disponibilidad_y_muestra(client, db):
    from app.models.empresa import Empresa
    from app.models.ciudad import Ciudad
    from app.models.departamento import Departamento
    from app.models.servicio import Servicio
    from app.models.usuario import Usuario
    from tests.test_autenticacion import datos_usuario

    usuario = datos_usuario()
    usuario["correo_usuario"] = "catalogo-extra@test.com"
    usuario["rol"] = "empresa"
    registro = client.post(
        "/api/v1/usuarios/auth/registro",
        json=usuario
    )
    id_usuario = registro.json()["id_usuario"]
    login = client.post(
        "/api/v1/usuarios/auth/login",
        json={
            "correo_usuario": usuario["correo_usuario"],
            "contrasena_usuario": usuario["contrasena_usuario"]
        }
    )
    headers = {
        "Authorization": f"Bearer {login.json()['access_token']}"
    }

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
        id_empresa="900-CATALOGO",
        nombre_empresa="Catalogo",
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
        id_empresa="900-CATALOGO"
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

    usuario = datos_usuario()
    usuario["correo_usuario"] = "disponibilidad-etapa2@test.com"
    usuario["rol"] = "empresa"
    registro = client.post(
        "/api/v1/usuarios/auth/registro",
        json=usuario
    )
    id_usuario = registro.json()["id_usuario"]
    login = client.post(
        "/api/v1/usuarios/auth/login",
        json={
            "correo_usuario": usuario["correo_usuario"],
            "contrasena_usuario": usuario["contrasena_usuario"]
        }
    )
    headers = {
        "Authorization": f"Bearer {login.json()['access_token']}"
    }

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