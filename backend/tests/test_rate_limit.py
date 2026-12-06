"""Pruebas del limite de peticiones por IP en login, registro y recuperacion."""

import pytest

from app.utils.rate_limit import LimitadorVentana, reiniciar_limitadores


def test_ventana_bloquea_al_superar_el_maximo():
    t = [0.0]
    limitador = LimitadorVentana(3, 60, reloj=lambda: t[0])

    resultados = [limitador.registrar("ip")[0] for _ in range(4)]
    assert resultados == [True, True, True, False]

    permitido, espera = limitador.registrar("ip")
    assert not permitido and espera == 60


def test_ventana_separa_ips_y_expira():
    t = [0.0]
    limitador = LimitadorVentana(1, 10, reloj=lambda: t[0])

    assert limitador.registrar("a")[0]
    assert not limitador.registrar("a")[0]
    assert limitador.registrar("b")[0]

    t[0] = 11
    assert limitador.registrar("a")[0]


@pytest.fixture
def limite_activo(monkeypatch):
    monkeypatch.setenv("RATE_LIMIT_ENABLED", "true")
    reiniciar_limitadores()
    yield
    reiniciar_limitadores()


def test_login_responde_429_tras_demasiados_intentos(client, limite_activo):
    codigos = []
    for i in range(12):
        respuesta = client.post(
            "/api/v1/usuarios/auth/login",
            json={
                "correo_usuario": f"nadie{i}@test.com",
                "contrasena_usuario": "Incorrecta#2026"
            }
        )
        codigos.append(respuesta.status_code)

    assert 429 not in codigos[:10]
    assert codigos[-1] == 429
    assert respuesta.headers.get("Retry-After", "").isdigit()


def test_limite_desactivado_no_bloquea(client):
    # conftest define RATE_LIMIT_ENABLED=false
    codigos = {
        client.post(
            "/api/v1/usuarios/auth/login",
            json={
                "correo_usuario": f"nadie{i}@test.com",
                "contrasena_usuario": "Incorrecta#2026"
            }
        ).status_code
        for i in range(15)
    }
    assert 429 not in codigos
