# Guía de despliegue de TuEvento

```
Navegador ──▶ Vercel · Frontend (React/Vite)
                 │  VITE_API_URL
                 ▼
              Vercel · Backend (FastAPI, función serverless)
                 │                         │
                 ▼                         ▼
        Supabase · Postgres          Supabase · Storage
        (pooler, puerto 6543)        (bucket privado)
```

Tiempo estimado: 2 horas la primera vez. El plan gratuito de Vercel y Supabase alcanza para una demostración.

## Qué ya está corregido en este código

| Problema | Corrección aplicada |
|---|---|
| `.env` con secretos en el historial | `scripts/limpiar_historial.sh` + `.gitignore` reforzado (`.env*`, `.opencode/`, `node_modules/`) |
| Cuentas demo con clave pública | `database/8_SEED_PRODUCCION.sql` (sin usuarios) + `backend/scripts/crear_admin.py` |
| Tablas expuestas por la API pública de Supabase | El seed activa Row Level Security en todas las tablas |
| Python 3.14 | `backend/.python-version` ahora es `3.12` |
| Sin límite de peticiones por IP | `app/utils/rate_limit.py`: login 10/min; registro, recuperación y restablecimiento 5–10 cada 10 min (responde 429 con `Retry-After`) |
| Token en `localStorage` (riesgo si hay XSS) | `Frontend/vercel.json` añade CSP y cabeceras de seguridad que dificultan inyectar scripts |
| Subidas de 5 MB fallarían en Vercel (tope ~4,5 MB) | Límite bajado a 4 MB en backend y frontend |
| `/docs` público, `SELECT 1` en cada arranque | Ocultos/eliminados en Vercel (`main.py`) |
| `fondo.jpg` de 2,3 MB | Comprimida a 176 KB |
| Basura en el zip, `package-lock.json` vacío | Eliminados; `backend/.vercelignore` excluye tests y cachés |
| README sin sección de despliegue | Añadida |

## Qué NO puede hacerse desde el código (te toca a ti)

Revocar claves, reescribir **tu** historial en GitHub, crear cuentas y cargar variables. Por eso existen las fases siguientes.

---

## Fase 0 — Secretos (obligatoria, antes de publicar)

1. **Revoca la contraseña de aplicación de Gmail** que estaba en el `.env` antiguo: <https://myaccount.google.com/apppasswords>. Esto es lo que realmente te protege; reescribir el historial solo reduce la exposición.
2. **Genera una `SECRET_KEY` nueva** (no reutilices la de desarrollo):
   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
   ```
3. **Pon el repositorio en privado** mientras limpias (GitHub → Settings → Danger Zone).
4. **Limpia el historial** (elimina `.env`, `Frontend/.env`, 5.400 archivos de `node_modules` y `.opencode`). Haz antes un commit con este código nuevo y luego:
   ```bash
   pip install git-filter-repo
   bash scripts/limpiar_historial.sh      # hace respaldo, limpia y verifica
   git push origin --force --all
   git push origin --force --tags
   ```
   Tus compañeros deben borrar su copia y volver a clonar.

---

## Fase 1 — Supabase (base de datos + archivos)

### 1.1 Proyecto
<https://supabase.com> → **New project**. Usa una contraseña de base de datos **solo con letras y números** (evita tener que codificar caracteres en la URL).

### 1.2 Tablas — SQL Editor, uno por uno, en este orden

| Orden | Archivo |
|---|---|
| 1 | `database/1_CREAR_TABLAS.sql` |
| 2 | `database/2_FUNCIONES_DISPARADORES.sql` |
| 3 | `database/8_SEED_PRODUCCION.sql` (catálogos + RLS) |

🚫 **No ejecutes** `3_INSERCION DE DATOS.sql` (crea un administrador con clave pública). Los scripts 4–7 no hacen falta.

Al terminar el seed verás una tabla con `rowsecurity = true` para cada tabla. Si no, revisa el paso 3.

> **Importante:** este es el **primer contacto real del esquema con PostgreSQL** (las pruebas automáticas usan SQLite). Si el script 1 o 2 falla a medias, reinicia el esquema y repite:
> ```sql
> drop schema public cascade;
> create schema public;
> grant all on schema public to postgres, anon, authenticated, service_role;
> ```
> Si encuentras un error, copia el mensaje exacto: es un hallazgo valioso y se corrige en el SQL.

### 1.3 Bucket
**Storage → New bucket** → nombre `tuevento-assets`, **privado**.

### 1.4 Tres datos para Vercel

| Dato | Dónde | Variable |
|---|---|---|
| Cadena de conexión | **Connect → Transaction pooler** (puerto **6543**) | `DATABASE_URL` |
| URL del proyecto | Project Settings → API | `SUPABASE_URL` |
| Clave secreta (`sb_secret_…`) | Project Settings → API Keys | `SUPABASE_SECRET_KEY` |

Usa el **pooler**, no la conexión directa (puede no funcionar desde Vercel y las funciones serverless agotan conexiones). Si la URL empieza por `postgres://`, cámbiala a `postgresql://`. La clave `secret` jamás va en el frontend.

