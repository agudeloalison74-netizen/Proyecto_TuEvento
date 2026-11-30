import api from "./api";

// Registro público de una cuenta empresarial y su empresa en una sola operación.
export const registrarEmpresa = async (datosEmpresa) => {
    const response = await api.post(
        "/empresas/registro",
        datosEmpresa
    );

    return response.data;
};

// Obtener todas las empresas
export const obtenerEmpresas = async () => {
    const response = await api.get(
        "/empresas/"
    );

    return response.data;
};

// Obtener una empresa por NIT
export const obtenerEmpresa = async (idEmpresa) => {
    const response = await api.get(
        `/empresas/${idEmpresa}`
    );

    return response.data;
};