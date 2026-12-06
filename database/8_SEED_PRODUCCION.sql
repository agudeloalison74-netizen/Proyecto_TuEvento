-- =====================================================================
-- TuEvento - Datos iniciales para PRODUCCION (sin cuentas ni datos demo)
-- =====================================================================
-- Ejecutar DESPUES de 1_CREAR_TABLAS.sql y 2_FUNCIONES_DISPARADORES.sql.
-- NO ejecutar 3_INSERCION DE DATOS.sql en produccion: crea cuentas demo
-- (incluida una de administrador) con una clave publicada en el README.
--
-- Es idempotente: se puede ejecutar varias veces sin duplicar datos.
-- Ejecutar desde el SQL Editor de Supabase (usa UTF-8).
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

-- ---------------------------------------------------------------------
-- 5. SEGURIDAD EN SUPABASE: activar Row Level Security en TODAS las tablas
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