---

## Fase 2 — Correo (SMTP)

Gmail sirve para pruebas pero tiene límites diarios bajos y puede bloquear cuentas. El backend usa SMTP estándar, así que **no hay que cambiar código**: solo las variables. Opciones con plan gratuito: **Brevo**, **Resend** o **SendGrid** (todos ofrecen "SMTP relay"). Con cualquiera, copia desde su panel: `SMTP_HOST`, `SMTP_PORT` (587), `SMTP_USER`, `SMTP_PASSWORD`, y usa como `SMTP_FROM` un remitente que hayas verificado allí.

---

## Fase 3 — Backend en Vercel

1. <https://vercel.com/new> → importa el repositorio.
2. **Project Name** `tuevento-api` · **Root Directory** `backend` · Vercel detecta `main.py` (variable `app`) y usa `.python-version` (3.12).
3. Variables de entorno:

| Variable | Valor |
|---|---|
| `DATABASE_URL` | cadena del pooler |
| `SECRET_KEY` | la clave **nueva** de 64 hex |
| `CORS_ORIGINS` | provisional: `http://localhost:3001` (se corrige en la Fase 5) |
| `SMTP_HOST` / `SMTP_PORT` | del proveedor (p. ej. `587`) |
| `SMTP_USER` / `SMTP_PASSWORD` / `SMTP_FROM` | del proveedor |
| `SMTP_USE_TLS` / `SMTP_USE_SSL` | `true` / `false` |
| `SUPABASE_URL` | `https://xxxx.supabase.co` |
| `SUPABASE_SECRET_KEY` | `sb_secret_…` |
| `SUPABASE_STORAGE_BUCKET` | `tuevento-assets` |

4. **Deploy** y prueba `https://tuevento-api.vercel.app/api/v1/health` → `{"status":"ok","database":"ok",...}`. Si da 503, revisa `DATABASE_URL` en *Deployments → Logs*.

---

## Fase 4 — Frontend en Vercel

1. Importa **el mismo repositorio** otra vez.
2. **Project Name** `tuevento` · **Root Directory** `Frontend` · Framework **Vite**.
3. Variable: `VITE_API_URL=https://tuevento-api.vercel.app` (sin `/` final y **sin** `/api/v1`). Las variables `VITE_*` se incrustan al compilar: si la cambias, redespliega.
4. **Deploy.**

> **CSP:** `Frontend/vercel.json` solo permite conectarse a `*.vercel.app`. Si usas **dominio propio** para la API, añádelo en `connect-src` e `img-src` de ese archivo (p. ej. `https://api.midominio.com`) o el navegador bloqueará las llamadas. Síntoma: errores "Refused to connect… Content Security Policy" en la consola (F12).

