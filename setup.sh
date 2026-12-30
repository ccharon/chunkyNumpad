#!/usr/bin/env bash
# Install the toolchain into .tools/ (or $P3D_TOOLS): official Blender build, checksum-verified,
# plus the Python packages lib3mf and manifold3d for it. Linux x64. Idempotent.
set -euo pipefail
cd "$(dirname "$0")"
VER=5.2.5
TOOLS=${P3D_TOOLS:-$PWD/.tools}
DIR=$TOOLS/blender-$VER-linux-x64
URL=https://download.blender.org/release/Blender${VER%.*}

mkdir -p "$TOOLS"
if [[ ! -x $DIR/blender ]]; then
  tmp=$(mktemp -d)
  trap 'rm -rf "$tmp"' EXIT
  echo "downloading Blender $VER ..."
  curl -sfL -o "$tmp/b.tar.xz" "$URL/blender-$VER-linux-x64.tar.xz"
  curl -sfL -o "$tmp/sums" "$URL/blender-$VER.sha256"
  want=$(grep "linux-x64.tar.xz" "$tmp/sums" | cut -d' ' -f1)
  echo "$want  $tmp/b.tar.xz" | sha256sum -c -
  tar -xJf "$tmp/b.tar.xz" -C "$TOOLS"
fi
ln -sfn "$(basename "$DIR")" "$TOOLS/blender"

PY=$(ls "$TOOLS"/blender/*/python/bin/python3* | head -1)
# --no-deps: numpy comes with Blender and must not be shadowed
"$PY" -m pip install -q --upgrade --no-deps --target "$TOOLS/p3d-pylib" lib3mf==2.5.0 manifold3d==3.5.5
"$TOOLS/blender/blender" -b --factory-startup --python-exit-code 2 --python-expr \
  "import sys; sys.path.insert(0, '$TOOLS/p3d-pylib'); import bpy, lib3mf, manifold3d; print('OK: Blender', bpy.app.version_string)" \
  | grep '^OK'
