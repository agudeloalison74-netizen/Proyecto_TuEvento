"""Migrates legacy plaintext passwords to bcrypt cost 12.

Run this only with a database backup and an operational DATABASE_URL.
"""

from app.config.database import SessionLocal
from app.models.usuario import Usuario
from app.utils.security import hash_password


def migrate_plaintext_passwords():
    db = SessionLocal()
    migrated = 0
    try:
        usuarios = db.query(Usuario).all()
        for usuario in usuarios:
            value = usuario.contrasena_usuario or ""
            if value and not value.startswith(("$2a$", "$2b$", "$2y$")):
                usuario.contrasena_usuario = hash_password(value)
                migrated += 1
        db.commit()
        return migrated
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    print(f"Contraseñas migradas: {migrate_plaintext_passwords()}")
