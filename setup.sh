#!/usr/bin/env bash
# Instala todo lo que necesita la skill edicion-vlog en un Mac con Apple Silicon.
# Uso:  ./setup.sh [CARPETA_DE_TRABAJO]     (por defecto ~/Movies/vlog)
# Es idempotente: se puede repetir sin romper nada.
set -euo pipefail
SKILL="$(cd "$(dirname "$0")" && pwd)"
TOOLS="$HOME/.local/share/video-tools"
HOME_VLOG="${1:-$HOME/Movies/vlog}"
say() { printf '\n\033[1m▸ %s\033[0m\n' "$*"; }

[ "$(uname -s)" = Darwin ] && [ "$(uname -m)" = arm64 ] || { echo "Necesita macOS con Apple Silicon"; exit 1; }

say "Herramientas (Homebrew)"
command -v brew >/dev/null || { echo "Instala Homebrew: https://brew.sh"; exit 1; }
for f in ffmpeg yt-dlp uv cliclick; do command -v "$f" >/dev/null || brew install "$f"; done

say "Entorno de Python en $TOOLS/.venv"
mkdir -p "$TOOLS"
[ -x "$TOOLS/.venv/bin/python" ] || uv venv -q -p 3.12 "$TOOLS/.venv"
uv pip install -q -p "$TOOLS/.venv" mlx-whisper demucs librosa soundfile pillow opencv-python-headless opentimelineio numpy

say "Máscara de persona (Apple Vision)"
xcode-select -p >/dev/null 2>&1 || { echo "Instala las Command Line Tools: xcode-select --install"; exit 1; }
swiftc -O "$SKILL/scripts/matte.swift" -o "$TOOLS/matte" 2>/dev/null

say "Carpeta de trabajo en $HOME_VLOG"
mkdir -p "$HOME_VLOG/proyectos"
if [ -L "$TOOLS/biblioteca" ] || [ -d "$TOOLS/biblioteca" ]; then
  echo "biblioteca ya existe: $(readlink "$TOOLS/biblioteca" || echo "$TOOLS/biblioteca")"
else
  mkdir -p "$HOME_VLOG/biblioteca" && ln -s "$HOME_VLOG/biblioteca" "$TOOLS/biblioteca"
fi

say "Biblioteca de música y efectos (Mixkit, licencia gratuita)"
"$TOOLS/.venv/bin/python" "$SKILL/scripts/biblioteca.py"

say "Instalar la skill en Claude Code"
mkdir -p "$HOME/.claude/skills"
if [ ! -e "$HOME/.claude/skills/edicion-vlog" ]; then ln -s "$SKILL" "$HOME/.claude/skills/edicion-vlog"; fi
printf '{"home": "%s", "autor": "%s"}\n' "$HOME_VLOG" "${USER}" > "$TOOLS/config.json"

say "Comprobación"
"$TOOLS/.venv/bin/python" "$SKILL/scripts/doctor.py"
cat <<EOF

Falta un paso manual en DaVinci Resolve (una sola vez):
  DaVinci Resolve › Preferences › System › Media Storage › Add → $HOME_VLOG › Save
Sin esto los clips salen «Media Offline» (la versión de la App Store solo lee carpetas autorizadas).
EOF
