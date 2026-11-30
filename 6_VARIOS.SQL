-- Consultas opcionales de diagnostico. Todas son de solo lectura.

SELECT
    current_database() AS base_de_datos,
    current_user AS usuario_conectado,
    CURRENT_TIMESTAMP AS fecha_hora;

SELECT
    schemaname AS esquema,
    relname AS tabla,
    n_live_tup AS filas_estimadas
FROM pg_stat_user_tables
WHERE schemaname = current_schema()
ORDER BY relname;

SELECT
    e.nombre_empresa,
    c.nombre_ciudad,
    COUNT(DISTINCT s.id_servicio) AS servicios,
    COUNT(DISTINCT r.id_reserva) AS reservas
FROM empresa AS e
JOIN ciudad AS c ON c.id_ciudad = e.id_ciudad
LEFT JOIN servicio AS s ON s.id_empresa = e.id_empresa
LEFT JOIN reserva AS r ON r.id_servicio = s.id_servicio
GROUP BY e.id_empresa, e.nombre_empresa, c.nombre_ciudad
ORDER BY e.nombre_empresa;
