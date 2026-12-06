# 🎉 TuEvento

## Instalación rápida

1. Instalar Python 3.12 o superior (el despliegue usa 3.12), Node.js 20+, PostgreSQL 16 y Git.
2. Clonar el repositorio y abrirlo en la raíz.
3. Windows: ejecutar `.\scripts\setup.ps1`.
4. Linux/macOS: ejecutar `./scripts/setup.sh`.
5. Crear la base PostgreSQL `tuevento` o usar Docker Compose.
6. Completar `SMTP_USER` y `SMTP_PASSWORD` en `.env`; con Gmail, usar una
   contraseña de aplicación (no la contraseña normal). Reiniciar el backend
   después de guardar cambios en `.env`.
7. Ejecutar el backend: `cd backend && py -m uvicorn main:app --reload`.
8. Ejecutar el frontend: `cd Frontend && npm run dev`.
9. Ejecutar pruebas: `cd backend && py -m pytest --cov=app`.
10. Ejecutar calidad: `py -m flake8 backend/app --max-line-length=100`.

Credenciales de demostración: `admin.demo@example.com`, `cliente.demo@example.com`
y `empresa.demo@example.com`. Contraseña común: `DemoTuEvento2026!`. Son
credenciales públicas exclusivas para demostración.

> ⚠️ **Solo para desarrollo local.** Nunca ejecutes `3_INSERCION DE DATOS.sql` en
> un servidor público: crearía un administrador con esta contraseña conocida.
> Para producción usa `database/8_SEED_PRODUCCION.sql` y
> `backend/scripts/crear_admin.py` (ver [Despliegue](#-despliegue-en-producción)).

TuEvento es una aplicación web para la gestión y reserva de eventos. 
La plataforma permite conectar a clientes con empresas encargadas de organizar eventos, facilitando la consulta de servicios y la solicitud de reservas.

El proyecto está dividido en un Backend desarrollado con FastAPI y un Frontend desarrollado con React y Bootstrap.

# 📁 Estructura real del proyecto

```text
Proyecto_TuEvento/
├── backend/
│   ├── app/                 # API FastAPI: config, controllers, models, routes, schemas y utils
│   ├── tests/               # Pruebas pytest
│   ├── main.py              # Punto de entrada de la API
│   └── requirements.txt     # Dependencias Python
├── Frontend/
│   ├── public/              # Archivos públicos de Vite
│   ├── src/
│   │   ├── assets/          # Imágenes y recursos importados
│   │   ├── components/      # Componentes reutilizables
│   │   ├── pages/           # Vistas React activas
│   │   ├── routes/          # Enrutamiento de la aplicación
│   │   ├── services/        # Cliente HTTP y servicios de API
│   │   └── styles/          # Estilos CSS
│   ├── package.json
│   └── package-lock.json
├── database/                # Esquema, datos y migraciones SQL
├── docs/                    # Documentación del proyecto y limpieza
├── .env.example             # Plantilla local del backend, sin credenciales
├── locustfile.py            # Prueba de carga de endpoints públicos
└── README.md
```

Los archivos `.env`, los entornos virtuales, `node_modules`, las cargas locales y
las salidas de compilación son configuración o artefactos locales: se conservan
en el equipo cuando se necesitan, pero no se versionan. Las dependencias del
frontend se instalan desde `Frontend/package-lock.json`.


# 💻 Tecnologías utilizadas

*Backend*
Python
FastAPI
SQLAlchemy
PostgreSQL
Pydantic
JWT
Passlib / Bcrypt
Uvicorn

*Frontend*
React
Vite
JavaScript
Bootstrap
CSS

*Herramientas*
Visual Studio Code
Git
GitHub
PostgreSQL
Figma
Jira

#🖥️ Frontend

El frontend de TuEvento está desarrollado utilizando React + Vite.

La estructura está organizada por responsabilidades para facilitar el mantenimiento y crecimiento de la aplicación.

src/assets/

Contiene recursos utilizados por la aplicación, como imágenes, iconos y otros archivos multimedia.

src/components/

Contiene componentes reutilizables de React.

Ejemplos:

Navbar
Footer
Cards
Formularios
Botones
Modales
src/context/

Contiene los Context API utilizados para compartir información entre diferentes componentes de la aplicación.

Por ejemplo:

Usuario autenticado
Sesión
Token JWT
src/pages/

Contiene las páginas principales de la aplicación.

Ejemplos:

Inicio
Login
Registro
Home del cliente
Home de la empresa
Reserva
Detalle del evento
Perfil
src/services/

Contiene las funciones encargadas de comunicarse con el Backend mediante solicitudes HTTP.

Aquí se realizarán las peticiones a la API, por ejemplo:

Registrar usuario
Iniciar sesión
Obtener empresas
Obtener servicios
Crear reserva
Consultar reservas
Cancelar reserva
src/styles/

Contiene los archivos CSS utilizados para personalizar la interfaz.

# 🎯 MVP - Reserva de eventos

El objetivo principal de la primera versión funcional del proyecto es desarrollar el MVP de reserva de eventos.

El flujo principal será:

Cliente
   ↓
Inicia sesión
   ↓
Visualiza empresas
   ↓
Selecciona una empresa
   ↓
Consulta sus servicios
   ↓
Selecciona un servicio
   ↓
Diligencia el formulario de reserva
   ↓
Envía la solicitud
   ↓
Backend procesa la reserva
   ↓
Se guarda la reserva en PostgreSQL
   ↓
Cliente puede consultar el estado de su reserva

# 🔐 Autenticación

El sistema utiliza autenticación mediante JWT (JSON Web Token).

El proceso funciona de la siguiente manera:

Frontend
   ↓
Login
   ↓
Backend
   ↓
Verificación de correo y contraseña
   ↓
Generación del JWT
   ↓
Frontend recibe el token
   ↓
Token almacenado para mantener la sesión

Las rutas que requieren autenticación estarán protegidas mediante el token.

En “Mi perfil”, cada usuario puede consultar y actualizar su nombre, apellido y
teléfono, y cambiar su contraseña. El correo se muestra como identificador de
inicio de sesión. Las cuentas empresariales también consultan los datos de su
empresa y sus servicios publicados; al volver a `/`, conservan su inicio
empresarial en lugar de ver la portada de clientes.

Desde el portal empresarial se puede subir el logo que aparece en las tarjetas
públicas y vincular cada evento publicado con servicios propios. El cliente
puede elegir uno de esos eventos y quitar del carrito los servicios que no
necesita. El calendario deshabilita por servicio los días con solicitudes
pendientes o reservas aceptadas; una solicitud rechazada libera ese día.
Administración también permite crear departamentos y ciudades desde su panel.

# 🔌 Comunicación Frontend - Backend

El Frontend y el Backend son proyectos independientes, pero se comunican mediante una API REST.

*Backend*

El servidor FastAPI se ejecuta normalmente en:

http://127.0.0.1:8000

La documentación de la API puede consultarse en:

http://127.0.0.1:8000/docs

*Frontend*

El frontend se ejecuta mediante Vite:

npm run dev

Vite mostrará una dirección similar a:

http://127.0.0.1:3001

# ⚙️ Instalación del Backend

Desde la raíz, crea la configuración local a partir de la plantilla y completa
los valores requeridos. El archivo `.env` no se versiona:

```powershell
Copy-Item .env.example .env
```

*Ingresar a la carpeta:*

cd backend

*Crear y activar el entorno virtual:*

python -m venv venv

*En PowerShell:*

.\venv\Scripts\Activate.ps1

*En Git Bash:*

source venv/Scripts/activate

*Instalar las dependencias:*

pip install -r requirements.txt

*Ejecutar el servidor:*

uvicorn main:app --reload

# ⚙️ Instalación del Frontend

*Ingresar a la carpeta:*

cd Frontend

*Crear la configuración local de Vite:*

```powershell
Copy-Item .env.example .env
```

*Instalar las dependencias:*

npm install

*Ejecutar el proyecto:*

npm run dev

El frontend está configurado para usar siempre el puerto `3001`. Si ese puerto
está ocupado, Vite mostrará un error en lugar de cambiar silenciosamente a otro.

# 🗄️ Base de datos

TuEvento usa PostgreSQL. En un computador nuevo, instala PostgreSQL, inicia el
servicio, crea una base vacia y ejecuta los siete scripts de
[`database/README.md`](./database/README.md) en el orden numerado:

```powershell
createdb -U postgres tuevento
psql -U postgres -d tuevento -v ON_ERROR_STOP=1 -f database/1_CREAR_TABLAS.sql
psql -U postgres -d tuevento -v ON_ERROR_STOP=1 -f database/2_FUNCIONES_DISPARADORES.sql
psql -U postgres -d tuevento -v ON_ERROR_STOP=1 -f "database/3_INSERCION DE DATOS.sql"
psql -U postgres -d tuevento -v ON_ERROR_STOP=1 -f database/4_CONSULTAS_MULTI.TABLA.sql
psql -U postgres -d tuevento -v ON_ERROR_STOP=1 -f database/5_VERIFICAR_DATOS_INSERTADOS.sql
psql -U postgres -d tuevento -v ON_ERROR_STOP=1 -f database/6_VARIOS.SQL
psql -U postgres -d tuevento -v ON_ERROR_STOP=1 -f database/7_MIGRACION_LOGO_EMPRESA.sql
```

Tambien puedes abrir los siete archivos en pgAdmin y ejecutarlos, en orden,
sobre la base `tuevento`. El tercer archivo carga datos ficticios de
demostracion. Sus credenciales estan documentadas en
[`database/README.md`](./database/README.md); no las uses en produccion.

Completa `.env` en la raíz (no lo subas a Git) con los datos de conexión.
La plantilla está en [`.env.example`](./.env.example):

```env
DATABASE_URL=postgresql://USUARIO:CONTRASENA@localhost:5432/tuevento
SECRET_KEY=REEMPLAZAR_POR_UNA_CLAVE_ALEATORIA
```

Genera un `SECRET_KEY` hexadecimal nuevo para cada instalación con
`python -c "import secrets; print(secrets.token_hex(32))"`. Reemplaza el texto
de ejemplo antes de iniciar el backend y no publiques el resultado. Si la contraseña
de PostgreSQL contiene caracteres especiales, codifícala para usarla dentro
de la URL. No compartas ni publiques el archivo `.env`.

# 🚀 Despliegue en producción

Arquitectura: **Vercel** (frontend + backend FastAPI) y **Supabase** (PostgreSQL + Storage).
La guía completa, paso a paso, está en [`docs/DESPLIEGUE.md`](./docs/DESPLIEGUE.md). Resumen:

1. Rotar secretos y limpiar el historial: `scripts/limpiar_historial.sh`.
2. Supabase: ejecutar `1_CREAR_TABLAS.sql`, `2_FUNCIONES_DISPARADORES.sql` y
   `8_SEED_PRODUCCION.sql` (**no** el 3); crear el bucket privado `tuevento-assets`.
3. Vercel, proyecto backend: Root Directory `backend`; variables `DATABASE_URL`
   (pooler, puerto 6543), `SECRET_KEY`, `CORS_ORIGINS`, `SMTP_*`, `SUPABASE_*`.
4. Vercel, proyecto frontend: Root Directory `Frontend`; variable `VITE_API_URL`.
5. Crear el administrador: `python backend/scripts/crear_admin.py --correo ... --nombre ... --apellido ...`.
6. Verificar: `python scripts/verificar_despliegue.py <URL-API> --frontend <URL-FRONT>`.

# 🔑 Variables de entorno

Las variables sensibles se guardan únicamente en los archivos `.env` locales,
ignorados por Git. Usa [`.env.example`](./.env.example) como plantilla del
backend y [`Frontend/.env.example`](./Frontend/.env.example) para Vite.

Para habilitar la recuperación de contraseña, configura SMTP en el `.env` local
del backend. En Gmail usa una contraseña de aplicación; no uses la contraseña
normal de la cuenta.

Para SMTP con SSL directo, configura `SMTP_USE_SSL=true`,
`SMTP_USE_TLS=false` y el puerto que indique tu proveedor. No publiques los
valores ni copies credenciales reales a los archivos `.env.example`.

Las bases nuevas creadas con `database/1_CREAR_TABLAS.sql` ya incluyen los
campos de puntuación y respuesta de reseñas, detalles de solicitudes,
moderación y recuperación de contraseña. Para una base existente, no vuelvas a
ejecutar el esquema inicial: respalda e inspecciona esa base antes de modificarla.

Los códigos expiran en 10 minutos y se invalidan después de verificarse o de
cinco intentos fallidos. Se puede solicitar un código nuevo después de un
minuto.
Frontend

La plantilla [`Frontend/.env.example`](./Frontend/.env.example) contiene la URL
local de la API. Cópiala como `Frontend/.env` y no publiques ese archivo.
🌳 Organización de ramas

El proyecto se maneja utilizando ramas independientes para cada parte del sistema.

Ejemplo:

main
├── backend/
├── Frontend/
├── database/
└── docs/

También se pueden crear ramas específicas para funcionalidades:


# 👥 Roles del sistema

TuEvento contempla diferentes roles dentro de la plataforma:

**Cliente**

*Puede:*

Registrarse.
Iniciar sesión.
Consultar empresas.
Consultar servicios.
Realizar solicitudes de reserva.
Consultar el estado de sus reservas.
Cancelar o modificar solicitudes según las reglas del sistema.

**Empresa**

*Puede:*

Gestionar su información.
Publicar servicios.
Gestionar solicitudes de eventos.
Consultar reservas.
Actualizar el estado de las solicitudes.

**Administrador**

*Puede:*

Gestionar usuarios.
Gestionar empresas.
Supervisar la información de la plataforma.
Administrar diferentes elementos del sistema.

# 🚀 Estado actual del proyecto

Actualmente se encuentra en desarrollo.

Backend
 Conexión con PostgreSQL
 Modelos
 Rutas de usuarios
 Registro de usuarios
 Login
 Encriptación de contraseñas
 Autenticación JWT
 Listado de usuarios
 Eliminación de usuarios
 Desarrollo completo de reservas
 Integración completa con el Frontend
Frontend
 Configuración inicial con React + Vite
 Estructura de carpetas
 Conexión con API
 Login conectado al Backend
 Registro conectado al Backend
 Manejo de sesión
 Página principal del cliente
 Consulta de empresas
 Consulta de servicios
 Formulario de reserva
 Envío de reserva al Backend
 Consulta del estado de reserva

# 🎯 Objetivo del MVP

El objetivo principal del MVP es permitir que un cliente pueda realizar una reserva de un evento de principio a fin, utilizando una interfaz desarrollada en React y Bootstrap y una API desarrollada con FastAPI conectada a PostgreSQL.

React + Bootstrap
       ↕
     REST API
       ↕
     FastAPI
       ↕
   SQLAlchemy
       ↕
   PostgreSQL

# 📌 Proyecto académico

Proyecto: TuEvento
Programa: Análisis y Desarrollo de Software
Metodología: Scrum
Tecnologías: React, Bootstrap, FastAPI, PostgreSQL

## Calidad y verificacion (Etapa 4)

La carpeta `backend/tests` contiene pruebas automatizadas que usan una base
SQLite temporal. No apuntes estas pruebas a una base PostgreSQL con datos reales.

En PowerShell, desde la raiz del proyecto:

```powershell
$env:DATABASE_URL = "sqlite://"
$env:SECRET_KEY = "clave-solo-para-pruebas"
Set-Location backend
..\.venv\Scripts\python.exe -m pytest --cov=app --cov-report=term-missing
..\.venv\Scripts\python.exe -m flake8 app tests --count --statistics
```

El chequeo global de flake8 reporta hallazgos preexistentes en otros archivos;
la Etapa 4 verifica por separado los archivos Python que modifica.

Para validar el frontend:

```powershell
Set-Location Frontend
npm.cmd run build
npm.cmd run dev
```

`locustfile.py` solo consulta el healthcheck y catalogos publicos; no crea ni
modifica datos y no requiere credenciales. Ejecuta una carga controlada contra
un entorno local de pruebas (nunca produccion) desde la raiz:

```powershell
.\.venv\Scripts\python.exe -m locust -f locustfile.py --host http://127.0.0.1:8000 --headless -u 50 -r 5 --run-time 5m
```

Para la prueba de estres separada, repite con `-u 100` y una tasa de inicio
moderada, observando recursos del backend y PostgreSQL. No ejecutes ambas cargas
simultaneamente.

### Mediciones manuales pendientes

La carga de Locust, Lighthouse, las pruebas visuales completas y la restauracion
de respaldo deben medirse en el entorno local del equipo:

- Locust: registra usuarios concurrentes, tasa de llegada, duracion, solicitudes
  por segundo, latencias p50/p95/p99 y porcentaje de errores. El objetivo
  documentado para el catalogo es p95 menor a 1.5 s con 50 usuarios; registra
  por separado la prueba de estres de 100 usuarios.
- Lighthouse: ejecuta auditoria de rendimiento y accesibilidad con el frontend
  y API locales, anotando puntuacion y condiciones de prueba.
- Interfaz: verifica login, registro, consulta de catalogo, actividad y paneles
  disponibles en 360x800 y 1920x1080; comprueba que no haya desbordamiento
  horizontal ni errores de consola/API.
- Respaldo: realiza backup y restauracion en una base de pruebas aislada, mide
  el RTO y confirma integridad. El objetivo es restaurar en 15 minutos.

No se han ejecutado aqui Locust, Lighthouse ni pruebas de respaldo/restauracion
contra PostgreSQL. La documentacion de scripts y precauciones esta en
[`database/README.md`](./database/README.md).

La seccion anterior "Estado actual del proyecto" describe el MVP inicial y no
debe interpretarse como una medicion de calidad o estado de despliegue actual.
