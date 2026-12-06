#!/usr/bin/env bash
# =====================================================================
# Limpia el historial de Git de TuEvento: elimina .env, node_modules y
# archivos de herramientas locales de TODAS las ramas y etiquetas.
#
# ANTES de ejecutarlo (esto es lo que realmente protege tus cuentas):
#   1. Revoca la contraseña de aplicación de Gmail que estaba en .env
#      https://myaccount.google.com/apppasswords
#   2. Genera una SECRET_KEY nueva (python -c "import secrets;print(secrets.token_hex(32))")
#   3. Avisa a tu equipo: tendrán que volver a clonar el repositorio.
#
# Requisitos:  pip install git-filter-repo
# Uso (desde la RAIZ del repositorio):  bash scripts/limpiar_historial.sh
# =====================================================================
set -euo pipefail

RUTAS_A_BORRAR=(
  ".env"
  "Frontend/.env"
  "Frontend/node_modules"
  ".opencode"
  "opencode.json"
)

[ -d .git ] || { echo "Ejecuta este script en la raiz del repositorio."; exit 1; }
command -v git-filter-repo >/dev/null 2>&1 || {
  echo "Falta git-filter-repo. Instalalo con:  pip install git-filter-repo"; exit 1; }

if [ -n "$(git status --porcelain)" ]; then
  echo "Hay cambios sin commitear. Haz commit o stash primero."; exit 1
fi

URL_REMOTO="$(git remote get-url origin 2>/dev/null || true)"
RESPALDO="../$(basename "$PWD")-respaldo-$(date +%Y%m%d-%H%M%S).git"

echo ">> 1/4  Respaldo completo del repositorio actual en: $RESPALDO"
git clone --mirror . "$RESPALDO" >/dev/null 2>&1
echo "        (si algo sale mal, restaura desde ahi)"

echo ">> 2/4  Reescribiendo el historial..."
ARGS=()
for r in "${RUTAS_A_BORRAR[@]}"; do ARGS+=(--path "$r"); done
git filter-repo --invert-paths "${ARGS[@]}" --force

echo ">> 3/4  Verificando que no queda rastro..."
RESTOS=0
for r in "${RUTAS_A_BORRAR[@]}"; do
  if [ -n "$(git log --all --oneline -- "$r" | head -1)" ]; then
    echo "        AUN HAY HISTORIAL DE: $r"; RESTOS=1
  fi
done
[ "$RESTOS" -eq 0 ] || { echo "La limpieza no fue completa."; exit 1; }
echo "        OK: ninguna de las rutas aparece ya en el historial."
git gc --prune=now --aggressive >/dev/null 2>&1 || true
echo "        Tamaño del repositorio ahora: $(du -sh .git | cut -f1)"

echo ">> 4/4  Subir el historial reescrito"
if [ -z "$URL_REMOTO" ]; then
  echo "        No se detecto remoto 'origin' (filter-repo lo quita)."
  echo "        Vuelve a agregarlo:  git remote add origin <URL-de-tu-repo>"
  URL_REMOTO="<URL-de-tu-repo>"
else
  git remote add origin "$URL_REMOTO"
fi
echo
echo "Para publicar (SOBRESCRIBE el historial en GitHub):"
echo "    git push origin --force --all"
echo "    git push origin --force --tags"
echo
echo "Despues, en GitHub:"
echo "  - Si el repo tiene forks o pull requests antiguos, los commits viejos"
echo "    pueden seguir visibles por su hash: por eso la rotacion de claves"
echo "    (paso previo) es obligatoria, no opcional."
echo "  - Cada companero debe borrar su copia local y volver a clonar."
