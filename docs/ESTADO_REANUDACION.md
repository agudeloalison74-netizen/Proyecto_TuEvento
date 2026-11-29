# Estado de reanudación

## Fase R

- Rama: `cierre-final`, seguimiento remoto existente y copia `respaldo-main`.
- Working tree limpio al inicio.
- Estado de dependencias: faltaban pytest-cov y binarios de Vite; se restauraron npm
  y las herramientas backend requeridas.
- Prueba inicial: 76/79 aprobadas, cobertura 79 %.
- Prueba corregida: 79/79 aprobadas, cobertura 80 %, build frontend exitoso.
- Cachés y artefactos locales siguen fuera del control de versiones.

## Fase 0

HECHO. Se creó `docs/LINEA_BASE.md` y se registró el resultado inicial/corregido.

## Fase 1

HECHO. `.gitignore` cubre `.env`, entornos, caches, uploads y respaldos. La limpieza
histórica ya está documentada en `docs/LIMPIEZA.md`.

## Fase 2

| Punto | Estado | Evidencia |
| --- | --- | --- |
| 1. Registro con rol libre | HECHO | `RegistroRequest` usa `Literal`; el controlador fuerza `"cliente"`. |
| 2. Endpoints protegidos | HECHO | Dependencias `get_current_user`, `get_admin_user` y comprobaciones de propiedad. |
| 3. SECRET_KEY | HECHO | `.env.example` sin secreto real y validación mínima de 32 caracteres. |
| 4. Texto plano | HECHO | `verify_password` solo acepta bcrypt; existe script de migración a costo 12. |
| 5. Cobertura | HECHO | `pytest --cov=app`: 80 %, 79 pruebas aprobadas. |
| 6. Respaldos | PARCIAL | Scripts backup/restore creados; restaura temporal pendiente de PostgreSQL local. |

## Fases 3 y 4

- Rutas protegidas por rol y interceptor 401 implementados en el frontend.
- Validaciones futuras y cantidad positiva agregadas al esquema de reservas.
- Catálogos: nombres no vacíos, PUT y unicidad implementados.
- Reseñas: filtros backend por puntuación, servicio, fecha y respuesta.
- Empresas públicas: filtro por estado activo y aprobación.
- Permisos: dependencia reusable `require_permission("recurso:accion")` creada.
- Auditoría: filtros por usuario, acción y rango, además de endpoint de alertas.
- Suscripciones y pagos ya existían en el panel/admin avanzado y se conservan.
- Pendiente cierre visual/automatizado de Lighthouse, Locust y reconstrucción PostgreSQL.
