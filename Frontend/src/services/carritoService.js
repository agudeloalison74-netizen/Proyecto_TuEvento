export function guardarEventoSeleccionado(evento) {
    let serviciosActuales = [];
    try {
        serviciosActuales = JSON.parse(
            localStorage.getItem("serviciosSeleccionados") || "[]"
        );
    } catch {
        throw new Error("No se pudo leer el carrito de servicios.");
    }

    if (!Array.isArray(serviciosActuales)) {
        throw new Error("El carrito de servicios tiene un formato no válido.");
    }

    const serviciosDelEvento = (evento.servicios || []).map((servicio) => ({
        ...servicio,
        id_evento: evento.id_evento,
        nombre_evento: evento.nombre_evento,
        nombre_empresa: evento.nombre_empresa
    }));
    const serviciosManuales = serviciosActuales.filter(
        (servicio) => !servicio.id_evento
    );
    const serviciosPorId = new Map(
        serviciosManuales.map((servicio) => [servicio.id_servicio, servicio])
    );
    serviciosDelEvento.forEach((servicio) => {
        serviciosPorId.set(servicio.id_servicio, {
            ...serviciosPorId.get(servicio.id_servicio),
            ...servicio
        });
    });
    const serviciosUnicos = [...serviciosPorId.values()];

    localStorage.setItem(
        "serviciosSeleccionados",
        JSON.stringify(serviciosUnicos)
    );
    localStorage.setItem(
        "eventoSeleccionado",
        JSON.stringify({
            id_evento: evento.id_evento,
            nombre_evento: evento.nombre_evento,
            nombre_empresa: evento.nombre_empresa
        })
    );
    localStorage.removeItem("servicioPendiente");
}

export function procesarEventoPendiente() {
    const eventoPendiente = localStorage.getItem("eventoPendiente");
    if (!eventoPendiente) {
        return false;
    }

    let evento;
    try {
        evento = JSON.parse(eventoPendiente);
    } catch {
        throw new Error("El evento pendiente tiene un formato no válido.");
    }

    if (
        !evento?.id_evento ||
        !Array.isArray(evento.servicios) ||
        evento.servicios.length === 0
    ) {
        throw new Error("El evento pendiente no contiene servicios disponibles.");
    }

    guardarEventoSeleccionado(evento);
    localStorage.removeItem("eventoPendiente");
    return true;
}
