import axios from "axios";

export const obtenerTokenSesion = () => {
    const token = localStorage.getItem("token");
    return token?.trim() || null;
};

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

const api = axios.create({
    baseURL: `${API_URL.replace(/\/$/, "")}/api/v1`,
    headers: {
        "Content-Type": "application/json",
    },
});

// =========================================================
// INTERCEPTOR: ADJUNTAR TOKEN JWT SI EXISTE
// =========================================================
api.interceptors.request.use((config) => {
    if (config.skipAuth) {
        delete config.headers.Authorization;
        delete config.headers.authorization;
        return config;
    }

    const token = obtenerTokenSesion();

    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }

    return config;
});

api.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.response?.status === 401) {
            [
                "token",
                "usuario",
                "usuarioAutenticado",
                "tipoUsuario",
                "reservaPendiente",
                "reservaTemporal"
            ].forEach((clave) => localStorage.removeItem(clave));
            window.location.replace("/login");
        }
        return Promise.reject(error);
    }
);

export default api;