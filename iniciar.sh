#!/usr/bin/env sh
# =====================================================================
#  PLAYLOG en Linux o Mac:   ./iniciar.sh   (o:  sh iniciar.sh)
#  La primera vez prepara un entorno de Python con lo necesario.
# =====================================================================
set -e
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1

PY=python3
if ! "$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' 2>/dev/null; then
  echo "Necesitas Python 3.11 o más nuevo: https://www.python.org/downloads/"
  exit 1
fi

# El entorno va fuera del proyecto (por si está en una carpeta sincronizada con la nube)
if [ "$(uname)" = "Darwin" ]; then
  ENTORNO="$HOME/Library/Application Support/Playlog/entorno"
else
  ENTORNO="${XDG_DATA_HOME:-$HOME/.local/share}/playlog/entorno"
fi
if [ ! -x "$ENTORNO/bin/python" ]; then
  echo "Preparando Playlog por primera vez..."
  "$PY" -m venv "$ENTORNO"
fi
if ! cmp -s requirements.txt "$ENTORNO/requirements.txt"; then
  echo "Instalando las librerías de Playlog..."
  "$ENTORNO/bin/python" -m pip install --disable-pip-version-check -q -r requirements.txt
  cp requirements.txt "$ENTORNO/requirements.txt"
fi

exec "$ENTORNO/bin/python" -m playlog "$@"
