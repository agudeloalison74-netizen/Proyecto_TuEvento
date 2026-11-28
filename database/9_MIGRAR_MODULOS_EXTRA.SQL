CREATE TABLE IF NOT EXISTS favorito (
    id_favorito SERIAL PRIMARY KEY,
    id_usuario INT NOT NULL REFERENCES usuario(id_usuario) ON DELETE CASCADE,
    id_empresa VARCHAR(20) NOT NULL REFERENCES empresa(id_empresa) ON DELETE CASCADE,
    UNIQUE (id_usuario, id_empresa)
);

CREATE TABLE IF NOT EXISTS notificacion (
    id_notificacion SERIAL PRIMARY KEY,
    id_usuario INT NOT NULL REFERENCES usuario(id_usuario) ON DELETE CASCADE,
    titulo VARCHAR(150) NOT NULL,
    mensaje TEXT NOT NULL,
    leida BOOLEAN NOT NULL DEFAULT FALSE,
    creada_en TIMESTAMP NOT NULL
);

CREATE TABLE IF NOT EXISTS mensaje (
    id_mensaje SERIAL PRIMARY KEY,
    id_remitente INT NOT NULL REFERENCES usuario(id_usuario) ON DELETE CASCADE,
    id_destinatario INT NOT NULL REFERENCES usuario(id_usuario) ON DELETE CASCADE,
    contenido TEXT NOT NULL,
    creado_en TIMESTAMP NOT NULL
);

CREATE TABLE IF NOT EXISTS suscripcion (
    id_suscripcion SERIAL PRIMARY KEY,
    id_empresa VARCHAR(20) NOT NULL UNIQUE REFERENCES empresa(id_empresa) ON DELETE CASCADE,
    estado VARCHAR(30) NOT NULL DEFAULT 'PENDIENTE',
    fecha_inicio DATE,
    fecha_vencimiento DATE
);
