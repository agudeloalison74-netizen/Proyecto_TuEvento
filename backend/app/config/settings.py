
import os

from dotenv import load_dotenv


load_dotenv()


# =========================================================
# BASE DE DATOS
# =========================================================

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("Falta la variable DATABASE_URL")


# =========================================================
# JWT
# =========================================================

SECRET_KEY = os.getenv("SECRET_KEY")

if not SECRET_KEY:
    raise ValueError("Falta la variable SECRET_KEY")
if len(SECRET_KEY.strip()) < 32:
    raise ValueError("SECRET_KEY debe tener al menos 32 caracteres")


# =========================================================
# CORREO ELECTRÓNICO (SMTP)
# =========================================================

SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
SMTP_FROM = os.getenv("SMTP_FROM", SMTP_USER)

SMTP_USE_TLS = os.getenv(
    "SMTP_USE_TLS", "true"
).lower() == "true"

SMTP_USE_SSL = os.getenv(
    "SMTP_USE_SSL", "false"
).lower() == "true"


# =========================================================
# SUPABASE STORAGE (archivos persistentes en despliegues serverless)
# =========================================================

SUPABASE_URL = os.getenv("SUPABASE_URL", "").rstrip("/")
if SUPABASE_URL.endswith("/rest/v1"):
    SUPABASE_URL = SUPABASE_URL[:-len("/rest/v1")]
SUPABASE_SECRET_KEY = os.getenv("SUPABASE_SECRET_KEY", "")
SUPABASE_STORAGE_BUCKET = os.getenv(
    "SUPABASE_STORAGE_BUCKET", "tuevento-assets"
)
