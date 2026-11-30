import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import "./App.css";

import logo from "./assets/img/logo.png";
import evento1 from "./assets/img/evento1.jpg";
import evento2 from "./assets/img/evento2.jpg";
import evento3 from "./assets/img/evento3.jpg";
import evento4 from "./assets/img/evento4.jpg";

import { obtenerEmpresas } from "./services/empresaService";
import api from "./services/api";
import { cerrarSesion } from "./services/usuarioService";
import AuthenticatedImage from "./components/AuthenticatedImage";

const ICONOS_CATEGORIA = {
    matrimonios: "💍",
    cumpleaños: "🎂",
    quinceañeros: "👑",
    fiestas: "🎉",
    graduaciones: "🎓",
    "baby showers": "👶",
    "eventos empresariales": "💼",
    conferencias: "🎤",
    decoración: "✨",
    catering: "🍽️",
    fotografía: "📸",
    "música y dj": "🎧"
};

function App() {

    const navigate = useNavigate();

    const [favoritos, setFavoritos] = useState([]);
    const [errorFavoritos, setErrorFavoritos] = useState("");

    useEffect(() => {
        if (localStorage.getItem("usuarioAutenticado") !== "true") {
            setFavoritos([]);
            return;
        }

        api.get("/favoritos/")
            .then((respuesta) => {
                setFavoritos(
                    respuesta.data.map((favorito) => favorito.id_empresa)
                );
            })
            .catch((error) => {
                setFavoritos([]);
                setErrorFavoritos(
                    error.response?.data?.detail ||
                    "No se pudieron cargar tus empresas favoritas."
                );
            });
    }, []);

    // =========================
    // SESIÓN
    // =========================

    const [usuarioAutenticado, setUsuarioAutenticado] = useState(
        localStorage.getItem("usuarioAutenticado") === "true"
    );

    const [usuario, setUsuario] = useState(() => {

        try {

            return JSON.parse(
                localStorage.getItem("usuario") || "null"
            );

        } catch {

            return null;

        }

    });

    useEffect(() => {
        if (!usuarioAutenticado || usuario?.nombre_usuario) {
            return undefined;
        }

        let activa = true;
        api.get("/usuarios/me")
            .then((respuesta) => {
                if (!activa) {
                    return;
                }

                const usuarioActualizado = {
                    ...(usuario || {}),
                    ...respuesta.data
                };
                localStorage.setItem(
                    "usuario",
                    JSON.stringify(usuarioActualizado)
                );
                setUsuario(usuarioActualizado);
            })
            .catch((error) => {
                console.error(
                    "No se pudo cargar el perfil del usuario:",
                    error
                );
            });

        return () => {
            activa = false;
        };
    }, [usuarioAutenticado, usuario]);


    // =========================
    // EMPRESAS
    // =========================

    const [empresas, setEmpresas] = useState([]);

    // Ciudades que vienen del backend
    const [ciudades, setCiudades] = useState([]);
    const [categorias, setCategorias] = useState([]);
    const [busquedaEmpresa, setBusquedaEmpresa] = useState("");
    const [ciudadFiltro, setCiudadFiltro] = useState("");
    const [categoriaFiltro, setCategoriaFiltro] = useState("");

    // Estado de carga
    const [cargandoEmpresas, setCargandoEmpresas] = useState(true);

    const [errorEmpresas, setErrorEmpresas] = useState("");


    // =========================
    // CARGAR EMPRESAS
    // =========================

    useEffect(() => {

        const cargarDatos = async () => {

            try {

                setCargandoEmpresas(true);
                setErrorEmpresas("");

                // Obtener empresas
                const empresasBackend =
                    await obtenerEmpresas();

                // Obtener ciudades
                const ciudadesResponse =
                    await api.get("/ciudades/");

                // Obtener servicios
                const serviciosResponse =
                    await api.get("/servicios/");
                const eventosResponse =
                    await api.get("/eventos/");

                setCiudades(
                    ciudadesResponse.data
                );


                // Preparar empresas para mostrarlas
                const empresasPreparadas =
                    empresasBackend.map(
                        (empresa) => {

                            const ciudadEncontrada =
                                ciudadesResponse.data.find(
                                    (ciudad) =>
                                        ciudad.id_ciudad ===
                                        empresa.id_ciudad
                                );

                            return {
                                id: empresa.id_empresa,
                                id_empresa: empresa.id_empresa,

                                nombre:
                                    empresa.nombre_empresa,

                                categoria:
                                    "Empresa de eventos",

                                ciudad:
                                    ciudadEncontrada
                                        ? ciudadEncontrada.nombre_ciudad
                                        : "Ciudad no disponible",

                                logo_url: empresa.logo_url,

                                descripcion:
                                    empresa.descripcion_empresa ||
                                    "Empresa dedicada a la organización de eventos.",

                                contacto:
                                    empresa.contacto_empresa,

                                direccion:
                                    empresa.direccion_empresa,

                                id_ciudad:
                                    empresa.id_ciudad,

                                id_usuario:
                                    empresa.id_usuario,

                                servicios: serviciosResponse.data.filter(
                                    (servicio) =>
                                        servicio.id_empresa === empresa.id_empresa
                                ),
                                categorias_evento: eventosResponse.data
                                    .filter((evento) =>
                                        evento.id_empresa === empresa.id_empresa
                                    )
                                    .map((evento) => evento.id_categoria)
                            };
                        }
                    );


                setEmpresas(
                    empresasPreparadas
                );

            } catch (error) {

                console.error(
                    "Error al cargar empresas:",
                    error
                );

                if (
                    error.response?.data?.detail
                ) {

                    setErrorEmpresas(
                        error.response.data.detail
                    );

                } else {

                    setErrorEmpresas(
                        "No se pudieron cargar las empresas."
                    );
                }

            } finally {

                setCargandoEmpresas(false);

            }

        };


        cargarDatos();

    }, []);

    useEffect(() => {
        let activa = true;

        api.get("/categorias/")
            .then((respuesta) => {
                if (activa) {
                    setCategorias(respuesta.data);
                }
            })
            .catch((error) => {
                console.error("Error al cargar categorías:", error);
            });

        return () => {
            activa = false;
        };
    }, []);


    // =========================
    // ACTUALIZAR SESIÓN
    // =========================

    useEffect(() => {

        const actualizarSesion = () => {

            const autenticado =
                localStorage.getItem(
                    "usuarioAutenticado"
                ) === "true";

            setUsuarioAutenticado(
                autenticado
            );

            try {

                const usuarioGuardado =
                    JSON.parse(
                        localStorage.getItem(
                            "usuario"
                        ) || "null"
                    );

                setUsuario(
                    usuarioGuardado
                );

            } catch {

                setUsuario(null);

            }

        };


        window.addEventListener(
            "storage",
            actualizarSesion
        );


        return () => {

            window.removeEventListener(
                "storage",
                actualizarSesion
            );

        };

    }, []);


    // =========================
    // CERRAR SESIÓN
    // =========================

    const handleCerrarSesion = () => {
        cerrarSesion();

        setUsuarioAutenticado(
            false
        );

        setUsuario(
            null
        );

        navigate("/");

    };


    // =========================
    // NOMBRE DEL USUARIO
    // =========================

    const nombreUsuario =
        usuario?.nombre_usuario ||
        usuario?.usuario?.nombre_usuario ||
        usuario?.user?.nombre_usuario ||
        "Usuario";

    const esAdministrador = ["admin", "administrador"].includes(
        usuario?.rol?.toLowerCase()
    );


    // =========================
    // FAVORITOS
    // =========================

    const toggleFavorito = async (id) => {
        if (localStorage.getItem("usuarioAutenticado") !== "true") {
            navigate("/login");
            return;
        }

        try {
            if (favoritos.includes(id)) {
                await api.delete(`/favoritos/${encodeURIComponent(id)}`);
                setFavoritos((actuales) =>
                    actuales.filter((favorito) => favorito !== id)
                );
            } else {
                await api.post(`/favoritos/${encodeURIComponent(id)}`);
                setFavoritos((actuales) =>
                    actuales.includes(id) ? actuales : [...actuales, id]
                );
            }
            setErrorFavoritos("");
        } catch (error) {
            console.error("No se pudo actualizar el favorito:", error);
            setErrorFavoritos(
                error.response?.data?.detail ||
                "No se pudo actualizar la empresa favorita."
            );
        }
    };

    const empresasFiltradas = empresas.filter((empresa) => {
        const termino = busquedaEmpresa.trim().toLocaleLowerCase();
        const coincideTexto = !termino || [
            empresa.nombre,
            empresa.descripcion
        ].some((valor) => valor?.toLocaleLowerCase().includes(termino));
        const coincideCiudad =
            !ciudadFiltro || String(empresa.id_ciudad) === ciudadFiltro;
        const coincideCategoria =
            !categoriaFiltro ||
            empresa.categorias_evento?.includes(Number(categoriaFiltro));
        return coincideTexto && coincideCiudad && coincideCategoria;
    });


    // =========================
    // RESERVAR
    // =========================

    const handleReservar = () => {

        const autenticado =
            localStorage.getItem(
                "usuarioAutenticado"
            ) === "true";

        if (!autenticado) {

            navigate("/login");

            return;
        }

        navigate("/reserva");
    };


    // =========================
    // RENDER
    // =========================

    return (

        <div className="tuevento-page">


            {/* =========================
                NAVBAR
            ========================= */}

            <nav className="navbar navbar-expand-lg navbar-light bg-white shadow-sm sticky-top">

                <div className="container">

                    <Link
                        to="/"
                        className="navbar-brand"
                    >
                        <img
                            src={logo}
                            alt="TuEvento"
                            style={{
                                height: "48px",
                                width: "auto"
                            }}
                        />
                    </Link>


                    <button
                        className="navbar-toggler"
                        type="button"
                        data-bs-toggle="collapse"
                        data-bs-target="#navbarTuEvento"
                    >

                        <span className="navbar-toggler-icon"></span>

                    </button>


                    <div
                        className="collapse navbar-collapse"
                        id="navbarTuEvento"
                    >

                        <ul className="navbar-nav mx-auto">

                            <li className="nav-item">

                                <a
                                    href="#inicio"
                                    className="nav-link"
                                >
                                    Inicio
                                </a>

                            </li>

                            <li className="nav-item">

                                <a
                                    href="#empresas"
                                    className="nav-link"
                                >
                                    Empresas
                                </a>

                            </li>

                            <li className="nav-item">

                                <a
                                    href="#categorias"
                                    className="nav-link"
                                >
                                    Categorías
                                </a>

                            </li>

                            <li className="nav-item">

                                <a
                                    href="#destacado"
                                    className="nav-link"
                                >
                                    Evento destacado
                                </a>

                            </li>

                        </ul>


                        {/* =========================
                            CUENTA
                        ========================= */}

                        <div className="d-flex gap-2 align-items-center">

                            {usuarioAutenticado ? (

                                <>
                                    {esAdministrador && (
                                        <div className="dropdown">
                                            <button
                                                className="btn btn-outline-primary dropdown-toggle"
                                                type="button"
                                                data-bs-toggle="dropdown"
                                            >
                                                <i className="bi bi-grid-fill me-1"></i>
                                                Gestión
                                            </button>

                                            <ul className="dropdown-menu dropdown-menu-end">
                                                <li>
                                                    <Link className="dropdown-item" to="/empresas">
                                                        <i className="bi bi-building-fill me-2"></i>
                                                        Empresas
                                                    </Link>
                                                </li>
                                                <li>
                                                    <Link className="dropdown-item" to="/categorias">
                                                        <i className="bi bi-tags-fill me-2"></i>
                                                        Categorías
                                                    </Link>
                                                </li>
                                                <li>
                                                    <Link className="dropdown-item" to="/departamentos">
                                                        <i className="bi bi-map-fill me-2"></i>
                                                        Departamentos
                                                    </Link>
                                                </li>
                                                <li>
                                                    <Link className="dropdown-item" to="/resenas">
                                                        <i className="bi bi-star-fill me-2"></i>
                                                        Reseñas
                                                    </Link>
                                                </li>
                                            </ul>
                                        </div>
                                    )}

                                    <Link
                                        to="/perfil"
                                        className="btn btn-outline-primary"
                                    >
                                        Mi perfil
                                    </Link>

                                    <span
                                        className="fw-semibold"
                                        style={{
                                            color: "#6C2BD9"
                                        }}
                                    >
                                        Hola, {nombreUsuario}
                                    </span>

                                    <button
                                        type="button"
                                        className="btn btn-outline-primary"
                                        onClick={handleCerrarSesion}
                                    >
                                        Cerrar sesión
                                    </button>
                                </>

                            ) : (

                                <>
                                    <Link
                                        to="/login"
                                        className="btn btn-outline-primary"
                                    >
                                        Iniciar sesión
                                    </Link>

                                    <Link
                                        to="/registro"
                                        className="btn btn-primary"
                                    >
                                        Registrarse
                                    </Link>
                                </>

                            )}

                        </div>

                    </div>

                </div>

            </nav>



            {/* =========================
                HERO + CARRUSEL
            ========================= */}

            <section
                id="inicio"
                className="hero-section"
            >

                <div className="container">

                    <div className="row align-items-center g-5">


                        <div className="col-lg-6">

                            <span className="hero-label">
                                ✨ TODO PARA TU EVENTO
                            </span>


                            <h1 className="hero-title">

                                Haz de tu evento

                                <span>
                                    {" "}un momento inolvidable.
                                </span>

                            </h1>


                            <p className="hero-text">

                                Encuentra empresas, servicios y
                                experiencias para crear el evento
                                que siempre has imaginado.

                            </p>


                            <div className="d-flex gap-3 flex-wrap">

                                <a
                                    href="#empresas"
                                    className="btn btn-primary btn-lg"
                                >
                                    Explorar empresas
                                </a>

                                <a
                                    href="#categorias"
                                    className="btn btn-outline-secondary btn-lg"
                                >
                                    Ver categorías
                                </a>

                            </div>


                            <div className="hero-stats mt-5">

                                <div>

                                    <strong>
                                        +100
                                    </strong>

                                    <span>
                                        Empresas
                                    </span>

                                </div>

                                <div>

                                    <strong>
                                        +500
                                    </strong>

                                    <span>
                                        Servicios
                                    </span>

                                </div>

                                <div>

                                    <strong>
                                        32
                                    </strong>

                                    <span>
                                        Categorías
                                    </span>

                                </div>

                            </div>

                        </div>



                        <div className="col-lg-6">

                            <div
                                id="carruselEventos"
                                className="carousel slide carousel-fade shadow-lg rounded-4 overflow-hidden"
                                data-bs-ride="carousel"
                            >

                                <div className="carousel-indicators">

                                    <button
                                        type="button"
                                        data-bs-target="#carruselEventos"
                                        data-bs-slide-to="0"
                                        className="active"
                                    ></button>

                                    <button
                                        type="button"
                                        data-bs-target="#carruselEventos"
                                        data-bs-slide-to="1"
                                    ></button>

                                    <button
                                        type="button"
                                        data-bs-target="#carruselEventos"
                                        data-bs-slide-to="2"
                                    ></button>

                                </div>


                                <div className="carousel-inner">


                                    <div className="carousel-item active">

                                        <img
                                            src={evento1}
                                            className="d-block w-100"
                                            alt="Evento"
                                        />

                                        <div className="carousel-caption">

                                            <h5>
                                                Momentos inolvidables
                                            </h5>

                                            <p>
                                                Haz realidad el evento de tus sueños.
                                            </p>

                                        </div>

                                    </div>


                                    <div className="carousel-item">

                                        <img
                                            src={evento2}
                                            className="d-block w-100"
                                            alt="Celebración"
                                        />

                                        <div className="carousel-caption">

                                            <h5>
                                                Celebra a lo grande
                                            </h5>

                                            <p>
                                                Encuentra los mejores servicios.
                                            </p>

                                        </div>

                                    </div>


                                    <div className="carousel-item">

                                        <img
                                            src={evento3}
                                            className="d-block w-100"
                                            alt="Evento empresarial"
                                        />

                                        <div className="carousel-caption">

                                            <h5>
                                                Todo en un solo lugar
                                            </h5>

                                            <p>
                                                Empresas preparadas para tu evento.
                                            </p>

                                        </div>

                                    </div>

                                </div>


                                <button
                                    className="carousel-control-prev"
                                    type="button"
                                    data-bs-target="#carruselEventos"
                                    data-bs-slide="prev"
                                >

                                    <span className="carousel-control-prev-icon"></span>

                                </button>


                                <button
                                    className="carousel-control-next"
                                    type="button"
                                    data-bs-target="#carruselEventos"
                                    data-bs-slide="next"
                                >

                                    <span className="carousel-control-next-icon"></span>

                                </button>

                            </div>

                        </div>

                    </div>

                </div>

            </section>



            {/* =========================
                CATEGORÍAS
            ========================= */}

            <section
                id="categorias"
                className="categories-section py-5"
            >

                <div className="container">

                    <div className="section-heading text-center">

                        <span>
                            EXPLORA
                        </span>

                        <h2>
                            ¿Qué tipo de evento estás planeando?
                        </h2>

                        <p>
                            Encuentra exactamente lo que necesitas.
                        </p>

                    </div>


                    <div className="row g-3 mt-4">

                        {categorias.map(
                            (categoria, index) => (

                                <div
                                    className="col-6 col-md-4 col-lg-3"
                                    key={index}
                                >

                                    <div className="category-card">

                                        <div className="category-icon">
                                            {ICONOS_CATEGORIA[
                                                categoria.nombre_categoria.toLowerCase()
                                            ] || "🎉"}
                                        </div>

                                        <h5>
                                            {categoria.nombre_categoria}
                                        </h5>

                                    </div>

                                </div>

                            )
                        )}

                    </div>

                </div>

            </section>



            {/* =========================
                EMPRESAS
            ========================= */}

            <section
                id="empresas"
                className="companies-section py-5"
            >

                <div className="container">

                    <div className="section-heading">

                        <span>
                            EMPRESAS DESTACADAS
                        </span>

                        <h2>
                            Encuentra la empresa perfecta
                        </h2>

                        <p>
                            Conoce empresas y descubre todos los
                            servicios que tienen para ofrecerte.
                        </p>

                    </div>

                    {errorFavoritos && (
                        <div className="alert alert-warning mt-3" role="alert">
                            {errorFavoritos}
                        </div>
                    )}

                    <div className="row g-3 mt-3" aria-label="Filtros de empresas">
                        <div className="col-md-4">
                            <label className="form-label" htmlFor="buscar-empresa">
                                Buscar empresa
                            </label>
                            <input
                                id="buscar-empresa"
                                className="form-control"
                                type="search"
                                value={busquedaEmpresa}
                                onChange={(event) => setBusquedaEmpresa(event.target.value)}
                                placeholder="Nombre o descripción"
                            />
                        </div>
                        <div className="col-md-4">
                            <label className="form-label" htmlFor="filtro-ciudad">
                                Ciudad
                            </label>
                            <select
                                id="filtro-ciudad"
                                className="form-select"
                                value={ciudadFiltro}
                                onChange={(event) => setCiudadFiltro(event.target.value)}
                            >
                                <option value="">Todas las ciudades</option>
                                {ciudades.map((ciudad) => (
                                    <option key={ciudad.id_ciudad} value={ciudad.id_ciudad}>
                                        {ciudad.nombre_ciudad}
                                    </option>
                                ))}
                            </select>
                        </div>
                        <div className="col-md-4">
                            <label className="form-label" htmlFor="filtro-categoria">
                                Tipo de evento
                            </label>
                            <select
                                id="filtro-categoria"
                                className="form-select"
                                value={categoriaFiltro}
                                onChange={(event) => setCategoriaFiltro(event.target.value)}
                            >
                                <option value="">Todos los tipos</option>
                                {categorias.map((categoria) => (
                                    <option
                                        key={categoria.id_categoria}
                                        value={categoria.id_categoria}
                                    >
                                        {categoria.nombre_categoria}
                                    </option>
                                ))}
                            </select>
                        </div>
                    </div>

                    {/* CARGANDO */}

                    {cargandoEmpresas && (

                        <div className="text-center py-5">

                            <div
                                className="spinner-border"
                                role="status"
                            >
                            </div>

                            <p className="mt-3">
                                Cargando empresas...
                            </p>

                        </div>

                    )}


                    {/* ERROR */}

                    {!cargandoEmpresas &&
                        errorEmpresas && (

                            <div
                                className="alert alert-danger mt-4"
                                role="alert"
                            >

                                {errorEmpresas}

                            </div>

                        )}


                    {/* SIN EMPRESAS */}

                    {!cargandoEmpresas &&
                        !errorEmpresas &&
                        empresas.length === 0 && (

                            <div
                                className="alert alert-info mt-4"
                            >

                                Todavía no hay empresas
                                registradas.

                            </div>

                        )}


                    {/* EMPRESAS */}

                    {!cargandoEmpresas &&
                        !errorEmpresas &&
                        empresasFiltradas.length > 0 && (

                            <div className="row g-4 mt-3">

                                {empresasFiltradas.map(
                                    (empresa) => (

                                        <div
                                            className="col-md-6 col-lg-4"
                                            key={empresa.id}
                                        >

                                            <div className="company-card">


                                                <div className="company-image">

                                                    {empresa.logo_url ? (
                                                        <AuthenticatedImage
                                                            url={empresa.logo_url}
                                                            alt={`Logo de ${empresa.nombre}`}
                                                            className="company-logo-image"
                                                        />
                                                    ) : (
                                                        <div
                                                            className="company-logo-placeholder"
                                                            role="img"
                                                            aria-label={`Logo no cargado para ${empresa.nombre}`}
                                                        >
                                                            {empresa.nombre.slice(0, 1).toUpperCase()}
                                                        </div>
                                                    )}


                                                    <button
                                                        type="button"
                                                        className="favorite-button"
                                                        aria-label={favoritos.includes(empresa.id)
                                                            ? `Quitar ${empresa.nombre} de favoritos`
                                                            : `Agregar ${empresa.nombre} a favoritos`}
                                                        onClick={() =>
                                                            toggleFavorito(
                                                                empresa.id
                                                            )
                                                        }
                                                    >

                                                        {favoritos.includes(
                                                            empresa.id
                                                        )
                                                            ? "♥"
                                                            : "♡"
                                                        }

                                                    </button>

                                                </div>


                                                <div className="company-content">

                                                    <span className="company-category">

                                                        {empresa.categoria}

                                                    </span>


                                                    <h3>
                                                        {empresa.nombre}
                                                    </h3>


                                                    <p className="company-city">
                                                        📍 {empresa.ciudad}
                                                    </p>


                                                    <p className="company-description">

                                                        {empresa.descripcion}

                                                    </p>


                                                    <div className="company-buttons">

                                                        <Link
                                                            to={`/empresa/${empresa.id}`}
                                                            className="btn btn-outline-primary"
                                                            state={{
                                                                empresa:
                                                                    empresa
                                                            }}
                                                        >

                                                            Ver empresa

                                                        </Link>


                                                        <Link
                                                            to={`/evento/${empresa.id}`}
                                                            className="btn btn-primary"
                                                            state={{
                                                                empresa:
                                                                    empresa
                                                            }}
                                                        >

                                                            Ver detalles

                                                        </Link>

                                                    </div>

                                                </div>

                                            </div>

                                        </div>

                                    )
                                )}

                            </div>

                        )}

                    {!cargandoEmpresas &&
                        !errorEmpresas &&
                        empresas.length > 0 &&
                        empresasFiltradas.length === 0 && (
                            <div className="alert alert-info mt-4">
                                No hay empresas que coincidan con esos filtros.
                            </div>
                        )}

                </div>

            </section>



            {/* =========================
                EVENTO DESTACADO
            ========================= */}

            <section
                id="destacado"
                className="featured-section py-5"
            >

                <div className="container">

                    <div className="row align-items-center g-5">


                        <div className="col-lg-6">

                            <img
                                src={evento4}
                                alt="Evento destacado"
                                className="featured-image"
                            />

                        </div>


                        <div className="col-lg-6">

                            <span className="featured-label">
                                ✨ EVENTO DESTACADO
                            </span>


                            <h2>
                                Momentos inolvidables
                            </h2>


                            <p>
                                Cada evento tiene una historia diferente.
                                En TuEvento queremos ayudarte a encontrar
                                las empresas y servicios que hagan realidad
                                esa historia.
                            </p>


                            <p>
                                Explora diferentes opciones, conoce sus
                                servicios y elige la alternativa que mejor
                                se adapte a lo que estás buscando.
                            </p>


                        </div>

                    </div>

                </div>

            </section>



            {/* =========================
                SOBRE TUEVENTO
            ========================= */}

            <section className="about-section py-5">

                <div className="container">

                    <div className="row align-items-center">


                        <div className="col-lg-7">

                            <span>
                                SOBRE TUEVENTO
                            </span>

                            <h2>
                                Todo lo que necesitas para
                                crear tu evento.
                            </h2>

                            <p>
                                TuEvento conecta personas que quieren
                                organizar un evento con empresas
                                especializadas en diferentes tipos de
                                celebraciones.
                            </p>

                            <p>
                                Desde decoración y catering hasta
                                fotografía, música y organización,
                                encontrarás diferentes opciones
                                para hacer realidad tu idea.
                            </p>

                        </div>


                        <div className="col-lg-5">

                            <div className="about-box">

                                <div>
                                    🎉
                                </div>

                                <h4>
                                    Tu evento comienza aquí.
                                </h4>

                                <p>
                                    Explora, compara y encuentra
                                    todo en un solo lugar.
                                </p>

                            </div>

                        </div>

                    </div>

                </div>

            </section>



            {/* =========================
                CTA
            ========================= */}

            {!usuarioAutenticado && (

                <section className="cta-section py-5">

                    <div className="container">

                        <div className="cta-box text-center">

                            <h2>
                                ¿Listo para crear tu próximo evento?
                            </h2>

                            <p>
                                Encuentra las mejores empresas y
                                empieza a planearlo hoy.
                            </p>

                            <Link
                                to="/registro"
                                className="btn btn-light btn-lg"
                            >
                                Crear mi cuenta
                            </Link>

                        </div>

                    </div>

                </section>

            )}



            {/* =========================
                FOOTER
            ========================= */}

            <footer className="footer">

                <div className="container">

                    <div className="row g-4">


                        <div className="col-md-6">

                            <img
                                src={logo}
                                alt="TuEvento"
                                style={{
                                    height: "50px",
                                    width: "auto"
                                }}
                            />

                            <p className="mt-3">
                                Conectamos tus ideas con las empresas
                                que harán realidad tu evento.
                            </p>

                        </div>


                        <div className="col-md-3">

                            <h5>
                                TuEvento
                            </h5>

                            <a href="#inicio">
                                Inicio
                            </a>

                            <a href="#empresas">
                                Empresas
                            </a>

                            <a href="#categorias">
                                Categorías
                            </a>

                        </div>


                        <div className="col-md-3">

                            <h5>
                                Cuenta
                            </h5>

                            {!usuarioAutenticado ? (

                                <>
                                    <Link to="/login">
                                        Iniciar sesión
                                    </Link>

                                    <Link to="/registro">
                                        Registrarse
                                    </Link>

                                    <Link to="/registro-empresa">
                                        Registrar empresa
                                    </Link>
                                </>

                            ) : (

                                <button
                                    type="button"
                                    className="footer-logout-button"
                                    onClick={handleCerrarSesion}
                                >
                                    Cerrar sesión
                                </button>

                            )}

                        </div>

                    </div>


                    <hr />


                    <p className="text-center mb-0">
                        © 2026 TuEvento. Todos los derechos reservados.
                    </p>

                </div>

            </footer>

        </div>
    );
}


export default App;
