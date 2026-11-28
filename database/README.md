# Migraciones y pruebas de PostgreSQL

## Scripts disponibles

- `1_CREAR_TABLAS.sql`: esquema para una base nueva.
- `2_FUNCIONES_DISPARADORES..sql` y `3_INSERCION DE DATOS.sql`: funciones,
  disparadores y datos de referencia para entornos de desarrollo.
- `7_ACTUALIZAR_RESENAS.sql` y `8_ACTUALIZAR_SOLICITUDES.sql`: cambios previos
  para bases que ya existian.
- `9_MIGRAR_MODULOS_EXTRA.SQL`: crea tablas de favoritos, mensajes,
  notificaciones y suscripciones.
- `10_ETAPA1_SEGURIDAD_INTEGRIDAD.SQL`: agrega estados de cuenta, indices y
  bitacora de auditoria.
- `11_ETAPA2_DISPONIBILIDAD_MENSAJERIA.SQL`: agrega datos de disponibilidad y
  relacion de mensajes con empresas.
- `12_ETAPA3_ADMIN_SUSCRIPCIONES_PAGOS.SQL`: agrega moderacion, permisos, pagos
  y campos de suscripcion.

## Base nueva y base existente

En una base nueva, empieza con `1_CREAR_TABLAS.sql`. Ejecuta los scripts de
funciones/datos solo si corresponden al entorno y despues revisa las migraciones
requeridas para el codigo desplegado.

En una base existente, no ejecutes todos los archivos indiscriminadamente.
Compara el esquema actual con cada `ALTER TABLE` y ejecuta los cambios faltantes
en orden: scripts historicos aplicables, 9, 10, 11 y 12. Los scripts 9 a 12
incluyen transacciones y varias sentencias idempotentes, pero eso no sustituye
un respaldo ni la revision del esquema real.

Antes de ejecutar una migracion:

1. Confirma la base y el entorno de destino.
2. Toma un respaldo PostgreSQL verificable.
3. Revisa las columnas, constraints e indices que ya existen.
4. Ejecuta una migracion por vez y valida el resultado antes de continuar.
5. Conserva el registro de la fecha, script y resultado.

**No ejecutes `10_ETAPA1_SEGURIDAD_INTEGRIDAD.SQL` sin revisar primero la
sentencia `ALTER TABLE servicio DROP COLUMN IF EXISTS id_disponibilidad`.**
Esa sentencia elimina una columna existente y puede borrar datos o romper una
integracion local. La migracion no se ejecuto durante la Etapa 4; se requiere
confirmar el impacto y decidir expresamente si se conserva o se elimina esa
columna antes de aplicarla.

La migracion 11 fue reportada como ejecutada manualmente por el usuario durante
la Etapa 2. Confirma su estado en la base antes de repetirla. La migracion 12
queda pendiente de aplicacion y validacion en PostgreSQL.

No guardes contrasenas, tokens ni URLs de conexion en scripts, historial de
comandos o evidencias compartidas. Ejecuta las pruebas automatizadas del
backend con la base SQLite temporal documentada en el `README.md` principal.
