#!/usr/bin/env sh
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$ROOT"

DB_NAME=${DB_NAME:-tuevento}
DB_USER=${DB_USER:-tuevento_app}
DB_PASSWORD=${DB_PASSWORD:-CambiarEnLocal}

if [ ! -f .env ]; then
    SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(64))")
    sed "s|SECRET_KEY=|SECRET_KEY=$SECRET_KEY|" .env.example |
        sed "s|postgresql://usuario:CAMBIAR@localhost:5432/tuevento|postgresql://$DB_USER:$DB_PASSWORD@localhost:5432/$DB_NAME|" \
        > .env
fi

createdb --if-not-exists --owner="$DB_USER" "$DB_NAME" 2>/dev/null || true
psql -d "$DB_NAME" -v ON_ERROR_STOP=1 -f database/01_esquema.sql
psql -d "$DB_NAME" -v ON_ERROR_STOP=1 -f database/02_funciones_disparadores.sql
psql -d "$DB_NAME" -v ON_ERROR_STOP=1 -f database/03_datos_iniciales.sql
psql -d "$DB_NAME" -v ON_ERROR_STOP=1 -f database/04_datos_demo.sql

mkdir -p backend/uploads/muestras
python3 -m pip install -r backend/requirements.txt
cd Frontend
npm ci
npm run build
cd "$ROOT"
echo "Setup completado."
