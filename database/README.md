# Base de datos TuEvento

## Instalacion desde cero

Requisitos: PostgreSQL instalado y en ejecucion, y `psql` disponible en la
terminal. Crea una base vacia llamada `tuevento`:

```powershell
createdb -U postgres tuevento
```

Desde la raiz del proyecto, ejecuta los archivos en este orden:

1. `1_CREAR_TABLAS.sql` — crea el esquema completo que necesita el backend.
2. `2_FUNCIONES_DISPARADORES.sql` — protege la bitacora de auditoria.
3. `3_INSERCION DE DATOS.sql` — carga datos ficticios para probar el sistema.
4. `4_CONSULTAS_MULTI.TABLA.sql` — consultas de ejemplo de varias tablas.
5. `5_VERIFICAR_DATOS_INSERTADOS.sql` — comprueba los datos cargados.
6. `6_VARIOS.SQL` — consultas opcionales de diagnostico.
7. `7_MIGRACION_LOGO_EMPRESA.sql` — agrega el campo de logo (es idempotente).

```powershell
psql -U postgres -d tuevento -v ON_ERROR_STOP=1 -f database/1_CREAR_TABLAS.sql
psql -U postgres -d tuevento -v ON_ERROR_STOP=1 -f database/2_FUNCIONES_DISPARADORES.sql
psql -U postgres -d tuevento -v ON_ERROR_STOP=1 -f "database/3_INSERCION DE DATOS.sql"
psql -U postgres -d tuevento -v ON_ERROR_STOP=1 -f database/4_CONSULTAS_MULTI.TABLA.sql
psql -U postgres -d tuevento -v ON_ERROR_STOP=1 -f database/5_VERIFICAR_DATOS_INSERTADOS.sql
psql -U postgres -d tuevento -v ON_ERROR_STOP=1 -f database/6_VARIOS.SQL
psql -U postgres -d tuevento -v ON_ERROR_STOP=1 -f database/7_MIGRACION_LOGO_EMPRESA.sql
```

Tambien puedes abrir cada archivo en pgAdmin y ejecutarlo sobre la base
`tuevento`, respetando el orden. Ejecuta los pasos 1 y 2 solo una vez sobre una
base vacia. El paso 3 se puede repetir; crea o actualiza solamente cuentas y
registros ficticios de demostracion. Los pasos 4 a 6 son consultas de lectura.

Las cuentas demo usan la clave `DemoTuEvento2026!`:

- `admin.demo@example.com`
- `cliente.demo@example.com`
- `empresa.demo@example.com`
- `eventos.demo@example.com`

Son cuentas publicas de prueba; no las uses en produccion ni guardes datos
reales en una instalacion de demostracion.

## Configuracion del backend

Desde la raiz, copia `.env.example` a `.env` y configura la URL de PostgreSQL
y una clave secreta nueva. No compartas ni subas `.env` a Git.

```env
DATABASE_URL=postgresql://USUARIO:CONTRASENA@localhost:5432/tuevento
SECRET_KEY=GENERA_UNA_CLAVE_ALEATORIA_DE_AL_MENOS_32_CARACTERES
```

Si la contrasena de PostgreSQL contiene caracteres especiales, codificala para
usarla en la URL de conexion. Para generar una clave aleatoria:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```
