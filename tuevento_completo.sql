-- =====================================================================
-- TuEvento - Base de datos UNIFICADA (PostgreSQL)
-- =====================================================================
-- Reune en un solo archivo los scripts de la carpeta database/:
--   1_CREAR_TABLAS.sql                (esquema; ya incluye logo_filename,
--                                      por eso 7_MIGRACION_LOGO_EMPRESA.sql
--                                      no hace falta)
--   2_FUNCIONES_DISPARADORES.sql      (bitacora de auditoria inmutable)
--   8_SEED_PRODUCCION.sql             (permisos, categorias, departamentos
--                                      y ciudades de Colombia)
--   3_INSERCION DE DATOS.sql          (cuentas y datos DEMO)
-- Los scripts 4, 5 y 6 son consultas de lectura: estan en
-- tuevento_consultas.sql.
--
-- Uso (sobre una base vacia):
--   createdb -U postgres tuevento
--   psql -U postgres -d tuevento -v ON_ERROR_STOP=1 -f tuevento_completo.sql
--
-- IMPORTANTE: la SECCION 4 (datos demo) crea cuentas publicas, incluida una
-- de administrador, con la clave DemoTuEvento2026!. Para PRODUCCION borra
-- la seccion 4 completa antes de ejecutar el script.
-- =====================================================================

\set ON_ERROR_STOP on

-- =====================================================================
-- SECCION 1: ESQUEMA (tablas e indices)
-- =====================================================================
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
    logo_filename VARCHAR(100),
    id_ciudad INTEGER NOT NULL
        REFERENCES ciudad(id_ciudad)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    id_usuario INTEGER NOT NULL
        REFERENCES usuario(id_usuario)
        ON DELETE CASCADE ON UPDATE CASCADE,
    estado VARCHAR(30) NOT NULL DEFAULT 'ACTIVA',
    suspendida_hasta TIMESTAMP,
    aprobada BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP,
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

