--
-- PostgreSQL database dump
--

\restrict 9f2fWmtIw86j5MH2aRrGo9bpbSpPWIFwF5lxbz97e2FFDXspebaERph1r6Ac66A

-- Dumped from database version 16.15 (Ubuntu 16.15-0ubuntu0.24.04.1)
-- Dumped by pg_dump version 16.15 (Ubuntu 16.15-0ubuntu0.24.04.1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Name: impedir_modificacion_auditoria(); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.impedir_modificacion_auditoria() RETURNS trigger
    LANGUAGE plpgsql
    AS $$
BEGIN
    RAISE EXCEPTION 'La bitacora de auditoria es inmutable';
END;
$$;


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: alerta_seguridad; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.alerta_seguridad (
    id_alerta integer NOT NULL,
    tipo character varying(100) NOT NULL,
    descripcion character varying(500) NOT NULL,
    usuario character varying(200),
    fecha_hora timestamp without time zone DEFAULT CURRENT_TIMESTAMP NOT NULL
);


--
-- Name: alerta_seguridad_id_alerta_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.alerta_seguridad_id_alerta_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: alerta_seguridad_id_alerta_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.alerta_seguridad_id_alerta_seq OWNED BY public.alerta_seguridad.id_alerta;


--
-- Name: bitacora_auditoria; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.bitacora_auditoria (
    id_auditoria integer NOT NULL,
    id_administrador integer NOT NULL,
    accion character varying(100) NOT NULL,
    recurso character varying(200) NOT NULL,
    detalle character varying(500),
    fecha_hora timestamp without time zone DEFAULT CURRENT_TIMESTAMP NOT NULL
);


--
-- Name: bitacora_auditoria_id_auditoria_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.bitacora_auditoria_id_auditoria_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: bitacora_auditoria_id_auditoria_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.bitacora_auditoria_id_auditoria_seq OWNED BY public.bitacora_auditoria.id_auditoria;


--
-- Name: categoria; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.categoria (
    id_categoria integer NOT NULL,
    nombre_categoria character varying(100) NOT NULL,
    descripcion_categoria text
);


--
-- Name: categoria_id_categoria_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.categoria_id_categoria_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: categoria_id_categoria_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.categoria_id_categoria_seq OWNED BY public.categoria.id_categoria;


--
-- Name: ciudad; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.ciudad (
    id_ciudad integer NOT NULL,
    nombre_ciudad character varying(50) NOT NULL,
    id_departamento integer NOT NULL
);


--
-- Name: ciudad_id_ciudad_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.ciudad_id_ciudad_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: ciudad_id_ciudad_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.ciudad_id_ciudad_seq OWNED BY public.ciudad.id_ciudad;


--
-- Name: departamento; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.departamento (
    id_departamento integer NOT NULL,
    nombre_departamento character varying(100) NOT NULL
);


--
-- Name: departamento_id_departamento_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.departamento_id_departamento_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: departamento_id_departamento_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.departamento_id_departamento_seq OWNED BY public.departamento.id_departamento;


--
-- Name: disponibilidad; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.disponibilidad (
    id_disponibilidad integer NOT NULL,
    fecha_hora timestamp without time zone NOT NULL,
    estado character varying(30) NOT NULL,
    id_servicio integer,
    CONSTRAINT ck_disponibilidad_estado CHECK (((estado)::text = ANY ((ARRAY['DISPONIBLE'::character varying, 'OCUPADO'::character varying])::text[])))
);


--
-- Name: disponibilidad_id_disponibilidad_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.disponibilidad_id_disponibilidad_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: disponibilidad_id_disponibilidad_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.disponibilidad_id_disponibilidad_seq OWNED BY public.disponibilidad.id_disponibilidad;


--
-- Name: empresa; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.empresa (
    id_empresa character varying(20) NOT NULL,
    nombre_empresa character varying(150) NOT NULL,
    descripcion_empresa text,
    contacto_empresa character varying(100),
    direccion_empresa character varying(200),
    logo_filename character varying(100),
    id_ciudad integer NOT NULL,
    id_usuario integer NOT NULL,
    estado character varying(30) DEFAULT 'ACTIVA'::character varying NOT NULL,
    suspendida_hasta timestamp without time zone,
    aprobada boolean DEFAULT true NOT NULL,
    created_at timestamp without time zone,
    CONSTRAINT ck_empresa_estado CHECK (((estado)::text = ANY ((ARRAY['ACTIVA'::character varying, 'BLOQUEADA'::character varying, 'SUSPENDIDA'::character varying])::text[])))
);


--
-- Name: evento; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.evento (
    id_evento integer NOT NULL,
    nombre_evento character varying(100) NOT NULL,
    descripcion_evento text,
    id_empresa character varying(20) NOT NULL,
    id_categoria integer NOT NULL
);


--
-- Name: evento_id_evento_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.evento_id_evento_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: evento_id_evento_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.evento_id_evento_seq OWNED BY public.evento.id_evento;


--
-- Name: favorito; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.favorito (
    id_favorito integer NOT NULL,
    id_usuario integer NOT NULL,
    id_empresa character varying(20) NOT NULL
);


--
-- Name: favorito_id_favorito_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.favorito_id_favorito_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: favorito_id_favorito_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.favorito_id_favorito_seq OWNED BY public.favorito.id_favorito;


--
-- Name: mensaje; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.mensaje (
    id_mensaje integer NOT NULL,
    id_remitente integer NOT NULL,
    id_destinatario integer NOT NULL,
    id_empresa character varying(20),
    contenido text NOT NULL,
    creado_en timestamp without time zone NOT NULL
);


--
-- Name: mensaje_id_mensaje_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.mensaje_id_mensaje_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: mensaje_id_mensaje_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.mensaje_id_mensaje_seq OWNED BY public.mensaje.id_mensaje;


--
-- Name: muestra; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.muestra (
    id_muestra integer NOT NULL,
    descripcion_muestra text,
    url character varying(500),
    id_servicio integer NOT NULL,
    id_evento integer,
    estado_moderacion character varying(30) DEFAULT 'PENDIENTE'::character varying NOT NULL,
    motivo_rechazo text,
    creado_en timestamp without time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    CONSTRAINT ck_muestra_moderacion_estado CHECK (((estado_moderacion)::text = ANY ((ARRAY['PENDIENTE'::character varying, 'APROBADO'::character varying, 'RECHAZADO'::character varying])::text[])))
);


--
-- Name: muestra_id_muestra_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.muestra_id_muestra_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: muestra_id_muestra_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.muestra_id_muestra_seq OWNED BY public.muestra.id_muestra;


--
-- Name: notificacion; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.notificacion (
    id_notificacion integer NOT NULL,
    id_usuario integer NOT NULL,
    titulo character varying(150) NOT NULL,
    mensaje text NOT NULL,
    leida boolean DEFAULT false NOT NULL,
    creada_en timestamp without time zone NOT NULL
);


--
-- Name: notificacion_id_notificacion_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.notificacion_id_notificacion_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: notificacion_id_notificacion_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.notificacion_id_notificacion_seq OWNED BY public.notificacion.id_notificacion;


--
-- Name: pago; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.pago (
    id_pago integer NOT NULL,
    id_empresa character varying(20) NOT NULL,
    monto numeric(12,2) NOT NULL,
    estado character varying(30) DEFAULT 'PENDIENTE'::character varying NOT NULL,
    proveedor character varying(50),
    referencia_externa character varying(150),
    creado_en timestamp without time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    CONSTRAINT ck_pago_estado CHECK (((estado)::text = ANY ((ARRAY['PENDIENTE'::character varying, 'CONFIRMADO'::character varying, 'RECHAZADO'::character varying, 'REEMBOLSADO'::character varying])::text[]))),
    CONSTRAINT ck_pago_monto CHECK ((monto > (0)::numeric))
);


--
-- Name: pago_id_pago_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.pago_id_pago_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: pago_id_pago_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.pago_id_pago_seq OWNED BY public.pago.id_pago;


--
-- Name: permiso; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.permiso (
    id_permiso integer NOT NULL,
    rol character varying(30) NOT NULL,
    codigo character varying(100) NOT NULL
);


--
-- Name: permiso_id_permiso_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.permiso_id_permiso_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: permiso_id_permiso_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.permiso_id_permiso_seq OWNED BY public.permiso.id_permiso;


--
-- Name: recuperacion_contrasena; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.recuperacion_contrasena (
    correo_usuario character varying(255) NOT NULL,
    codigo_hash character varying(255) NOT NULL,
    expira_en double precision NOT NULL,
    intentos integer DEFAULT 0 NOT NULL
);


--
-- Name: resena; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.resena (
    id_resena integer NOT NULL,
    fecha_resena date DEFAULT CURRENT_DATE NOT NULL,
    descripcion_resena text,
    calificacion smallint,
    respuesta_empresa text,
    id_reserva integer NOT NULL,
    estado_moderacion character varying(30) DEFAULT 'PENDIENTE'::character varying NOT NULL,
    CONSTRAINT ck_resena_calificacion_range CHECK (((calificacion IS NULL) OR ((calificacion >= 1) AND (calificacion <= 5)))),
    CONSTRAINT ck_resena_moderacion_estado CHECK (((estado_moderacion)::text = ANY ((ARRAY['PENDIENTE'::character varying, 'APROBADO'::character varying, 'RECHAZADO'::character varying])::text[])))
);


--
-- Name: resena_id_resena_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.resena_id_resena_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: resena_id_resena_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.resena_id_resena_seq OWNED BY public.resena.id_resena;


--
-- Name: reserva; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.reserva (
    id_reserva integer NOT NULL,
    fecha_hora timestamp without time zone NOT NULL,
    estado character varying(30) DEFAULT 'PENDIENTE'::character varying NOT NULL,
    precio_total numeric(12,2) DEFAULT 0.00 NOT NULL,
    tipo_evento character varying(100),
    cantidad_personas integer,
    mensaje text,
    id_usuario integer NOT NULL,
    id_servicio integer NOT NULL,
    CONSTRAINT ck_reserva_cantidad_personas_positive CHECK (((cantidad_personas IS NULL) OR (cantidad_personas > 0)))
);


--
-- Name: reserva_id_reserva_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.reserva_id_reserva_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: reserva_id_reserva_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.reserva_id_reserva_seq OWNED BY public.reserva.id_reserva;


--
-- Name: servicio; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.servicio (
    id_servicio integer NOT NULL,
    nombre_servicio character varying(150) NOT NULL,
    descripcion_servicio text NOT NULL,
    precio_referencia numeric(12,2),
    id_empresa character varying(20) NOT NULL
);


--
-- Name: servicio_evento; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.servicio_evento (
    id_servicio integer NOT NULL,
    id_evento integer NOT NULL
);


--
-- Name: servicio_id_servicio_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.servicio_id_servicio_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: servicio_id_servicio_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.servicio_id_servicio_seq OWNED BY public.servicio.id_servicio;


--
-- Name: servicio_reserva; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.servicio_reserva (
    id_reserva integer NOT NULL,
    id_evento integer,
    id_servicio integer NOT NULL
);


--
-- Name: suscripcion; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.suscripcion (
    id_suscripcion integer NOT NULL,
    id_empresa character varying(20) NOT NULL,
    estado character varying(30) DEFAULT 'PENDIENTE'::character varying NOT NULL,
    fecha_inicio date,
    fecha_vencimiento date,
    plan character varying(50) DEFAULT 'MENSUAL'::character varying NOT NULL,
    precio_mensual numeric(12,2) DEFAULT 0 NOT NULL,
    CONSTRAINT ck_suscripcion_estado CHECK (((estado)::text = ANY ((ARRAY['ACTIVA'::character varying, 'PENDIENTE'::character varying, 'VENCIDA'::character varying, 'SUSPENDIDA'::character varying])::text[])))
);


--
-- Name: suscripcion_id_suscripcion_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.suscripcion_id_suscripcion_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: suscripcion_id_suscripcion_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.suscripcion_id_suscripcion_seq OWNED BY public.suscripcion.id_suscripcion;


--
-- Name: usuario; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.usuario (
    id_usuario integer NOT NULL,
    nombre_usuario character varying(50) NOT NULL,
    apellido_usuario character varying(50) NOT NULL,
    correo_usuario character varying(255) NOT NULL,
    telefono_usuario character varying(20),
    contrasena_usuario character varying(255),
    rol character varying(50) NOT NULL,
    estado character varying(30) DEFAULT 'ACTIVA'::character varying NOT NULL,
    intentos_login integer DEFAULT 0 NOT NULL,
    bloqueado_hasta timestamp without time zone,
    version_sesion integer DEFAULT 1 NOT NULL,
    CONSTRAINT ck_usuario_estado CHECK (((estado)::text = ANY ((ARRAY['ACTIVA'::character varying, 'BLOQUEADA'::character varying, 'SUSPENDIDA'::character varying])::text[]))),
    CONSTRAINT ck_usuario_intentos_login CHECK (((intentos_login >= 0) AND (intentos_login <= 5)))
);


--
-- Name: usuario_id_usuario_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.usuario_id_usuario_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: usuario_id_usuario_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.usuario_id_usuario_seq OWNED BY public.usuario.id_usuario;


--
-- Name: alerta_seguridad id_alerta; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.alerta_seguridad ALTER COLUMN id_alerta SET DEFAULT nextval('public.alerta_seguridad_id_alerta_seq'::regclass);


--
-- Name: bitacora_auditoria id_auditoria; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.bitacora_auditoria ALTER COLUMN id_auditoria SET DEFAULT nextval('public.bitacora_auditoria_id_auditoria_seq'::regclass);


--
-- Name: categoria id_categoria; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.categoria ALTER COLUMN id_categoria SET DEFAULT nextval('public.categoria_id_categoria_seq'::regclass);


--
-- Name: ciudad id_ciudad; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ciudad ALTER COLUMN id_ciudad SET DEFAULT nextval('public.ciudad_id_ciudad_seq'::regclass);


--
-- Name: departamento id_departamento; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.departamento ALTER COLUMN id_departamento SET DEFAULT nextval('public.departamento_id_departamento_seq'::regclass);


--
-- Name: disponibilidad id_disponibilidad; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.disponibilidad ALTER COLUMN id_disponibilidad SET DEFAULT nextval('public.disponibilidad_id_disponibilidad_seq'::regclass);


--
-- Name: evento id_evento; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.evento ALTER COLUMN id_evento SET DEFAULT nextval('public.evento_id_evento_seq'::regclass);


--
-- Name: favorito id_favorito; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.favorito ALTER COLUMN id_favorito SET DEFAULT nextval('public.favorito_id_favorito_seq'::regclass);


--
-- Name: mensaje id_mensaje; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.mensaje ALTER COLUMN id_mensaje SET DEFAULT nextval('public.mensaje_id_mensaje_seq'::regclass);


--
-- Name: muestra id_muestra; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.muestra ALTER COLUMN id_muestra SET DEFAULT nextval('public.muestra_id_muestra_seq'::regclass);


--
-- Name: notificacion id_notificacion; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notificacion ALTER COLUMN id_notificacion SET DEFAULT nextval('public.notificacion_id_notificacion_seq'::regclass);


--
-- Name: pago id_pago; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.pago ALTER COLUMN id_pago SET DEFAULT nextval('public.pago_id_pago_seq'::regclass);


--
-- Name: permiso id_permiso; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.permiso ALTER COLUMN id_permiso SET DEFAULT nextval('public.permiso_id_permiso_seq'::regclass);


--
-- Name: resena id_resena; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.resena ALTER COLUMN id_resena SET DEFAULT nextval('public.resena_id_resena_seq'::regclass);


--
-- Name: reserva id_reserva; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.reserva ALTER COLUMN id_reserva SET DEFAULT nextval('public.reserva_id_reserva_seq'::regclass);


--
-- Name: servicio id_servicio; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.servicio ALTER COLUMN id_servicio SET DEFAULT nextval('public.servicio_id_servicio_seq'::regclass);


--
-- Name: suscripcion id_suscripcion; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.suscripcion ALTER COLUMN id_suscripcion SET DEFAULT nextval('public.suscripcion_id_suscripcion_seq'::regclass);


--
-- Name: usuario id_usuario; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.usuario ALTER COLUMN id_usuario SET DEFAULT nextval('public.usuario_id_usuario_seq'::regclass);


--
-- Data for Name: alerta_seguridad; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.alerta_seguridad (id_alerta, tipo, descripcion, usuario, fecha_hora) FROM stdin;
\.


--
-- Data for Name: bitacora_auditoria; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.bitacora_auditoria (id_auditoria, id_administrador, accion, recurso, detalle, fecha_hora) FROM stdin;
1	1	DEMO	instalacion	Registro de ejemplo para la presentacion de TuEvento.	2026-12-07 18:53:43.392648
\.


--
-- Data for Name: categoria; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.categoria (id_categoria, nombre_categoria, descripcion_categoria) FROM stdin;
3	Infantiles	Fiestas y actividades para ninos.
4	Culturales	Conciertos, exposiciones y festivales.
5	Academicos	Graduaciones, seminarios y congresos.
6	Deportivos	Torneos, carreras y encuentros deportivos.
1	Sociales	Bodas y celebraciones familiares.
2	Corporativos	Conferencias y encuentros empresariales.
\.


--
-- Data for Name: ciudad; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.ciudad (id_ciudad, nombre_ciudad, id_departamento) FROM stdin;
1	Leticia	1
2	Rionegro	2
3	Envigado	2
5	Arauca	3
6	Soledad	4
7	Barranquilla	4
8	Cartagena de Indias	5
9	Tunja	6
10	Manizales	7
11	Florencia	8
12	Yopal	9
13	Popayán	10
14	Valledupar	11
15	Quibdó	12
16	Montería	13
17	Soacha	14
18	Chía	14
20	Inírida	15
21	San José del Guaviare	16
22	Neiva	17
23	Riohacha	18
24	Santa Marta	19
25	Villavicencio	20
26	Pasto	21
27	Cúcuta	22
28	Mocoa	23
29	Armenia	24
30	Pereira	25
31	San Andrés	26
32	Floridablanca	27
33	Bucaramanga	27
34	Sincelejo	28
35	Ibagué	29
36	Palmira	30
37	Cali	30
38	Mitú	31
39	Puerto Carreño	32
4	Medellín	2
19	Bogotá	14
\.


--
-- Data for Name: departamento; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.departamento (id_departamento, nombre_departamento) FROM stdin;
1	Amazonas
3	Arauca
4	Atlántico
5	Bolívar
6	Boyacá
7	Caldas
8	Caquetá
9	Casanare
10	Cauca
11	Cesar
12	Chocó
13	Córdoba
15	Guainía
16	Guaviare
17	Huila
18	La Guajira
19	Magdalena
20	Meta
21	Nariño
22	Norte de Santander
23	Putumayo
24	Quindío
25	Risaralda
26	San Andrés y Providencia
27	Santander
28	Sucre
29	Tolima
30	Valle del Cauca
31	Vaupés
32	Vichada
2	Antioquia
14	Cundinamarca
\.


--
-- Data for Name: disponibilidad; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.disponibilidad (id_disponibilidad, fecha_hora, estado, id_servicio) FROM stdin;
1	2026-12-14 17:00:00	DISPONIBLE	1
2	2026-12-17 15:00:00	DISPONIBLE	2
3	2026-12-21 18:00:00	DISPONIBLE	3
4	2026-11-07 18:00:00	OCUPADO	3
\.


--
-- Data for Name: empresa; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.empresa (id_empresa, nombre_empresa, descripcion_empresa, contacto_empresa, direccion_empresa, logo_filename, id_ciudad, id_usuario, estado, suspendida_hasta, aprobada, created_at) FROM stdin;
900100001-1	Celebraciones Antioquia S.A.S.	Organizacion de bodas, celebraciones y eventos sociales.	Laura Eventos	Calle 10 # 20-30	\N	4	3	ACTIVA	\N	t	\N
900100002-2	Sonido y Eventos Bogota	Alquiler de sonido e iluminacion para eventos.	Mateo Sonido	Carrera 7 # 50-20	\N	19	4	ACTIVA	\N	t	\N
\.


--
-- Data for Name: evento; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.evento (id_evento, nombre_evento, descripcion_evento, id_empresa, id_categoria) FROM stdin;
1	Boda en Jardin	Celebracion al aire libre para familiares y amigos.	900100001-1	1
2	Conferencia Empresarial	Evento corporativo con sonido e iluminacion.	900100002-2	2
\.


--
-- Data for Name: favorito; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.favorito (id_favorito, id_usuario, id_empresa) FROM stdin;
1	2	900100001-1
\.


--
-- Data for Name: mensaje; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.mensaje (id_mensaje, id_remitente, id_destinatario, id_empresa, contenido, creado_en) FROM stdin;
1	2	3	900100001-1	Hola, quisiera conocer mas sobre sus servicios para bodas.	2026-12-07 17:53:43.392648
2	3	2	900100001-1	Con gusto, ofrecemos catering y decoracion para tu celebracion.	2026-12-07 18:53:43.392648
\.


--
-- Data for Name: muestra; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.muestra (id_muestra, descripcion_muestra, url, id_servicio, id_evento, estado_moderacion, motivo_rechazo, creado_en) FROM stdin;
1	Montaje de mesa para una celebracion.	https://placehold.co/800x500?text=Catering+TuEvento	1	\N	APROBADO	\N	2026-12-07 18:53:43.392648
2	Iluminacion para evento corporativo.	https://placehold.co/800x500?text=Sonido+TuEvento	3	\N	APROBADO	\N	2026-12-07 18:53:43.392648
\.


--
-- Data for Name: notificacion; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.notificacion (id_notificacion, id_usuario, titulo, mensaje, leida, creada_en) FROM stdin;
1	2	Bienvenido a TuEvento	Explora empresas y servicios para planear tu evento.	f	2026-12-07 18:53:43.392648
\.


--
-- Data for Name: pago; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.pago (id_pago, id_empresa, monto, estado, proveedor, referencia_externa, creado_en) FROM stdin;
1	900100001-1	99000.00	CONFIRMADO	DEMO	DEMO-TUEVENTO-SUSCRIPCION	2026-11-30 18:53:43.392648
\.


--
-- Data for Name: permiso; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.permiso (id_permiso, rol, codigo) FROM stdin;
1	administrador	gestionar_usuarios
2	administrador	moderar_contenido
3	empresa	gestionar_servicios
\.


--
-- Data for Name: recuperacion_contrasena; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.recuperacion_contrasena (correo_usuario, codigo_hash, expira_en, intentos) FROM stdin;
\.


--
-- Data for Name: resena; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.resena (id_resena, fecha_resena, descripcion_resena, calificacion, respuesta_empresa, id_reserva, estado_moderacion) FROM stdin;
1	2026-11-08	Excelente servicio y muy buena calidad de sonido.	5	Gracias por elegirnos para su evento.	1	APROBADO
\.


--
-- Data for Name: reserva; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.reserva (id_reserva, fecha_hora, estado, precio_total, tipo_evento, cantidad_personas, mensaje, id_usuario, id_servicio) FROM stdin;
1	2026-11-07 18:00:00	FINALIZADA	1200000.00	Conferencia empresarial	80	Reserva de demostracion ya realizada.	2	3
2	2026-12-14 17:00:00	PENDIENTE	1800000.00	Boda en jardin	60	Solicito informacion sobre el menu y montaje.	2	1
3	2026-12-17 15:00:00	PENDIENTE	850000.00	Boda en jardin	60	Busco una decoracion floral en tonos claros.	2	2
\.


--
-- Data for Name: servicio; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.servicio (id_servicio, nombre_servicio, descripcion_servicio, precio_referencia, id_empresa) FROM stdin;
1	Catering para eventos	Menu para celebraciones con opciones para los invitados.	1800000.00	900100001-1
2	Decoracion elegante	Decoracion floral y montaje para celebraciones.	850000.00	900100001-1
3	Sonido e iluminacion	Sistema de audio, microfonos e iluminacion de escenario.	1200000.00	900100002-2
\.


--
-- Data for Name: servicio_evento; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.servicio_evento (id_servicio, id_evento) FROM stdin;
1	1
2	1
3	2
\.


--
-- Data for Name: servicio_reserva; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.servicio_reserva (id_reserva, id_evento, id_servicio) FROM stdin;
1	2	3
2	1	1
3	1	2
\.


--
-- Data for Name: suscripcion; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.suscripcion (id_suscripcion, id_empresa, estado, fecha_inicio, fecha_vencimiento, plan, precio_mensual) FROM stdin;
1	900100001-1	ACTIVA	2026-11-07	2027-01-06	MENSUAL	99000.00
\.


--
-- Data for Name: usuario; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.usuario (id_usuario, nombre_usuario, apellido_usuario, correo_usuario, telefono_usuario, contrasena_usuario, rol, estado, intentos_login, bloqueado_hasta, version_sesion) FROM stdin;
1	Alex	Administrador Demo	admin.demo@example.com	3000000001	$2b$12$MdbCumROtBJ7msmGXuszKOGRHnCiCHBhwDxJw1KyQp5gaA/F3v8iG	Administrador	ACTIVA	0	\N	1
2	Camila	Cliente Demo	cliente.demo@example.com	3000000002	$2b$12$MdbCumROtBJ7msmGXuszKOGRHnCiCHBhwDxJw1KyQp5gaA/F3v8iG	Cliente	ACTIVA	0	\N	1
3	Laura	Eventos Demo	empresa.demo@example.com	3000000003	$2b$12$MdbCumROtBJ7msmGXuszKOGRHnCiCHBhwDxJw1KyQp5gaA/F3v8iG	Empresa	ACTIVA	0	\N	1
4	Mateo	Sonido Demo	eventos.demo@example.com	3000000004	$2b$12$MdbCumROtBJ7msmGXuszKOGRHnCiCHBhwDxJw1KyQp5gaA/F3v8iG	Empresa	ACTIVA	0	\N	1
\.


--
-- Name: alerta_seguridad_id_alerta_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.alerta_seguridad_id_alerta_seq', 1, false);


--
-- Name: bitacora_auditoria_id_auditoria_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.bitacora_auditoria_id_auditoria_seq', 1, true);


--
-- Name: categoria_id_categoria_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.categoria_id_categoria_seq', 8, true);


--
-- Name: ciudad_id_ciudad_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.ciudad_id_ciudad_seq', 41, true);


--
-- Name: departamento_id_departamento_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.departamento_id_departamento_seq', 34, true);


--
-- Name: disponibilidad_id_disponibilidad_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.disponibilidad_id_disponibilidad_seq', 4, true);


--
-- Name: evento_id_evento_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.evento_id_evento_seq', 2, true);


--
-- Name: favorito_id_favorito_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.favorito_id_favorito_seq', 1, true);


--
-- Name: mensaje_id_mensaje_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.mensaje_id_mensaje_seq', 2, true);


--
-- Name: muestra_id_muestra_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.muestra_id_muestra_seq', 2, true);


--
-- Name: notificacion_id_notificacion_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.notificacion_id_notificacion_seq', 1, true);


--
-- Name: pago_id_pago_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.pago_id_pago_seq', 1, true);


--
-- Name: permiso_id_permiso_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.permiso_id_permiso_seq', 6, true);


--
-- Name: resena_id_resena_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.resena_id_resena_seq', 1, true);


--
-- Name: reserva_id_reserva_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.reserva_id_reserva_seq', 3, true);


--
-- Name: servicio_id_servicio_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.servicio_id_servicio_seq', 3, true);


--
-- Name: suscripcion_id_suscripcion_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.suscripcion_id_suscripcion_seq', 1, true);


--
-- Name: usuario_id_usuario_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.usuario_id_usuario_seq', 4, true);


--
-- Name: alerta_seguridad alerta_seguridad_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.alerta_seguridad
    ADD CONSTRAINT alerta_seguridad_pkey PRIMARY KEY (id_alerta);


--
-- Name: bitacora_auditoria bitacora_auditoria_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.bitacora_auditoria
    ADD CONSTRAINT bitacora_auditoria_pkey PRIMARY KEY (id_auditoria);


--
-- Name: categoria categoria_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.categoria
    ADD CONSTRAINT categoria_pkey PRIMARY KEY (id_categoria);


--
-- Name: ciudad ciudad_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ciudad
    ADD CONSTRAINT ciudad_pkey PRIMARY KEY (id_ciudad);


--
-- Name: departamento departamento_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.departamento
    ADD CONSTRAINT departamento_pkey PRIMARY KEY (id_departamento);


--
-- Name: disponibilidad disponibilidad_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.disponibilidad
    ADD CONSTRAINT disponibilidad_pkey PRIMARY KEY (id_disponibilidad);


--
-- Name: empresa empresa_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.empresa
    ADD CONSTRAINT empresa_pkey PRIMARY KEY (id_empresa);


--
-- Name: evento evento_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.evento
    ADD CONSTRAINT evento_pkey PRIMARY KEY (id_evento);


--
-- Name: favorito favorito_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.favorito
    ADD CONSTRAINT favorito_pkey PRIMARY KEY (id_favorito);


--
-- Name: mensaje mensaje_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.mensaje
    ADD CONSTRAINT mensaje_pkey PRIMARY KEY (id_mensaje);


--
-- Name: muestra muestra_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.muestra
    ADD CONSTRAINT muestra_pkey PRIMARY KEY (id_muestra);


--
-- Name: notificacion notificacion_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notificacion
    ADD CONSTRAINT notificacion_pkey PRIMARY KEY (id_notificacion);


--
-- Name: pago pago_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.pago
    ADD CONSTRAINT pago_pkey PRIMARY KEY (id_pago);


--
-- Name: permiso permiso_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.permiso
    ADD CONSTRAINT permiso_pkey PRIMARY KEY (id_permiso);


--
-- Name: recuperacion_contrasena recuperacion_contrasena_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.recuperacion_contrasena
    ADD CONSTRAINT recuperacion_contrasena_pkey PRIMARY KEY (correo_usuario);


--
-- Name: resena resena_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.resena
    ADD CONSTRAINT resena_pkey PRIMARY KEY (id_resena);


--
-- Name: reserva reserva_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.reserva
    ADD CONSTRAINT reserva_pkey PRIMARY KEY (id_reserva);


--
-- Name: servicio_evento servicio_evento_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.servicio_evento
    ADD CONSTRAINT servicio_evento_pkey PRIMARY KEY (id_servicio, id_evento);


--
-- Name: servicio servicio_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.servicio
    ADD CONSTRAINT servicio_pkey PRIMARY KEY (id_servicio);


--
-- Name: servicio_reserva servicio_reserva_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.servicio_reserva
    ADD CONSTRAINT servicio_reserva_pkey PRIMARY KEY (id_reserva, id_servicio);


--
-- Name: suscripcion suscripcion_id_empresa_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.suscripcion
    ADD CONSTRAINT suscripcion_id_empresa_key UNIQUE (id_empresa);


--
-- Name: suscripcion suscripcion_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.suscripcion
    ADD CONSTRAINT suscripcion_pkey PRIMARY KEY (id_suscripcion);


--
-- Name: favorito uq_favorito_usuario_empresa; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.favorito
    ADD CONSTRAINT uq_favorito_usuario_empresa UNIQUE (id_usuario, id_empresa);


--
-- Name: permiso uq_permiso_rol_codigo; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.permiso
    ADD CONSTRAINT uq_permiso_rol_codigo UNIQUE (rol, codigo);


--
-- Name: usuario usuario_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.usuario
    ADD CONSTRAINT usuario_pkey PRIMARY KEY (id_usuario);


--
-- Name: idx_alerta_seguridad_fecha; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_alerta_seguridad_fecha ON public.alerta_seguridad USING btree (fecha_hora DESC);


--
-- Name: idx_bitacora_accion_fecha; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_bitacora_accion_fecha ON public.bitacora_auditoria USING btree (accion, fecha_hora);


--
-- Name: idx_disponibilidad_servicio; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_disponibilidad_servicio ON public.disponibilidad USING btree (id_servicio);


--
-- Name: idx_empresa_estado_aprobada; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_empresa_estado_aprobada ON public.empresa USING btree (estado, aprobada);


--
-- Name: idx_mensaje_destinatario; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_mensaje_destinatario ON public.mensaje USING btree (id_destinatario);


--
-- Name: idx_mensaje_empresa; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_mensaje_empresa ON public.mensaje USING btree (id_empresa);


--
-- Name: idx_notificacion_usuario_leida; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_notificacion_usuario_leida ON public.notificacion USING btree (id_usuario, leida);


--
-- Name: idx_pago_empresa; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_pago_empresa ON public.pago USING btree (id_empresa);


--
-- Name: idx_pago_estado; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_pago_estado ON public.pago USING btree (estado);


--
-- Name: idx_resena_servicio_fecha; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_resena_servicio_fecha ON public.resena USING btree (fecha_resena, calificacion);


--
-- Name: idx_reserva_estado; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_reserva_estado ON public.reserva USING btree (estado);


--
-- Name: idx_reserva_servicio; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_reserva_servicio ON public.reserva USING btree (id_servicio);


--
-- Name: idx_reserva_usuario; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_reserva_usuario ON public.reserva USING btree (id_usuario);


--
-- Name: idx_servicio_empresa; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_servicio_empresa ON public.servicio USING btree (id_empresa);


--
-- Name: idx_suscripcion_estado; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_suscripcion_estado ON public.suscripcion USING btree (estado);


--
-- Name: uq_categoria_nombre_lower; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_categoria_nombre_lower ON public.categoria USING btree (lower((nombre_categoria)::text));


--
-- Name: uq_ciudad_departamento_lower; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_ciudad_departamento_lower ON public.ciudad USING btree (lower((nombre_ciudad)::text), id_departamento);


--
-- Name: uq_departamento_nombre_lower; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_departamento_nombre_lower ON public.departamento USING btree (lower((nombre_departamento)::text));


--
-- Name: uq_disponibilidad_servicio_fecha; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_disponibilidad_servicio_fecha ON public.disponibilidad USING btree (id_servicio, fecha_hora) WHERE (id_servicio IS NOT NULL);


--
-- Name: uq_usuario_correo_lower; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_usuario_correo_lower ON public.usuario USING btree (lower((correo_usuario)::text));


--
-- Name: bitacora_auditoria trg_bitacora_solo_lectura_delete; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_bitacora_solo_lectura_delete BEFORE DELETE ON public.bitacora_auditoria FOR EACH ROW EXECUTE FUNCTION public.impedir_modificacion_auditoria();


--
-- Name: bitacora_auditoria trg_bitacora_solo_lectura_update; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_bitacora_solo_lectura_update BEFORE UPDATE ON public.bitacora_auditoria FOR EACH ROW EXECUTE FUNCTION public.impedir_modificacion_auditoria();


--
-- Name: bitacora_auditoria bitacora_auditoria_id_administrador_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.bitacora_auditoria
    ADD CONSTRAINT bitacora_auditoria_id_administrador_fkey FOREIGN KEY (id_administrador) REFERENCES public.usuario(id_usuario);


--
-- Name: ciudad ciudad_id_departamento_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ciudad
    ADD CONSTRAINT ciudad_id_departamento_fkey FOREIGN KEY (id_departamento) REFERENCES public.departamento(id_departamento) ON UPDATE CASCADE ON DELETE CASCADE;


--
-- Name: disponibilidad disponibilidad_id_servicio_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.disponibilidad
    ADD CONSTRAINT disponibilidad_id_servicio_fkey FOREIGN KEY (id_servicio) REFERENCES public.servicio(id_servicio) ON UPDATE CASCADE ON DELETE CASCADE;


--
-- Name: empresa empresa_id_ciudad_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.empresa
    ADD CONSTRAINT empresa_id_ciudad_fkey FOREIGN KEY (id_ciudad) REFERENCES public.ciudad(id_ciudad) ON UPDATE CASCADE ON DELETE RESTRICT;


--
-- Name: empresa empresa_id_usuario_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.empresa
    ADD CONSTRAINT empresa_id_usuario_fkey FOREIGN KEY (id_usuario) REFERENCES public.usuario(id_usuario) ON UPDATE CASCADE ON DELETE CASCADE;


--
-- Name: evento evento_id_categoria_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.evento
    ADD CONSTRAINT evento_id_categoria_fkey FOREIGN KEY (id_categoria) REFERENCES public.categoria(id_categoria) ON UPDATE CASCADE ON DELETE RESTRICT;


--
-- Name: evento evento_id_empresa_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.evento
    ADD CONSTRAINT evento_id_empresa_fkey FOREIGN KEY (id_empresa) REFERENCES public.empresa(id_empresa) ON UPDATE CASCADE ON DELETE CASCADE;


--
-- Name: favorito favorito_id_empresa_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.favorito
    ADD CONSTRAINT favorito_id_empresa_fkey FOREIGN KEY (id_empresa) REFERENCES public.empresa(id_empresa) ON DELETE CASCADE;


--
-- Name: favorito favorito_id_usuario_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.favorito
    ADD CONSTRAINT favorito_id_usuario_fkey FOREIGN KEY (id_usuario) REFERENCES public.usuario(id_usuario) ON DELETE CASCADE;


--
-- Name: mensaje mensaje_id_destinatario_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.mensaje
    ADD CONSTRAINT mensaje_id_destinatario_fkey FOREIGN KEY (id_destinatario) REFERENCES public.usuario(id_usuario) ON DELETE CASCADE;


--
-- Name: mensaje mensaje_id_empresa_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.mensaje
    ADD CONSTRAINT mensaje_id_empresa_fkey FOREIGN KEY (id_empresa) REFERENCES public.empresa(id_empresa) ON UPDATE CASCADE ON DELETE CASCADE;


--
-- Name: mensaje mensaje_id_remitente_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.mensaje
    ADD CONSTRAINT mensaje_id_remitente_fkey FOREIGN KEY (id_remitente) REFERENCES public.usuario(id_usuario) ON DELETE CASCADE;


--
-- Name: muestra muestra_id_evento_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.muestra
    ADD CONSTRAINT muestra_id_evento_fkey FOREIGN KEY (id_evento) REFERENCES public.evento(id_evento) ON UPDATE CASCADE ON DELETE SET NULL;


--
-- Name: muestra muestra_id_servicio_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.muestra
    ADD CONSTRAINT muestra_id_servicio_fkey FOREIGN KEY (id_servicio) REFERENCES public.servicio(id_servicio) ON UPDATE CASCADE ON DELETE CASCADE;


--
-- Name: notificacion notificacion_id_usuario_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notificacion
    ADD CONSTRAINT notificacion_id_usuario_fkey FOREIGN KEY (id_usuario) REFERENCES public.usuario(id_usuario) ON DELETE CASCADE;


--
-- Name: pago pago_id_empresa_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.pago
    ADD CONSTRAINT pago_id_empresa_fkey FOREIGN KEY (id_empresa) REFERENCES public.empresa(id_empresa) ON DELETE RESTRICT;


--
-- Name: resena resena_id_reserva_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.resena
    ADD CONSTRAINT resena_id_reserva_fkey FOREIGN KEY (id_reserva) REFERENCES public.reserva(id_reserva) ON UPDATE CASCADE ON DELETE CASCADE;


--
-- Name: reserva reserva_id_servicio_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.reserva
    ADD CONSTRAINT reserva_id_servicio_fkey FOREIGN KEY (id_servicio) REFERENCES public.servicio(id_servicio) ON UPDATE CASCADE ON DELETE RESTRICT;


--
-- Name: reserva reserva_id_usuario_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.reserva
    ADD CONSTRAINT reserva_id_usuario_fkey FOREIGN KEY (id_usuario) REFERENCES public.usuario(id_usuario) ON UPDATE CASCADE ON DELETE RESTRICT;


--
-- Name: servicio_evento servicio_evento_id_evento_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.servicio_evento
    ADD CONSTRAINT servicio_evento_id_evento_fkey FOREIGN KEY (id_evento) REFERENCES public.evento(id_evento) ON UPDATE CASCADE ON DELETE CASCADE;


--
-- Name: servicio_evento servicio_evento_id_servicio_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.servicio_evento
    ADD CONSTRAINT servicio_evento_id_servicio_fkey FOREIGN KEY (id_servicio) REFERENCES public.servicio(id_servicio) ON UPDATE CASCADE ON DELETE CASCADE;


--
-- Name: servicio servicio_id_empresa_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.servicio
    ADD CONSTRAINT servicio_id_empresa_fkey FOREIGN KEY (id_empresa) REFERENCES public.empresa(id_empresa) ON UPDATE CASCADE ON DELETE CASCADE;


--
-- Name: servicio_reserva servicio_reserva_id_evento_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.servicio_reserva
    ADD CONSTRAINT servicio_reserva_id_evento_fkey FOREIGN KEY (id_evento) REFERENCES public.evento(id_evento) ON UPDATE CASCADE ON DELETE SET NULL;


--
-- Name: servicio_reserva servicio_reserva_id_reserva_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.servicio_reserva
    ADD CONSTRAINT servicio_reserva_id_reserva_fkey FOREIGN KEY (id_reserva) REFERENCES public.reserva(id_reserva) ON UPDATE CASCADE ON DELETE CASCADE;


--
-- Name: servicio_reserva servicio_reserva_id_servicio_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.servicio_reserva
    ADD CONSTRAINT servicio_reserva_id_servicio_fkey FOREIGN KEY (id_servicio) REFERENCES public.servicio(id_servicio) ON UPDATE CASCADE ON DELETE CASCADE;


--
-- Name: suscripcion suscripcion_id_empresa_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.suscripcion
    ADD CONSTRAINT suscripcion_id_empresa_fkey FOREIGN KEY (id_empresa) REFERENCES public.empresa(id_empresa) ON DELETE CASCADE;


--
-- Name: alerta_seguridad; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.alerta_seguridad ENABLE ROW LEVEL SECURITY;

--
-- Name: bitacora_auditoria; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.bitacora_auditoria ENABLE ROW LEVEL SECURITY;

--
-- Name: categoria; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.categoria ENABLE ROW LEVEL SECURITY;

--
-- Name: ciudad; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.ciudad ENABLE ROW LEVEL SECURITY;

--
-- Name: departamento; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.departamento ENABLE ROW LEVEL SECURITY;

--
-- Name: disponibilidad; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.disponibilidad ENABLE ROW LEVEL SECURITY;

--
-- Name: empresa; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.empresa ENABLE ROW LEVEL SECURITY;

--
-- Name: evento; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.evento ENABLE ROW LEVEL SECURITY;

--
-- Name: favorito; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.favorito ENABLE ROW LEVEL SECURITY;

--
-- Name: mensaje; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.mensaje ENABLE ROW LEVEL SECURITY;

--
-- Name: muestra; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.muestra ENABLE ROW LEVEL SECURITY;

--
-- Name: notificacion; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.notificacion ENABLE ROW LEVEL SECURITY;

--
-- Name: pago; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.pago ENABLE ROW LEVEL SECURITY;

--
-- Name: permiso; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.permiso ENABLE ROW LEVEL SECURITY;

--
-- Name: recuperacion_contrasena; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.recuperacion_contrasena ENABLE ROW LEVEL SECURITY;

--
-- Name: resena; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.resena ENABLE ROW LEVEL SECURITY;

--
-- Name: reserva; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.reserva ENABLE ROW LEVEL SECURITY;

--
-- Name: servicio; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.servicio ENABLE ROW LEVEL SECURITY;

--
-- Name: servicio_evento; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.servicio_evento ENABLE ROW LEVEL SECURITY;

--
-- Name: servicio_reserva; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.servicio_reserva ENABLE ROW LEVEL SECURITY;

--
-- Name: suscripcion; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.suscripcion ENABLE ROW LEVEL SECURITY;

--
-- Name: usuario; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.usuario ENABLE ROW LEVEL SECURITY;

--
-- PostgreSQL database dump complete
--

\unrestrict 9f2fWmtIw86j5MH2aRrGo9bpbSpPWIFwF5lxbz97e2FFDXspebaERph1r6Ac66A

