import { useEffect, useRef, useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import AuthenticatedImage from "../components/AuthenticatedImage";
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
    const [categorias, setCategorias] = useState([]);
    const [eventos, setEventos] = useState([]);
    const [muestras, setMuestras] = useState([]);
    const [serviciosEvento, setServiciosEvento] = useState({});
    const [logoFile, setLogoFile] = useState(null);
    const [vistaPreviaLogo, setVistaPreviaLogo] = useState("");
    const logoInputRef = useRef(null);
    const [imagenMuestra, setImagenMuestra] = useState(null);
    const [vistaPreviaMuestra, setVistaPreviaMuestra] = useState("");
    const imagenMuestraRef = useRef(null);
    const [nuevoEvento, setNuevoEvento] = useState({
        nombre_evento: "",
        descripcion_evento: "",
        id_categoria: "",
        id_servicios: []
    });
    const [nuevaMuestra, setNuevaMuestra] = useState({
        id_servicio: "",
        descripcion_muestra: "",
        id_evento: ""
    });

    useEffect(() => {
        if (!imagenMuestra) {
            setVistaPreviaMuestra("");
            return undefined;
        }

        const url = URL.createObjectURL(imagenMuestra);
        setVistaPreviaMuestra(url);
        return () => URL.revokeObjectURL(url);
    }, [imagenMuestra]);

    useEffect(() => {
        if (!logoFile) {
            setVistaPreviaLogo("");
            return undefined;
        }

        const url = URL.createObjectURL(logoFile);
        setVistaPreviaLogo(url);
        return () => URL.revokeObjectURL(url);
    }, [logoFile]);

    useEffect(() => {
        setServiciosEvento(Object.fromEntries(
            eventos.map((evento) => [
                evento.id_evento,
                (evento.servicios || []).map(
                    (servicio) => String(servicio.id_servicio)
                )
            ])
        ));
    }, [eventos]);

    const handleCerrarSesion = () => {
        cerrarSesion();
        navigate("/");
    };

    useEffect(() => {
        let activa = true;

        const cargarServicios = async () => {
            try {
                const resultados = await Promise.allSettled([
                    api.get("/empresas/mis-servicios"),
                    api.get("/eventos/mi-empresa"),
                    api.get("/muestras/mi-empresa"),
                    api.get("/categorias/")
                ]);
                if (!activa) return;

                const [
                    resultadoServicios,
                    resultadoEventos,
                    resultadoMuestras,
                    resultadoCategorias
                ] = resultados;

                if (resultadoServicios.status === "rejected") {
                    setError(
                        resultadoServicios.reason?.response?.data?.detail ||
                        "No se pudieron cargar los servicios de la empresa."
                    );
                    return;
                }

                setDatos(resultadoServicios.value.data);
                const erroresAuxiliares = [];
                [
                    {
                        resultado: resultadoEventos,
                        nombre: "eventos",
                        actualizar: setEventos
                    },
                    {
                        resultado: resultadoMuestras,
                        nombre: "trabajos del portafolio",
                        actualizar: setMuestras
                    },
                    {
                        resultado: resultadoCategorias,
                        nombre: "categorías",
                        actualizar: setCategorias
                    }
                ].forEach(({ resultado, nombre, actualizar }) => {
                    if (resultado.status === "fulfilled") {
                        actualizar(resultado.value.data);
                        return;
                    }

                    actualizar([]);
                    const detalle = resultado.reason?.response?.data?.detail;
                    erroresAuxiliares.push(
                        `${nombre}${typeof detalle === "string" ? ` (${detalle})` : ""}`
                    );
                });

                if (erroresAuxiliares.length > 0) {
                    setError(
                        `No se pudieron cargar ${erroresAuxiliares.join(", ")}. Las demás funciones siguen disponibles.`
                    );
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
        if (nuevoEvento.id_servicios.length === 0) {
            setError("Asocia al menos un servicio de tu empresa al evento.");
            return;
        }
        setGuardando(true);
        setError("");
        setMensaje("");
        try {
            await api.post("/eventos/", {
                ...nuevoEvento,
                id_categoria: Number(nuevoEvento.id_categoria),
                id_servicios: nuevoEvento.id_servicios.map(Number),
                id_empresa: datos.empresa.id_empresa
            });
            setNuevoEvento({
                nombre_evento: "",
                descripcion_evento: "",
                id_categoria: "",
                id_servicios: []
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

    const guardarServiciosEvento = async (evento) => {
        const ids = serviciosEvento[evento.id_evento] || [];
        if (ids.length === 0) {
            setError("Cada evento debe tener al menos un servicio asociado.");
            return;
        }
        setGuardando(true);
        setError("");
        setMensaje("");
        try {
            await api.put(`/eventos/${evento.id_evento}/servicios`, {
                id_servicios: ids.map(Number)
            });
            await recargarEventos();
            setMensaje("Servicios del evento actualizados.");
        } catch (errorActualizar) {
            setError(
                errorActualizar.response?.data?.detail ||
                "No se pudieron actualizar los servicios del evento."
            );
        } finally {
            setGuardando(false);
        }
    };

    const seleccionarLogo = (evento) => {
        const archivo = evento.target.files?.[0] || null;
        if (!archivo) {
            setLogoFile(null);
            return;
        }
        const extension = archivo.name.split(".").pop()?.toLowerCase();
        if (
            !["jpg", "jpeg", "png", "webp"].includes(extension) ||
            (archivo.type && !["image/jpeg", "image/png", "image/webp"].includes(archivo.type))
        ) {
            setError("Selecciona un logo JPG, PNG o WEBP.");
            evento.target.value = "";
            setLogoFile(null);
            return;
        }
        if (archivo.size > 4 * 1024 * 1024) {
            setError("El logo no puede superar los 4 MB.");
            evento.target.value = "";
            setLogoFile(null);
            return;
        }
        setError("");
        setLogoFile(archivo);
    };

    const subirLogo = async (evento) => {
        evento.preventDefault();
        if (!logoFile) {
            setError("Selecciona el archivo del logo antes de subirlo.");
            return;
        }
        setGuardando(true);
        setError("");
        setMensaje("");
        try {
            const datosLogo = new FormData();
            datosLogo.append("imagen", logoFile);
            const respuesta = await api.post("/empresas/mi-logo", datosLogo, {
                headers: { "Content-Type": "multipart/form-data" }
            });
            setDatos((actuales) => ({
                ...actuales,
                empresa: respuesta.data
            }));
            setLogoFile(null);
            if (logoInputRef.current) {
                logoInputRef.current.value = "";
            }
            setMensaje("Logo de empresa actualizado.");
        } catch (errorLogo) {
            setError(
                errorLogo.response?.data?.detail ||
                "No se pudo guardar el logo."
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
        if (!imagenMuestra) {
            setError("Selecciona una fotografía para continuar.");
            return;
        }
        setGuardando(true);
        setError("");
        setMensaje("");
        try {
            const datosMuestra = new FormData();
            datosMuestra.append("id_servicio", nuevaMuestra.id_servicio);
            datosMuestra.append(
                "descripcion_muestra",
                nuevaMuestra.descripcion_muestra
            );
            if (nuevaMuestra.id_evento) {
                datosMuestra.append("id_evento", nuevaMuestra.id_evento);
            }
            datosMuestra.append("imagen", imagenMuestra);
            await api.post("/muestras/upload", datosMuestra, {
                headers: { "Content-Type": "multipart/form-data" }
            });
            setNuevaMuestra({
                id_servicio: "",
                descripcion_muestra: "",
                id_evento: ""
            });
            setImagenMuestra(null);
            if (imagenMuestraRef.current) {
                imagenMuestraRef.current.value = "";
            }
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

    const seleccionarImagenMuestra = (evento) => {
        const archivo = evento.target.files?.[0] || null;
        if (!archivo) {
            setImagenMuestra(null);
            return;
        }

        const extension = archivo.name.split(".").pop()?.toLowerCase();
        const extensionesPermitidas = ["jpg", "jpeg", "png", "webp"];
        const tiposPermitidos = ["image/jpeg", "image/png", "image/webp"];
        if (
            !extensionesPermitidas.includes(extension) ||
            (archivo.type && !tiposPermitidos.includes(archivo.type))
        ) {
            setError("Selecciona una imagen JPG, PNG o WEBP.");
            evento.target.value = "";
            setImagenMuestra(null);
            return;
        }
        if (archivo.size > 4 * 1024 * 1024) {
            setError("La imagen no puede superar los 4 MB.");
            evento.target.value = "";
            setImagenMuestra(null);
            return;
        }

        setError("");
        setImagenMuestra(archivo);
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
            await Promise.all([recargarServicios(), recargarEventos()]);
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

    return (
        <main className="empresa-home">
            <header className="empresa-home-header">
                <div className="empresa-home-heading">
                    <span className="empresa-home-label">PORTAL EMPRESARIAL</span>
                    <h1>{datos?.empresa.nombre_empresa || "Mis servicios"}</h1>
                    <p>
                        Consulta los servicios publicados por tu empresa.
                    </p>
                </div>
                <div className="empresa-home-actions">
                    <a href="#publicar-servicio" className="empresa-home-link">
                        Publicar servicio
                    </a>
                    <Link to="/perfil" className="empresa-home-link">
                        Mi perfil
                    </Link>
                    <a href="#servicios" className="empresa-home-link">
                        Mis servicios
                    </a>
                    <a href="#portafolio" className="empresa-home-link">
                        Eventos y trabajos
                    </a>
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
                <p className="empresa-home-message error" role="alert">{error}</p>
            )}
            {mensaje && (
                <p className="empresa-home-message success" role="status">{mensaje}</p>
            )}

            {!cargando && datos && (
                <section className="empresa-logo-panel" aria-labelledby="empresa-logo-title">
                    <div className="empresa-logo-current">
                        {vistaPreviaLogo ? (
                            <img src={vistaPreviaLogo} alt="Vista previa del logo" />
                        ) : datos.empresa.logo_url ? (
                            <AuthenticatedImage
                                url={datos.empresa.logo_url}
                                alt={`Logo de ${datos.empresa.nombre_empresa}`}
                                className="empresa-logo-preview"
                            />
                        ) : (
                            <div className="empresa-logo-placeholder">
                                {datos.empresa.nombre_empresa.slice(0, 1).toUpperCase()}
                            </div>
                        )}
                    </div>
                    <form onSubmit={subirLogo} className="empresa-servicio-form">
                        <h2 id="empresa-logo-title">Logo de tu empresa</h2>
                        <p>
                            Este logo se mostrará en las tarjetas públicas y en tu perfil.
                        </p>
                        <label className="empresa-file-label">
                            Selecciona un logo JPG, PNG o WEBP (máximo 4 MB)
                            <input
                                ref={logoInputRef}
                                type="file"
                                accept=".jpg,.jpeg,.png,.webp,image/jpeg,image/png,image/webp"
                                onChange={seleccionarLogo}
                            />
                        </label>
                        <button type="submit" disabled={guardando || !logoFile}>
                            {guardando ? "Guardando..." : "Subir logo"}
                        </button>
                    </form>
                </section>
            )}

            {!cargando && datos && (
                <section className="empresa-servicios" id="servicios">
                    <div className="empresa-servicios-form-grid">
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
                    </div>

                    <section className="empresa-servicios-lista">
                        <h2>Mis servicios publicados</h2>
                        {servicioEditando && (
                            <form
                                onSubmit={guardarServicio}
                                className="empresa-servicio-form empresa-servicio-edicion"
                            >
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
                                <button type="submit" disabled={guardando}>
                                    Guardar cambios
                                </button>
                                <button
                                    type="button"
                                    onClick={() => setServicioEditando(null)}
                                >
                                    Cancelar
                                </button>
                            </form>
                        )}
                        {datos.servicios.length === 0 ? (
                            <p className="empresa-home-message">
                                Tu empresa todavía no tiene servicios publicados.
                            </p>
                        ) : (
                            <div className="empresa-servicios-catalogo">
                                {datos.servicios.map((servicio) => (
                                    <article
                                        className="empresa-servicio-card"
                                        key={servicio.id_servicio}
                                    >
                                        <h3>{servicio.nombre_servicio}</h3>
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
                                ))}
                            </div>
                        )}
                    </section>

                    <section className="empresa-portafolio" id="portafolio">
                        <div className="empresa-portafolio-panel">
                            <h2>Eventos que pueden elegir tus clientes</h2>
                            <p>
                                Publica un evento y asócialo únicamente con servicios de tu empresa.
                            </p>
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
                                <fieldset
                                    className="empresa-event-services-list"
                                    disabled={guardando || datos.servicios.length === 0}
                                >
                                    <legend>Servicios disponibles para este evento</legend>
                                    {datos.servicios.map((servicio) => (
                                        <label key={servicio.id_servicio}>
                                            <input
                                                type="checkbox"
                                                checked={nuevoEvento.id_servicios.includes(
                                                    String(servicio.id_servicio)
                                                )}
                                                onChange={(evento) =>
                                                    setNuevoEvento((actual) => ({
                                                        ...actual,
                                                        id_servicios: evento.target.checked
                                                            ? [
                                                                ...actual.id_servicios,
                                                                String(servicio.id_servicio)
                                                            ]
                                                            : actual.id_servicios.filter(
                                                                (id) => id !== String(servicio.id_servicio)
                                                            )
                                                    }))
                                                }
                                            />
                                            <span>
                                                {servicio.nombre_servicio} · $
                                                {Number(servicio.precio_referencia || 0).toLocaleString("es-CO")}
                                            </span>
                                        </label>
                                    ))}
                                    {datos.servicios.length === 0 && (
                                        <p className="empresa-form-guide">
                                            Publica un servicio antes de crear un evento.
                                        </p>
                                    )}
                                </fieldset>
                                <button
                                    type="submit"
                                    disabled={guardando || datos.servicios.length === 0}
                                >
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
                                        <fieldset
                                            className="empresa-event-services-list"
                                            disabled={guardando || datos.servicios.length === 0}
                                        >
                                            <legend>Servicios asociados</legend>
                                            {datos.servicios.map((servicio) => (
                                                <label key={servicio.id_servicio}>
                                                    <input
                                                        type="checkbox"
                                                        checked={(
                                                            serviciosEvento[evento.id_evento] || []
                                                        ).includes(String(servicio.id_servicio))}
                                                        onChange={(cambio) =>
                                                            setServiciosEvento((actual) => {
                                                                const seleccionados =
                                                                    actual[evento.id_evento] || [];
                                                                return {
                                                                    ...actual,
                                                                    [evento.id_evento]: cambio.target.checked
                                                                        ? [
                                                                            ...seleccionados,
                                                                            String(servicio.id_servicio)
                                                                        ]
                                                                        : seleccionados.filter(
                                                                            (id) => id !== String(servicio.id_servicio)
                                                                        )
                                                                };
                                                            })
                                                        }
                                                    />
                                                    <span>{servicio.nombre_servicio}</span>
                                                </label>
                                            ))}
                                        </fieldset>
                                        <button
                                            type="button"
                                            onClick={() => guardarServiciosEvento(evento)}
                                            disabled={guardando || datos.servicios.length === 0}
                                        >
                                            Guardar servicios del evento
                                        </button>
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

                        <div className="empresa-portafolio-panel">
                            <h2>Galería de fotos por servicio</h2>
                            <p>
                                Sube fotografías reales desde tu dispositivo asociadas a uno de tus servicios publicados para mostrar resultados a tus clientes.
                            </p>
                            {datos.servicios.length === 0 && (
                                <p className="empresa-form-guide">
                                    Primero publica un servicio para habilitar esta opción
                                </p>
                            )}
                            <form
                                onSubmit={crearMuestra}
                                className="empresa-servicio-form"
                            >
                                <fieldset disabled={guardando || datos.servicios.length === 0}>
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
                                    {eventos.length > 0 && (
                                        <select
                                            aria-label="Evento realizado relacionado (opcional)"
                                            value={nuevaMuestra.id_evento}
                                            onChange={(evento) =>
                                                setNuevaMuestra((actual) => ({
                                                    ...actual,
                                                    id_evento: evento.target.value
                                                }))
                                            }
                                        >
                                            <option value="">Sin asociar a un evento</option>
                                            {eventos.map((evento) => (
                                                <option
                                                    key={evento.id_evento}
                                                    value={evento.id_evento}
                                                >
                                                    {evento.nombre_evento}
                                                </option>
                                            ))}
                                        </select>
                                    )}
                                    <label className="empresa-file-label">
                                        Fotografía (JPG, PNG o WEBP; máximo 4 MB)
                                        <input
                                            ref={imagenMuestraRef}
                                            aria-label="Fotografía del trabajo"
                                            type="file"
                                            accept=".jpg,.jpeg,.png,.webp,image/jpeg,image/png,image/webp"
                                            onChange={seleccionarImagenMuestra}
                                            required
                                        />
                                    </label>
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
                                    <button type="submit">
                                        Agregar foto al servicio
                                    </button>
                                </fieldset>
                                {vistaPreviaMuestra && (
                                    <div className="empresa-muestra-preview">
                                        <span>Vista previa</span>
                                        <img
                                            src={vistaPreviaMuestra}
                                            alt="Vista previa de la fotografía seleccionada"
                                        />
                                    </div>
                                )}
                            </form>
                            <p className="empresa-moderacion-aviso">
                                Sube solo fotografías reales de servicios o eventos prestados. Todo el contenido pasa por revisión y moderación antes de publicarse.
                            </p>
                            <div className="empresa-portafolio-lista">
                                {muestras.length === 0 ? (
                                    <p>Aún no has agregado trabajos.</p>
                                ) : muestras.map((muestra) => (
                                    <article
                                        className="empresa-servicio-card"
                                        key={muestra.id_muestra}
                                    >
                                        {muestra.url && (
                                            <AuthenticatedImage
                                                className="empresa-muestra-imagen"
                                                url={muestra.url}
                                                alt="Fotografía de un trabajo realizado"
                                            />
                                        )}
                                        <h3>
                                            {datos.servicios.find(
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
                                        <span>Estado: {muestra.estado_moderacion}</span>
                                        {muestra.motivo_rechazo && (
                                            <p className="empresa-muestra-motivo">
                                                Motivo de rechazo: {muestra.motivo_rechazo}
                                            </p>
                                        )}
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
