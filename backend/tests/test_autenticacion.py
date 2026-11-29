import re

import pytest

from app.models.usuario import Usuario
from app.utils.security import decode_access_token, password_needs_rehash


def datos_usuario():
    return {
        "nombre_usuario": "Laura",
        "apellido_usuario": "Gomez",
        "correo_usuario": "laura.qa@test.com",
        "telefono_usuario": "3001234567",
        "contrasena_usuario": "Evento#2026",
        "rol": "Cliente"
    }


def test_restaurar_contrasena_no_requiere_sesion(client, db):
    import time

    from app.controllers.usuario_controller import _hash_codigo
    from app.models.recuperacion_contrasena import RecuperacionContrasena

    datos = datos_usuario()
    respuesta = client.post(
        "/api/v1/usuarios/auth/restablecer-contrasena",
        json={
            "correo_usuario": datos["correo_usuario"],
            "codigo": "123456",
            "contrasena_nueva": "NuevaClave#2026"
        }
    )
    assert respuesta.status_code == 400
    assert respuesta.json()["detail"] == (
        "El código no es válido o ya venció."
    )

    registro = client.post(
        "/api/v1/usuarios/auth/registro",
        json=datos
    )
    assert registro.status_code == 201
    db.add(RecuperacionContrasena(
        correo_usuario=datos["correo_usuario"],
        codigo_hash=_hash_codigo(datos["correo_usuario"], "123456"),
        expira_en=time.time() + 300,
        intentos=0
    ))
    db.commit()

    restablecida = client.post(
        "/api/v1/usuarios/auth/restablecer-contrasena",
        json={
            "correo_usuario": datos["correo_usuario"],
            "codigo": "123456",
            "contrasena_nueva": "NuevaClave#2026"
        }
    )

    assert restablecida.status_code == 200
    assert restablecida.json()["mensaje"] == (
        "La contraseña se cambió correctamente."
    )
    login = client.post(
        "/api/v1/usuarios/auth/login",
        json={
            "correo_usuario": datos["correo_usuario"],
            "contrasena_usuario": "NuevaClave#2026"
        }
    )
    assert login.status_code == 200


# CP-AUT-01: Registro exitoso
def test_registro_exitoso(client):

    respuesta = client.post(
        "/api/v1/usuarios/auth/registro",
        json=datos_usuario()
    )

    assert respuesta.status_code == 201

    datos = respuesta.json()

    assert datos["correo_usuario"] == "laura.qa@test.com"
    assert datos["nombre_usuario"] == "Laura"
    assert datos["rol"] == "cliente"


@pytest.mark.parametrize("rol", ["empresa", "admin", "administrador"])
def test_registro_publico_rechaza_roles_privilegiados(client, rol):
    usuario = datos_usuario()
    usuario["rol"] = rol

    respuesta = client.post(
        "/api/v1/usuarios/auth/registro",
        json=usuario
    )

    assert respuesta.status_code == 422


# CP-AUT-02: Registro con correo duplicado
def test_registro_correo_duplicado(client):

    usuario = datos_usuario()

    primera_respuesta = client.post(
        "/api/v1/usuarios/auth/registro",
        json=usuario
    )

    segunda_respuesta = client.post(
        "/api/v1/usuarios/auth/registro",
        json=usuario
    )

    assert primera_respuesta.status_code == 201
    assert segunda_respuesta.status_code == 400


# CP-AUT-04: Inicio de sesión exitoso
def test_login_exitoso(client):

    usuario = datos_usuario()

    client.post(
        "/api/v1/usuarios/auth/registro",
        json=usuario
    )

    respuesta = client.post(
        "/api/v1/usuarios/auth/login",
        json={
            "correo_usuario": usuario["correo_usuario"],
            "contrasena_usuario": usuario["contrasena_usuario"]
        }
    )

    assert respuesta.status_code == 200

    datos = respuesta.json()

    assert "access_token" in datos
    assert datos["token_type"] == "bearer"
    payload = decode_access_token(datos["access_token"])
    assert payload["nombre_usuario"] == usuario["nombre_usuario"]
    assert payload["apellido_usuario"] == usuario["apellido_usuario"]


def test_registro_guarda_bcrypt_y_migra_texto_plano(client, db):
    usuario = datos_usuario()
    usuario["correo_usuario"] = "bcrypt@test.com"

    respuesta = client.post(
        "/api/v1/usuarios/auth/registro",
        json=usuario
    )
    assert respuesta.status_code == 201

    registro = db.query(Usuario).filter(
        Usuario.correo_usuario == usuario["correo_usuario"]
    ).first()
    assert registro.contrasena_usuario.startswith("$2")
    assert not password_needs_rehash(registro.contrasena_usuario)

    registro.contrasena_usuario = usuario["contrasena_usuario"]
    db.commit()

    login = client.post(
        "/api/v1/usuarios/auth/login",
        json={
            "correo_usuario": usuario["correo_usuario"],
            "contrasena_usuario": usuario["contrasena_usuario"]
        }
    )
    assert login.status_code == 200
    db.refresh(registro)
    assert registro.contrasena_usuario.startswith("$2")


