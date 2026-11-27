#!/usr/bin/env bash
# =====================================================================
#  PLAYLOG para Linux: lo prepara TODO y arranca la app
# ---------------------------------------------------------------------
#  Pensado para un ordenador recién instalado, sin nada:
#    1. Si falta Python (o es demasiado viejo), lo instala.
#    2. Crea un "entorno" con las librerías de Playlog.
#    3. Abre el puerto en el cortafuegos para que entre el móvil.
#    4. Arranca Playlog.
#
#  Cómo usarlo (desde una terminal, en la carpeta de Playlog):
#    bash iniciar-linux.sh                 → arrancar
#    bash iniciar-linux.sh --puerto 8080   → arrancar en otro puerto
#    bash iniciar-linux.sh --servicio      → que Playlog arranque solo al encender el ordenador
#    bash iniciar-linux.sh --quitar-servicio
#
#  Si dejas este archivo junto a playlog4.zip (sin descomprimir), lo descomprime él.
# =====================================================================
set -euo pipefail

# ---------- Colores y mensajes (solo para que se lea mejor) ----------
verde=$'\e[32m'; amarillo=$'\e[33m'; rojo=$'\e[31m'; negrita=$'\e[1m'; normal=$'\e[0m'
paso()  { echo "${negrita}${verde}==>${normal} ${negrita}$*${normal}"; }
aviso() { echo "${amarillo}  ! $*${normal}"; }
fallo() { echo "${rojo}  ✗ $*${normal}"; exit 1; }

# ---------- Leer las opciones ----------
SERVICIO=""; PUERTO=8000; OPCIONES=()
while [ $# -gt 0 ]; do
  case "$1" in
    --servicio)        SERVICIO="instalar" ;;
    --quitar-servicio) SERVICIO="quitar" ;;
    --puerto)          PUERTO="$2"; OPCIONES+=("$1" "$2"); shift ;;
    *)                 OPCIONES+=("$1") ;;
  esac
  shift
done

# ---------- Dónde están las cosas ----------
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE="${XDG_DATA_HOME:-$HOME/.local/share}/playlog"   # entorno y herramientas: fuera del proyecto
ENTORNO="$BASE/entorno"
export PYTHONDONTWRITEBYTECODE=1

# ¿El proyecto está aquí mismo, en una subcarpeta, o solo tenemos el zip?
if   [ -f "$AQUI/playlog/__main__.py" ];          then PROYECTO="$AQUI"
elif [ -f "$AQUI/playlog4/playlog/__main__.py" ]; then PROYECTO="$AQUI/playlog4"
elif [ -f "$AQUI/playlog4.zip" ]; then
  PROYECTO="$AQUI/playlog4"; DESCOMPRIMIR=1
else
  fallo "No encuentro Playlog. Pon este archivo dentro de la carpeta playlog4 (o junto a playlog4.zip)."
fi

# ---------- sudo: solo se usa para instalar programas del sistema ----------
if [ "$(id -u)" -eq 0 ]; then SUDO=""; else SUDO="sudo"; fi
como_admin() {
  if [ -n "$SUDO" ] && ! command -v sudo >/dev/null; then fallo "Necesito permisos de administrador y no hay 'sudo'."; fi
  $SUDO "$@"
}

# ---------- 1. Python ----------
python_valido() {   # ¿Este Python es 3.11 o más nuevo y sabe crear entornos?
  "$1" -c 'import sys, venv, ensurepip; sys.exit(0 if sys.version_info >= (3, 11) else 1)' >/dev/null 2>&1
}
buscar_python() {
  for candidato in python3.13 python3.12 python3.11 python3; do
    if command -v "$candidato" >/dev/null && python_valido "$(command -v "$candidato")"; then
      command -v "$candidato"; return 0
    fi
  done
  return 1
}
instalar_paquetes() {   # Usa el instalador de cada familia de Linux
  if   command -v apt-get >/dev/null; then como_admin apt-get update -qq && como_admin apt-get install -y -qq python3 python3-venv python3-pip curl unzip
  elif command -v dnf     >/dev/null; then como_admin dnf install -y -q python3 python3-pip curl unzip
  elif command -v pacman  >/dev/null; then como_admin pacman -Sy --noconfirm --needed python python-pip curl unzip
  elif command -v zypper  >/dev/null; then como_admin zypper --non-interactive install python3 python3-pip curl unzip
  else aviso "No conozco el instalador de programas de este Linux."; return 1
  fi
}

PY="$(buscar_python || true)"
if [ -z "$PY" ] && [ ! -x "$ENTORNO/bin/python" ]; then
  paso "Instalando Python (te pedirá tu contraseña de usuario)"
  instalar_paquetes || true
  PY="$(buscar_python || true)"
fi