CREATE TABLE alerta_seguridad (
    id_alerta SERIAL PRIMARY KEY,
    tipo VARCHAR(100) NOT NULL,
    descripcion VARCHAR(500) NOT NULL,
    usuario VARCHAR(200),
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
CREATE INDEX idx_empresa_estado_aprobada
    ON empresa (estado, aprobada);
CREATE INDEX idx_resena_servicio_fecha
    ON resena (fecha_resena, calificacion);
CREATE INDEX idx_alerta_seguridad_fecha
    ON alerta_seguridad (fecha_hora DESC);
CREATE INDEX idx_bitacora_accion_fecha
    ON bitacora_auditoria (accion, fecha_hora);

COMMIT;

-- =====================================================================
-- SECCION 2: FUNCIONES Y DISPARADORES
-- =====================================================================
BEGIN;

CREATE OR REPLACE FUNCTION impedir_modificacion_auditoria()
RETURNS TRIGGER AS $$
BEGIN
    RAISE EXCEPTION 'La bitacora de auditoria es inmutable';
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_bitacora_solo_lectura_update
    ON bitacora_auditoria;
CREATE TRIGGER trg_bitacora_solo_lectura_update
BEFORE UPDATE ON bitacora_auditoria
FOR EACH ROW EXECUTE FUNCTION impedir_modificacion_auditoria();

DROP TRIGGER IF EXISTS trg_bitacora_solo_lectura_delete
    ON bitacora_auditoria;
CREATE TRIGGER trg_bitacora_solo_lectura_delete
BEFORE DELETE ON bitacora_auditoria
FOR EACH ROW EXECUTE FUNCTION impedir_modificacion_auditoria();

COMMIT;

-- =====================================================================
-- SECCION 3: DATOS INICIALES (permisos, categorias, departamentos, ciudades)
-- =====================================================================
BEGIN;

-- ---------------------------------------------------------------------
-- 1. Permisos por rol
-- ---------------------------------------------------------------------
INSERT INTO permiso (rol, codigo) VALUES
    ('administrador', 'gestionar_usuarios'),
    ('administrador', 'moderar_contenido'),
    ('empresa',       'gestionar_servicios')
ON CONFLICT (rol, codigo) DO NOTHING;

-- ---------------------------------------------------------------------
-- 2. Categorias de eventos (el administrador puede editarlas despues)
-- ---------------------------------------------------------------------
INSERT INTO categoria (nombre_categoria, descripcion_categoria) VALUES
    ('Sociales',      'Bodas, cumpleanos y celebraciones familiares.'),
    ('Corporativos',  'Conferencias, lanzamientos y encuentros empresariales.'),
    ('Infantiles',    'Fiestas y actividades para ninos.'),
    ('Culturales',    'Conciertos, exposiciones y festivales.'),
    ('Academicos',    'Graduaciones, seminarios y congresos.'),
    ('Deportivos',    'Torneos, carreras y encuentros deportivos.')
ON CONFLICT (LOWER(nombre_categoria)) DO NOTHING;

-- ---------------------------------------------------------------------
-- 3. Departamentos de Colombia
-- ---------------------------------------------------------------------
INSERT INTO departamento (nombre_departamento) VALUES
    ('Amazonas'), ('Antioquia'), ('Arauca'), ('Atlántico'), ('Bolívar'),
    ('Boyacá'), ('Caldas'), ('Caquetá'), ('Casanare'), ('Cauca'),
    ('Cesar'), ('Chocó'), ('Córdoba'), ('Cundinamarca'), ('Guainía'),
    ('Guaviare'), ('Huila'), ('La Guajira'), ('Magdalena'), ('Meta'),
    ('Nariño'), ('Norte de Santander'), ('Putumayo'), ('Quindío'),
    ('Risaralda'), ('San Andrés y Providencia'), ('Santander'), ('Sucre'),
    ('Tolima'), ('Valle del Cauca'), ('Vaupés'), ('Vichada')
ON CONFLICT (LOWER(nombre_departamento)) DO NOTHING;

-- ---------------------------------------------------------------------
-- 4. Ciudades principales (capitales + algunas ciudades grandes)
--    El administrador puede agregar mas desde su panel.
-- ---------------------------------------------------------------------
INSERT INTO ciudad (nombre_ciudad, id_departamento)
SELECT v.ciudad, d.id_departamento
FROM (VALUES
    ('Leticia',               'Amazonas'),
    ('Medellín',              'Antioquia'),
    ('Envigado',              'Antioquia'),
    ('Rionegro',              'Antioquia'),
    ('Arauca',                'Arauca'),
    ('Barranquilla',          'Atlántico'),
    ('Soledad',               'Atlántico'),
    ('Cartagena de Indias',   'Bolívar'),
    ('Tunja',                 'Boyacá'),
    ('Manizales',             'Caldas'),
    ('Florencia',             'Caquetá'),
    ('Yopal',                 'Casanare'),
    ('Popayán',               'Cauca'),
    ('Valledupar',            'Cesar'),
    ('Quibdó',                'Chocó'),
    ('Montería',              'Córdoba'),
    ('Bogotá',                'Cundinamarca'),
    ('Chía',                  'Cundinamarca'),
    ('Soacha',                'Cundinamarca'),
    ('Inírida',               'Guainía'),
    ('San José del Guaviare', 'Guaviare'),
    ('Neiva',                 'Huila'),
    ('Riohacha',              'La Guajira'),
    ('Santa Marta',           'Magdalena'),
    ('Villavicencio',         'Meta'),
    ('Pasto',                 'Nariño'),
    ('Cúcuta',                'Norte de Santander'),
    ('Mocoa',                 'Putumayo'),
    ('Armenia',               'Quindío'),
    ('Pereira',               'Risaralda'),
    ('San Andrés',            'San Andrés y Providencia'),
    ('Bucaramanga',           'Santander'),
    ('Floridablanca',         'Santander'),
    ('Sincelejo',             'Sucre'),
    ('Ibagué',                'Tolima'),
    ('Cali',                  'Valle del Cauca'),
    ('Palmira',               'Valle del Cauca'),
    ('Mitú',                  'Vaupés'),
    ('Puerto Carreño',        'Vichada')
) AS v(ciudad, departamento)
JOIN departamento d
  ON LOWER(d.nombre_departamento) = LOWER(v.departamento)
ON CONFLICT (LOWER(nombre_ciudad), id_departamento) DO NOTHING;

COMMIT;

-- =====================================================================
-- SECCION 4: DATOS DEMO (BORRAR ESTA SECCION EN PRODUCCION)
-- Cuentas: admin.demo@example.com, cliente.demo@example.com,
--          empresa.demo@example.com, eventos.demo@example.com
-- Clave de todas: DemoTuEvento2026!
-- =====================================================================
BEGIN;

DO $$
DECLARE
    v_departamento INTEGER;
    v_ciudad_medellin INTEGER;
    v_ciudad_bogota INTEGER;
    v_admin INTEGER;
    v_cliente INTEGER;
    v_usuario_empresa INTEGER;
    v_usuario_eventos INTEGER;
    v_empresa VARCHAR(20);
    v_empresa_eventos VARCHAR(20);
    v_categoria_social INTEGER;
    v_categoria_corporativa INTEGER;
    v_evento_boda INTEGER;
    v_evento_conferencia INTEGER;
    v_servicio_catering INTEGER;
    v_servicio_decoracion INTEGER;
    v_servicio_sonido INTEGER;
    v_reserva_finalizada INTEGER;
    v_reserva_pendiente INTEGER;
    v_reserva_decoracion INTEGER;
    v_fecha_catering TIMESTAMP;
    v_fecha_decoracion TIMESTAMP;
    v_fecha_sonido TIMESTAMP;
    v_fecha_finalizada TIMESTAMP;
    v_password_hash VARCHAR(255) :=
        '$2b$12$MdbCumROtBJ7msmGXuszKOGRHnCiCHBhwDxJw1KyQp5gaA/F3v8iG';
BEGIN
    v_fecha_catering := CURRENT_DATE + 7 + TIME '17:00';
    v_fecha_decoracion := CURRENT_DATE + 10 + TIME '15:00';
    v_fecha_sonido := CURRENT_DATE + 14 + TIME '18:00';
    v_fecha_finalizada := CURRENT_DATE - 30 + TIME '18:00';

    INSERT INTO departamento (nombre_departamento)
    VALUES ('Antioquia')
    ON CONFLICT (LOWER(nombre_departamento))
    DO UPDATE SET nombre_departamento = EXCLUDED.nombre_departamento
    RETURNING id_departamento INTO v_departamento;

    INSERT INTO ciudad (nombre_ciudad, id_departamento)
    VALUES ('Medellín', v_departamento)
    ON CONFLICT (LOWER(nombre_ciudad), id_departamento)
    DO UPDATE SET nombre_ciudad = EXCLUDED.nombre_ciudad
    RETURNING id_ciudad INTO v_ciudad_medellin;

    INSERT INTO departamento (nombre_departamento)
    VALUES ('Cundinamarca')
    ON CONFLICT (LOWER(nombre_departamento))
    DO UPDATE SET nombre_departamento = EXCLUDED.nombre_departamento
    RETURNING id_departamento INTO v_departamento;

    INSERT INTO ciudad (nombre_ciudad, id_departamento)
    VALUES ('Bogotá', v_departamento)
    ON CONFLICT (LOWER(nombre_ciudad), id_departamento)
    DO UPDATE SET nombre_ciudad = EXCLUDED.nombre_ciudad
    RETURNING id_ciudad INTO v_ciudad_bogota;

    INSERT INTO usuario (
        nombre_usuario, apellido_usuario, correo_usuario,
        telefono_usuario, contrasena_usuario, rol, estado
    )
    VALUES (
        'Alex', 'Administrador Demo', 'admin.demo@example.com',
        '3000000001', v_password_hash, 'Administrador', 'ACTIVA'
    )
    ON CONFLICT (LOWER(correo_usuario)) DO UPDATE SET
        nombre_usuario = EXCLUDED.nombre_usuario,
        apellido_usuario = EXCLUDED.apellido_usuario,
        telefono_usuario = EXCLUDED.telefono_usuario,
        contrasena_usuario = EXCLUDED.contrasena_usuario,
        rol = EXCLUDED.rol,
        estado = EXCLUDED.estado,
        intentos_login = 0,
        bloqueado_hasta = NULL
    RETURNING id_usuario INTO v_admin;

    INSERT INTO usuario (
        nombre_usuario, apellido_usuario, correo_usuario,
        telefono_usuario, contrasena_usuario, rol, estado
    )
    VALUES (
        'Camila', 'Cliente Demo', 'cliente.demo@example.com',
        '3000000002', v_password_hash, 'Cliente', 'ACTIVA'
    )
    ON CONFLICT (LOWER(correo_usuario)) DO UPDATE SET
        nombre_usuario = EXCLUDED.nombre_usuario,
        apellido_usuario = EXCLUDED.apellido_usuario,
        telefono_usuario = EXCLUDED.telefono_usuario,
        contrasena_usuario = EXCLUDED.contrasena_usuario,
        rol = EXCLUDED.rol,
        estado = EXCLUDED.estado,
        intentos_login = 0,
        bloqueado_hasta = NULL
    RETURNING id_usuario INTO v_cliente;

    INSERT INTO usuario (
        nombre_usuario, apellido_usuario, correo_usuario,
        telefono_usuario, contrasena_usuario, rol, estado
    )
    VALUES (
        'Laura', 'Eventos Demo', 'empresa.demo@example.com',
        '3000000003', v_password_hash, 'Empresa', 'ACTIVA'
    )
    ON CONFLICT (LOWER(correo_usuario)) DO UPDATE SET
        nombre_usuario = EXCLUDED.nombre_usuario,
        apellido_usuario = EXCLUDED.apellido_usuario,
        telefono_usuario = EXCLUDED.telefono_usuario,
        contrasena_usuario = EXCLUDED.contrasena_usuario,
        rol = EXCLUDED.rol,
        estado = EXCLUDED.estado,
        intentos_login = 0,
        bloqueado_hasta = NULL
    RETURNING id_usuario INTO v_usuario_empresa;

    INSERT INTO usuario (
        nombre_usuario, apellido_usuario, correo_usuario,
        telefono_usuario, contrasena_usuario, rol, estado
    )
    VALUES (
        'Mateo', 'Sonido Demo', 'eventos.demo@example.com',
        '3000000004', v_password_hash, 'Empresa', 'ACTIVA'
    )
    ON CONFLICT (LOWER(correo_usuario)) DO UPDATE SET
        nombre_usuario = EXCLUDED.nombre_usuario,
        apellido_usuario = EXCLUDED.apellido_usuario,
        telefono_usuario = EXCLUDED.telefono_usuario,
        contrasena_usuario = EXCLUDED.contrasena_usuario,
        rol = EXCLUDED.rol,
        estado = EXCLUDED.estado,
        intentos_login = 0,
        bloqueado_hasta = NULL
    RETURNING id_usuario INTO v_usuario_eventos;

    INSERT INTO empresa (
        id_empresa, nombre_empresa, descripcion_empresa,
        contacto_empresa, direccion_empresa, id_ciudad, id_usuario, estado
    )
    VALUES (
        '900100001-1', 'Celebraciones Antioquia S.A.S.',
        'Organizacion de bodas, celebraciones y eventos sociales.',
        'Laura Eventos', 'Calle 10 # 20-30',
        v_ciudad_medellin, v_usuario_empresa, 'ACTIVA'
    )
    ON CONFLICT (id_empresa) DO UPDATE SET
        nombre_empresa = EXCLUDED.nombre_empresa,
        descripcion_empresa = EXCLUDED.descripcion_empresa,
        contacto_empresa = EXCLUDED.contacto_empresa,
        direccion_empresa = EXCLUDED.direccion_empresa,
        id_ciudad = EXCLUDED.id_ciudad,
        id_usuario = EXCLUDED.id_usuario,
        estado = EXCLUDED.estado
    RETURNING id_empresa INTO v_empresa;

    INSERT INTO empresa (
        id_empresa, nombre_empresa, descripcion_empresa,
        contacto_empresa, direccion_empresa, id_ciudad, id_usuario, estado
    )
    VALUES (
        '900100002-2', 'Sonido y Eventos Bogota',
        'Alquiler de sonido e iluminacion para eventos.',
        'Mateo Sonido', 'Carrera 7 # 50-20',
        v_ciudad_bogota, v_usuario_eventos, 'ACTIVA'
    )
    ON CONFLICT (id_empresa) DO UPDATE SET
        nombre_empresa = EXCLUDED.nombre_empresa,
        descripcion_empresa = EXCLUDED.descripcion_empresa,
        contacto_empresa = EXCLUDED.contacto_empresa,
        direccion_empresa = EXCLUDED.direccion_empresa,
        id_ciudad = EXCLUDED.id_ciudad,
        id_usuario = EXCLUDED.id_usuario,
        estado = EXCLUDED.estado
    RETURNING id_empresa INTO v_empresa_eventos;

    INSERT INTO categoria (nombre_categoria, descripcion_categoria)
    VALUES ('Sociales', 'Bodas y celebraciones familiares.')
    ON CONFLICT (LOWER(nombre_categoria))
    DO UPDATE SET descripcion_categoria = EXCLUDED.descripcion_categoria
    RETURNING id_categoria INTO v_categoria_social;

    INSERT INTO categoria (nombre_categoria, descripcion_categoria)
    VALUES ('Corporativos', 'Conferencias y encuentros empresariales.')
    ON CONFLICT (LOWER(nombre_categoria))
    DO UPDATE SET descripcion_categoria = EXCLUDED.descripcion_categoria
    RETURNING id_categoria INTO v_categoria_corporativa;

    SELECT id_evento INTO v_evento_boda
    FROM evento
    WHERE LOWER(nombre_evento) = LOWER('Boda en Jardin')
      AND id_empresa = v_empresa
    ORDER BY id_evento
    LIMIT 1;

    IF v_evento_boda IS NULL THEN
        INSERT INTO evento (
            nombre_evento, descripcion_evento, id_empresa, id_categoria
        )
        VALUES (
            'Boda en Jardin',
            'Celebracion al aire libre para familiares y amigos.',
            v_empresa, v_categoria_social
        )
        RETURNING id_evento INTO v_evento_boda;
    ELSE
        UPDATE evento
        SET descripcion_evento =
                'Celebracion al aire libre para familiares y amigos.',
            id_categoria = v_categoria_social
        WHERE id_evento = v_evento_boda;
    END IF;

    SELECT id_evento INTO v_evento_conferencia
    FROM evento
    WHERE LOWER(nombre_evento) = LOWER('Conferencia Empresarial')
      AND id_empresa = v_empresa_eventos
    ORDER BY id_evento
    LIMIT 1;

    IF v_evento_conferencia IS NULL THEN
        INSERT INTO evento (
            nombre_evento, descripcion_evento, id_empresa, id_categoria
        )
        VALUES (
            'Conferencia Empresarial',
            'Evento corporativo con sonido e iluminacion.',
            v_empresa_eventos, v_categoria_corporativa
        )
        RETURNING id_evento INTO v_evento_conferencia;
    ELSE
        UPDATE evento
        SET descripcion_evento =
                'Evento corporativo con sonido e iluminacion.',
            id_categoria = v_categoria_corporativa
        WHERE id_evento = v_evento_conferencia;
    END IF;

    SELECT id_servicio INTO v_servicio_catering
    FROM servicio
    WHERE LOWER(nombre_servicio) = LOWER('Catering para eventos')
      AND id_empresa = v_empresa
    ORDER BY id_servicio
    LIMIT 1;

    IF v_servicio_catering IS NULL THEN
        INSERT INTO servicio (
            nombre_servicio, descripcion_servicio,
            precio_referencia, id_empresa
        )
        VALUES (
            'Catering para eventos',
            'Menu para celebraciones con opciones para los invitados.',
            1800000, v_empresa
        )
        RETURNING id_servicio INTO v_servicio_catering;
    ELSE
        UPDATE servicio
        SET descripcion_servicio =
                'Menu para celebraciones con opciones para los invitados.',
            precio_referencia = 1800000
        WHERE id_servicio = v_servicio_catering;
    END IF;

    SELECT id_servicio INTO v_servicio_decoracion
    FROM servicio
    WHERE LOWER(nombre_servicio) = LOWER('Decoracion elegante')
      AND id_empresa = v_empresa
    ORDER BY id_servicio
    LIMIT 1;

    IF v_servicio_decoracion IS NULL THEN
        INSERT INTO servicio (
            nombre_servicio, descripcion_servicio,
            precio_referencia, id_empresa
        )
        VALUES (
            'Decoracion elegante',
            'Decoracion floral y montaje para celebraciones.',
            850000, v_empresa
        )
        RETURNING id_servicio INTO v_servicio_decoracion;
    ELSE
        UPDATE servicio
        SET descripcion_servicio =
                'Decoracion floral y montaje para celebraciones.',
            precio_referencia = 850000
        WHERE id_servicio = v_servicio_decoracion;
    END IF;

    SELECT id_servicio INTO v_servicio_sonido
    FROM servicio
    WHERE LOWER(nombre_servicio) = LOWER('Sonido e iluminacion')
      AND id_empresa = v_empresa_eventos
    ORDER BY id_servicio
    LIMIT 1;

    IF v_servicio_sonido IS NULL THEN
        INSERT INTO servicio (
            nombre_servicio, descripcion_servicio,
            precio_referencia, id_empresa
        )
        VALUES (
            'Sonido e iluminacion',
            'Sistema de audio, microfonos e iluminacion de escenario.',
            1200000, v_empresa_eventos
        )
        RETURNING id_servicio INTO v_servicio_sonido;
    ELSE
        UPDATE servicio
        SET descripcion_servicio =
                'Sistema de audio, microfonos e iluminacion de escenario.',
            precio_referencia = 1200000
        WHERE id_servicio = v_servicio_sonido;
    END IF;

    INSERT INTO disponibilidad (fecha_hora, estado, id_servicio)
    VALUES (v_fecha_catering, 'DISPONIBLE', v_servicio_catering)
    ON CONFLICT (id_servicio, fecha_hora)
        WHERE id_servicio IS NOT NULL
    DO UPDATE SET estado = EXCLUDED.estado;

    INSERT INTO disponibilidad (fecha_hora, estado, id_servicio)
    VALUES (v_fecha_decoracion, 'DISPONIBLE', v_servicio_decoracion)
    ON CONFLICT (id_servicio, fecha_hora)
        WHERE id_servicio IS NOT NULL
    DO UPDATE SET estado = EXCLUDED.estado;

    INSERT INTO disponibilidad (fecha_hora, estado, id_servicio)
    VALUES (v_fecha_sonido, 'DISPONIBLE', v_servicio_sonido)
    ON CONFLICT (id_servicio, fecha_hora)
        WHERE id_servicio IS NOT NULL
    DO UPDATE SET estado = EXCLUDED.estado;

    INSERT INTO disponibilidad (fecha_hora, estado, id_servicio)
    VALUES (v_fecha_finalizada, 'OCUPADO', v_servicio_sonido)
    ON CONFLICT (id_servicio, fecha_hora)
        WHERE id_servicio IS NOT NULL
    DO UPDATE SET estado = EXCLUDED.estado;

    INSERT INTO muestra (
        descripcion_muestra, url, id_servicio, estado_moderacion
    )
    SELECT
        'Montaje de mesa para una celebracion.',
        'https://placehold.co/800x500?text=Catering+TuEvento',
        v_servicio_catering, 'APROBADO'
    WHERE NOT EXISTS (
        SELECT 1
        FROM muestra
        WHERE id_servicio = v_servicio_catering
          AND descripcion_muestra = 'Montaje de mesa para una celebracion.'
    );

    INSERT INTO muestra (
        descripcion_muestra, url, id_servicio, estado_moderacion
    )
    SELECT
        'Iluminacion para evento corporativo.',
        'https://placehold.co/800x500?text=Sonido+TuEvento',
        v_servicio_sonido, 'APROBADO'
    WHERE NOT EXISTS (
        SELECT 1
        FROM muestra
        WHERE id_servicio = v_servicio_sonido
          AND descripcion_muestra =
              'Iluminacion para evento corporativo.'
    );

    INSERT INTO servicio_evento (id_servicio, id_evento)
    VALUES (v_servicio_catering, v_evento_boda)
    ON CONFLICT DO NOTHING;

    INSERT INTO servicio_evento (id_servicio, id_evento)
    VALUES (v_servicio_decoracion, v_evento_boda)
    ON CONFLICT DO NOTHING;

    INSERT INTO servicio_evento (id_servicio, id_evento)
    VALUES (v_servicio_sonido, v_evento_conferencia)
    ON CONFLICT DO NOTHING;

    SELECT id_reserva INTO v_reserva_finalizada
    FROM reserva
    WHERE id_usuario = v_cliente
      AND id_servicio = v_servicio_sonido
      AND fecha_hora = v_fecha_finalizada
    ORDER BY id_reserva
    LIMIT 1;

    IF v_reserva_finalizada IS NULL THEN
        INSERT INTO reserva (
            fecha_hora, estado, precio_total, tipo_evento,
            cantidad_personas, mensaje, id_usuario, id_servicio
        )
        VALUES (
            v_fecha_finalizada, 'FINALIZADA', 1200000,
            'Conferencia empresarial', 80,
            'Reserva de demostracion ya realizada.',
            v_cliente, v_servicio_sonido
        )
        RETURNING id_reserva INTO v_reserva_finalizada;
    ELSE
        UPDATE reserva
        SET estado = 'FINALIZADA',
            precio_total = 1200000,
            tipo_evento = 'Conferencia empresarial',
            cantidad_personas = 80,
            mensaje = 'Reserva de demostracion ya realizada.'
        WHERE id_reserva = v_reserva_finalizada;
    END IF;

    SELECT id_reserva INTO v_reserva_pendiente
    FROM reserva
    WHERE id_usuario = v_cliente
      AND id_servicio = v_servicio_catering
      AND fecha_hora = v_fecha_catering
    ORDER BY id_reserva
    LIMIT 1;

    IF v_reserva_pendiente IS NULL THEN
        INSERT INTO reserva (
            fecha_hora, estado, precio_total, tipo_evento,
            cantidad_personas, mensaje, id_usuario, id_servicio
        )
        VALUES (
            v_fecha_catering, 'PENDIENTE', 1800000,
            'Boda en jardin', 60,
            'Solicito informacion sobre el menu y montaje.',
            v_cliente, v_servicio_catering
        )
        RETURNING id_reserva INTO v_reserva_pendiente;
    ELSE
        UPDATE reserva
        SET estado = 'PENDIENTE',
            precio_total = 1800000,
            tipo_evento = 'Boda en jardin',
            cantidad_personas = 60,
            mensaje = 'Solicito informacion sobre el menu y montaje.'
        WHERE id_reserva = v_reserva_pendiente;
    END IF;

    SELECT id_reserva INTO v_reserva_decoracion
    FROM reserva
    WHERE id_usuario = v_cliente
      AND id_servicio = v_servicio_decoracion
      AND fecha_hora = v_fecha_decoracion
    ORDER BY id_reserva
    LIMIT 1;

    IF v_reserva_decoracion IS NULL THEN
        INSERT INTO reserva (
            fecha_hora, estado, precio_total, tipo_evento,
            cantidad_personas, mensaje, id_usuario, id_servicio
        )
        VALUES (
            v_fecha_decoracion, 'PENDIENTE', 850000,
            'Boda en jardin', 60,
            'Busco una decoracion floral en tonos claros.',
            v_cliente, v_servicio_decoracion
        )
        RETURNING id_reserva INTO v_reserva_decoracion;
    ELSE
        UPDATE reserva
        SET estado = 'PENDIENTE',
            precio_total = 850000,
            tipo_evento = 'Boda en jardin',
            cantidad_personas = 60,
            mensaje = 'Busco una decoracion floral en tonos claros.'
        WHERE id_reserva = v_reserva_decoracion;
    END IF;

    INSERT INTO servicio_reserva (id_reserva, id_evento, id_servicio)
    VALUES (v_reserva_finalizada, v_evento_conferencia, v_servicio_sonido)
    ON CONFLICT (id_reserva, id_servicio)
    DO UPDATE SET id_evento = EXCLUDED.id_evento;

    INSERT INTO servicio_reserva (id_reserva, id_evento, id_servicio)
    VALUES (v_reserva_pendiente, v_evento_boda, v_servicio_catering)
    ON CONFLICT (id_reserva, id_servicio)
    DO UPDATE SET id_evento = EXCLUDED.id_evento;

    INSERT INTO servicio_reserva (id_reserva, id_evento, id_servicio)
    VALUES (v_reserva_decoracion, v_evento_boda, v_servicio_decoracion)
    ON CONFLICT (id_reserva, id_servicio)
    DO UPDATE SET id_evento = EXCLUDED.id_evento;

    INSERT INTO resena (
        fecha_resena, descripcion_resena, calificacion,
        respuesta_empresa, id_reserva, estado_moderacion
    )
    SELECT
        CURRENT_DATE - 29,
        'Excelente servicio y muy buena calidad de sonido.',
        5,
        'Gracias por elegirnos para su evento.',
        v_reserva_finalizada,
        'APROBADO'
    WHERE NOT EXISTS (
        SELECT 1 FROM resena WHERE id_reserva = v_reserva_finalizada
    );

    INSERT INTO favorito (id_usuario, id_empresa)
    VALUES (v_cliente, v_empresa)
    ON CONFLICT (id_usuario, id_empresa) DO NOTHING;

    INSERT INTO notificacion (id_usuario, titulo, mensaje, leida, creada_en)
    SELECT
        v_cliente,
        'Bienvenido a TuEvento',
        'Explora empresas y servicios para planear tu evento.',
        FALSE,
        CURRENT_TIMESTAMP
    WHERE NOT EXISTS (
        SELECT 1
        FROM notificacion
        WHERE id_usuario = v_cliente
          AND titulo = 'Bienvenido a TuEvento'
    );

    INSERT INTO mensaje (
        id_remitente, id_destinatario, id_empresa, contenido, creado_en
    )
    SELECT
        v_cliente, v_usuario_empresa, v_empresa,
        'Hola, quisiera conocer mas sobre sus servicios para bodas.',
        CURRENT_TIMESTAMP - INTERVAL '1 hour'
    WHERE NOT EXISTS (
        SELECT 1
        FROM mensaje
        WHERE id_remitente = v_cliente
          AND id_destinatario = v_usuario_empresa
          AND id_empresa = v_empresa
          AND contenido =
              'Hola, quisiera conocer mas sobre sus servicios para bodas.'
    );

    INSERT INTO mensaje (
        id_remitente, id_destinatario, id_empresa, contenido, creado_en
    )
    SELECT
        v_usuario_empresa, v_cliente, v_empresa,
        'Con gusto, ofrecemos catering y decoracion para tu celebracion.',
        CURRENT_TIMESTAMP
    WHERE NOT EXISTS (
        SELECT 1
        FROM mensaje
        WHERE id_remitente = v_usuario_empresa
          AND id_destinatario = v_cliente
          AND id_empresa = v_empresa
          AND contenido =
              'Con gusto, ofrecemos catering y decoracion para tu celebracion.'
    );

    INSERT INTO suscripcion (
        id_empresa, estado, fecha_inicio, fecha_vencimiento,
        plan, precio_mensual
    )
    VALUES (
        v_empresa, 'ACTIVA', CURRENT_DATE - 30,
        CURRENT_DATE + 30, 'MENSUAL', 99000
    )
    ON CONFLICT (id_empresa) DO UPDATE SET
        estado = EXCLUDED.estado,
        fecha_inicio = EXCLUDED.fecha_inicio,
        fecha_vencimiento = EXCLUDED.fecha_vencimiento,
        plan = EXCLUDED.plan,
        precio_mensual = EXCLUDED.precio_mensual;

    INSERT INTO permiso (rol, codigo)
    VALUES
        ('administrador', 'gestionar_usuarios'),
        ('administrador', 'moderar_contenido'),
        ('empresa', 'gestionar_servicios')
    ON CONFLICT (rol, codigo) DO NOTHING;

    INSERT INTO pago (
        id_empresa, monto, estado, proveedor,
        referencia_externa, creado_en
    )
    SELECT
        v_empresa, 99000, 'CONFIRMADO', 'DEMO',
        'DEMO-TUEVENTO-SUSCRIPCION',
        CURRENT_TIMESTAMP - INTERVAL '7 days'
    WHERE NOT EXISTS (
        SELECT 1
        FROM pago
        WHERE referencia_externa = 'DEMO-TUEVENTO-SUSCRIPCION'
    );

    INSERT INTO bitacora_auditoria (
        id_administrador, accion, recurso, detalle
    )
    SELECT
        v_admin, 'DEMO', 'instalacion',
        'Registro de ejemplo para la presentacion de TuEvento.'
    WHERE NOT EXISTS (
        SELECT 1
        FROM bitacora_auditoria
        WHERE id_administrador = v_admin
          AND accion = 'DEMO'
          AND recurso = 'instalacion'
          AND detalle =
              'Registro de ejemplo para la presentacion de TuEvento.'
    );
END
$$;

COMMIT;

-- =====================================================================
-- SECCION 5: SEGURIDAD (Row Level Security; pensado para Supabase)
-- =====================================================================
-- Activar Row Level Security en TODAS las tablas
-- ---------------------------------------------------------------------
-- Supabase expone automaticamente las tablas del esquema "public" por una
-- API REST publica (PostgREST). Sin RLS, cualquiera con la clave "anon"
-- (que es publica) podria leer o modificar tablas como "usuario"
-- (correos y hashes de contrasena). Este backend se conecta directo a
-- Postgres con el rol "postgres", que ignora RLS, asi que activarlo NO
-- afecta a la aplicacion y bloquea el acceso por la API REST.
DO $$
DECLARE
    t RECORD;
BEGIN
    FOR t IN
        SELECT tablename FROM pg_tables WHERE schemaname = 'public'
    LOOP
        EXECUTE format(
            'ALTER TABLE public.%I ENABLE ROW LEVEL SECURITY', t.tablename
        );
    END LOOP;
END
$$;

-- Verificacion: todas las filas deben mostrar rowsecurity = true
SELECT tablename, rowsecurity
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY tablename;
