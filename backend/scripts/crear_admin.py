"""Crea (o restablece la clave de) la cuenta de administrador de produccion.

Uso, desde la carpeta backend, con DATABASE_URL y SECRET_KEY definidas
en el entorno o en el .env de la raiz:

    python scripts/crear_admin.py --correo admin@tudominio.com --nombre Ana --apellido Perez

La contrasena se pide por consola sin mostrarla (o se toma de la variable
ADMIN_PASSWORD). Nunca la escribas en el codigo ni la subas a Git.

Si el correo ya existe, no se modifica nada salvo que uses --reset, en cuyo
caso se cambia la contrasena y se desbloquea la cuenta.
"""

import argparse
import getpass
import os
import re
import sys
from pathlib import Path

# Permite ejecutar el script directamente: python scripts/crear_admin.py
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config.database import SessionLocal  # noqa: E402
from app.models.usuario import Usuario  # noqa: E402
from app.utils.security import hash_password  # noqa: E402

LONGITUD_MINIMA = 12
PATRON_CORREO = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validar_contrasena(valor: str) -> str | None:
    """Devuelve un mensaje de error o None si la contrasena es aceptable."""
    if len(valor) < LONGITUD_MINIMA:
        return f"Debe tener al menos {LONGITUD_MINIMA} caracteres."
    if not re.search(r"[a-z]", valor) or not re.search(r"[A-Z]", valor):
        return "Debe combinar mayusculas y minusculas."
    if not re.search(r"\d", valor):
        return "Debe incluir al menos un numero."
    if "demotuevento" in valor.lower():
        return "No uses la clave de las cuentas demo."
    return None


def obtener_contrasena() -> str:
    desde_entorno = os.getenv("ADMIN_PASSWORD")
    if desde_entorno:
        return desde_entorno
    primera = getpass.getpass("Contrasena del administrador: ")
    segunda = getpass.getpass("Repite la contrasena: ")
    if primera != segunda:
        sys.exit("Las contrasenas no coinciden.")
    return primera


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--correo", required=True)
    parser.add_argument("--nombre", required=True)
    parser.add_argument("--apellido", required=True)
    parser.add_argument("--telefono", default="3000000000")
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Si el correo ya existe, cambia su contrasena y lo desbloquea.",
    )
    args = parser.parse_args()

    correo = args.correo.strip().lower()
    if not PATRON_CORREO.match(correo):
        sys.exit("El correo no tiene un formato valido.")
    if correo.endswith("@example.com"):
        sys.exit("Usa un correo real, no uno de example.com.")

    contrasena = obtener_contrasena()
    problema = validar_contrasena(contrasena)
    if problema:
        sys.exit(f"Contrasena rechazada: {problema}")

    db = SessionLocal()
    try:
        existente = (
            db.query(Usuario)
            .filter(Usuario.correo_usuario.ilike(correo))
            .first()
        )

        if existente and not args.reset:
            sys.exit(
                "Ya existe un usuario con ese correo. "
                "Usa --reset para cambiar su contrasena."
            )

        if existente:
            existente.contrasena_usuario = hash_password(contrasena)
            existente.rol = "Administrador"
            existente.estado = "ACTIVA"
            existente.intentos_login = 0
            existente.bloqueado_hasta = None
            accion = "actualizado"
        else:
            db.add(
                Usuario(
                    nombre_usuario=args.nombre.strip(),
                    apellido_usuario=args.apellido.strip(),
                    correo_usuario=correo,
                    telefono_usuario=args.telefono.strip(),
                    contrasena_usuario=hash_password(contrasena),
                    rol="Administrador",
                    estado="ACTIVA",
                    intentos_login=0,
                    version_sesion=1,
                )
            )
            accion = "creado"

        db.commit()
        print(f"Administrador {accion}: {correo}")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
