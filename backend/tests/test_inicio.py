
def test_inicio_api(client):

    respuesta = client.get("/")

    assert respuesta.status_code == 200

    datos = respuesta.json()

    assert datos["status"] is True
    assert datos["mensaje"] == "API TuEvento funcionando"
    assert datos["code"] == 200


def test_healthcheck(client):
    respuesta = client.get("/api/v1/health")
    assert respuesta.status_code == 200
    assert respuesta.json()["status"] == "ok"
