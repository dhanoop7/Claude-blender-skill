#!/usr/bin/env bash
# Installs what the engine needs on a Linux machine (Claude Code on the web, or a rented one). Safe to run again.
#   bash setup.sh            everything
#   bash setup.sh --no-voice skip the word-timing model (about 480 MB)
# Normal Blender comes from download.blender.org, which must be an allowed domain of the environment.
# If it is blocked, Blender's Python package from pypi.org is used instead.
set -uo pipefail
S="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
H="${EV_HOME:-$HOME/.cache/explainer-video}"; mkdir -p "$H/models"
V=4.5.17
say() { printf '\n== %s\n' "$*"; }
SUDO=""; [ "$(id -u)" = 0 ] || SUDO="sudo"

say "system packages"
$SUDO apt-get update -qq || true
for p in ffmpeg xvfb unzip xz-utils bzip2 python3-venv fonts-open-sans fonts-liberation fonts-liberation-sans-narrow \
         libgl1 libegl1 libgl1-mesa-dri libglx-mesa0 libx11-6 libxi6 libxxf86vm1 libxfixes3 libxrender1 libxkbcommon0 libsm6 libice6; do
  $SUDO apt-get install -y -qq "$p" >/dev/null 2>&1 || echo "could not install $p"
done

say "python tools"
[ -x "$H/venv/bin/python" ] || python3 -m venv "$H/venv"
"$H/venv/bin/python" -m pip install -q numpy scipy sherpa-onnx || echo "could not install the python tools"

say "Blender $V"
if [ ! -x "$H/blender-app/blender" ] && [ ! -x "$H/bpy-env/bin/python" ]; then
  rm -rf "$H/dl"; mkdir -p "$H/dl"
  if curl -fL --retry 2 -o "$H/dl/b.tar.xz" "https://download.blender.org/release/Blender${V%.*}/blender-$V-linux-x64.tar.xz"; then
    mkdir -p "$H/blender-app" && tar xJf "$H/dl/b.tar.xz" -C "$H/blender-app" --strip-components=1
  else
    echo "download.blender.org is blocked: using the pypi package"
    "$H/venv/bin/python" -m pip install -q uv && "$H/venv/bin/uv" venv -q --python 3.11 "$H/bpy-env" && "$H/venv/bin/uv" pip install -q --python "$H/bpy-env/bin/python" "bpy==$V"
  fi
  rm -rf "$H/dl"
fi

say "people add-on (MPFB)"
E="$H/blender-user/extensions/user_default"
[ -d "$E/mpfb" ] || { mkdir -p "$E/mpfb" "$H/blender-user/config"; unzip -q "$S/vendor/mpfb-2.0.18.zip" -d "$E/mpfb"; }
[ -f "$E/mpfb/__init__.py" ] || { d=$(dirname "$(find "$E/mpfb" -maxdepth 3 -name blender_manifest.toml | head -1)"); mv "$d"/* "$E/mpfb/"; }

if [ "${1:-}" != "--no-voice" ] && ! ls -d "$H"/models/sherpa-onnx-nemo-parakeet* >/dev/null 2>&1; then
  say "word-timing model"
  curl -fL --retry 2 -o "$H/models/p.tar.bz2" https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8.tar.bz2 \
    && tar xjf "$H/models/p.tar.bz2" -C "$H/models"
  rm -f "$H/models/p.tar.bz2"
fi

say "check"
python3 "$S/ev.py" doctor
