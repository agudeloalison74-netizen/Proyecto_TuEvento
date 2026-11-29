# Base de datos TuEvento

## Instalación portátil consolidada

Ejecutar los nuevos scripts en orden:

1. `01_esquema.sql`
2. `02_funciones_disparadores.sql`
3. `03_datos_iniciales.sql`
4. `04_datos_demo.sql`
5. `05_consultas.sql`

Windows:

```powershell
.\scripts\setup.ps1
```

Linux/macOS:

```sh
./scripts/setup.sh
```

Los scripts históricos siguen disponibles como referencia.

## Instalacion desde cero

La fuente vigente del esquema completo es `1_CREAR_TABLAS.sql`. Crea las
tablas, llaves foraneas, restricciones, indices y disparadores necesarios por
el backend actual. Incluye los modulos de autenticacion, reservas, mensajes,
moderacion, permisos, suscripciones, pagos y auditoria.

1. Instala PostgreSQL en el computador y asegúrate de que el servicio esté
   iniciado.
2. Crea una base vacía llamada `tuevento` (en pgAdmin o con `createdb`).
3. Desde la raiz del proyecto, ejecuta el script:

   ```powershell
   psql -U postgres -d tuevento -f database/1_CREAR_TABLAS.sql
   ```

   En pgAdmin, abre `1_CREAR_TABLAS.sql` en el Query Tool conectado a `tuevento`
   y ejecuta el archivo completo.
4. Crea `backend\.env` a partir del ejemplo de conexión del README principal y
   configura `DATABASE_URL` y `SECRET_KEY`.
5. Inicia el backend desde `backend` y comprueba `http://127.0.0.1:8000/api/v1/health`.

El script crea la estructura vacía; no crea usuarios administradores ni
registros ficticios. Registra usuarios desde la aplicación o inserta datos
propios con contraseñas generadas por el backend.

Si tu base existente ya tiene el campo `muestra.estado_moderacion`, ejecuta una
sola vez `13_MIGRAR_MUESTRAS_IMAGENES.MODERACION.SQL` en pgAdmin o con `psql`;
agrega la asociación opcional a un evento, la fecha de envío y el motivo de
rechazo de las fotografías. No ejecutes esta migración después de crear la base
desde cero: esos campos ya están incluidos en `1_CREAR_TABLAS.sql`. Para bases
más antiguas, respalda e inspecciona el esquema antes de decidir qué migraciones
aplicar.

Las fotografías subidas se guardan en `backend/uploads/muestras` (máximo 5 MB,
JPG, PNG o WEBP). Esa carpeta no se incluye en Git; conserva una copia de ella
si necesitas respaldar las imágenes locales.

## Datos para una demostracion

Para poblar una base recién creada con empresas, servicios, disponibilidad,
reservas, mensajes y otros ejemplos, ejecuta opcionalmente
`DATOS_DEMO_PRESENTACION.sql` después de `1_CREAR_TABLAS.sql`. El archivo se
puede ejecutar más de una vez. Desde la raíz del proyecto:

```powershell
psql -U postgres -d tuevento -f database/DATOS_DEMO_PRESENTACION.sql
```

O ábrelo en pgAdmin conectado a `tuevento` y ejecuta el archivo. Usa estas
cuentas ficticias:

- Administrador: `admin.demo@example.com`
- Cliente: `cliente.demo@example.com`
- Empresa: `empresa.demo@example.com`
- Otra empresa: `eventos.demo@example.com`
- Contraseña para todas: `DemoTuEvento2026!`

Son credenciales públicas de demostración: no las uses en producción. Para
volver a mostrar la reserva como pendiente, vuelve a ejecutar el archivo de
datos demo.

## Archivos historicos

Los scripts `7_ACTUALIZAR_RESENAS.sql`, `8_ACTUALIZAR_SOLICITUDES.sql` y
`9_MIGRAR_MODULOS_EXTRA.SQL` a `12_ETAPA3_ADMIN_SUSCRIPCIONES_PAGOS.SQL` son
migraciones para bases antiguas. **No los ejecutes** después de crear la base
nueva con `1_CREAR_TABLAS.sql`; las estructuras que agregan ya están incluidas.
La migración 13 se aplica únicamente a bases existentes que aún no tengan los
campos nuevos de muestras.

El script `3_INSERCION DE DATOS.sql` es un conjunto antiguo de datos de prueba:
no forma parte de la instalación y no debe ejecutarse sobre el esquema vigente.
No se deben usar sus contraseñas de demostración en una instalación real.

Para una base ya existente, no ejecutes el script inicial ni todas las
migraciones a ciegas. Primero toma un respaldo, inspecciona el esquema y aplica
solo las migraciones que falten. En particular, el script 10 elimina
`servicio.id_disponibilidad`; confirma el impacto antes de aplicarlo.
