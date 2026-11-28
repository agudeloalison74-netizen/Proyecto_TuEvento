from decimal import Decimal

from tests.conftest import admin_headers
from tests.test_autenticacion import datos_usuario
from app.models.departamento import Departamento
from app.models.ciudad import Ciudad
from app.models.empresa import Empresa
from app.models.muestra import Muestra
from app.models.resena import Resena
from app.models.reserva import Reserva
from app.models.servicio import Servicio


def preparar_empresa_para_etapa3(client, db):
    datos = datos_usuario()
    datos["correo_usuario"] = "empresa-etapa3@test.com"
    datos["rol"] = "empresa"
    registro = client.post(
        "/api/v1/usuarios/auth/registro",
        json=datos
    )
    id_usuario = registro.json()["id_usuario"]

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

    moderada = client.patch(
        "/api/v1/admin/moderacion/muestras/1",
        headers=headers,
        json={"estado": "APROBADO", "motivo": "Contenido válido"}
    )
    assert moderada.status_code == 200
    assert moderada.json()["estado_moderacion"] == "APROBADO"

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
        headers=headers
    )
    assert estadisticas.status_code == 200
    assert estadisticas.json()["empresas"] >= 1

    usuarios_csv = client.get(
        "/api/v1/admin/reportes/usuarios.csv",
        headers=headers
    )
    assert usuarios_csv.status_code == 200
    assert "correo_usuario" in usuarios_csv.text
