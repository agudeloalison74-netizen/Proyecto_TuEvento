from app.utils import object_storage


class RespuestaStorage:
    def __init__(self, contenido=b""):
        self.contenido = contenido

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self):
        return self.contenido


def configurar_storage(monkeypatch):
    monkeypatch.setattr(
        object_storage, "SUPABASE_URL", "https://proyecto.supabase.co"
    )
    monkeypatch.setattr(object_storage, "SUPABASE_SECRET_KEY", "secreto-test")
    monkeypatch.setattr(
        object_storage, "SUPABASE_STORAGE_BUCKET", "tuevento-assets"
    )


def test_upload_object_envia_archivo_al_bucket(monkeypatch):
    configurar_storage(monkeypatch)
    solicitudes = []

    def fake_urlopen(solicitud, timeout):
        solicitudes.append((solicitud, timeout))
        return RespuestaStorage()

    monkeypatch.setattr(object_storage, "urlopen", fake_urlopen)

    object_storage.upload_object("logos/logo.png", b"imagen", "image/png")

    solicitud, timeout = solicitudes[0]
    assert solicitud.method == "POST"
    assert solicitud.full_url.endswith("/tuevento-assets/logos/logo.png")
    assert solicitud.data == b"imagen"
    assert solicitud.get_header("Content-type") == "image/png"
    assert solicitud.get_header("X-upsert") == "true"
    assert timeout == 20


def test_download_object_devuelve_el_contenido(monkeypatch):
    configurar_storage(monkeypatch)
    solicitudes = []

    def fake_urlopen(solicitud, timeout):
        solicitudes.append(solicitud)
        return RespuestaStorage(b"contenido")

    monkeypatch.setattr(object_storage, "urlopen", fake_urlopen)

    contenido = object_storage.download_object("muestras/foto.webp")

    assert contenido == b"contenido"
    assert solicitudes[0].method == "GET"
    assert solicitudes[0].full_url.endswith(
        "/tuevento-assets/muestras/foto.webp"
    )


def test_delete_object_pide_eliminar_la_ruta(monkeypatch):
    configurar_storage(monkeypatch)
    solicitudes = []

    def fake_urlopen(solicitud, timeout):
        solicitudes.append(solicitud)
        return RespuestaStorage()

    monkeypatch.setattr(object_storage, "urlopen", fake_urlopen)

    object_storage.delete_object("logos/logo.png")

    solicitud = solicitudes[0]
    assert solicitud.method == "DELETE"
    assert solicitud.full_url.endswith("/storage/v1/object/tuevento-assets")
    assert solicitud.data == b'{"prefixes": ["logos/logo.png"]}'
