from decimal import Decimal

from tests.conftest import admin_headers, crear_usuario_empresa_test
from app.models.departamento import Departamento
from app.models.ciudad import Ciudad
from app.models.categoria import Categoria
from app.models.empresa import Empresa
from app.models.evento import Evento
from app.models.muestra import Muestra
from app.models.resena import Resena
from app.models.reserva import Reserva
from app.models.servicio import Servicio


def preparar_empresa_para_etapa3(client, db):
    id_usuario, _headers = crear_usuario_empresa_test(
        db,
        "empresa-etapa3@test.com"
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
        id_empresa="900-ETAPA3",
        nombre_empresa="Empresa Etapa 3",
        descripcion_empresa="Prueba",
        contacto_empresa="3000000000",
        direccion_empresa="Calle 1",
        id_ciudad=1,
        id_usuario=id_usuario
    ))
    db.commit()
    db.add(Servicio(
        id_servicio=1,
        nombre_servicio="Servicio Etapa 3",
        descripcion_servicio="Prueba",
        precio_referencia=Decimal("100000"),
        id_empresa="900-ETAPA3"
    ))
    db.commit()
    db.add(Muestra(
        id_muestra=1,
        descripcion_muestra="Muestra de prueba",
        url="https://example.test/muestra.jpg",
        id_servicio=1,
        estado_moderacion="PENDIENTE"
    ))
    db.commit()
    return "900-ETAPA3"


def test_moderacion_suscripcion_permiso_y_pago(client, db):
    id_empresa = preparar_empresa_para_etapa3(client, db)
    headers = admin_headers(client)

    muestras = client.get(
        "/api/v1/admin/moderacion/muestras",
        headers=headers
    )
    assert muestras.status_code == 200
    muestra_listada = muestras.json()[0]
    assert muestra_listada["empresa_nombre"] == "Empresa Etapa 3"
    assert muestra_listada["servicio_nombre"] == "Servicio Etapa 3"
    assert muestra_listada["creado_en"]

    moderada = client.patch(
        "/api/v1/admin/moderacion/muestras/1",
        headers=headers,
        json={"estado": "APROBADO", "motivo": "Contenido válido"}
    )
    assert moderada.status_code == 200
    assert moderada.json()["estado_moderacion"] == "APROBADO"

    rechazo_sin_motivo = client.patch(
        "/api/v1/admin/moderacion/muestras/1",
        headers=headers,
        json={"estado": "RECHAZADO"}
    )
    assert rechazo_sin_motivo.status_code == 422

    rechazada = client.patch(
        "/api/v1/admin/moderacion/muestras/1",
        headers=headers,
        json={
            "estado": "RECHAZADO",
            "motivo": "La imagen no corresponde al servicio."
        }
    )
    assert rechazada.status_code == 200
    assert rechazada.json()["motivo_rechazo"] == (
        "La imagen no corresponde al servicio."
    )

    aprobada_de_nuevo = client.patch(
        "/api/v1/admin/moderacion/muestras/1",
        headers=headers,
        json={"estado": "APROBADO"}
    )
    assert aprobada_de_nuevo.status_code == 200
    assert aprobada_de_nuevo.json()["motivo_rechazo"] is None

    permiso = client.post(
        "/api/v1/permisos/",
        headers=headers,
        json={"rol": "empresa", "codigo": "GESTIONAR_SERVICIOS"}
    )
    assert permiso.status_code == 201

    suscripcion = client.patch(
        f"/api/v1/admin/suscripciones/{id_empresa}",
        headers=headers,
        json={
            "estado": "ACTIVA",
            "fecha_inicio": "2026-11-01",
            "fecha_vencimiento": "2026-12-01",
            "precio_mensual": "150000",
            "plan": "MENSUAL"
        }
    )
    assert suscripcion.status_code == 200
    assert suscripcion.json()["estado"] == "ACTIVA"

    pago = client.post(
        "/api/v1/admin/pagos/",
        headers=headers,
        json={
            "id_empresa": id_empresa,
            "monto": "150000",
            "proveedor": "CONECTOR_CONFIGURABLE",
            "referencia_externa": "PRUEBA-001"
        }
    )
    assert pago.status_code == 200
    pago_id = pago.json()["id_pago"]

    confirmado = client.patch(
        f"/api/v1/admin/pagos/{pago_id}/confirmar",
        headers=headers
    )
    assert confirmado.status_code == 200
    assert confirmado.json()["estado"] == "CONFIRMADO"

    reembolsado = client.patch(
        f"/api/v1/admin/pagos/{pago_id}/reembolsar",
        headers=headers
    )
    assert reembolsado.status_code == 200
    assert reembolsado.json()["estado"] == "REEMBOLSADO"

    estadisticas = client.get(
        "/api/v1/admin/estadisticas",
        headers=headers,
        params={
            "fecha_inicio": "2026-01-01",
            "fecha_fin": "2026-12-31"
        }
    )
    assert estadisticas.status_code == 200
    assert estadisticas.json()["empresas"] >= 1
    assert estadisticas.json()["fecha_inicio"] == "2026-01-01"

    periodo_invalido = client.get(
        "/api/v1/admin/estadisticas",
        headers=headers,
        params={
            "fecha_inicio": "2026-12-31",
            "fecha_fin": "2026-01-01"
        }
    )
    assert periodo_invalido.status_code == 422

    reservas_csv = client.get(
        "/api/v1/admin/reportes/reservas.csv",
        headers=headers,
        params={"fecha_inicio": "2026-01-01"}
    )
    assert reservas_csv.status_code == 200
    assert "id_reserva" in reservas_csv.text

    usuarios_csv = client.get(
        "/api/v1/admin/reportes/usuarios.csv",
        headers=headers
    )
    assert usuarios_csv.status_code == 200
    assert "correo_usuario" in usuarios_csv.text


