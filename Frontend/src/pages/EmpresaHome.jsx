import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import api from "../services/api";
import { cerrarSesion } from "../services/usuarioService";
import "../styles/empresaHome.css";


function EmpresaHome() {
    const navigate = useNavigate();
    const [datos, setDatos] = useState(null);
    const [cargando, setCargando] = useState(true);
    const [error, setError] = useState("");
    const [guardando, setGuardando] = useState(false);
    const [mensaje, setMensaje] = useState("");
    const [servicioEditando, setServicioEditando] = useState(null);
    const [nuevoServicio, setNuevoServicio] = useState({
        nombre_servicio: "",
        descripcion_servicio: "",
        precio_referencia: ""
    });
    const [disponibilidades, setDisponibilidades] = useState([]);
    const [categorias, setCategorias] = useState([]);
    const [eventos, setEventos] = useState([]);
    const [muestras, setMuestras] = useState([]);
    const [nuevaDisponibilidad, setNuevaDisponibilidad] = useState({
        id_servicio: "",
        fecha_hora: "",
        estado: "DISPONIBLE"
    });
    const [nuevoEvento, setNuevoEvento] = useState({
        nombre_evento: "",
        descripcion_evento: "",
        id_categoria: ""
    });
    const [nuevaMuestra, setNuevaMuestra] = useState({
        id_servicio: "",
        descripcion_muestra: "",
        url: ""
    });

    const handleCerrarSesion = () => {
        cerrarSesion();
        navigate("/");
    };

    useEffect(() => {
        let activa = true;

        const cargarServicios = async () => {
            try {
                const [
                    respuesta,
                    respuestaDisponibilidad,
                    respuestaEventos,
                    respuestaMuestras,
                    respuestaCategorias
                ] = await Promise.all([
                    api.get("/empresas/mis-servicios"),
                    api.get("/disponibilidades/mi-empresa"),
                    api.get("/eventos/mi-empresa"),
                    api.get("/muestras/mi-empresa"),
                    api.get("/categorias/")
                ]);
                if (activa) {
                    setDatos(respuesta.data);
                    setDisponibilidades(respuestaDisponibilidad.data);
                    setEventos(respuestaEventos.data);
                    setMuestras(respuestaMuestras.data);
                    setCategorias(respuestaCategorias.data);
                }
            } catch (errorCarga) {
                if (activa) {
                    setError(
                        errorCarga.response?.data?.detail ||
                        "No se pudieron cargar los servicios de la empresa."
                    );
                }
            } finally {
                if (activa) {
                    setCargando(false);
                }
            }
        };

        cargarServicios();
        return () => {
            activa = false;
        };
    }, []);

    const recargarServicios = async () => {
        const respuesta = await api.get("/empresas/mis-servicios");
        setDatos(respuesta.data);
    };

    const recargarEventos = async () => {
        const respuesta = await api.get("/eventos/mi-empresa");
        setEventos(respuesta.data);
    };

    const recargarMuestras = async () => {
        const respuesta = await api.get("/muestras/mi-empresa");
        setMuestras(respuesta.data);
    };

    const crearServicio = async (evento) => {
        evento.preventDefault();
        setGuardando(true);
        setError("");
        setMensaje("");
        try {
            await api.post("/servicios/", {
                nombre_servicio: nuevoServicio.nombre_servicio,
                descripcion_servicio: nuevoServicio.descripcion_servicio,
                precio_referencia:
                    nuevoServicio.precio_referencia === ""
                        ? null
                        : Number(nuevoServicio.precio_referencia),
                id_empresa: datos.empresa.id_empresa
            });
            setNuevoServicio({
                nombre_servicio: "",
                descripcion_servicio: "",
                precio_referencia: ""
            });
            await recargarServicios();
            setMensaje("Servicio publicado correctamente.");
        } catch (errorCrear) {
            setError(
                errorCrear.response?.data?.detail ||
                "No se pudo publicar el servicio."
            );
        } finally {
            setGuardando(false);
        }
    };

    const crearEvento = async (evento) => {
        evento.preventDefault();
        setGuardando(true);
        setError("");
        setMensaje("");
        try {
            await api.post("/eventos/", {
                ...nuevoEvento,
                id_categoria: Number(nuevoEvento.id_categoria),
                id_empresa: datos.empresa.id_empresa
            });
            setNuevoEvento({
                nombre_evento: "",
                descripcion_evento: "",
                id_categoria: ""
            });
            await recargarEventos();
            setMensaje("Evento agregado a tu portafolio.");
        } catch (errorCrear) {
            setError(
                errorCrear.response?.data?.detail ||
                "No se pudo registrar el evento."
            );
        } finally {
            setGuardando(false);
        }
    };

    const eliminarEvento = async (evento) => {
        if (!window.confirm(`¿Eliminar el evento ${evento.nombre_evento}?`)) {
            return;
        }
        setGuardando(true);
        setError("");
        setMensaje("");
        try {
            await api.delete(`/eventos/${evento.id_evento}`);
            await recargarEventos();
            setMensaje("Evento eliminado del portafolio.");
        } catch (errorEliminar) {
            setError(
                errorEliminar.response?.data?.detail ||
                "No se pudo eliminar el evento."
            );
        } finally {
            setGuardando(false);
        }
    };

    const crearMuestra = async (evento) => {
        evento.preventDefault();
        setGuardando(true);
        setError("");
        setMensaje("");
        try {
            await api.post("/muestras/", {
                ...nuevaMuestra,
                id_servicio: Number(nuevaMuestra.id_servicio)
            });
            setNuevaMuestra({
                id_servicio: "",
                descripcion_muestra: "",
                url: ""
            });
            await recargarMuestras();
            setMensaje("Trabajo agregado; será visible cuando lo apruebe el administrador.");
        } catch (errorCrear) {
            setError(
                errorCrear.response?.data?.detail ||
                "No se pudo agregar el trabajo."
            );
        } finally {
            setGuardando(false);
        }
    };

    const eliminarMuestra = async (muestra) => {
        if (!window.confirm("¿Eliminar este trabajo del portafolio?")) {
            return;
        }
        setGuardando(true);
        setError("");
        setMensaje("");
        try {
            await api.delete(`/muestras/${muestra.id_muestra}`);
            await recargarMuestras();
            setMensaje("Trabajo eliminado del portafolio.");
        } catch (errorEliminar) {
            setError(
                errorEliminar.response?.data?.detail ||
                "No se pudo eliminar el trabajo."
            );
        } finally {
            setGuardando(false);
        }
    };

    const guardarServicio = async (evento) => {
        evento.preventDefault();
        setGuardando(true);
        setError("");
        setMensaje("");
        try {
            await api.put(
                `/servicios/${servicioEditando.id_servicio}`,
                {
                    nombre_servicio: servicioEditando.nombre_servicio,
                    descripcion_servicio: servicioEditando.descripcion_servicio,
                    precio_referencia:
                        servicioEditando.precio_referencia === null ||
                        servicioEditando.precio_referencia === ""
                            ? null
                            : Number(servicioEditando.precio_referencia)
                }
            );
            setServicioEditando(null);
            await recargarServicios();
            setMensaje("Servicio actualizado correctamente.");
        } catch (errorActualizar) {
            setError(
                errorActualizar.response?.data?.detail ||
                "No se pudo actualizar el servicio."
            );
        } finally {
            setGuardando(false);
        }
    };

    const eliminarServicio = async (servicio) => {
        if (!window.confirm(
            `¿Eliminar el servicio ${servicio.nombre_servicio}?`
        )) {
            return;
        }
        setGuardando(true);
        setError("");
        setMensaje("");
        try {
            await api.delete(`/servicios/${servicio.id_servicio}`);
            await recargarServicios();
            setMensaje("Servicio eliminado correctamente.");
        } catch (errorEliminar) {
            setError(
                errorEliminar.response?.data?.detail ||
                "No se pudo eliminar el servicio."
            );
        } finally {
            setGuardando(false);
        }
    };

    const crearDisponibilidad = async (evento) => {
        evento.preventDefault();
        setGuardando(true);
        setError("");
        setMensaje("");
        try {
            await api.post("/disponibilidades/", {
                id_servicio: Number(nuevaDisponibilidad.id_servicio),
                fecha_hora: nuevaDisponibilidad.fecha_hora,
                estado: nuevaDisponibilidad.estado
            });
            const respuesta = await api.get(
                "/disponibilidades/mi-empresa"
            );
            setDisponibilidades(respuesta.data);
            setNuevaDisponibilidad({
                id_servicio: "",
                fecha_hora: "",
                estado: "DISPONIBLE"
            });
            setMensaje("Disponibilidad registrada correctamente.");
        } catch (errorDisponibilidad) {
            setError(
                errorDisponibilidad.response?.data?.detail ||
                "No se pudo registrar la disponibilidad."
            );
        } finally {
            setGuardando(false);
        }
    };

    const eliminarDisponibilidad = async (disponibilidad) => {
        setGuardando(true);
        setError("");
        setMensaje("");
        try {
            await api.delete(
                `/disponibilidades/${disponibilidad.id_disponibilidad}`
            );
            setDisponibilidades((actuales) =>
                actuales.filter(
                    (item) =>
                        item.id_disponibilidad
                        !== disponibilidad.id_disponibilidad
                )
            );
            setMensaje("Disponibilidad eliminada correctamente.");
        } catch (errorEliminar) {
            setError(
                errorEliminar.response?.data?.detail ||
                "No se pudo eliminar la disponibilidad."
            );
        } finally {
            setGuardando(false);
        }
    };

    return (
        <main className="empresa-home">
            <header className="empresa-home-header">
                <div>
                    <span className="empresa-home-label">PORTAL EMPRESARIAL</span>
                    <h1>{datos?.empresa.nombre_empresa || "Mis servicios"}</h1>
                    <p>
                        Consulta los servicios publicados por tu empresa.
                    </p>
                </div>
                <div className="empresa-home-actions">
                    <Link
                        to="/empresa-home#publicar-servicio"
                        className="empresa-home-link"
                    >
                        Publicar servicio
                    </Link>
                    <Link to="/perfil" className="empresa-home-link">
                        Mi perfil
                    </Link>
                    <Link to="/empresa-home#servicios" className="empresa-home-link">
                        Mis servicios
                    </Link>
                    <Link
                        to="/empresa-home#portafolio"
                        className="empresa-home-link"
                    >
                        Eventos y trabajos
                    </Link>
                    <Link to="/empresa/solicitudes" className="empresa-home-link">
                        Solicitudes de servicios
                    </Link>
                    <button
                        type="button"
                        className="empresa-home-logout"
                        onClick={handleCerrarSesion}
                    >
                        Cerrar sesión
                    </button>
                </div>
            </header>

            {cargando && <p role="status">Cargando servicios...</p>}
            {!cargando && error && (
                <p className="empresa-home-message" role="alert">{error}</p>
            )}
            {mensaje && (
                <p className="empresa-home-message" role="status">{mensaje}</p>
            )}

            {!cargando && !error && (
                <section className="empresa-servicios" id="servicios">
                    <form
                        onSubmit={crearDisponibilidad}
                        className="empresa-servicio-form"
                    >
                        <h2>Registrar disponibilidad</h2>
                        <select
                            aria-label="Servicio"
                            value={nuevaDisponibilidad.id_servicio}
                            onChange={(evento) =>
                                setNuevaDisponibilidad((actual) => ({
                                    ...actual,
                                    id_servicio: evento.target.value
                                }))
                            }
                            required
                        >
                            <option value="">Selecciona un servicio</option>
                            {datos?.servicios.map((servicio) => (
                                <option
                                    key={servicio.id_servicio}
                                    value={servicio.id_servicio}
                                >
                                    {servicio.nombre_servicio}
                                </option>
                            ))}
                        </select>
                        <input
                            aria-label="Fecha y hora"
                            type="datetime-local"
                            value={nuevaDisponibilidad.fecha_hora}
                            onChange={(evento) =>
                                setNuevaDisponibilidad((actual) => ({
                                    ...actual,
                                    fecha_hora: evento.target.value
                                }))
                            }
                            required
                        />
                        <select
                            aria-label="Estado de disponibilidad"
                            value={nuevaDisponibilidad.estado}
                            onChange={(evento) =>
                                setNuevaDisponibilidad((actual) => ({
                                    ...actual,
                                    estado: evento.target.value
                                }))
                            }
                        >
                            <option value="DISPONIBLE">Disponible</option>
                            <option value="OCUPADO">Ocupado</option>
                        </select>
                        <button type="submit" disabled={guardando}>
                            Registrar disponibilidad
                        </button>
                    </form>

                    {disponibilidades.length > 0 && (
                        <div className="empresa-servicio-form">
                            <h2>Horarios configurados</h2>
                            {disponibilidades.map((item) => (
                                <div
                                    key={item.id_disponibilidad}
                                    className="empresa-servicio-actions"
                                >
                                    <span>
                                        Servicio {item.id_servicio}:{" "}
                                        {new Date(item.fecha_hora).toLocaleString("es-CO")}
                                        {" — "}
                                        {item.estado}
                                    </span>
                                    <button
                                        type="button"
                                        onClick={() =>
                                            eliminarDisponibilidad(item)
                                        }
                                        disabled={guardando}
                                    >
                                        Eliminar
                                    </button>
                                </div>
                            ))}
                        </div>
                    )}

                    <form
                        onSubmit={crearServicio}
                        className="empresa-servicio-form"
                        id="publicar-servicio"
                    >
                        <h2>Publicar nuevo servicio</h2>
                        <input
                            aria-label="Nombre del servicio"
                            placeholder="Nombre del servicio"
                            value={nuevoServicio.nombre_servicio}
                            onChange={(evento) => setNuevoServicio((actual) => ({
                                ...actual,
                                nombre_servicio: evento.target.value
                            }))}
                            required
                        />
                        <textarea
                            aria-label="Descripción del servicio"
                            placeholder="Descripción"
                            value={nuevoServicio.descripcion_servicio}
                            onChange={(evento) => setNuevoServicio((actual) => ({
                                ...actual,
                                descripcion_servicio: evento.target.value
                            }))}
                            required
                        />
                        <input
                            aria-label="Precio de referencia"
                            type="number"
                            min="0"
                            step="0.01"
                            placeholder="Precio de referencia"
                            value={nuevoServicio.precio_referencia}
                            onChange={(evento) => setNuevoServicio((actual) => ({
                                ...actual,
                                precio_referencia: evento.target.value
                            }))}
                        />
                        <button type="submit" disabled={guardando}>
                            {guardando ? "Guardando..." : "Publicar servicio"}
                        </button>
                    </form>

                    {servicioEditando && (
                        <form onSubmit={guardarServicio} className="empresa-servicio-form">
                            <h2>Editar servicio</h2>
                            <input
                                aria-label="Nombre del servicio"
                                value={servicioEditando.nombre_servicio}
                                onChange={(evento) => setServicioEditando((actual) => ({
                                    ...actual,
                                    nombre_servicio: evento.target.value
                                }))}
                                required
                            />
                            <textarea
                                aria-label="Descripción del servicio"
                                value={servicioEditando.descripcion_servicio}
                                onChange={(evento) => setServicioEditando((actual) => ({
                                    ...actual,
                                    descripcion_servicio: evento.target.value
                                }))}
                                required
                            />
                            <input
                                aria-label="Precio de referencia"
                                type="number"
                                min="0"
                                step="0.01"
                                value={servicioEditando.precio_referencia ?? ""}
                                onChange={(evento) => setServicioEditando((actual) => ({
                                    ...actual,
                                    precio_referencia: evento.target.value
                                }))}
                            />
                            <button type="submit" disabled={guardando}>Guardar cambios</button>
                            <button type="button" onClick={() => setServicioEditando(null)}>
                                Cancelar
                            </button>
                        </form>
                    )}
                    {datos.servicios.length === 0 ? (
                        <p className="empresa-home-message">
                            Tu empresa todavía no tiene servicios publicados.
                        </p>
                    ) : (
                        datos.servicios.map((servicio) => (
                            <article
                                className="empresa-servicio-card"
                                key={servicio.id_servicio}
                            >
                                <h2>{servicio.nombre_servicio}</h2>
                                <p>{servicio.descripcion_servicio}</p>
                                {servicio.precio_referencia !== null && (
                                    <strong>
                                        Precio de referencia: $
                                        {Number(servicio.precio_referencia).toLocaleString("es-CO")}
                                    </strong>
                                )}
                                <div className="empresa-servicio-actions">
                                    <button
                                        type="button"
                                        onClick={() => setServicioEditando({ ...servicio })}
                                        disabled={guardando}
                                    >
                                        Editar
                                    </button>
                                    <button
                                        type="button"
                                        onClick={() => eliminarServicio(servicio)}
                                        disabled={guardando}
                                    >
                                        Eliminar
                                    </button>
                                </div>
                            </article>
                        ))
                    )}

                    <section className="empresa-portafolio" id="portafolio">
                        <div>
                            <h2>Eventos realizados</h2>
                            <p>Comparte eventos en los que ha participado tu empresa.</p>
                            <form
                                onSubmit={crearEvento}
                                className="empresa-servicio-form"
                            >
                                <input
                                    aria-label="Nombre del evento"
                                    placeholder="Nombre del evento"
                                    value={nuevoEvento.nombre_evento}
                                    onChange={(evento) =>
                                        setNuevoEvento((actual) => ({
                                            ...actual,
                                            nombre_evento: evento.target.value
                                        }))
                                    }
                                    required
                                />
                                <textarea
                                    aria-label="Descripción del evento"
                                    placeholder="Descripción"
                                    value={nuevoEvento.descripcion_evento}
                                    onChange={(evento) =>
                                        setNuevoEvento((actual) => ({
                                            ...actual,
                                            descripcion_evento: evento.target.value
                                        }))
                                    }
                                />
                                <select
                                    aria-label="Categoría del evento"
                                    value={nuevoEvento.id_categoria}
                                    onChange={(evento) =>
                                        setNuevoEvento((actual) => ({
                                            ...actual,
                                            id_categoria: evento.target.value
                                        }))
                                    }
                                    required
                                >
                                    <option value="">Selecciona una categoría</option>
                                    {categorias.map((categoria) => (
                                        <option
                                            key={categoria.id_categoria}
                                            value={categoria.id_categoria}
                                        >
                                            {categoria.nombre_categoria}
                                        </option>
                                    ))}
                                </select>
                                <button type="submit" disabled={guardando}>
                                    Registrar evento
                                </button>
                            </form>
                            <div className="empresa-portafolio-lista">
                                {eventos.length === 0 ? (
                                    <p>Aún no has registrado eventos.</p>
                                ) : eventos.map((evento) => (
                                    <article
                                        className="empresa-servicio-card"
                                        key={evento.id_evento}
                                    >
                                        <h3>{evento.nombre_evento}</h3>
                                        <p>{evento.descripcion_evento}</p>
                                        <button
                                            type="button"
                                            onClick={() => eliminarEvento(evento)}
                                            disabled={guardando}
                                        >
                                            Eliminar evento
                                        </button>
                                    </article>
                                ))}
                            </div>
                        </div>

                        <div>
                            <h2>Trabajos realizados</h2>
                            <p>Agrega imágenes con una URL asociada a uno de tus servicios.</p>
                            <form
                                onSubmit={crearMuestra}
                                className="empresa-servicio-form"
                            >
                                <select
                                    aria-label="Servicio relacionado con el trabajo"
                                    value={nuevaMuestra.id_servicio}
                                    onChange={(evento) =>
                                        setNuevaMuestra((actual) => ({
                                            ...actual,
                                            id_servicio: evento.target.value
                                        }))
                                    }
                                    required
                                >
                                    <option value="">Selecciona un servicio</option>
                                    {datos.servicios.map((servicio) => (
                                        <option
                                            key={servicio.id_servicio}
                                            value={servicio.id_servicio}
                                        >
                                            {servicio.nombre_servicio}
                                        </option>
                                    ))}
                                </select>
                                <input
                                    aria-label="URL de la imagen"
                                    type="url"
                                    placeholder="https://.../imagen.jpg"
                                    value={nuevaMuestra.url}
                                    onChange={(evento) =>
                                        setNuevaMuestra((actual) => ({
                                            ...actual,
                                            url: evento.target.value
                                        }))
                                    }
                                />
                                <textarea
                                    aria-label="Descripción del trabajo"
                                    placeholder="Descripción del trabajo"
                                    value={nuevaMuestra.descripcion_muestra}
                                    onChange={(evento) =>
                                        setNuevaMuestra((actual) => ({
                                            ...actual,
                                            descripcion_muestra: evento.target.value
                                        }))
                                    }
                                />
                                <button
                                    type="submit"
                                    disabled={guardando || datos.servicios.length === 0}
                                >
                                    Agregar trabajo
                                </button>
                            </form>
                            <div className="empresa-portafolio-lista">
                                {muestras.length === 0 ? (
                                    <p>Aún no has agregado trabajos.</p>
                                ) : muestras.map((muestra) => (
                                    <article
                                        className="empresa-servicio-card"
                                        key={muestra.id_muestra}
                                    >
                                        {muestra.url && (
                                            <img
                                                className="empresa-muestra-imagen"
                                                src={muestra.url}
                                                alt={muestra.descripcion_muestra || "Trabajo realizado"}
                                            />
                                        )}
                                        <h3>
                                            {datos.servicios.find(
                                                (servicio) =>
                                                    servicio.id_servicio === muestra.id_servicio
                                            )?.nombre_servicio || "Servicio"}
                                        </h3>
                                        <p>{muestra.descripcion_muestra}</p>
                                        <span>Estado: {muestra.estado_moderacion}</span>
                                        <button
                                            type="button"
                                            onClick={() => eliminarMuestra(muestra)}
                                            disabled={guardando}
                                        >
                                            Eliminar trabajo
                                        </button>
                                    </article>
                                ))}
                            </div>
                        </div>
                    </section>
                </section>
            )}
        </main>
    );
}

export default EmpresaHome;
