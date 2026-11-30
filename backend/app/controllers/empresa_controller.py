from sqlalchemy.orm import Session

from app.models.empresa import Empresa
from app.models.ciudad import Ciudad
from app.models.usuario import Usuario
from app.models.servicio import Servicio

from app.schemas.empresa_schema import (
    EmpresaCreate,
    EmpresaUpdate,
    RegistroEmpresaRequest
)
from app.utils.security import hash_password


def obtener_empresas(db: Session):

    return db.query(Empresa).all()


def obtener_empresa(
    db: Session,
    id_empresa: str
):

    return db.query(Empresa).filter(
        Empresa.id_empresa == id_empresa
    ).first()


def obtener_empresa_y_servicios(
    db: Session,
    id_usuario: int
):
    empresa = (
        db.query(Empresa)
        .filter(Empresa.id_usuario == id_usuario)
        .first()
    )

    if not empresa:
        return None

    servicios = (
        db.query(Servicio)
        .filter(Servicio.id_empresa == empresa.id_empresa)
        .all()
    )

    return {
        "empresa": empresa,
        "servicios": servicios
    }


def crear_empresa(
    db: Session,
    empresa: EmpresaCreate
):

    ciudad = db.query(Ciudad).filter(
        Ciudad.id_ciudad == empresa.id_ciudad
    ).first()

    if not ciudad:

        return None, "La ciudad indicada no existe"

    usuario = db.query(Usuario).filter(
        Usuario.id_usuario == empresa.id_usuario
    ).first()

    if not usuario:

        return None, "El usuario indicado no existe"

    empresa_existente = db.query(Empresa).filter(
        Empresa.id_empresa == empresa.id_empresa
    ).first()

    if empresa_existente:

        return None, "El NIT de la empresa ya está registrado"

    nueva_empresa = Empresa(

        id_empresa=empresa.id_empresa,

        nombre_empresa=empresa.nombre_empresa,

        descripcion_empresa=empresa.descripcion_empresa,

        contacto_empresa=empresa.contacto_empresa,

        direccion_empresa=empresa.direccion_empresa,

        id_ciudad=empresa.id_ciudad,

        id_usuario=empresa.id_usuario
    )

    db.add(nueva_empresa)

    db.commit()

    db.refresh(nueva_empresa)

    return nueva_empresa, None


def registrar_empresa_publica(
    db: Session,
    datos: RegistroEmpresaRequest
):
    correo = str(datos.correo_usuario)
    if db.query(Usuario).filter(
        Usuario.correo_usuario == correo
    ).first():
        return None, "El correo electrónico ya está registrado"

    if db.query(Empresa).filter(
        Empresa.id_empresa == datos.id_empresa
    ).first():
        return None, "El NIT de la empresa ya está registrado"

    ciudad = db.query(Ciudad).filter(
        Ciudad.id_ciudad == datos.id_ciudad
    ).first()
    if not ciudad:
        return None, "La ciudad indicada no existe"

    usuario = Usuario(
        nombre_usuario=datos.nombre_empresa,
        apellido_usuario="Empresa",
        correo_usuario=correo,
        telefono_usuario=datos.contacto_empresa,
        contrasena_usuario=hash_password(datos.contrasena_usuario),
        rol="empresa"
    )
    db.add(usuario)
    db.flush()

    empresa = Empresa(
        id_empresa=datos.id_empresa,
        nombre_empresa=datos.nombre_empresa,
        descripcion_empresa=datos.descripcion_empresa,
        contacto_empresa=datos.contacto_empresa,
        direccion_empresa=datos.direccion_empresa,
        id_ciudad=datos.id_ciudad,
        id_usuario=usuario.id_usuario
    )
    db.add(empresa)
    db.commit()
    db.refresh(empresa)
    return empresa, None


def actualizar_empresa(
    db: Session,
    id_usuario: int,
    datos: EmpresaUpdate
):
    empresa = (
        db.query(Empresa)
        .filter(Empresa.id_usuario == id_usuario)
        .first()
    )

    if not empresa:
        return None, "No hay una empresa asociada a esta cuenta"

    ciudad = db.query(Ciudad).filter(
        Ciudad.id_ciudad == datos.id_ciudad
    ).first()
    if not ciudad:
        return None, "La ciudad indicada no existe"

    empresa.nombre_empresa = datos.nombre_empresa
    empresa.descripcion_empresa = datos.descripcion_empresa
    empresa.contacto_empresa = datos.contacto_empresa
    empresa.direccion_empresa = datos.direccion_empresa
    empresa.id_ciudad = datos.id_ciudad

    db.commit()
    db.refresh(empresa)
    return empresa, None


def eliminar_empresa(
    db: Session,
    id_empresa: str
):
    empresa = (
        db.query(Empresa)
        .filter(
            Empresa.id_empresa == id_empresa
        )
        .first()
    )

    if not empresa:
        return None

    db.delete(empresa)
    db.commit()

    return empresa
