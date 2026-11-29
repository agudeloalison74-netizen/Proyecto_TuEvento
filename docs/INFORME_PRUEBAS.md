# Informe de pruebas

## Resultados reales

- Pytest: 82 pruebas aprobadas, 0 fallos.
- Cobertura: 80 % sobre `backend/app`.
- Frontend: `npm run build` aprobado; Vite transformó 138 módulos.
- Flake8: `backend/app --max-line-length=100` sin errores.
- Bandit: 0 hallazgos Medios/Altos; 1 hallazgo Bajo por el literal OAuth `bearer`.
- Radon: todos los módulos mantienen calificación A o B en mantenimiento.
- Complejidad: algunos controladores/rutas tienen complejidad B, sin hallazgos C salvo
  `crear_reservas_evento`; no se encontró una calificación inferior a B en el resultado
  requerido.

## No ejecutado

- Locust 50 y 100 usuarios: no se dejó un servidor PostgreSQL de carga disponible
  durante la validación.
- Lighthouse: no se ejecutó porque requiere un entorno navegador disponible y una
  medición reproducible de la aplicación desplegada.
- Reconstrucción completa de la base SQL consolidada y setup nuevo: pendiente de
  validación porque no hay PostgreSQL local/configurado en esta sesión.