# Plan B: si el Python del sistema es demasiado viejo (por ejemplo Ubuntu 22.04 trae el 3.10),
# se usa "uv", una herramienta que descarga un Python moderno solo para Playlog, sin tocar el sistema.
UV=""
if [ -z "$PY" ] && [ ! -x "$ENTORNO/bin/python" ]; then
  paso "Tu Linux trae un Python antiguo: descargo uno moderno solo para Playlog"
  command -v curl >/dev/null || instalar_paquetes || fallo "Necesito 'curl' para descargarlo."
  mkdir -p "$BASE/uv"
  curl -LsSf https://astral.sh/uv/install.sh | env UV_INSTALL_DIR="$BASE/uv" INSTALLER_NO_MODIFY_PATH=1 sh >/dev/null \
    || fallo "No he podido descargar uv. ¿Hay conexión a internet?"
  UV="$BASE/uv/uv"
fi

# ---------- Descomprimir el proyecto si solo hay zip ----------
if [ "${DESCOMPRIMIR:-0}" = 1 ]; then
  paso "Descomprimiendo playlog4.zip"
  if command -v unzip >/dev/null; then unzip -q -o "$AQUI/playlog4.zip" -d "$AQUI"
  else "${PY:-python3}" -m zipfile -e "$AQUI/playlog4.zip" "$AQUI"; fi
fi
cd "$PROYECTO"

# ---------- 2. El entorno con las librerías ----------
if [ -x "$ENTORNO/bin/python" ] && ! "$ENTORNO/bin/python" -c 'import sys' >/dev/null 2>&1; then
  aviso "El entorno anterior está roto: lo vuelvo a crear."; rm -rf "$ENTORNO"
fi
if [ ! -x "$ENTORNO/bin/python" ]; then
  paso "Preparando Playlog por primera vez (tarda un minuto)"
  mkdir -p "$BASE"
  if [ -n "$UV" ]; then "$UV" venv -q --python 3.12 "$ENTORNO"
  else "$PY" -m venv "$ENTORNO"; fi
  rm -f "$ENTORNO/requirements.txt"
fi
if ! cmp -s requirements.txt "$ENTORNO/requirements.txt"; then
  paso "Instalando las librerías de Playlog"
  if "$ENTORNO/bin/python" -m pip --version >/dev/null 2>&1; then
    "$ENTORNO/bin/python" -m pip install --disable-pip-version-check -q -r requirements.txt
  else   # entornos creados con uv no traen pip
    "${UV:-$BASE/uv/uv}" pip install -q --python "$ENTORNO/bin/python" -r requirements.txt
  fi
  cp requirements.txt "$ENTORNO/requirements.txt"
fi

# ---------- 3. Cortafuegos: dejar pasar al móvil (solo la primera vez para cada puerto) ----------
MARCA="$BASE/cortafuegos-$PUERTO"
if [ ! -f "$MARCA" ]; then
  if command -v ufw >/dev/null && como_admin ufw status 2>/dev/null | grep -q "Status: active\|Estado: activo"; then
    paso "Abriendo el puerto $PUERTO en el cortafuegos (ufw)"
    como_admin ufw allow "$PUERTO"/tcp >/dev/null
  elif command -v firewall-cmd >/dev/null && firewall-cmd --state >/dev/null 2>&1; then
    paso "Abriendo el puerto $PUERTO en el cortafuegos (firewalld)"
    como_admin firewall-cmd -q --permanent --add-port="$PUERTO"/tcp && como_admin firewall-cmd -q --reload
  fi
  mkdir -p "$BASE" && touch "$MARCA"
fi

# ---------- Opcional: arrancar solo al encender el ordenador ----------
UNIDAD="$HOME/.config/systemd/user/playlog.service"
if [ "$SERVICIO" = "instalar" ]; then
  command -v systemctl >/dev/null || fallo "Este Linux no usa systemd: no puedo crear el servicio."
  paso "Creando el servicio: Playlog arrancará solo al encender el ordenador"
  mkdir -p "$(dirname "$UNIDAD")"
  cat > "$UNIDAD" <<EOF
[Unit]
Description=Playlog, tu biblioteca de videojuegos
After=network-online.target

[Service]
WorkingDirectory=$PROYECTO
Environment=PYTHONDONTWRITEBYTECODE=1
ExecStart=$ENTORNO/bin/python -m playlog --sin-navegador --puerto $PUERTO
Restart=on-failure

[Install]
WantedBy=default.target
EOF
  systemctl --user daemon-reload
  systemctl --user enable --now playlog.service
  como_admin loginctl enable-linger "$USER"   # que funcione aunque nadie inicie sesión
  echo
  echo "  Listo. Playlog ya está funcionando y volverá a arrancar solo tras cada reinicio."
  echo "  Ver si va:      systemctl --user status playlog"
  echo "  Ver mensajes:   journalctl --user -u playlog -f"
  echo "  Quitarlo:       bash iniciar-linux.sh --quitar-servicio"
  exit 0
fi
if [ "$SERVICIO" = "quitar" ]; then
  systemctl --user disable --now playlog.service 2>/dev/null || true
  rm -f "$UNIDAD"; systemctl --user daemon-reload 2>/dev/null || true
  paso "Servicio quitado: Playlog ya no arrancará solo."
  exit 0
fi

# ---------- 4. ¡Arrancar! ----------
if systemctl --user is-active --quiet playlog.service 2>/dev/null; then
  aviso "Playlog ya está funcionando como servicio (abre http://localhost:$PUERTO)."
fi
exec "$ENTORNO/bin/python" -m playlog "${OPCIONES[@]}"
