#!/bin/sh
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 LOKY_MAX_CPU_COUNT=1
for stage in build forecast storage pipeline bi checks; do
  echo "Running $stage"
  python "$stage.py"
done
python -m unittest -v test_release
if command -v node >/dev/null; then node test_ui.cjs; fi
if [ -n "${DATABASE_URL:-}" ]; then python warehouse.py; fi
