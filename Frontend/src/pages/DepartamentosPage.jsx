import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import api from "../services/api";
import "../styles/gestion.css";


function DepartamentosPage() {

    const navigate = useNavigate();

    const autenticado =
        localStorage.getItem("usuarioAutenticado") === "true";

    useEffect(() => {
        if (!autenticado) {
            navigate("/login");
        }
    }, [autenticado, navigate]);

    const [departamentos, setDepartamentos] = useState([]);
    const [ciudades, setCiudades] = useState([]);
    const [cargando, setCargando] = useState(true);
    const [error, setError] = useState("");

    const [nombreDepartamento, setNombreDepartamento] = useState("");
    const [nombreCiudad, setNombreCiudad] = useState("");
    const [idDepartamentoCiudad, setIdDepartamentoCiudad] = useState("");
    const [enviando, setEnviando] = useState(false);

    useEffect(() => {
        cargarDepartamentos();
    }, []);

    const cargarDepartamentos = async () => {
        try {
            setCargando(true);
            setError("");

            const [respuestaDepartamentos, respuestaCiudades] = await Promise.all([
                api.get("/departamentos/"),
                api.get("/ciudades/")
            ]);
            setDepartamentos(respuestaDepartamentos.data);
            setCiudades(respuestaCiudades.data);

        } catch (err) {
            console.error("Error al cargar departamentos:", err);
            setError("No se pudieron cargar los departamentos.");

        } finally {
            setCargando(false);
        }
    };

    const handleSubmit = async (e) => {
        e.preventDefault();

        if (!nombreDepartamento.trim()) {
            alert("El nombre del departamento es obligatorio.");
            return;
        }

        try {
            setEnviando(true);

            await api.post("/departamentos/", {
                nombre_departamento: nombreDepartamento,
            });

            setNombreDepartamento("");

            await cargarDepartamentos();

        } catch (err) {
            console.error("Error al registrar departamento:", err);

            if (err.response?.data?.detail) {
                alert(err.response.data.detail);
            } else {
                alert("No se pudo registrar el departamento.");
            }

        } finally {
            setEnviando(false);
        }
    };

    const registrarCiudad = async (evento) => {
        evento.preventDefault();
        try {
            setEnviando(true);
            setError("");
            await api.post("/ciudades/", {
                nombre_ciudad: nombreCiudad,
                id_departamento: Number(idDepartamentoCiudad)
            });
            setNombreCiudad("");
            setIdDepartamentoCiudad("");
            await cargarDepartamentos();
        } catch (errorRegistro) {
            setError(
                errorRegistro.response?.data?.detail ||
                "No se pudo registrar la ciudad."
            );
        } finally {
            setEnviando(false);
        }
    };

    const eliminarDepartamento = async (departamento) => {
        if (!window.confirm(
            `¿Eliminar el departamento ${departamento.nombre_departamento} y sus ciudades?`
        )) return;
        try {
            await api.delete(`/departamentos/${departamento.id_departamento}`);
            await cargarDepartamentos();
        } catch (errorEliminar) {
            setError(
                errorEliminar.response?.data?.detail ||
                "No se pudo eliminar el departamento."
            );
        }
    };

    const eliminarCiudad = async (ciudad) => {
        if (!window.confirm(`¿Eliminar la ciudad ${ciudad.nombre_ciudad}?`)) {
            return;
        }
        try {
            await api.delete(`/ciudades/${ciudad.id_ciudad}`);
            setCiudades((actuales) =>
                actuales.filter((item) => item.id_ciudad !== ciudad.id_ciudad)
            );
        } catch (errorEliminar) {
            setError(
                errorEliminar.response?.data?.detail ||
                "No se pudo eliminar la ciudad."
            );
        }
    };

    if (!autenticado) {
        return null;
    }

    return (
        <div className="gestion-page">
            <div className="container">

                <Link to="/" className="gestion-back">
                    <i className="bi bi-arrow-left"></i> Volver al inicio
                </Link>

                <div className="gestion-header">
                    <span className="gestion-eyebrow">GESTIÓN DE UBICACIONES</span>
                    <h1>
                        <span className="gestion-header-icon">
                            <i className="bi bi-map-fill"></i>
                        </span>
                        Departamentos
                    </h1>
                    <p>
                        Registra los departamentos donde TuEvento tiene
                        presencia y consulta los que ya están dados de alta.
                    </p>
                </div>

                <div className="gestion-grid">

                    <div className="gestion-card">
                        <div className="gestion-card-title">
                            <span className="icono"><i className="bi bi-plus-lg"></i></span>
                            <h3>Registrar departamento</h3>
                        </div>

                        <form onSubmit={handleSubmit}>

                            <div className="gestion-field">
                                <label>Nombre</label>
                                <input
                                    type="text"
                                    value={nombreDepartamento}
                                    onChange={(e) => setNombreDepartamento(e.target.value)}
                                    placeholder="Ej: Cundinamarca"
                                    required
                                />
                            </div>

                            <button
                                type="submit"
                                className="gestion-btn-submit"
                                disabled={enviando}
                            >
                                {enviando ? "Guardando..." : "Registrar departamento"}
                            </button>

                        </form>
                    </div>

                    <div className="gestion-card">
                        <div className="gestion-card-title">
                            <span className="icono"><i className="bi bi-plus-lg"></i></span>
                            <h3>Registrar ciudad</h3>
                        </div>
                        <form onSubmit={registrarCiudad}>
                            <div className="gestion-field">
                                <label htmlFor="nombre-ciudad">Nombre</label>
                                <input
                                    id="nombre-ciudad"
                                    type="text"
                                    value={nombreCiudad}
                                    onChange={(evento) => setNombreCiudad(evento.target.value)}
                                    required
                                />
                            </div>
                            <div className="gestion-field">
                                <label htmlFor="departamento-ciudad">Departamento</label>
                                <select
                                    id="departamento-ciudad"
                                    value={idDepartamentoCiudad}
                                    onChange={(evento) => setIdDepartamentoCiudad(evento.target.value)}
                                    required
                                >
                                    <option value="">Selecciona un departamento</option>
                                    {departamentos.map((departamento) => (
                                        <option
                                            key={departamento.id_departamento}
                                            value={departamento.id_departamento}
                                        >
                                            {departamento.nombre_departamento}
                                        </option>
                                    ))}
                                </select>
                            </div>
                            <button
                                type="submit"
                                className="gestion-btn-submit"
                                disabled={enviando || departamentos.length === 0}
                            >
                                {enviando ? "Guardando..." : "Registrar ciudad"}
                            </button>
                        </form>
                    </div>

                    <div className="gestion-card">
                        <div className="gestion-list-header">
                            <div className="gestion-card-title" style={{ marginBottom: 0 }}>
                                <span className="icono"><i className="bi bi-list-ul"></i></span>
                                <h3>Departamentos registrados</h3>
                            </div>

                            {!cargando && !error && (
                                <span className="gestion-count">
                                    {departamentos.length}
                                </span>
                            )}
                        </div>

                        {cargando && (
                            <div className="gestion-estado">
                                <div className="gestion-spinner"></div>
                                <p>Cargando departamentos...</p>
                            </div>
                        )}

                        {!cargando && error && (
                            <div className="gestion-estado gestion-estado-error">
                                <div className="gestion-estado-icono">
                                    <i className="bi bi-exclamation-triangle"></i>
                                </div>
                                <p>{error}</p>
                            </div>
                        )}

                        {!cargando && !error && departamentos.length === 0 && (
                            <div className="gestion-estado">
                                <div className="gestion-estado-icono">
                                    <i className="bi bi-inbox"></i>
                                </div>
                                <p>Todavía no hay departamentos registrados.</p>
                            </div>
                        )}

                        {!cargando && !error && departamentos.length > 0 && (
                            <div className="gestion-table-wrapper">
                                <table className="gestion-table">
                                    <thead>
                                        <tr>
                                            <th>ID</th>
                                            <th>Nombre</th>
                                            <th>Acciones</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {departamentos.map((departamento) => (
                                            <tr key={departamento.id_departamento}>
                                                <td>
                                                    <span className="gestion-id-badge">
                                                        {departamento.id_departamento}
                                                    </span>
                                                </td>
                                                <td>{departamento.nombre_departamento}</td>
                                                <td>
                                                    <button
                                                        type="button"
                                                        className="gestion-btn-submit"
                                                        onClick={() => eliminarDepartamento(departamento)}
                                                    >
                                                        Eliminar
                                                    </button>
                                                </td>
                                            </tr>
                                        ))}
                                    </tbody>
                                </table>
                            </div>
                        )}
                    </div>

                    <div className="gestion-card">
                        <div className="gestion-list-header">
                            <div className="gestion-card-title" style={{ marginBottom: 0 }}>
                                <span className="icono"><i className="bi bi-list-ul"></i></span>
                                <h3>Ciudades registradas</h3>
                            </div>
                            {!cargando && !error && (
                                <span className="gestion-count">{ciudades.length}</span>
                            )}
                        </div>
                        {!cargando && !error && ciudades.length === 0 ? (
                            <div className="gestion-estado">
                                <p>Todavía no hay ciudades registradas.</p>
                            </div>
                        ) : (
                            !cargando && !error && (
                                <div className="gestion-table-wrapper">
                                    <table className="gestion-table">
                                        <thead>
                                            <tr>
                                                <th>Ciudad</th>
                                                <th>Departamento</th>
                                                <th>Acciones</th>
                                            </tr>
                                        </thead>
                                        <tbody>
                                            {ciudades.map((ciudad) => (
                                                <tr key={ciudad.id_ciudad}>
                                                    <td>{ciudad.nombre_ciudad}</td>
                                                    <td>
                                                        {departamentos.find(
                                                            (item) => item.id_departamento === ciudad.id_departamento
                                                        )?.nombre_departamento || "No disponible"}
                                                    </td>
                                                    <td>
                                                        <button
                                                            type="button"
                                                            className="gestion-btn-submit"
                                                            onClick={() => eliminarCiudad(ciudad)}
                                                        >
                                                            Eliminar
                                                        </button>
                                                    </td>
                                                </tr>
                                            ))}
                                        </tbody>
                                    </table>
                                </div>
                            )
                        )}
                    </div>

                </div>
            </div>
        </div>
    );
}

export default DepartamentosPage;
