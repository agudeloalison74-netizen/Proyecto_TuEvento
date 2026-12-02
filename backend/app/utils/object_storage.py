"""Operaciones mínimas contra Supabase Storage usando su API HTTP."""

import json
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from app.config.settings import (
    SUPABASE_SECRET_KEY,
    SUPABASE_STORAGE_BUCKET,
    SUPABASE_URL,
)


class StorageError(RuntimeError):
    """Error de configuración o de comunicación con el almacenamiento."""


def storage_configured() -> bool:
    return bool(SUPABASE_URL and SUPABASE_SECRET_KEY)


def _object_url(object_path: str) -> str:
    if not storage_configured():
        raise StorageError("Supabase Storage no está configurado.")

    bucket = quote(SUPABASE_STORAGE_BUCKET, safe="")
    path = quote(object_path.lstrip("/"), safe="/")
    return f"{SUPABASE_URL}/storage/v1/object/{bucket}/{path}"


def _request(method: str, url: str, body: bytes | None = None,
             content_type: str | None = None) -> bytes:
    if not storage_configured():
        raise StorageError("Supabase Storage no está configurado.")

    headers = {
        "Authorization": f"Bearer {SUPABASE_SECRET_KEY}",
        "apikey": SUPABASE_SECRET_KEY,
    }
    if content_type:
        headers["Content-Type"] = content_type

    request = Request(url, data=body, headers=headers, method=method)
    try:
        with urlopen(request, timeout=20) as response:
            return response.read()
    except HTTPError as error:
        raise StorageError(
            f"Supabase Storage respondió con HTTP {error.code}."
        ) from error
    except (URLError, TimeoutError, OSError) as error:
        raise StorageError("No se pudo conectar con Supabase Storage.") from error


def upload_object(object_path: str, content: bytes,
                  content_type: str) -> None:
    headers_body = content
    url = _object_url(object_path)
    headers = {
        "Authorization": f"Bearer {SUPABASE_SECRET_KEY}",
        "apikey": SUPABASE_SECRET_KEY,
        "Content-Type": content_type,
        "x-upsert": "true",
    }
    request = Request(url, data=headers_body, headers=headers, method="POST")
    try:
        with urlopen(request, timeout=20):
            return
    except HTTPError as error:
        raise StorageError(
            f"Supabase Storage respondió con HTTP {error.code}."
        ) from error
    except (URLError, TimeoutError, OSError) as error:
        raise StorageError("No se pudo conectar con Supabase Storage.") from error


def download_object(object_path: str) -> bytes:
    return _request("GET", _object_url(object_path))


def delete_object(object_path: str) -> None:
    bucket = quote(SUPABASE_STORAGE_BUCKET, safe="")
    url = f"{SUPABASE_URL}/storage/v1/object/{bucket}"
    body = json.dumps({"prefixes": [object_path.lstrip("/")]}).encode()
    _request("DELETE", url, body, "application/json")
