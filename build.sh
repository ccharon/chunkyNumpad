#!/usr/bin/env bash
# Build the chunky keycaps -> out/<model>/.  Usage: ./build.sh [models/<name> ...] [--no-preview]
# Needs ./setup.sh once; another toolchain folder can be given with P3D_TOOLS.
set -euo pipefail
cd "$(dirname "$0")"
TOOLS=${P3D_TOOLS:-$PWD/.tools}
export P3D_PYLIB=$TOOLS/p3d-pylib
models=(); opts=()
for a in "$@"; do case $a in --*) opts+=("$a") ;; *) models+=("${a%/}") ;; esac; done
((${#models[@]})) || models=(models/*)
rc=0
for m in "${models[@]}"; do
  echo "== $m"
  "$TOOLS/blender/blender" -b --factory-startup --python-exit-code 2 \
    --python lib/p3d/runner.py -- "$PWD/$m" "${opts[@]}" || rc=1
done
exit $rc
