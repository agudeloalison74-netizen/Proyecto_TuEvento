
import { useEffect, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";

import AuthenticatedImage from "../components/AuthenticatedImage";
import api from "../services/api";
import { listarResenasPublicas } from "../services/resenaService";
import { guardarEventoSeleccionado } from "../services/carritoService";
import "../styles/empresas.css";

function DetalleEmpresa() {

    const location = useLocation();
    const navigate = useNavigate();

    const empresa = location.state?.empresa;
    const idEmpresa = empresa?.id_empresa || empresa?.id;
    const autenticado =
        localStorage.getItem("usuarioAutenticado") === "true";
    let rolActual = "";
    try {
        rolActual = JSON.parse(localStorage.getItem("usuario") || "null")
            ?.rol?.toLowerCase() || "";
    } catch {
        rolActual = "";
    }
    const [eventos, setEventos] = useState([]);
    const [muestras, setMuestras] = useState([]);
    const [categorias, setCategorias] = useState([]);
    const [resenas, setResenas] = useState([]);
    const [errorPortafolio, setErrorPortafolio] = useState("");

    useEffect(() => {
        if (!idEmpresa) {
            return;
        }

        let activa = true;
        const cargarPortafolio = async () => {
            try {
                const [
                    respuestaEventos,
                    respuestaMuestras,
                    respuestaCategorias,
                    resenasPublicas
                ] = await Promise.all([
                    api.get("/eventos/"),
                    api.get("/muestras/"),
                    api.get("/categorias/"),
                    listarResenasPublicas(idEmpresa)
                ]);
                if (!activa) {
                    return;
                }

                const servicios = empresa.servicios || [];
                const idsServicios = new Set(
                    servicios.map((servicio) => servicio.id_servicio)
                );
                setEventos(
                    respuestaEventos.data.filter(
                        (evento) => evento.id_empresa === idEmpresa
                    )
                );
                setMuestras(
                    respuestaMuestras.data.filter(
                        (muestra) => idsServicios.has(muestra.id_servicio)
                    )
                );
                setCategorias(respuestaCategorias.data);
                setResenas(resenasPublicas);
            } catch (errorCarga) {
                if (activa) {
                    setErrorPortafolio(
                        errorCarga.response?.data?.detail ||
                        "No se pudo cargar el portafolio de esta empresa."
                    );
                }
            }
        };

        cargarPortafolio();
        return () => {
            activa = false;
        };
    }, [empresa, idEmpresa]);

    if (!empresa) {

        return (
            <div className="container py-5">

                <h2>
                    Empresa no encontrada
                </h2>

                <Link
                    to="/"
                    className="btn btn-primary mt-3"
                >
                    Volver al inicio
                </Link>

            </div>
        );

    }

    const handleReservar = (servicio) => {

        const autenticado =
            localStorage.getItem("usuarioAutenticado") === "true";

        if (!autenticado) {
            localStorage.setItem(
                "servicioPendiente",
                JSON.stringify({
                    ...servicio,
                    nombre_empresa: empresa.nombre
                })
            );
            navigate("/login");
            return;
        }

        navigate("/reserva", {
            state: {
                servicio: {
                    ...servicio,
                    nombre_empresa: empresa.nombre
                }
            }
        });

    };

    const handleContactar = () => {
        const usuarioAutenticado =
            localStorage.getItem("usuarioAutenticado") === "true";
        let usuario = null;
        try {
            usuario = JSON.parse(localStorage.getItem("usuario") || "null");
        } catch {
            usuario = null;
        }

        if (!usuarioAutenticado || usuario?.rol?.toLowerCase() !== "cliente") {
            navigate("/login");
            return;
        }

        navigate(
            `/cliente/actividad?empresa=${encodeURIComponent(idEmpresa)}`
        );
    };

    const handleSeleccionarEvento = (evento) => {
        if (!evento.servicios?.length) {
            setErrorPortafolio(
                "Este evento todavía no tiene servicios asociados."
            );
            return;
        }

        const eventoParaCarrito = {
            ...evento,
            nombre_empresa: empresa.nombre,
            servicios: evento.servicios
        };
        if (!autenticado) {
            localStorage.setItem(
                "eventoPendiente",
                JSON.stringify(eventoParaCarrito)
            );
            navigate("/login");
            return;
        }
        if (rolActual !== "cliente") {
            setErrorPortafolio("Inicia sesión con una cuenta de cliente para elegir este evento.");
            return;
        }

        try {
            guardarEventoSeleccionado(eventoParaCarrito);
            navigate("/mi-evento");
        } catch (errorCarrito) {
            setErrorPortafolio(
                errorCarrito.message ||
                "No se pudo agregar el evento a tu selección."
            );
        }
    };

    return (

        <div className="empresa-detail-page">

            <div className="container py-5">

                <Link
                    to="/"
                    className="empresa-back"
                >
                    ← Volver a empresas
                </Link>

                <div className="empresa-detail-card mt-4">

                    <div className="row g-0">

                        <div className="col-lg-5">

                            {empresa.logo_url ? (
                                <AuthenticatedImage
                                    url={empresa.logo_url}
                                    alt={`Logo de ${empresa.nombre}`}
                                    className="empresa-detail-image"
                                />
                            ) : (
                                <div
                                    className="empresa-detail-image empresa-logo-placeholder"
                                    role="img"
                                    aria-label={`Logo no cargado para ${empresa.nombre}`}
                                >
                                    {empresa.nombre?.slice(0, 1).toUpperCase() || "E"}
                                </div>
                            )}

                        </div>

                        <div className="col-lg-7">

                            <div className="empresa-detail-content">

                                <span className="company-category">
                                    {empresa.categoria}
                                </span>

                                <h1>
                                    {empresa.nombre}
                                </h1>

                                <p className="company-city">
                                    📍 {empresa.ciudad}
                                </p>

                                <p className="empresa-detail-description">
                                    {empresa.descripcion}
                                </p>

                                {(!autenticado || rolActual === "cliente") && (
                                    <button
                                        type="button"
                                        className="btn btn-outline-primary"
                                        onClick={handleContactar}
                                    >
                                        Contactar empresa
                                    </button>
                                )}

                                <hr />

                                <h3>
                                    Servicios disponibles
                                </h3>

                                <div className="services-list">

                                    {empresa.servicios &&
                                    empresa.servicios.length > 0 ? (

                                        empresa.servicios.map((servicio) => (

                                            <div
                                                className="service-item"
                                                key={servicio.id_servicio}
                                            >

                                                <strong>
                                                    {servicio.nombre_servicio}
                                                </strong>

                                                <p>
                                                    {servicio.descripcion_servicio}
                                                </p>

                                                <strong>
                                                    ${Number(
                                                        servicio.precio_referencia || 0
                                                    ).toLocaleString("es-CO")}
                                                </strong>
                                                <button
                                                    type="button"
                                                    className="btn btn-outline-primary mt-2"
                                                    onClick={() => handleReservar(servicio)}
                                                >
                                                    Solicitar este servicio
                                                </button>
                                            </div>

                                        ))

                                    ) : (

                                        <p>
                                            Esta empresa todavía no tiene servicios registrados.
                                        </p>

                                    )}

                                </div>

                                <section className="empresa-public-portafolio mt-5">
                                    <h2>Eventos y trabajos realizados</h2>
                                    {errorPortafolio && (
                                        <p role="alert">{errorPortafolio}</p>
                                    )}
                                    <div className="empresa-public-portafolio-grid">
                                        {eventos.map((evento) => (
                                            <article
                                                className="empresa-public-evento"
                                                key={evento.id_evento}
                                            >
                                                <span>Evento realizado</span>
                                                <h3>{evento.nombre_evento}</h3>
                                                <p>
                                                    {categorias.find(
                                                        (categoria) =>
                                                            categoria.id_categoria === evento.id_categoria
                                                    )?.nombre_categoria}
                                                </p>
                                                <p>{evento.descripcion_evento}</p>
                                                <div className="empresa-public-evento-servicios">
                                                    <strong>Servicios incluidos</strong>
                                                    {evento.servicios?.length ? (
                                                        <ul>
                                                            {evento.servicios.map((servicio) => (
                                                                <li key={servicio.id_servicio}>
                                                                    {servicio.nombre_servicio}
                                                                </li>
                                                            ))}
                                                        </ul>
                                                    ) : (
                                                        <p>La empresa aún no ha asociado servicios.</p>
                                                    )}
                                                </div>
                                                <button
                                                    type="button"
                                                    className="btn btn-primary"
                                                    disabled={!evento.servicios?.length}
                                                    onClick={() => handleSeleccionarEvento(evento)}
                                                >
                                                    Elegir este evento
                                                </button>
                                            </article>
                                        ))}
                                        {muestras.map((muestra) => (
                                            <article
                                                className="empresa-public-muestra"
                                                key={muestra.id_muestra}
                                            >
                                                {muestra.url && (
                                                    <AuthenticatedImage
                                                        className="empresa-public-muestra-imagen"
                                                        url={muestra.url}
                                                        alt="Fotografía de un trabajo realizado"
                                                    />
                                                )}
                                                <h3>
                                                    {empresa.servicios?.find(
                                                        (servicio) =>
                                                            servicio.id_servicio === muestra.id_servicio
                                                    )?.nombre_servicio || "Servicio"}
                                                    {muestra.id_evento && (
                                                        <> · {eventos.find(
                                                            (evento) =>
                                                                evento.id_evento === muestra.id_evento
                                                        )?.nombre_evento || "Evento realizado"}</>
                                                    )}
                                                </h3>
                                                <p>{muestra.descripcion_muestra}</p>
                                            </article>
                                        ))}
                                    </div>
                                    {!errorPortafolio && eventos.length === 0 && muestras.length === 0 && (
                                        <p>Esta empresa aún no ha publicado eventos o trabajos.</p>
                                    )}
                                </section>

                                <section className="empresa-public-resenas mt-5">
                                    <h2>Opiniones de clientes</h2>
                                    {resenas.length === 0 ? (
                                        <p>Aún no hay reseñas aprobadas para esta empresa.</p>
                                    ) : (
                                        resenas.map((resena) => (
                                            <article
                                                className="empresa-public-resena"
                                                key={resena.id_resena}
                                            >
                                                <div className="empresa-public-resena-heading">
                                                    <h3>{resena.nombre_servicio}</h3>
                                                    <span aria-label={`${resena.calificacion} de 5 estrellas`}>
                                                        {"★".repeat(resena.calificacion || 0)}
                                                        {"☆".repeat(5 - (resena.calificacion || 0))}
                                                    </span>
                                                </div>
                                                <p>{resena.descripcion_resena}</p>
                                                <small>
                                                    {resena.nombre_cliente} · {new Date(
                                                        `${resena.fecha_resena}T00:00:00`
                                                    ).toLocaleDateString("es-CO")}
                                                </small>
                                                {resena.respuesta_empresa && (
                                                    <p>
                                                        <strong>Respuesta de la empresa:</strong>{" "}
                                                        {resena.respuesta_empresa}
                                                    </p>
                                                )}
                                            </article>
                                        ))
                                    )}
                                </section>

                            </div>

                        </div>

                    </div>

                </div>

            </div>

        </div>

    );

}

export default DetalleEmpresa;
