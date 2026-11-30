import { useEffect, useState } from "react";

import api from "../services/api";

const DIAS_SEMANA = ["L", "M", "X", "J", "V", "S", "D"];

function fechaLocal(fecha) {
    const anio = fecha.getFullYear();
    const mes = String(fecha.getMonth() + 1).padStart(2, "0");
    const dia = String(fecha.getDate()).padStart(2, "0");
    return `${anio}-${mes}-${dia}`;
}

function CalendarioDisponibilidad({
    serviceIds = [],
    selectedDate,
    onDateChange
}) {
    const claveServicios = [...new Set(
        serviceIds.map(Number).filter(Number.isInteger)
    )].sort((a, b) => a - b).join(",");
    const idsServicio = claveServicios
        ? claveServicios.split(",").map(Number)
        : [];
    const hoy = new Date();
    const [mesVisible, setMesVisible] = useState(
        () => new Date(hoy.getFullYear(), hoy.getMonth(), 1)
    );
    const [fechasOcupadas, setFechasOcupadas] = useState(new Set());
    const [cargando, setCargando] = useState(false);
    const [error, setError] = useState("");

    useEffect(() => {
        if (!selectedDate) {
            return;
        }
        const [anio, mes] = selectedDate.split("-").map(Number);
        setMesVisible(new Date(anio, mes - 1, 1));
    }, [selectedDate]);

    useEffect(() => {
        let activa = true;
        if (idsServicio.length === 0) {
            setFechasOcupadas(new Set());
            setError("");
            setCargando(false);
            return undefined;
        }

        const parametros = new URLSearchParams();
        idsServicio.forEach((idServicio) => {
            parametros.append("id_servicio", String(idServicio));
        });

        setFechasOcupadas(new Set());
        setCargando(true);
        setError("");
        api.get(`/reservas/fechas-ocupadas?${parametros.toString()}`)
            .then((respuesta) => {
                if (!activa) {
                    return;
                }
                setFechasOcupadas(new Set(
                    respuesta.data.map((item) =>
                        `${item.id_servicio}:${item.fecha}`
                    )
                ));
            })
            .catch((errorCarga) => {
                if (activa) {
                    setError(
                        errorCarga.response?.data?.detail ||
                        "No se pudieron consultar las fechas reservadas."
                    );
                }
            })
            .finally(() => {
                if (activa) {
                    setCargando(false);
                }
            });

        return () => {
            activa = false;
        };
    }, [claveServicios]);

    const diasDelMes = new Date(
        mesVisible.getFullYear(),
        mesVisible.getMonth() + 1,
        0
    ).getDate();
    const primerDia = (new Date(
        mesVisible.getFullYear(),
        mesVisible.getMonth(),
        1
    ).getDay() + 6) % 7;
    const celdas = [
        ...Array(primerDia).fill(null),
        ...Array.from({ length: diasDelMes }, (_valor, indice) => indice + 1)
    ];
    const mesActual = new Date(hoy.getFullYear(), hoy.getMonth(), 1);
    const mesAnteriorDisponible = mesVisible > mesActual;
    const nombreMes = mesVisible.toLocaleDateString("es-CO", {
        month: "long",
        year: "numeric"
    });

    const fechaDia = (dia) => fechaLocal(new Date(
        mesVisible.getFullYear(),
        mesVisible.getMonth(),
        dia
    ));

    const estaOcupado = (dia) => idsServicio.some((idServicio) =>
        fechasOcupadas.has(`${idServicio}:${fechaDia(dia)}`)
    );

    const fechaSeleccionadaOcupada = Boolean(
        selectedDate && idsServicio.some((idServicio) =>
            fechasOcupadas.has(`${idServicio}:${selectedDate}`)
        )
    );

    useEffect(() => {
        if (!selectedDate || cargando || idsServicio.length === 0) {
            return;
        }
        if (fechaSeleccionadaOcupada) {
            onDateChange("");
        }
    }, [
        claveServicios,
        cargando,
        fechaSeleccionadaOcupada,
        selectedDate,
        onDateChange
    ]);

    if (idsServicio.length === 0) {
        return (
            <p className="calendar-help">
                Agrega un servicio para consultar sus fechas disponibles.
            </p>
        );
    }

    return (
        <div className="calendar-picker">
            <p className="calendar-help">
                Las fechas con solicitudes pendientes o reservas aceptadas se
                deshabilitan para cada servicio seleccionado.
            </p>
            <div className="calendar-heading">
                <button
                    type="button"
                    aria-label="Mes anterior"
                    disabled={!mesAnteriorDisponible || cargando}
                    onClick={() => setMesVisible((actual) =>
                        new Date(actual.getFullYear(), actual.getMonth() - 1, 1)
                    )}
                >
                    ‹
                </button>
                <strong>{nombreMes}</strong>
                <button
                    type="button"
                    aria-label="Mes siguiente"
                    disabled={cargando}
                    onClick={() => setMesVisible((actual) =>
                        new Date(actual.getFullYear(), actual.getMonth() + 1, 1)
                    )}
                >
                    ›
                </button>
            </div>
            <div className="calendar-grid" role="grid" aria-label="Fechas disponibles">
                {DIAS_SEMANA.map((dia, indice) => (
                    <span
                        key={`${dia}-${indice}`}
                        className="calendar-weekday"
                        aria-hidden="true"
                    >
                        {dia}
                    </span>
                ))}
                {celdas.map((dia, indice) => {
                    if (!dia) {
                        return <span key={`vacio-${indice}`} aria-hidden="true" />;
                    }
                    const fecha = fechaDia(dia);
                    const ocupado = estaOcupado(dia);
                    const anteriorAHoy = fecha <= fechaLocal(hoy);
                    return (
                        <button
                            key={fecha}
                            type="button"
                            role="gridcell"
                            aria-label={`${dia} de ${nombreMes}${ocupado ? ", no disponible" : ""}`}
                            aria-pressed={selectedDate === fecha}
                            className={[
                                "calendar-day",
                                selectedDate === fecha ? "selected" : "",
                                ocupado ? "occupied" : ""
                            ].filter(Boolean).join(" ")}
                            disabled={anteriorAHoy || ocupado || cargando}
                            onClick={() => onDateChange(fecha)}
                        >
                            {dia}
                        </button>
                    );
                })}
            </div>
            {cargando && (
                <p className="calendar-status" role="status">
                    Consultando disponibilidad...
                </p>
            )}
            {error && <p className="calendar-error" role="alert">{error}</p>}
            {selectedDate && (
                <p className="calendar-selected">
                    Fecha elegida:{" "}
                    <strong>
                        {new Date(`${selectedDate}T12:00:00`).toLocaleDateString("es-CO")}
                    </strong>
                </p>
            )}
        </div>
    );
}

export default CalendarioDisponibilidad;
