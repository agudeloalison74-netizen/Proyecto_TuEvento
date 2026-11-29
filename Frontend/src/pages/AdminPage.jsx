import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import AuthenticatedImage from "../components/AuthenticatedImage";
import api from "../services/api";
import { cerrarSesion } from "../services/usuarioService";
import "../styles/admin.css";

function AdminPage() {
    const navigate = useNavigate();
    const [seccion, setSeccion] = useState("usuarios");
    const [usuarios, setUsuarios] = useState([]);
    const [empresas, setEmpresas] = useState([]);
    const [filtroEmpresas, setFiltroEmpresas] = useState("");
    const [reservas, setReservas] = useState([]);
    const [eventosSupervision, setEventosSupervision] = useState([]);
    const [auditoria, setAuditoria] = useState([]);
    const [alertasSeguridad, setAlertasSeguridad] = useState([]);
    const [permisos, setPermisos] = useState([]);
    const [nuevoPermisoRol, setNuevoPermisoRol] = useState("cliente");
    const [nuevoPermisoCodigo, setNuevoPermisoCodigo] = useState("");
    const [filtroAuditoria, setFiltroAuditoria] = useState("");
    const [filtroEventos, setFiltroEventos] = useState("");
    const [categorias, setCategorias] = useState([]);
    const [estadisticas, setEstadisticas] = useState(null);
    const [suscripciones, setSuscripciones] = useState([]);
    const [muestrasModeracion, setMuestrasModeracion] = useState([]);
    const [resenasModeracion, setResenasModeracion] = useState([]);
    const [cargando, setCargando] = useState(true);
    const [error, setError] = useState("");
    const [usuarioEditando, setUsuarioEditando] = useState(null);
    const [guardando, setGuardando] = useState(false);
    const [errorEdicion, setErrorEdicion] = useState("");
    const [idAdministrador, setIdAdministrador] = useState(null);
    const [filtroModeracion, setFiltroModeracion] = useState("TODOS");
    const [motivosRechazo, setMotivosRechazo] = useState({});
    const [muestraModerando, setMuestraModerando] = useState(null);
    const [fechaInicio, setFechaInicio] = useState("");
    const [fechaFin, setFechaFin] = useState("");

    useEffect(() => {
        try {
            const usuario = JSON.parse(localStorage.getItem("usuario") || "null");
            setIdAdministrador(Number(usuario?.id_usuario) || null);
        } catch {
            setIdAdministrador(null);
        }
    }, []);

    const cargarDatos = async () => {
        setCargando(true);
        setError("");

        try {
            const [
                respuestaUsuarios,
                respuestaEmpresas,
                respuestaReservas,
                respuestaEventos,
                respuestaCategorias,
                respuestaEstadisticas,
                respuestaSuscripciones,
                respuestaMuestras,
                respuestaResenas,
                respuestaAuditoria,
                respuestaAlertas,
                respuestaPermisos
            ] = await Promise.all([
                api.get("/usuarios/"),
                api.get("/empresas/"),
                api.get("/reservas/"),
                api.get("/admin/eventos"),
                api.get("/categorias/"),
                api.get("/admin/estadisticas"),
                api.get("/admin/suscripciones/"),
                api.get("/admin/moderacion/muestras"),
                api.get("/admin/moderacion/resenas"),
                api.get("/auditoria/"),
                api.get("/auditoria/alertas"),
                api.get("/permisos/")
            ]);

            setUsuarios(respuestaUsuarios.data);
            setEmpresas(respuestaEmpresas.data);
            setReservas(respuestaReservas.data);
            setEventosSupervision(respuestaEventos.data);
            setCategorias(respuestaCategorias.data);
            setEstadisticas(respuestaEstadisticas.data);
            setSuscripciones(respuestaSuscripciones.data);
            setMuestrasModeracion(respuestaMuestras.data);
            setResenasModeracion(respuestaResenas.data);
            setAuditoria(respuestaAuditoria.data);
            setAlertasSeguridad(respuestaAlertas.data);
            setPermisos(respuestaPermisos.data);
        } catch (errorCarga) {
            setError(
                errorCarga.response?.data?.detail ||
                "No se pudieron cargar los datos de administración."
            );
        } finally {
            setCargando(false);
        }
    };

    useEffect(() => {
        cargarDatos();
    }, []);

    const handleCerrarSesion = () => {
        cerrarSesion();
        navigate("/login");
    };

    const handleEliminarUsuario = async (usuario) => {
        if (!window.confirm(`¿Eliminar la cuenta de ${usuario.nombre_usuario} ${usuario.apellido_usuario}?`)) {
            return;
        }

        try {
            await api.delete(`/usuarios/${usuario.id_usuario}`);
            setUsuarios((actuales) =>
                actuales.filter((item) => item.id_usuario !== usuario.id_usuario)
            );
            setEmpresas((actuales) =>
                actuales.filter((empresa) => empresa.id_usuario !== usuario.id_usuario)
            );
            setError("");
        } catch (errorEliminar) {
            setError(
                errorEliminar.response?.data?.detail ||
                "No se pudo eliminar el usuario."
            );
        }
    };

    const handleEliminarEmpresa = async (empresa) => {
        if (!window.confirm(`¿Eliminar la empresa ${empresa.nombre_empresa}?`)) {
            return;
        }

        try {
            await api.delete(`/empresas/${encodeURIComponent(empresa.id_empresa)}`);
            setEmpresas((actuales) =>
                actuales.filter((item) => item.id_empresa !== empresa.id_empresa)
            );
            setError("");
        } catch (errorEliminar) {
            setError(
                errorEliminar.response?.data?.detail ||
                "No se pudo eliminar la empresa."
            );
        }
    };

    const handleEditarEmpresa = async (empresa) => {
        const nombre = window.prompt("Nombre de la empresa:", empresa.nombre_empresa);
        if (nombre === null) return;
        const contacto = window.prompt(
            "Contacto:",
            empresa.contacto_empresa || ""
        );
        if (contacto === null) return;
        const descripcion = window.prompt(
            "Descripción:",
            empresa.descripcion_empresa || ""
        );
        if (descripcion === null) return;

        try {
            const respuesta = await api.put(
                `/empresas/${encodeURIComponent(empresa.id_empresa)}`,
                {
                    nombre_empresa: nombre,
                    descripcion_empresa: descripcion || null,
                    contacto_empresa: contacto || null,
                    direccion_empresa: empresa.direccion_empresa || null,
                    id_ciudad: empresa.id_ciudad
                }
            );
            setEmpresas((actuales) =>
                actuales.map((item) =>
                    item.id_empresa === empresa.id_empresa
                        ? respuesta.data
                        : item
                )
            );
            setError("");
        } catch (errorActualizar) {
            setError(
                errorActualizar.response?.data?.detail ||
                "No se pudo actualizar la empresa."
            );
        }
    };

    const handleEditarCategoria = async (categoria) => {
        const nombre = window.prompt(
            "Nombre de la categoría:",
            categoria.nombre_categoria
        );
        if (nombre === null) return;
        const descripcion = window.prompt(
            "Descripción de la categoría:",
            categoria.descripcion_categoria || ""
        );
        if (descripcion === null) return;

        try {
            const respuesta = await api.put(
                `/categorias/${categoria.id_categoria}`,
                {
                    nombre_categoria: nombre,
                    descripcion_categoria: descripcion || null
                }
            );
            setCategorias((actuales) =>
                actuales.map((item) =>
                    item.id_categoria === categoria.id_categoria
                        ? respuesta.data
                        : item
                )
            );
            setError("");
        } catch (errorActualizar) {
            setError(
                errorActualizar.response?.data?.detail ||
                "No se pudo actualizar la categoría."
            );
        }
    };

    const handleEliminarCategoria = async (categoria) => {
        if (!window.confirm(
            `¿Eliminar la categoría ${categoria.nombre_categoria}?`
        )) {
            return;
        }
        try {
            await api.delete(`/categorias/${categoria.id_categoria}`);
            setCategorias((actuales) =>
                actuales.filter(
                    (item) => item.id_categoria !== categoria.id_categoria
                )
            );
            setError("");
        } catch (errorEliminar) {
            setError(
                errorEliminar.response?.data?.detail ||
                "No se pudo eliminar la categoría."
            );
        }
    };

    const handleEditarUsuario = (usuario) => {
        setUsuarioEditando({
            ...usuario,
            nombre_usuario: usuario.nombre_usuario || "",
            apellido_usuario: usuario.apellido_usuario || "",
            telefono_usuario: usuario.telefono_usuario || ""
        });
        setErrorEdicion("");
        setError("");
    };

    const cambiarEstadoUsuario = async (usuario, estado) => {
        try {
            const respuesta = await api.patch(
                `/usuarios/${usuario.id_usuario}/estado`,
                { estado }
            );
            setUsuarios((actuales) =>
                actuales.map((item) =>
                    item.id_usuario === respuesta.data.id_usuario
                        ? respuesta.data
                        : item
                )
            );
            setError("");
        } catch (errorEstado) {
            setError(
                errorEstado.response?.data?.detail ||
                "No se pudo cambiar el estado del usuario."
            );
        }
    };

    const cambiarEstadoEmpresa = async (empresa, estado) => {
        try {
            const respuesta = await api.patch(
                `/empresas/${encodeURIComponent(empresa.id_empresa)}/estado`,
                { estado }
            );
            setEmpresas((actuales) =>
                actuales.map((item) =>
                    item.id_empresa === respuesta.data.id_empresa
                        ? respuesta.data
                        : item
                )
            );
            setError("");
        } catch (errorEstado) {
            setError(
                errorEstado.response?.data?.detail ||
                "No se pudo cambiar el estado de la empresa."
            );
        }
    };

    const handleRestablecerUsuario = async (usuario) => {
        if (!window.confirm(
            `¿Restablecer la contraseña de ${usuario.nombre_usuario} ${usuario.apellido_usuario}?`
        )) {
            return;
        }

        try {
            const respuesta = await api.post(
                `/usuarios/${usuario.id_usuario}/restablecer-contrasena`
            );
            setError("");
            window.alert(respuesta.data.mensaje);
        } catch (errorReset) {
            setError(
                errorReset.response?.data?.detail ||
                "No se pudo restablecer la contraseña."
            );
        }
    };

    const handleGuardarUsuario = async (event) => {
        event.preventDefault();
        setGuardando(true);
        setErrorEdicion("");

        try {
            const respuesta = await api.put(
                `/usuarios/${usuarioEditando.id_usuario}`,
                {
                    nombre_usuario: usuarioEditando.nombre_usuario,
                    apellido_usuario: usuarioEditando.apellido_usuario,
                    telefono_usuario: usuarioEditando.telefono_usuario
                }
            );

            setUsuarios((actuales) =>
                actuales.map((usuario) =>
                    usuario.id_usuario === respuesta.data.id_usuario
                        ? respuesta.data
                        : usuario
                )
            );
            setUsuarioEditando(null);
        } catch (errorGuardar) {
            setErrorEdicion(
                errorGuardar.response?.data?.detail ||
                "No se pudieron guardar los cambios del usuario."
            );
        } finally {
            setGuardando(false);
        }
    };

    const moderarMuestra = async (muestra, estado) => {
        const motivo = (motivosRechazo[muestra.id_muestra] || "").trim();
        if (estado === "RECHAZADO" && !motivo) {
            setError("Escribe el motivo antes de rechazar la fotografía.");
            return;
        }

        setMuestraModerando(muestra.id_muestra);
        setError("");
        try {
            const respuesta = await api.patch(
                `/admin/moderacion/muestras/${muestra.id_muestra}`,
                { estado, motivo: estado === "RECHAZADO" ? motivo : null }
            );
            setMuestrasModeracion((actuales) =>
                actuales.map((item) =>
                    item.id_muestra === muestra.id_muestra
                        ? { ...item, ...respuesta.data }
                        : item
                )
            );
            setMotivosRechazo((actuales) => {
                const nuevos = { ...actuales };
                delete nuevos[muestra.id_muestra];
                return nuevos;
            });
        } catch (errorModeracion) {
            setError(
                errorModeracion.response?.data?.detail ||
                "No se pudo actualizar la moderación de la fotografía."
            );
        } finally {
            setMuestraModerando(null);
        }
    };

    const moderarResena = async (resena, estado) => {
        const motivo = estado === "RECHAZADO"
            ? window.prompt("Indica el motivo del rechazo:")?.trim()
            : "";
        if (estado === "RECHAZADO" && !motivo) {
            return;
        }
        setError("");
        try {
            const respuesta = await api.patch(
                `/admin/moderacion/resenas/${resena.id_resena}`,
                { estado, motivo: motivo || null }
            );
            setResenasModeracion((actuales) =>
                actuales.map((item) =>
                    item.id_resena === resena.id_resena
                        ? { ...item, ...respuesta.data }
                        : item
                )
            );
        } catch (errorModeracion) {
            setError(
                errorModeracion.response?.data?.detail ||
                "No se pudo actualizar la moderación de la reseña."
            );
        }
    };

    const filtrarEstadisticas = async () => {
        setError("");
        try {
            const respuesta = await api.get("/admin/estadisticas", {
                params: {
                    fecha_inicio: fechaInicio || undefined,
                    fecha_fin: fechaFin || undefined
                }
            });
            setEstadisticas(respuesta.data);
        } catch (errorFiltro) {
            setError(
                errorFiltro.response?.data?.detail ||
                "No se pudieron actualizar las estadísticas."
            );
        }
    };

    const descargarReporteReservas = async () => {
        setError("");
        try {
            const respuesta = await api.get("/admin/reportes/reservas.csv", {
                params: {
                    fecha_inicio: fechaInicio || undefined,
                    fecha_fin: fechaFin || undefined
                },
                responseType: "blob"
            });
            const url = window.URL.createObjectURL(
                new Blob([respuesta.data], { type: "text/csv" })
            );
            const enlace = document.createElement("a");
            enlace.href = url;
            enlace.download = "reservas_tuevento.csv";
            document.body.appendChild(enlace);
            enlace.click();
            enlace.remove();
            window.URL.revokeObjectURL(url);
        } catch (errorDescarga) {
            setError(
                errorDescarga.response?.data?.detail ||
                "No se pudo descargar el reporte de reservas."
            );
        }
    };

    const crearPermiso = async () => {
        if (!nuevoPermisoCodigo.trim()) return;
        try {
            await api.post("/permisos/", {
                rol: nuevoPermisoRol,
                codigo: nuevoPermisoCodigo.trim()
            });
            const respuesta = await api.get("/permisos/");
            setPermisos(respuesta.data);
            setNuevoPermisoCodigo("");
        } catch (errorPermiso) {
            setError(
                errorPermiso.response?.data?.detail ||
                "No se pudo crear el permiso."
            );
        }
    };

    const eliminarPermiso = async (idPermiso) => {
        try {
            await api.delete(`/permisos/${idPermiso}`);
            setPermisos((actual) =>
                actual.filter((permiso) => permiso.id_permiso !== idPermiso)
            );
        } catch (errorPermiso) {
            setError(
                errorPermiso.response?.data?.detail ||
                "No se pudo eliminar el permiso."
            );
        }
    };

    const descargarReporte = async (tipo, formato) => {
        setError("");
        try {
            const respuesta = await api.get(
                `/admin/reportes/${tipo}.${formato}`,
                {
                    params: {
                        fecha_inicio: fechaInicio || undefined,
                        fecha_fin: fechaFin || undefined
                    },
                    responseType: "blob"
                }
            );
            const tipoContenido = formato === "xlsx"
                ? "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                : "text/csv";
            const url = window.URL.createObjectURL(
                new Blob([respuesta.data], { type: tipoContenido })
            );
            const enlace = document.createElement("a");
            enlace.href = url;
            enlace.download = `${tipo}_tuevento.${formato}`;
            document.body.appendChild(enlace);
            enlace.click();
            enlace.remove();
            window.URL.revokeObjectURL(url);
        } catch (errorDescarga) {
            setError(
                errorDescarga.response?.data?.detail ||
                `No se pudo descargar el reporte ${tipo}.`
            );
        }
    };

    const eliminarResenaModeracion = async (resena) => {
        if (!window.confirm("¿Eliminar esta reseña de forma permanente?")) {
            return;
        }
        setError("");
        try {
            await api.delete(`/resenas/${resena.id_resena}`);
            setResenasModeracion((actuales) =>
                actuales.filter((item) => item.id_resena !== resena.id_resena)
            );
        } catch (errorEliminar) {
            setError(
                errorEliminar.response?.data?.detail ||
                "No se pudo eliminar la reseña."
            );
        }
    };

    const muestrasFiltradas = muestrasModeracion.filter(
        (muestra) =>
            filtroModeracion === "TODOS" ||
            muestra.estado_moderacion === filtroModeracion
    );
    const eventosFiltrados = eventosSupervision.filter((evento) => {
        const termino = filtroEventos.trim().toLocaleLowerCase();
        return !termino || [
            evento.nombre_evento,
            evento.empresa_nombre,
            evento.categoria_nombre,
            evento.descripcion_evento
        ].some((valor) => valor?.toLocaleLowerCase().includes(termino));
    });
    const empresasFiltradas = empresas.filter((empresa) => {
        const termino = filtroEmpresas.trim().toLocaleLowerCase();
        return !termino || [
            empresa.id_empresa,
            empresa.nombre_empresa,
            empresa.contacto_empresa
        ].some((valor) => valor?.toLocaleLowerCase().includes(termino));
    });
    const resenasFiltradas = resenasModeracion.filter(
        (resena) =>
            filtroModeracion === "TODOS" ||
            resena.estado_moderacion === filtroModeracion
    );
    const auditoriaFiltrada = auditoria.filter((registro) => {
        const termino = filtroAuditoria.trim().toLocaleLowerCase();
        return !termino || [
            registro.accion,
            registro.recurso,
            registro.detalle
        ].some((valor) => valor?.toLocaleLowerCase().includes(termino));
    });

    return (
        <main className="admin-page">
            <header className="admin-header">
                <a className="admin-brand" href="/">
                    Tu<span>Evento</span>
                    <small>Administración</small>
                </a>
                <button
                    type="button"
                    className="admin-logout"
                    onClick={handleCerrarSesion}
                >
                    <i className="bi bi-box-arrow-right" aria-hidden="true"></i>
                    Cerrar sesión
                </button>
            </header>

            <div className="admin-content">
                <section className="admin-welcome">
                    <span className="admin-eyebrow">CENTRO DE CONTROL</span>
                    <h1>Panel de administración</h1>
                    <p>Gestiona las cuentas y empresas registradas en TuEvento.</p>
                </section>

                <section className="admin-summary" aria-label="Resumen">
                    <article className="admin-summary-card">
                        <span className="admin-summary-icon"><i className="bi bi-people-fill"></i></span>
                        <div>
                            <strong>{usuarios.length}</strong>
                            <span>Usuarios registrados</span>
                        </div>
                    </article>
                    <article className="admin-summary-card">
                        <span className="admin-summary-icon"><i className="bi bi-building"></i></span>
                        <div>
                            <strong>{empresas.length}</strong>
                            <span>Empresas registradas</span>
                        </div>
                    </article>
                    <article className="admin-summary-card">
                        <span className="admin-summary-icon"><i className="bi bi-calendar-event"></i></span>
                        <div>
                            <strong>{estadisticas?.reservas ?? reservas.length}</strong>
                            <span>Solicitudes registradas</span>
                        </div>
                    </article>
                    {estadisticas && (
                        <>
                            <article className="admin-summary-card">
                                <span className="admin-summary-icon"><i className="bi bi-person-check"></i></span>
                                <div>
                                    <strong>{estadisticas.usuarios_activos}</strong>
                                    <span>Usuarios activos</span>
                                </div>
                            </article>
                            <article className="admin-summary-card">
                                <span className="admin-summary-icon"><i className="bi bi-credit-card"></i></span>
                                <div>
                                    <strong>{estadisticas.suscripciones_activas}</strong>
                                    <span>Suscripciones activas</span>
                                </div>
                            </article>
                        </>
                    )}
                </section>

                <section className="admin-report-controls" aria-label="Filtros de estadísticas">
                    <label>
                        Desde
                        <input
                            type="date"
                            value={fechaInicio}
                            onChange={(event) => setFechaInicio(event.target.value)}
                        />
                    </label>
                    <label>
                        Hasta
                        <input
                            type="date"
                            value={fechaFin}
                            onChange={(event) => setFechaFin(event.target.value)}
                        />
                    </label>
                    <button type="button" onClick={filtrarEstadisticas}>
                        Actualizar período
                    </button>
                    <button type="button" onClick={descargarReporteReservas}>
                        Descargar reservas CSV
                    </button>
                    {["empresas", "suscripciones", "eventos"].map((tipo) => (
                        <div key={tipo} className="admin-report-download">
                            <button
                                type="button"
                                onClick={() => descargarReporte(tipo, "csv")}
                            >
                                {tipo} CSV
                            </button>
                            <button
                                type="button"
                                onClick={() => descargarReporte(tipo, "xlsx")}
                            >
                                {tipo} Excel
                            </button>
                        </div>
                    ))}
                </section>

                <section className="admin-management">
                    <div className="admin-management-heading">
                        <div>
                            <span className="admin-eyebrow">GESTIÓN</span>
                            <h2>Directorio de TuEvento</h2>
                        </div>
                        <button
                            type="button"
                            className="admin-refresh"
                            onClick={cargarDatos}
                            disabled={cargando}
                        >
                            <i className="bi bi-arrow-clockwise" aria-hidden="true"></i>
                            Actualizar
                        </button>
                    </div>

                    <div className="admin-tabs" role="tablist" aria-label="Secciones de gestión">
                        <button
                            type="button"
                            role="tab"
                            aria-selected={seccion === "usuarios"}
                            className={seccion === "usuarios" ? "active" : ""}
                            onClick={() => setSeccion("usuarios")}
                        >
                            <i className="bi bi-people" aria-hidden="true"></i>
                            Gestión usuarios
                        </button>
                        <button
                            type="button"
                            role="tab"
                            aria-selected={seccion === "empresas"}
                            className={seccion === "empresas" ? "active" : ""}
                            onClick={() => setSeccion("empresas")}
                        >
                            <i className="bi bi-buildings" aria-hidden="true"></i>
                            Gestión empresas
                        </button>
                        <button
                            type="button"
                            role="tab"
                            aria-selected={seccion === "eventos"}
                            className={seccion === "eventos" ? "active" : ""}
                            onClick={() => setSeccion("eventos")}
                        >
                            <i className="bi bi-calendar-event" aria-hidden="true"></i>
                            Supervisión eventos
                        </button>
                        <button
                            type="button"
                            role="tab"
                            aria-selected={seccion === "categorias"}
                            className={seccion === "categorias" ? "active" : ""}
                            onClick={() => setSeccion("categorias")}
                        >
                            <i className="bi bi-tags" aria-hidden="true"></i>
                            Categorías
                        </button>
                        <button
                            type="button"
                            role="tab"
                            aria-selected={seccion === "suscripciones"}
                            className={seccion === "suscripciones" ? "active" : ""}
                            onClick={() => setSeccion("suscripciones")}
                        >
                            <i className="bi bi-credit-card" aria-hidden="true"></i>
                            Suscripciones
                        </button>
                        <button
                            type="button"
                            role="tab"
                            aria-selected={seccion === "moderacion"}
                            className={seccion === "moderacion" ? "active" : ""}
                            onClick={() => setSeccion("moderacion")}
                        >
                            <i className="bi bi-shield-check" aria-hidden="true"></i>
                            Moderación
                        </button>
                        <button
                            type="button"
                            role="tab"
                            aria-selected={seccion === "auditoria"}
                            className={seccion === "auditoria" ? "active" : ""}
                            onClick={() => setSeccion("auditoria")}
                        >
                            <i className="bi bi-journal-check" aria-hidden="true"></i>
                            Auditoría
                        </button>
                        <button
                            type="button"
                            role="tab"
                            aria-selected={seccion === "permisos"}
                            className={seccion === "permisos" ? "active" : ""}
                            onClick={() => setSeccion("permisos")}
                        >
                            <i className="bi bi-key" aria-hidden="true"></i>
                            Permisos
                        </button>
                    </div>

                    {error && <p className="admin-message error" role="alert">{error}</p>}
                    {cargando ? (
                        <p className="admin-message" role="status">Cargando información...</p>
                    ) : (
                        <div className="admin-table-wrap">
                            {seccion === "usuarios" ? (
                                <table className="admin-table">
                                    <thead>
                                        <tr>
                                            <th>Nombre</th>
                                            <th>Correo</th>
                                            <th>Rol</th>
                                            <th>Estado</th>
                                            <th>Acciones</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {usuarios.map((usuario) => (
                                            <tr key={usuario.id_usuario}>
                                                <td>
                                                    {usuario.nombre_usuario} {usuario.apellido_usuario}
                                                </td>
                                                <td>{usuario.correo_usuario}</td>
                                                <td><span className="admin-role">{usuario.rol}</span></td>
                                                <td>{usuario.estado || "ACTIVA"}</td>
                                                <td className="admin-actions">
                                                    <button
                                                        type="button"
                                                        className="admin-icon-button edit"
                                                        aria-label={`Editar ${usuario.nombre_usuario}`}
                                                        title="Editar usuario"
                                                        onClick={() => handleEditarUsuario(usuario)}
                                                    >
                                                        <i className="bi bi-pencil-square" aria-hidden="true"></i>
                                                    </button>
                                                    <button
                                                        type="button"
                                                        className="admin-icon-button"
                                                        aria-label={`Restablecer contraseña de ${usuario.nombre_usuario}`}
                                                        title="Restablecer contraseña"
                                                        onClick={() => handleRestablecerUsuario(usuario)}
                                                    >
                                                        <i className="bi bi-key" aria-hidden="true"></i>
                                                    </button>
                                                    <button
                                                        type="button"
                                                        className="admin-icon-button"
                                                        title={(usuario.estado || "ACTIVA") === "ACTIVA"
                                                            ? "Bloquear usuario"
                                                            : "Reactivar usuario"}
                                                        onClick={() => cambiarEstadoUsuario(
                                                            usuario,
                                                            (usuario.estado || "ACTIVA") === "ACTIVA"
                                                                ? "BLOQUEADA"
                                                                : "ACTIVA"
                                                        )}
                                                    >
                                                        <i className="bi bi-shield-lock" aria-hidden="true"></i>
                                                    </button>
                                                    <button
                                                        type="button"
                                                        className="admin-icon-button delete"
                                                        aria-label={`Eliminar ${usuario.nombre_usuario}`}
                                                        title="Eliminar usuario"
                                                        disabled={usuario.id_usuario === idAdministrador}
                                                        onClick={() => handleEliminarUsuario(usuario)}
                                                    >
                                                        <i className="bi bi-trash3" aria-hidden="true"></i>
                                                    </button>
                                                </td>
                                            </tr>
                                        ))}
                                        {usuarios.length === 0 && (
                                            <tr><td colSpan="4" className="admin-empty">No hay usuarios registrados.</td></tr>
                                        )}
                                    </tbody>
                                </table>
                            ) : seccion === "empresas" ? (
                                <>
                                <label className="admin-filter">
                                    Buscar empresa por nombre, NIT o contacto
                                    <input
                                        type="search"
                                        value={filtroEmpresas}
                                        onChange={(event) => setFiltroEmpresas(event.target.value)}
                                        placeholder="Buscar empresa"
                                    />
                                </label>
                                <table className="admin-table">
                                    <thead>
                                        <tr>
                                            <th>Empresa</th>
                                            <th>NIT</th>
                                            <th>Contacto</th>
                                            <th>Estado</th>
                                            <th>Acciones</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {empresasFiltradas.map((empresa) => (
                                            <tr key={empresa.id_empresa}>
                                                <td>{empresa.nombre_empresa}</td>
                                                <td>{empresa.id_empresa}</td>
                                                <td>{empresa.contacto_empresa || "Sin contacto"}</td>
                                                <td>{empresa.estado || "ACTIVA"}</td>
                                                <td className="admin-actions">
                                                    <button
                                                        type="button"
                                                        className="admin-icon-button edit"
                                                        aria-label={`Editar ${empresa.nombre_empresa}`}
                                                        title="Editar empresa"
                                                        onClick={() => handleEditarEmpresa(empresa)}
                                                    >
                                                        <i className="bi bi-pencil-square" aria-hidden="true"></i>
                                                    </button>
                                                    <button
                                                        type="button"
                                                        className="admin-icon-button"
                                                        title={(empresa.estado || "ACTIVA") === "ACTIVA"
                                                            ? "Suspender empresa"
                                                            : "Reactivar empresa"}
                                                        onClick={() => cambiarEstadoEmpresa(
                                                            empresa,
                                                            (empresa.estado || "ACTIVA") === "ACTIVA"
                                                                ? "SUSPENDIDA"
                                                                : "ACTIVA"
                                                        )}
                                                    >
                                                        <i className="bi bi-pause-circle" aria-hidden="true"></i>
                                                    </button>
                                                    <button
                                                        type="button"
                                                        className="admin-icon-button delete"
                                                        aria-label={`Eliminar ${empresa.nombre_empresa}`}
                                                        title="Eliminar empresa"
                                                        onClick={() => handleEliminarEmpresa(empresa)}
                                                    >
                                                        <i className="bi bi-trash3" aria-hidden="true"></i>
                                                    </button>
                                                </td>
                                            </tr>
                                        ))}
                                        {empresasFiltradas.length === 0 && (
                                            <tr><td colSpan="5" className="admin-empty">No hay empresas que coincidan con la búsqueda.</td></tr>
                                        )}
                                    </tbody>
                                </table>
                                </>
                            ) : seccion === "eventos" ? (
                                <>
                                    <label className="admin-filter">
                                        Buscar evento, empresa, categoría o descripción
                                        <input
                                            type="search"
                                            value={filtroEventos}
                                            onChange={(event) => setFiltroEventos(event.target.value)}
                                            placeholder="Escribe para filtrar"
                                        />
                                    </label>
                                    <table className="admin-table">
                                        <thead>
                                            <tr>
                                                <th>Evento</th>
                                                <th>Empresa</th>
                                                <th>Categoría</th>
                                                <th>Descripción</th>
                                                <th>Estado</th>
                                            </tr>
                                        </thead>
                                        <tbody>
                                            {eventosFiltrados.map((evento) => (
                                                <tr key={evento.id_evento}>
                                                    <td>{evento.nombre_evento}</td>
                                                    <td>{evento.empresa_nombre}</td>
                                                    <td>{evento.categoria_nombre}</td>
                                                    <td>{evento.descripcion_evento || "Sin descripción"}</td>
                                                    <td><span className="admin-role">{evento.estado}</span></td>
                                                </tr>
                                            ))}
                                            {eventosFiltrados.length === 0 && (
                                                <tr><td colSpan="5" className="admin-empty">No hay eventos que coincidan con la búsqueda.</td></tr>
                                            )}
                                        </tbody>
                                    </table>
                                </>
                            ) : seccion === "categorias" ? (
                                <table className="admin-table">
                                    <thead>
                                        <tr>
                                            <th>Categoría</th>
                                            <th>Descripción</th>
                                            <th>Acciones</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {categorias.map((categoria) => (
                                            <tr key={categoria.id_categoria}>
                                                <td>{categoria.nombre_categoria}</td>
                                                <td>{categoria.descripcion_categoria || "Sin descripción"}</td>
                                                <td className="admin-actions">
                                                    <button
                                                        type="button"
                                                        className="admin-icon-button edit"
                                                        aria-label={`Editar ${categoria.nombre_categoria}`}
                                                        onClick={() => handleEditarCategoria(categoria)}
                                                    >
                                                        <i className="bi bi-pencil-square" aria-hidden="true"></i>
                                                    </button>
                                                    <button
                                                        type="button"
                                                        className="admin-icon-button delete"
                                                        aria-label={`Eliminar ${categoria.nombre_categoria}`}
                                                        onClick={() => handleEliminarCategoria(categoria)}
                                                    >
                                                        <i className="bi bi-trash3" aria-hidden="true"></i>
                                                    </button>
                                                </td>
                                            </tr>
                                        ))}
                                        {categorias.length === 0 && (
                                            <tr><td colSpan="3" className="admin-empty">No hay categorías registradas.</td></tr>
                                        )}
                                    </tbody>
                                </table>
                            ) : seccion === "auditoria" ? (
                                <>
                                    <label className="admin-filter">
                                        Buscar por acción o recurso
                                        <input
                                            type="search"
                                            value={filtroAuditoria}
                                            onChange={(event) => setFiltroAuditoria(event.target.value)}
                                            placeholder="Buscar actividad"
                                        />
                                    </label>
                                    <table className="admin-table">
                                        <thead>
                                            <tr>
                                                <th>Fecha</th>
                                                <th>Administrador</th>
                                                <th>Acción</th>
                                                <th>Recurso</th>
                                                <th>Detalle</th>
                                            </tr>
                                        </thead>
                                        <tbody>
                                            {auditoriaFiltrada.map((registro) => (
                                                <tr key={registro.id_auditoria}>
                                                    <td>{new Date(registro.fecha_hora).toLocaleString("es-CO")}</td>
                                                    <td>{registro.id_administrador}</td>
                                                    <td>{registro.accion}</td>
                                                    <td>{registro.recurso}</td>
                                                    <td>{registro.detalle || "—"}</td>
                                                </tr>
                                            ))}
                                            {auditoriaFiltrada.length === 0 && (
                                                <tr>
                                                    <td colSpan="5" className="admin-empty">
                                                        No hay registros que coincidan con la búsqueda.
                                                    </td>
                                                </tr>
                                            )}
                                        </tbody>
                                    </table>
                                    <h3>Alertas de seguridad</h3>
                                    <table className="admin-table">
                                        <thead>
                                            <tr>
                                                <th>Fecha</th>
                                                <th>Tipo</th>
                                                <th>Usuario</th>
                                                <th>Descripción</th>
                                            </tr>
                                        </thead>
                                        <tbody>
                                            {alertasSeguridad.map((alerta) => (
                                                <tr key={alerta.id_alerta}>
                                                    <td>{new Date(alerta.fecha_hora).toLocaleString("es-CO")}</td>
                                                    <td>{alerta.tipo}</td>
                                                    <td>{alerta.usuario || "—"}</td>
                                                    <td>{alerta.descripcion}</td>
                                                </tr>
                                            ))}
                                            {alertasSeguridad.length === 0 && (
                                                <tr>
                                                    <td colSpan="4" className="admin-empty">
                                                        No hay alertas registradas.
                                                    </td>
                                                </tr>
                                            )}
                                        </tbody>
                                    </table>
                                </>
                            ) : seccion === "permisos" ? (
                                <>
                                    <div className="admin-filter">
                                        <label>
                                            Rol
                                            <select
                                                value={nuevoPermisoRol}
                                                onChange={(evento) =>
                                                    setNuevoPermisoRol(evento.target.value)
                                                }
                                            >
                                                <option value="cliente">Cliente</option>
                                                <option value="empresa">Empresa</option>
                                            </select>
                                        </label>
                                        <label>
                                            Permiso
                                            <input
                                                value={nuevoPermisoCodigo}
                                                onChange={(evento) =>
                                                    setNuevoPermisoCodigo(evento.target.value)
                                                }
                                                placeholder="recurso:accion"
                                            />
                                        </label>
                                        <button type="button" onClick={crearPermiso}>
                                            Agregar permiso
                                        </button>
                                    </div>
                                    <table className="admin-table">
                                    <thead>
                                        <tr>
                                            <th>Rol</th>
                                            <th>Permiso</th>
                                            <th>Acción</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {permisos.map((permiso) => (
                                            <tr key={permiso.id_permiso}>
                                                <td><span className="admin-role">{permiso.rol}</span></td>
                                                <td>{permiso.codigo}</td>
                                                <td>
                                                    {permiso.rol !== "administrador" && (
                                                        <button
                                                            type="button"
                                                            className="admin-icon-button delete"
                                                            onClick={() =>
                                                                eliminarPermiso(permiso.id_permiso)
                                                            }
                                                        >
                                                            Eliminar
                                                        </button>
                                                    )}
                                                </td>
                                            </tr>
                                        ))}
                                        {permisos.length === 0 && (
                                            <tr>
                                                <td colSpan="3" className="admin-empty">
                                                    No hay permisos configurados.
                                                </td>
                                            </tr>
                                        )}
                                    </tbody>
                                    </table>
                                </>
                            ) : seccion === "suscripciones" ? (
                                <table className="admin-table">
                                    <thead>
                                        <tr>
                                            <th>Empresa</th>
                                            <th>Estado</th>
                                            <th>Vencimiento</th>
                                            <th>Precio mensual</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {suscripciones.map((suscripcion) => (
                                            <tr key={suscripcion.id_suscripcion}>
                                                <td>{suscripcion.id_empresa}</td>
                                                <td><span className="admin-role">{suscripcion.estado}</span></td>
                                                <td>{suscripcion.fecha_vencimiento || "Sin definir"}</td>
                                                <td>${Number(suscripcion.precio_mensual || 0).toLocaleString("es-CO")}</td>
                                            </tr>
                                        ))}
                                        {suscripciones.length === 0 && (
                                            <tr><td colSpan="4" className="admin-empty">No hay suscripciones registradas.</td></tr>
                                        )}
                                    </tbody>
                                </table>
                            ) : (
                                <div className="admin-moderation-content">
                                    <section className="admin-moderation-section">
                                        <div className="admin-moderation-heading">
                                            <div>
                                                <span className="admin-eyebrow">PORTAFOLIO EMPRESARIAL</span>
                                                <h3>Moderación de fotografías</h3>
                                            </div>
                                            <label className="admin-filter">
                                                Filtrar por estado
                                                <select
                                                    value={filtroModeracion}
                                                    onChange={(event) =>
                                                        setFiltroModeracion(event.target.value)
                                                    }
                                                >
                                                    <option value="TODOS">Todos</option>
                                                    <option value="PENDIENTE">Pendientes</option>
                                                    <option value="APROBADO">Aprobadas</option>
                                                    <option value="RECHAZADO">Rechazadas</option>
                                                </select>
                                            </label>
                                        </div>

                                        {muestrasFiltradas.length === 0 ? (
                                            <p className="admin-empty">
                                                No hay fotografías con este estado.
                                            </p>
                                        ) : (
                                            <div className="admin-moderation-grid">
                                                {muestrasFiltradas.map((muestra) => (
                                                    <article
                                                        className="admin-moderation-card"
                                                        key={`muestra-${muestra.id_muestra}`}
                                                    >
                                                        {muestra.url ? (
                                                            <AuthenticatedImage
                                                                className="admin-moderation-image"
                                                                url={muestra.url}
                                                                alt="Fotografía enviada para moderación"
                                                            />
                                                        ) : (
                                                            <div className="admin-moderation-image-placeholder">
                                                                Sin imagen disponible
                                                            </div>
                                                        )}
                                                        <div className="admin-moderation-details">
                                                            <div className="admin-moderation-title">
                                                                <h4>
                                                                    {muestra.servicio_nombre || "Servicio"}
                                                                    {muestra.evento_nombre && ` · ${muestra.evento_nombre}`}
                                                                </h4>
                                                                <span className={`admin-moderation-status ${(
                                                                    muestra.estado_moderacion || "PENDIENTE"
                                                                ).toLowerCase()}`}>
                                                                    {muestra.estado_moderacion || "PENDIENTE"}
                                                                </span>
                                                            </div>
                                                            <p>
                                                                <strong>Empresa:</strong>{" "}
                                                                {muestra.empresa_nombre || "No disponible"}
                                                            </p>
                                                            <p>
                                                                <strong>Descripción:</strong>{" "}
                                                                {muestra.descripcion_muestra || "Sin descripción"}
                                                            </p>
                                                            <p>
                                                                <strong>Fecha:</strong>{" "}
                                                                {muestra.creado_en
                                                                    ? new Date(muestra.creado_en).toLocaleString("es-CO")
                                                                    : "Fecha no disponible"}
                                                            </p>
                                                            {muestra.motivo_rechazo && (
                                                                <p className="admin-rejection-reason">
                                                                    <strong>Motivo del rechazo:</strong>{" "}
                                                                    {muestra.motivo_rechazo}
                                                                </p>
                                                            )}
                                                            <label className="admin-rejection-field">
                                                                Motivo (obligatorio al rechazar)
                                                                <textarea
                                                                    value={motivosRechazo[muestra.id_muestra] || ""}
                                                                    onChange={(event) =>
                                                                        setMotivosRechazo((actuales) => ({
                                                                            ...actuales,
                                                                            [muestra.id_muestra]: event.target.value
                                                                        }))
                                                                    }
                                                                    rows="2"
                                                                />
                                                            </label>
                                                            <div className="admin-moderation-actions">
                                                                <button
                                                                    type="button"
                                                                    className="admin-approve"
                                                                    disabled={muestraModerando === muestra.id_muestra}
                                                                    onClick={() => moderarMuestra(muestra, "APROBADO")}
                                                                >
                                                                    Aprobar
                                                                </button>
                                                                <button
                                                                    type="button"
                                                                    className="admin-reject"
                                                                    disabled={
                                                                        muestraModerando === muestra.id_muestra ||
                                                                        !(motivosRechazo[muestra.id_muestra] || "").trim()
                                                                    }
                                                                    onClick={() => moderarMuestra(muestra, "RECHAZADO")}
                                                                >
                                                                    Rechazar
                                                                </button>
                                                            </div>
                                                        </div>
                                                    </article>
                                                ))}
                                            </div>
                                        )}
                                    </section>

                                    <section className="admin-moderation-section">
                                        <div className="admin-moderation-heading">
                                            <div>
                                                <span className="admin-eyebrow">OPINIONES</span>
                                                <h3>Estado de reseñas</h3>
                                            </div>
                                            <label className="admin-filter">
                                                Filtrar por estado
                                                <select
                                                    value={filtroModeracion}
                                                    onChange={(event) =>
                                                        setFiltroModeracion(event.target.value)
                                                    }
                                                >
                                                    <option value="TODOS">Todos</option>
                                                    <option value="PENDIENTE">Pendientes</option>
                                                    <option value="APROBADO">Aprobadas</option>
                                                    <option value="RECHAZADO">Rechazadas</option>
                                                </select>
                                            </label>
                                        </div>
                                        <table className="admin-table">
                                            <thead>
                                                <tr>
                                                    <th>Empresa y servicio</th>
                                                    <th>Cliente</th>
                                                    <th>Reseña</th>
                                                    <th>Calificación</th>
                                                    <th>Estado</th>
                                                    <th>Acciones</th>
                                                </tr>
                                            </thead>
                                            <tbody>
                                                {resenasFiltradas.map((resena) => (
                                                    <tr key={`resena-${resena.id_resena}`}>
                                                        <td>
                                                            <strong>{resena.empresa_nombre}</strong>
                                                            <br />
                                                            {resena.servicio_nombre}
                                                        </td>
                                                        <td>{resena.cliente_nombre}</td>
                                                        <td>{resena.descripcion_resena}</td>
                                                        <td>{resena.calificacion}/5</td>
                                                        <td>{resena.estado_moderacion || "PENDIENTE"}</td>
                                                        <td className="admin-actions">
                                                            <button
                                                                type="button"
                                                                className="admin-approve"
                                                                onClick={() => moderarResena(resena, "APROBADO")}
                                                            >
                                                                Aprobar
                                                            </button>
                                                            <button
                                                                type="button"
                                                                className="admin-reject"
                                                                onClick={() => moderarResena(resena, "RECHAZADO")}
                                                            >
                                                                Rechazar
                                                            </button>
                                                            <button
                                                                type="button"
                                                                className="admin-icon-button delete"
                                                                aria-label={`Eliminar reseña ${resena.id_resena}`}
                                                                onClick={() => eliminarResenaModeracion(resena)}
                                                            >
                                                                <i className="bi bi-trash3" aria-hidden="true"></i>
                                                            </button>
                                                        </td>
                                                    </tr>
                                                ))}
                                                {resenasFiltradas.length === 0 && (
                                                    <tr>
                                                        <td colSpan="6" className="admin-empty">
                                                            No hay reseñas con este estado.
                                                        </td>
                                                    </tr>
                                                )}
                                            </tbody>
                                        </table>
                                    </section>
                                </div>
                            )}
                        </div>
                    )}
                </section>
            </div>

            {usuarioEditando && (
                <div className="admin-modal-backdrop" onMouseDown={(event) => {
                    if (event.target === event.currentTarget && !guardando) {
                        setUsuarioEditando(null);
                    }
                }}>
                    <section
                        className="admin-modal"
                        role="dialog"
                        aria-modal="true"
                        aria-labelledby="admin-edit-title"
                    >
                        <button
                            type="button"
                            className="admin-modal-close"
                            aria-label="Cerrar"
                            onClick={() => setUsuarioEditando(null)}
                            disabled={guardando}
                        >
                            <i className="bi bi-x-lg" aria-hidden="true"></i>
                        </button>
                        <span className="admin-eyebrow">CUENTA DE USUARIO</span>
                        <h2 id="admin-edit-title">Editar usuario</h2>
                        {errorEdicion && (
                            <p className="admin-modal-error" role="alert">
                                {errorEdicion}
                            </p>
                        )}
                        <form onSubmit={handleGuardarUsuario}>
                            <label>
                                Nombre
                                <input
                                    required
                                    maxLength="100"
                                    value={usuarioEditando.nombre_usuario}
                                    onChange={(event) => setUsuarioEditando({
                                        ...usuarioEditando,
                                        nombre_usuario: event.target.value
                                    })}
                                />
                            </label>
                            <label>
                                Apellido
                                <input
                                    required
                                    maxLength="100"
                                    value={usuarioEditando.apellido_usuario}
                                    onChange={(event) => setUsuarioEditando({
                                        ...usuarioEditando,
                                        apellido_usuario: event.target.value
                                    })}
                                />
                            </label>
                            <label>
                                Teléfono
                                <input
                                    required
                                    maxLength="30"
                                    value={usuarioEditando.telefono_usuario}
                                    onChange={(event) => setUsuarioEditando({
                                        ...usuarioEditando,
                                        telefono_usuario: event.target.value
                                    })}
                                />
                            </label>
                            <label>
                                Correo
                                <input value={usuarioEditando.correo_usuario} disabled />
                            </label>
                            <div className="admin-modal-actions">
                                <button
                                    type="button"
                                    className="admin-cancel"
                                    onClick={() => setUsuarioEditando(null)}
                                    disabled={guardando}
                                >
                                    Cancelar
                                </button>
                                <button type="submit" className="admin-save" disabled={guardando}>
                                    {guardando ? "Guardando..." : "Guardar cambios"}
                                </button>
                            </div>
                        </form>
                    </section>
                </div>
            )}
        </main>
    );
}

export default AdminPage;
