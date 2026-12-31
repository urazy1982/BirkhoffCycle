#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
root="$PWD"
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cp src/*.py "$d"
cd "$d"
export PYTHONHASHSEED=0
python transfer.py
python degree.py
python expanded.py
python challenge.py
python uniqueness.py
python audit.py
for x in "$root"/results/*; do
    [[ "$x" == */LICENSE.md ]] && continue
    cmp "$x" "$(basename "$x")"
    echo "matched $(basename "$x")"
done
