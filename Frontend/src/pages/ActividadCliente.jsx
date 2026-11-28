import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import api from "../services/api";
import "../styles/actividad.css";

function ActividadCliente() {
    const [notificaciones, setNotificaciones] = useState([]);
    const [mensajes, setMensajes] = useState([]);
    const [cargando, setCargando] = useState(true);
    const [error, setError] = useState("");
    const [destinatario, setDestinatario] = useState("");
    const [idEmpresa, setIdEmpresa] = useState("");
    const [contenido, setContenido] = useState("");

    useEffect(() => {
        let activa = true;

        const cargarActividad = async () => {
            try {
                const [respuestaNotificaciones, respuestaMensajes] =
                    await Promise.all([
                        api.get("/notificaciones/"),
                        api.get("/mensajes/")
                    ]);
                if (activa) {
                    setNotificaciones(respuestaNotificaciones.data);
                    setMensajes(respuestaMensajes.data);
                }
            } catch (errorCarga) {
                if (activa) {
                    setError(
                        errorCarga.response?.data?.detail ||
                        "No se pudo cargar tu actividad."
                    );
                }
            } finally {
                if (activa) setCargando(false);
            }
        };

        cargarActividad();
        const intervalo = window.setInterval(cargarActividad, 15000);

        return () => {
            activa = false;
            window.clearInterval(intervalo);
        };
    }, []);

    const marcarLeida = async (idNotificacion) => {
        try {
            await api.patch(
                `/notificaciones/${idNotificacion}/leer`
            );
            setNotificaciones((actuales) =>
                actuales.map((item) =>
                    item.id_notificacion === idNotificacion
                        ? { ...item, leida: true }
                        : item
                )
            );
        } catch (errorLectura) {
            setError(
                errorLectura.response?.data?.detail ||
                "No se pudo actualizar la notificación."
            );
        }
    };

    const enviarMensaje = async (evento) => {
        evento.preventDefault();
        setError("");
        try {
            const respuesta = await api.post("/mensajes/", {
                id_empresa: idEmpresa || undefined,
                id_destinatario: destinatario
                    ? Number(destinatario)
                    : undefined,
                contenido
            });
            setMensajes((actuales) => [...actuales, respuesta.data]);
            setContenido("");
        } catch (errorEnvio) {
            setError(
                errorEnvio.response?.data?.detail ||
                "No se pudo enviar el mensaje."
            );
        }
    };

    return (
        <main className="actividad-page">
            <header className="actividad-topbar">
                <Link className="actividad-brand" to="/">
                    Tu<span>Evento</span>
                </Link>
                <Link className="actividad-back" to="/perfil">
                    Volver al perfil
                </Link>
            </header>

            <div className="actividad-content">
                <span className="actividad-eyebrow">TU ACTIVIDAD</span>
                <h1>Notificaciones y mensajes</h1>

                {cargando && <p>Cargando actividad...</p>}
                {error && <p className="actividad-alert" role="alert">{error}</p>}

                {!cargando && (
                    <>
                        <section>
                            <h2>Notificaciones</h2>
                            {notificaciones.length === 0 ? (
                                <p className="actividad-feedback">No tienes notificaciones.</p>
                            ) : (
                                notificaciones.map((notificacion) => (
                                    <article
                                        className="actividad-card"
                                        key={notificacion.id_notificacion}
                                    >
                                        <h3>{notificacion.titulo}</h3>
                                        <p>{notificacion.mensaje}</p>
                                        {!notificacion.leida && (
                                            <button
                                                type="button"
                                                className="actividad-button"
                                                onClick={() =>
                                                    marcarLeida(notificacion.id_notificacion)
                                                }
                                            >
                                                Marcar como leída
                                            </button>
                                        )}
                                    </article>
                                ))
                            )}
                        </section>

                        <section>
                            <h2>Mensajes</h2>
                            <form onSubmit={enviarMensaje} className="actividad-reply-form">
                                <label className="actividad-label" htmlFor="empresa-mensaje">
                                    NIT de la empresa
                                </label>
                                <input
                                    id="empresa-mensaje"
                                    className="actividad-input"
                                    value={idEmpresa}
                                    onChange={(evento) =>
                                        setIdEmpresa(evento.target.value)
                                    }
                                    placeholder="Ej. 900123456"
                                />
                                <label className="actividad-label" htmlFor="destinatario">
                                    ID de usuario destinatario (opcional)
                                </label>
                                <input
                                    id="destinatario"
                                    className="actividad-input"
                                    type="number"
                                    min="1"
                                    value={destinatario}
                                    onChange={(evento) => setDestinatario(evento.target.value)}
                                />
                                <label className="actividad-label" htmlFor="mensaje">
                                    Mensaje
                                </label>
                                <textarea
                                    id="mensaje"
                                    className="actividad-input"
                                    rows="3"
                                    maxLength="2000"
                                    value={contenido}
                                    onChange={(evento) => setContenido(evento.target.value)}
                                    required
                                />
                                <button type="submit" className="actividad-button">
                                    Enviar mensaje
                                </button>
                            </form>
                            {mensajes.length === 0 ? (
                                <p className="actividad-feedback">No tienes conversaciones.</p>
                            ) : (
                                mensajes.map((mensaje) => (
                                    <article
                                        className="actividad-card"
                                        key={mensaje.id_mensaje}
                                    >
                                        <p>{mensaje.contenido}</p>
                                        <small>
                                            {new Date(mensaje.creado_en).toLocaleString("es-CO")}
                                        </small>
                                    </article>
                                ))
                            )}
                        </section>
                    </>
                )}
            </div>
        </main>
    );
}

export default ActividadCliente;
