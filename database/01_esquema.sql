-- Esquema completo de TuEvento para una base PostgreSQL nueva.
-- Ejecutar una sola vez sobre una base vacia llamada tuevento.

BEGIN;

CREATE TABLE departamento (
    id_departamento SERIAL PRIMARY KEY,
    nombre_departamento VARCHAR(100) NOT NULL
);

CREATE TABLE ciudad (
    id_ciudad SERIAL PRIMARY KEY,
    nombre_ciudad VARCHAR(50) NOT NULL,
    id_departamento INTEGER NOT NULL
        REFERENCES departamento(id_departamento)
        ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE usuario (
    id_usuario SERIAL PRIMARY KEY,
    nombre_usuario VARCHAR(50) NOT NULL,
    apellido_usuario VARCHAR(50) NOT NULL,
    correo_usuario VARCHAR(255) NOT NULL,
    telefono_usuario VARCHAR(20),
    contrasena_usuario VARCHAR(255),
    rol VARCHAR(50) NOT NULL,
    estado VARCHAR(30) NOT NULL DEFAULT 'ACTIVA',
    intentos_login INTEGER NOT NULL DEFAULT 0,
    bloqueado_hasta TIMESTAMP,
    version_sesion INTEGER NOT NULL DEFAULT 1,
    CONSTRAINT ck_usuario_estado
        CHECK (estado IN ('ACTIVA', 'BLOQUEADA', 'SUSPENDIDA')),
    CONSTRAINT ck_usuario_intentos_login
        CHECK (intentos_login BETWEEN 0 AND 5)
);

CREATE TABLE empresa (
    id_empresa VARCHAR(20) PRIMARY KEY,
    nombre_empresa VARCHAR(150) NOT NULL,
    descripcion_empresa TEXT,
    contacto_empresa VARCHAR(100),
    direccion_empresa VARCHAR(200),
    id_ciudad INTEGER NOT NULL
        REFERENCES ciudad(id_ciudad)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    id_usuario INTEGER NOT NULL
        REFERENCES usuario(id_usuario)
        ON DELETE CASCADE ON UPDATE CASCADE,
    estado VARCHAR(30) NOT NULL DEFAULT 'ACTIVA',
    suspendida_hasta TIMESTAMP,
    CONSTRAINT ck_empresa_estado
        CHECK (estado IN ('ACTIVA', 'BLOQUEADA', 'SUSPENDIDA'))
);

CREATE TABLE categoria (
    id_categoria SERIAL PRIMARY KEY,
    nombre_categoria VARCHAR(100) NOT NULL,
    descripcion_categoria TEXT
);

CREATE TABLE evento (
    id_evento SERIAL PRIMARY KEY,
    nombre_evento VARCHAR(100) NOT NULL,
    descripcion_evento TEXT,
    id_empresa VARCHAR(20) NOT NULL
        REFERENCES empresa(id_empresa)
        ON DELETE CASCADE ON UPDATE CASCADE,
    id_categoria INTEGER NOT NULL
        REFERENCES categoria(id_categoria)
        ON DELETE RESTRICT ON UPDATE CASCADE
);

CREATE TABLE servicio (
    id_servicio SERIAL PRIMARY KEY,
    nombre_servicio VARCHAR(150) NOT NULL,
    descripcion_servicio TEXT NOT NULL,
    precio_referencia NUMERIC(12, 2),
    id_empresa VARCHAR(20) NOT NULL
        REFERENCES empresa(id_empresa)
        ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE disponibilidad (
    id_disponibilidad SERIAL PRIMARY KEY,
    fecha_hora TIMESTAMP NOT NULL,
    estado VARCHAR(30) NOT NULL,
    id_servicio INTEGER
        REFERENCES servicio(id_servicio)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT ck_disponibilidad_estado
        CHECK (estado IN ('DISPONIBLE', 'OCUPADO'))
);

CREATE TABLE muestra (
    id_muestra SERIAL PRIMARY KEY,
    descripcion_muestra TEXT,
    url VARCHAR(500),
    id_servicio INTEGER NOT NULL
        REFERENCES servicio(id_servicio)
        ON DELETE CASCADE ON UPDATE CASCADE,
    id_evento INTEGER
        REFERENCES evento(id_evento)
        ON DELETE SET NULL ON UPDATE CASCADE,
    estado_moderacion VARCHAR(30) NOT NULL DEFAULT 'PENDIENTE',
    motivo_rechazo TEXT,
    creado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT ck_muestra_moderacion_estado
        CHECK (estado_moderacion IN ('PENDIENTE', 'APROBADO', 'RECHAZADO'))
);

CREATE TABLE servicio_evento (
    id_servicio INTEGER NOT NULL
        REFERENCES servicio(id_servicio)
        ON DELETE CASCADE ON UPDATE CASCADE,
    id_evento INTEGER NOT NULL
        REFERENCES evento(id_evento)
        ON DELETE CASCADE ON UPDATE CASCADE,
    PRIMARY KEY (id_servicio, id_evento)
);

CREATE TABLE reserva (
    id_reserva SERIAL PRIMARY KEY,
    fecha_hora TIMESTAMP NOT NULL,
    estado VARCHAR(30) NOT NULL DEFAULT 'PENDIENTE',
    precio_total NUMERIC(12, 2) NOT NULL DEFAULT 0.00,
    tipo_evento VARCHAR(100),
    cantidad_personas INTEGER,
    mensaje TEXT,
    id_usuario INTEGER NOT NULL
        REFERENCES usuario(id_usuario)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    id_servicio INTEGER NOT NULL
        REFERENCES servicio(id_servicio)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT ck_reserva_cantidad_personas_positive
        CHECK (cantidad_personas IS NULL OR cantidad_personas > 0)
);

CREATE TABLE resena (
    id_resena SERIAL PRIMARY KEY,
    fecha_resena DATE NOT NULL DEFAULT CURRENT_DATE,
    descripcion_resena TEXT,
    calificacion SMALLINT,
    respuesta_empresa TEXT,
    id_reserva INTEGER NOT NULL
        REFERENCES reserva(id_reserva)
        ON DELETE CASCADE ON UPDATE CASCADE,
    estado_moderacion VARCHAR(30) NOT NULL DEFAULT 'PENDIENTE',
    CONSTRAINT ck_resena_calificacion_range
        CHECK (calificacion IS NULL OR calificacion BETWEEN 1 AND 5),
    CONSTRAINT ck_resena_moderacion_estado
        CHECK (estado_moderacion IN ('PENDIENTE', 'APROBADO', 'RECHAZADO'))
);

CREATE TABLE servicio_reserva (
    id_reserva INTEGER NOT NULL
        REFERENCES reserva(id_reserva)
        ON DELETE CASCADE ON UPDATE CASCADE,
    id_evento INTEGER
        REFERENCES evento(id_evento)
        ON DELETE SET NULL ON UPDATE CASCADE,
    id_servicio INTEGER NOT NULL
        REFERENCES servicio(id_servicio)
        ON DELETE CASCADE ON UPDATE CASCADE,
    PRIMARY KEY (id_reserva, id_servicio)
);

CREATE TABLE recuperacion_contrasena (
    correo_usuario VARCHAR(255) PRIMARY KEY,
    codigo_hash VARCHAR(255) NOT NULL,
    expira_en DOUBLE PRECISION NOT NULL,
    intentos INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE favorito (
    id_favorito SERIAL PRIMARY KEY,
    id_usuario INTEGER NOT NULL
        REFERENCES usuario(id_usuario) ON DELETE CASCADE,
    id_empresa VARCHAR(20) NOT NULL
        REFERENCES empresa(id_empresa) ON DELETE CASCADE,
    CONSTRAINT uq_favorito_usuario_empresa UNIQUE (id_usuario, id_empresa)
);

CREATE TABLE notificacion (
    id_notificacion SERIAL PRIMARY KEY,
    id_usuario INTEGER NOT NULL
        REFERENCES usuario(id_usuario) ON DELETE CASCADE,
    titulo VARCHAR(150) NOT NULL,
    mensaje TEXT NOT NULL,
    leida BOOLEAN NOT NULL DEFAULT FALSE,
    creada_en TIMESTAMP NOT NULL
);

CREATE TABLE mensaje (
    id_mensaje SERIAL PRIMARY KEY,
    id_remitente INTEGER NOT NULL
        REFERENCES usuario(id_usuario) ON DELETE CASCADE,
    id_destinatario INTEGER NOT NULL
        REFERENCES usuario(id_usuario) ON DELETE CASCADE,
    id_empresa VARCHAR(20)
        REFERENCES empresa(id_empresa)
        ON DELETE CASCADE ON UPDATE CASCADE,
    contenido TEXT NOT NULL,
    creado_en TIMESTAMP NOT NULL
);

CREATE TABLE suscripcion (
    id_suscripcion SERIAL PRIMARY KEY,
    id_empresa VARCHAR(20) NOT NULL UNIQUE
        REFERENCES empresa(id_empresa) ON DELETE CASCADE,
    estado VARCHAR(30) NOT NULL DEFAULT 'PENDIENTE',
    fecha_inicio DATE,
    fecha_vencimiento DATE,
    plan VARCHAR(50) NOT NULL DEFAULT 'MENSUAL',
    precio_mensual NUMERIC(12, 2) NOT NULL DEFAULT 0,
    CONSTRAINT ck_suscripcion_estado
        CHECK (estado IN ('ACTIVA', 'PENDIENTE', 'VENCIDA', 'SUSPENDIDA'))
);

CREATE TABLE permiso (
    id_permiso SERIAL PRIMARY KEY,
    rol VARCHAR(30) NOT NULL,
    codigo VARCHAR(100) NOT NULL,
    CONSTRAINT uq_permiso_rol_codigo UNIQUE (rol, codigo)
);

CREATE TABLE pago (
    id_pago SERIAL PRIMARY KEY,
    id_empresa VARCHAR(20) NOT NULL
        REFERENCES empresa(id_empresa) ON DELETE RESTRICT,
    monto NUMERIC(12, 2) NOT NULL,
    estado VARCHAR(30) NOT NULL DEFAULT 'PENDIENTE',
    proveedor VARCHAR(50),
    referencia_externa VARCHAR(150),
    creado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT ck_pago_monto CHECK (monto > 0),
    CONSTRAINT ck_pago_estado
        CHECK (estado IN ('PENDIENTE', 'CONFIRMADO', 'RECHAZADO', 'REEMBOLSADO'))
);

CREATE TABLE bitacora_auditoria (
    id_auditoria SERIAL PRIMARY KEY,
    id_administrador INTEGER NOT NULL
        REFERENCES usuario(id_usuario),
    accion VARCHAR(100) NOT NULL,
    recurso VARCHAR(200) NOT NULL,
    detalle VARCHAR(500),
    fecha_hora TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE UNIQUE INDEX uq_usuario_correo_lower
    ON usuario (LOWER(correo_usuario));
CREATE UNIQUE INDEX uq_categoria_nombre_lower
    ON categoria (LOWER(nombre_categoria));
CREATE UNIQUE INDEX uq_departamento_nombre_lower
    ON departamento (LOWER(nombre_departamento));
CREATE UNIQUE INDEX uq_ciudad_departamento_lower
    ON ciudad (LOWER(nombre_ciudad), id_departamento);

CREATE INDEX idx_reserva_usuario ON reserva (id_usuario);
CREATE INDEX idx_reserva_servicio ON reserva (id_servicio);
CREATE INDEX idx_reserva_estado ON reserva (estado);
CREATE INDEX idx_servicio_empresa ON servicio (id_empresa);
CREATE INDEX idx_disponibilidad_servicio ON disponibilidad (id_servicio);
CREATE UNIQUE INDEX uq_disponibilidad_servicio_fecha
    ON disponibilidad (id_servicio, fecha_hora)
    WHERE id_servicio IS NOT NULL;
CREATE INDEX idx_mensaje_empresa ON mensaje (id_empresa);
CREATE INDEX idx_mensaje_destinatario ON mensaje (id_destinatario);
CREATE INDEX idx_notificacion_usuario_leida ON notificacion (id_usuario, leida);
CREATE INDEX idx_pago_empresa ON pago (id_empresa);
CREATE INDEX idx_pago_estado ON pago (estado);
CREATE INDEX idx_suscripcion_estado ON suscripcion (estado);

CREATE FUNCTION impedir_modificacion_auditoria()
RETURNS TRIGGER AS $$
BEGIN
    RAISE EXCEPTION 'La bitacora de auditoria es inmutable';
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_bitacora_solo_lectura_update
BEFORE UPDATE ON bitacora_auditoria
FOR EACH ROW EXECUTE FUNCTION impedir_modificacion_auditoria();

CREATE TRIGGER trg_bitacora_solo_lectura_delete
BEFORE DELETE ON bitacora_auditoria
FOR EACH ROW EXECUTE FUNCTION impedir_modificacion_auditoria();

COMMIT;

-- Extensiones necesarias para el estado final de SQLAlchemy.
BEGIN;

ALTER TABLE empresa
    ADD COLUMN IF NOT EXISTS aprobada BOOLEAN NOT NULL DEFAULT TRUE;

ALTER TABLE empresa
    ADD COLUMN IF NOT EXISTS created_at TIMESTAMP;

CREATE TABLE IF NOT EXISTS alerta_seguridad (
    id_alerta SERIAL PRIMARY KEY,
    tipo VARCHAR(100) NOT NULL,
    descripcion VARCHAR(500) NOT NULL,
    usuario VARCHAR(200),
    fecha_hora TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_empresa_estado_aprobada
    ON empresa (estado, aprobada);
CREATE INDEX IF NOT EXISTS idx_resena_servicio_fecha
    ON resena (fecha_resena, calificacion);
CREATE INDEX IF NOT EXISTS idx_alerta_seguridad_fecha
    ON alerta_seguridad (fecha_hora DESC);
CREATE INDEX IF NOT EXISTS idx_bitacora_accion_fecha
    ON bitacora_auditoria (accion, fecha_hora);

COMMIT;