---

## Fase 5 — Cerrar el círculo

### 5.1 CORS
En el proyecto **backend**: `CORS_ORIGINS=https://tuevento.vercel.app` (origen exacto, sin ruta ni `/` final; varios separados por comas). **Redespliega el backend.**

### 5.2 Crear tu administrador
```bash
cd backend
pip install -r requirements.txt
export DATABASE_URL="postgresql://postgres.xxxx:CLAVE@...pooler.supabase.com:6543/postgres"
export SECRET_KEY="la-clave-nueva"
python scripts/crear_admin.py --correo tu@correo.com --nombre Tu --apellido Apellido
```
Pide la contraseña sin mostrarla (≥ 12 caracteres, mayúsculas, minúsculas y número).

### 5.3 Verificación automática
```bash
python scripts/verificar_despliegue.py https://tuevento-api.vercel.app --frontend https://tuevento.vercel.app
```
Comprueba salud y base, catálogos cargados, endpoints protegidos, **que la cuenta demo no exista**, CORS y las rutas de React. Debe terminar en "Todo lo crítico está bien".

### 5.4 Prueba manual (lo que el script no puede ver)
- [ ] Iniciar sesión como administrador
- [ ] Registrar una **empresa** y un **cliente** nuevos
- [ ] Empresa: **subir logo y una muestra** (≤ 4 MB) y comprobar que siguen tras recargar → Storage funciona
- [ ] Cliente: crear reserva; empresa: aceptarla
- [ ] **Recuperar contraseña**: llega el código al correo
- [ ] Probar 11 logins fallidos seguidos → el 11.º responde "Demasiados intentos" (429)

---

## Lo que sigue pendiente (y es honesto decirlo)

- **Locust (50/100 usuarios) y Lighthouse** nunca se midieron. Ejecútalos *después* de desplegar: Lighthouse desde Chrome DevTools sobre la URL real; Locust (`locustfile.py`) con pocos usuarios al principio para no agotar los límites del plan gratuito.
- **El límite de peticiones es por instancia**: en serverless cada instancia lleva su contador, así que frena abusos casuales pero no ataques serios. La defensa principal sigue siendo el bloqueo de cuenta tras 5 intentos (en base de datos). Para más protección, activa reglas de *rate limiting* en el Firewall de Vercel (revisa qué ofrece tu plan).
- **Token en `localStorage`**: aceptable para un MVP y mitigado con CSP, pero la solución definitiva (cookies `HttpOnly`) requiere rediseñar la autenticación y que frontend y API compartan dominio.

## Problemas frecuentes

| Síntoma | Causa probable | Solución |
|---|---|---|
| "Network Error" en el frontend | `VITE_API_URL` ausente o `CORS_ORIGINS` incorrecto | Corregir y **redesplegar** |
| Consola: "violates Content Security Policy" | API en dominio no listado en `vercel.json` | Añadir el dominio a `connect-src`/`img-src` |
| `health` devuelve 503 | `DATABASE_URL` mal copiada | Usar pooler 6543; revisar la contraseña |
| `Falta la variable SECRET_KEY` | No definida o < 32 caracteres | Definirla y redesplegar |
| Subir logo → 503 | Faltan `SUPABASE_URL`/`SUPABASE_SECRET_KEY` | Definirlas; el bucket debe existir |
| Subir logo → 502 | Bucket inexistente o clave errónea | Revisar nombre y clave `secret` |
| 413 al subir imagen | Archivo > ~4,5 MB | Usar imágenes ≤ 4 MB |
| No llega el correo | Credenciales SMTP o remitente no verificado | Revisar proveedor; mirar *Logs* de Vercel |
| 429 al iniciar sesión | Límite por IP (10/min) | Esperar el tiempo indicado en `Retry-After` |
| Build falla instalando dependencias | Versión de Python | Confirmar `.python-version` = `3.12` |