def test_reportes_empresas_suscripciones_y_eventos(client):
    headers = admin_headers(client)
    for tipo in ("empresas", "suscripciones", "eventos"):
        csv_respuesta = client.get(
            f"/api/v1/admin/reportes/{tipo}.csv",
            headers=headers
        )
        assert csv_respuesta.status_code == 200
        excel = client.get(
            f"/api/v1/admin/reportes/{tipo}.xlsx",
            headers=headers
        )
        assert excel.status_code == 200
        assert excel.headers["content-type"].startswith(
            "application/vnd.openxmlformats-officedocument"
        )


def test_admin_supervisa_y_filtra_eventos_de_portafolio(client, db):
    preparar_empresa_para_etapa3(client, db)
    db.add(Categoria(
        id_categoria=1,
        nombre_categoria="Matrimonios",
        descripcion_categoria="Celebraciones"
    ))
    db.commit()
    db.add(Evento(
        id_evento=1,
        nombre_evento="Boda en el jardín",
        descripcion_evento="Decoración floral",
        id_empresa="900-ETAPA3",
        id_categoria=1
    ))
    db.commit()
    headers = admin_headers(client)

    no_autorizado = client.get("/api/v1/admin/eventos")
    assert no_autorizado.status_code == 401

    eventos = client.get(
        "/api/v1/admin/eventos",
        headers=headers
    )
    assert eventos.status_code == 200
    assert eventos.json()[0]["nombre_evento"] == "Boda en el jardín"
    assert eventos.json()[0]["empresa_nombre"] == "Empresa Etapa 3"
    assert eventos.json()[0]["estado"] == "PUBLICADO"

    filtrados = client.get(
        "/api/v1/admin/eventos",
        headers=headers,
        params={"q": "jardín", "id_categoria": 1}
    )
    assert filtrados.status_code == 200
    assert len(filtrados.json()) == 1

    empresas_filtradas = client.get(
        "/api/v1/empresas/",
        params={"q": "Etapa", "id_categoria": 1}
    )
    assert empresas_filtradas.status_code == 200
    assert len(empresas_filtradas.json()) == 1

    no_coincide = client.get(
        "/api/v1/admin/eventos",
        headers=headers,
        params={"q": "sin coincidencia"}
    )
    assert no_coincide.status_code == 200
    assert no_coincide.json() == []

    categoria = client.post(
        "/api/v1/categorias/",
        headers=headers,
        json={
            "nombre_categoria": "Conferencias",
            "descripcion_categoria": "Eventos corporativos"
        }
    )
    assert categoria.status_code == 200
    categoria_id = categoria.json()["id_categoria"]

    actualizada = client.put(
        f"/api/v1/categorias/{categoria_id}",
        headers=headers,
        json={
            "nombre_categoria": "Congresos",
            "descripcion_categoria": "Reuniones profesionales"
        }
    )
    assert actualizada.status_code == 200
    assert actualizada.json()["nombre_categoria"] == "Congresos"

    eliminada = client.delete(
        f"/api/v1/categorias/{categoria_id}",
        headers=headers
    )
    assert eliminada.status_code == 204


def test_admin_lista_empresas_sin_filtrar_estado_o_aprobacion(client, db):
    id_empresa = preparar_empresa_para_etapa3(client, db)
    empresa = db.query(Empresa).filter(
        Empresa.id_empresa == id_empresa
    ).first()
    empresa.estado = "SUSPENDIDA"
    empresa.aprobada = False
    db.commit()
    headers = admin_headers(client)

    no_autorizado = client.get("/api/v1/admin/empresas")
    assert no_autorizado.status_code == 401

    respuesta = client.get(
        "/api/v1/admin/empresas",
        headers=headers
    )
    assert respuesta.status_code == 200
    assert len(respuesta.json()) == 1
    assert respuesta.json()[0]["id_empresa"] == id_empresa
    assert respuesta.json()[0]["estado"] == "SUSPENDIDA"
    assert respuesta.json()[0]["aprobada"] is False

    directorio_publico = client.get("/api/v1/empresas/")
    assert directorio_publico.status_code == 200
    assert directorio_publico.json() == []
