SELECT 'departamento' AS tabla, COUNT(*) AS registros FROM departamento
UNION ALL
SELECT 'ciudad', COUNT(*) FROM ciudad
UNION ALL
SELECT 'usuario', COUNT(*) FROM usuario
UNION ALL
SELECT 'empresa', COUNT(*) FROM empresa
UNION ALL
SELECT 'categoria', COUNT(*) FROM categoria
UNION ALL
SELECT 'evento', COUNT(*) FROM evento
UNION ALL
SELECT 'servicio', COUNT(*) FROM servicio
UNION ALL
SELECT 'disponibilidad', COUNT(*) FROM disponibilidad
UNION ALL
SELECT 'reserva', COUNT(*) FROM reserva
UNION ALL
SELECT 'resena', COUNT(*) FROM resena
ORDER BY tabla;

SELECT
    e.id_empresa,
    e.nombre_empresa,
    e.estado,
    e.aprobada,
    COUNT(DISTINCT s.id_servicio) AS total_servicios
FROM empresa AS e
LEFT JOIN servicio AS s ON s.id_empresa = e.id_empresa
GROUP BY e.id_empresa, e.nombre_empresa, e.estado, e.aprobada
ORDER BY e.nombre_empresa;

SELECT
    correo_usuario,
    rol,
    estado
FROM usuario
WHERE correo_usuario IN (
    'admin.demo@example.com',
    'cliente.demo@example.com',
    'empresa.demo@example.com',
    'eventos.demo@example.com'
)
ORDER BY correo_usuario;