# CP-AUT-05: Inicio de sesión con credenciales incorrectas
def test_login_credenciales_incorrectas(client):

    respuesta = client.post(
        "/api/v1/usuarios/auth/login",
        json={
            "correo_usuario": "inexistente@test.com",
            "contrasena_usuario": "ClaveIncorrecta123"
        }
    )

    assert respuesta.status_code == 401


def test_cuenta_se_bloquea_despues_de_cinco_intentos(client):
    usuario = datos_usuario()
    usuario["correo_usuario"] = "bloqueo@test.com"
    registro = client.post(
        "/api/v1/usuarios/auth/registro",
        json=usuario
    )
    assert registro.status_code == 201

    for _ in range(4):
        respuesta = client.post(
            "/api/v1/usuarios/auth/login",
            json={
                "correo_usuario": usuario["correo_usuario"],
                "contrasena_usuario": "Incorrecta#2026"
            }
        )
        assert respuesta.status_code == 401

    bloqueada = client.post(
        "/api/v1/usuarios/auth/login",
        json={
            "correo_usuario": usuario["correo_usuario"],
            "contrasena_usuario": "Incorrecta#2026"
        }
    )
    assert bloqueada.status_code == 423


def test_recuperacion_envia_codigo_y_contrasena_temporal(
    client,
    monkeypatch
):
    usuario = datos_usuario()
    registro = client.post(
        "/api/v1/usuarios/auth/registro",
        json=usuario
    )
    assert registro.status_code == 201

    correos = []
    monkeypatch.setattr(
        "app.controllers.usuario_controller.enviar_correo",
        lambda destinatario, asunto, cuerpo: correos.append(
            (destinatario, asunto, cuerpo)
        )
    )

    solicitud = client.post(
        "/api/v1/usuarios/auth/recuperar-contrasena",
        json={"correo_usuario": usuario["correo_usuario"]}
    )
    assert solicitud.status_code == 200
    assert correos[0][0] == usuario["correo_usuario"]

    codigo = re.search(r"\b\d{6}\b", correos[0][2]).group()
    codigo_incorrecto = (
        ("0" if codigo[0] != "0" else "1") + codigo[1:]
    )

    verificacion_incorrecta = client.post(
        "/api/v1/usuarios/auth/verificar-codigo",
        json={
            "correo_usuario": usuario["correo_usuario"],
            "codigo": codigo_incorrecto
        }
    )
    assert verificacion_incorrecta.status_code == 400

    verificacion = client.post(
        "/api/v1/usuarios/auth/verificar-codigo",
        json={
            "correo_usuario": usuario["correo_usuario"],
            "codigo": codigo
        }
    )
    assert verificacion.status_code == 200
    assert len(correos) == 2

    contrasena_temporal = re.search(
        r"Tu nueva contraseña temporal es: (.+)",
        correos[1][2]
    ).group(1)
    login = client.post(
        "/api/v1/usuarios/auth/login",
        json={
            "correo_usuario": usuario["correo_usuario"],
            "contrasena_usuario": contrasena_temporal
        }
    )
    assert login.status_code == 200

    cambio_sin_token = client.put(
        "/api/v1/usuarios/me/contrasena",
        json={
            "contrasena_actual": contrasena_temporal,
            "contrasena_nueva": "NuevaClave#2026"
        }
    )
    assert cambio_sin_token.status_code == 401
    assert cambio_sin_token.json()["detail"] == "Not authenticated"

    cambio = client.put(
        "/api/v1/usuarios/me/contrasena",
        headers={
            "Authorization": f"Bearer {login.json()['access_token']}"
        },
        json={
            "contrasena_actual": contrasena_temporal,
            "contrasena_nueva": "NuevaClave#2026"
        }
    )
    assert cambio.status_code == 200

    login_con_temporal = client.post(
        "/api/v1/usuarios/auth/login",
        json={
            "correo_usuario": usuario["correo_usuario"],
            "contrasena_usuario": contrasena_temporal
        }
    )
    assert login_con_temporal.status_code == 401

    login_con_nueva = client.post(
        "/api/v1/usuarios/auth/login",
        json={
            "correo_usuario": usuario["correo_usuario"],
            "contrasena_usuario": "NuevaClave#2026"
        }
    )
    assert login_con_nueva.status_code == 200

    codigo_reutilizado = client.post(
        "/api/v1/usuarios/auth/verificar-codigo",
        json={
            "correo_usuario": usuario["correo_usuario"],
            "codigo": codigo
        }
    )
    assert codigo_reutilizado.status_code == 400


def test_recuperacion_reporta_correo_sin_configurar(
    client,
    monkeypatch
):
    usuario = datos_usuario()
    registro = client.post(
        "/api/v1/usuarios/auth/registro",
        json=usuario
    )
    assert registro.status_code == 201

    def correo_sin_configurar(*_args):
        raise RuntimeError("Configuración SMTP faltante")

    monkeypatch.setattr(
        "app.controllers.usuario_controller.enviar_correo",
        correo_sin_configurar
    )

    respuesta = client.post(
        "/api/v1/usuarios/auth/recuperar-contrasena",
        json={"correo_usuario": usuario["correo_usuario"]}
    )

    assert respuesta.status_code == 503
    assert "correo de recuperación no está configurado" in (
        respuesta.json()["detail"]
    )
