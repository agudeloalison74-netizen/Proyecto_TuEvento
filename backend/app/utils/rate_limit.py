"""Limite de peticiones por IP para los endpoints sensibles.

Usa una ventana deslizante en memoria. Limitacion importante: en un
despliegue serverless (Vercel) cada instancia lleva su propio contador,
asi que esto es un freno contra abuso casual, no una garantia. Para
proteccion real, combinarlo con las reglas de rate limiting del
Firewall de Vercel. El bloqueo de cuenta tras 5 intentos fallidos de
login (en la base de datos) sigue siendo la defensa principal.

Variables de entorno:
    RATE_LIMIT_ENABLED  "false" para desactivarlo (por defecto activo).
    TRUST_PROXY         "true" para confiar en X-Forwarded-For fuera de Vercel.
"""

import math
import os
import threading
import time
from collections import deque

from fastapi import HTTPException, Request, status

MAX_CLAVES = 10_000


class LimitadorVentana:
    """Ventana deslizante: maximo `maximo` eventos por `ventana` segundos."""

    def __init__(self, maximo: int, ventana: float, reloj=time.monotonic):
        self.maximo = maximo
        self.ventana = ventana
        self._reloj = reloj
        self._eventos: dict[str, deque] = {}
        self._lock = threading.Lock()

    def registrar(self, clave: str) -> tuple[bool, int]:
        """Registra un intento. Devuelve (permitido, segundos_de_espera)."""
        ahora = self._reloj()
        limite = ahora - self.ventana
        with self._lock:
            if len(self._eventos) >= MAX_CLAVES:
                self._purgar(limite)
            cola = self._eventos.setdefault(clave, deque())
            while cola and cola[0] <= limite:
                cola.popleft()
            if len(cola) >= self.maximo:
                espera = math.ceil(cola[0] + self.ventana - ahora)
                return False, max(espera, 1)
            cola.append(ahora)
            return True, 0

    def reiniciar(self) -> None:
        with self._lock:
            self._eventos.clear()

    def _purgar(self, limite: float) -> None:
        vacias = [
            clave for clave, cola in self._eventos.items()
            if not cola or cola[-1] <= limite
        ]
        for clave in vacias:
            del self._eventos[clave]


_limitadores: dict[str, LimitadorVentana] = {}


def _habilitado() -> bool:
    return os.getenv("RATE_LIMIT_ENABLED", "true").lower() != "false"


def _ip_cliente(request: Request) -> str:
    confiar = bool(os.getenv("VERCEL")) or (
        os.getenv("TRUST_PROXY", "").lower() == "true"
    )
    if confiar:
        reenviado = request.headers.get("x-forwarded-for", "")
        if reenviado:
            return reenviado.split(",")[0].strip()
    return request.client.host if request.client else "desconocida"


def limitar(nombre: str, maximo: int, ventana: int):
    """Crea una dependencia de FastAPI que limita `maximo` por `ventana` s."""
    limitador = _limitadores.setdefault(
        nombre, LimitadorVentana(maximo, ventana)
    )

    def dependencia(request: Request) -> None:
        if not _habilitado():
            return
        permitido, espera = limitador.registrar(_ip_cliente(request))
        if not permitido:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=(
                    "Demasiados intentos. "
                    f"Intenta de nuevo en {espera} segundos."
                ),
                headers={"Retry-After": str(espera)},
            )

    return dependencia


def reiniciar_limitadores() -> None:
    """Vacia todos los contadores (usado por las pruebas)."""
    for limitador in _limitadores.values():
        limitador.reiniciar()
