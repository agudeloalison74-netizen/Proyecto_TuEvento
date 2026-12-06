import os

os.environ["DATABASE_URL"] = "sqlite://"
os.environ["SECRET_KEY"] = "test-secret-key-for-unit-tests-only-32-bytes"
os.environ["RATE_LIMIT_ENABLED"] = "false"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from app.config.database import Base, get_db


engine_test = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine_test
)


def admin_headers(_client=None):
    from app.models.usuario import Usuario
    from app.utils.security import create_access_token, hash_password

    with TestingSessionLocal() as db:
        usuario = db.query(Usuario).filter(
            Usuario.correo_usuario == "admin@test.com"
        ).first()
        if not usuario:
            usuario = Usuario(
                nombre_usuario="Admin",
                apellido_usuario="Prueba",
                correo_usuario="admin@test.com",
                telefono_usuario="3001234567",
                contrasena_usuario=hash_password("Admin#2026"),
                rol="Administrador",
                estado="ACTIVA"
            )
            db.add(usuario)
            db.commit()
            db.refresh(usuario)

        token = create_access_token({
            "sub": str(usuario.id_usuario),
            "rol": usuario.rol,
            "correo": usuario.correo_usuario,
            "nombre_usuario": usuario.nombre_usuario,
            "apellido_usuario": usuario.apellido_usuario
        })

    return {"Authorization": f"Bearer {token}"}


def crear_usuario_empresa_test(db, correo):
    from app.models.usuario import Usuario
    from app.utils.security import create_access_token, hash_password

    usuario = db.query(Usuario).filter(
        Usuario.correo_usuario == correo
    ).first()
    if not usuario:
        usuario = Usuario(
            nombre_usuario="Empresa de prueba",
            apellido_usuario="Empresa",
            correo_usuario=correo,
            telefono_usuario="3001234567",
            contrasena_usuario=hash_password("Empresa#2026"),
            rol="empresa",
            estado="ACTIVA"
        )
        db.add(usuario)
        db.commit()
        db.refresh(usuario)

    token = create_access_token({
        "sub": str(usuario.id_usuario),
        "rol": usuario.rol,
        "correo": usuario.correo_usuario,
        "nombre_usuario": usuario.nombre_usuario,
        "apellido_usuario": usuario.apellido_usuario
    })
    return usuario.id_usuario, {
        "Authorization": f"Bearer {token}"
    }


@pytest.fixture
def db():
    Base.metadata.drop_all(bind=engine_test)
    Base.metadata.create_all(bind=engine_test)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine_test)


@pytest.fixture
def client(db):
    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
