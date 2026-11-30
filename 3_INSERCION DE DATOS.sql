-- Datos ficticios para una presentacion local de TuEvento.
-- Ejecutar despues de 1_CREAR_TABLAS.sql y 2_FUNCIONES_DISPARADORES.sql.
-- Se puede ejecutar mas de una vez.
-- Cuentas demo: admin.demo@example.com, cliente.demo@example.com,
-- empresa.demo@example.com, eventos.demo@example.com
-- Clave para todas: DemoTuEvento2026!
-- No usar estas cuentas ni esta clave en produccion.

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
    VALUES ('Medellin', v_departamento)
    ON CONFLICT (LOWER(nombre_ciudad), id_departamento)
    DO UPDATE SET nombre_ciudad = EXCLUDED.nombre_ciudad
    RETURNING id_ciudad INTO v_ciudad_medellin;

    INSERT INTO departamento (nombre_departamento)
    VALUES ('Cundinamarca')
    ON CONFLICT (LOWER(nombre_departamento))
    DO UPDATE SET nombre_departamento = EXCLUDED.nombre_departamento
    RETURNING id_departamento INTO v_departamento;

    INSERT INTO ciudad (nombre_ciudad, id_departamento)
    VALUES ('Bogota', v_departamento)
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
