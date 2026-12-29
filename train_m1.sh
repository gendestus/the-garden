#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p runs/M1
flock -n runs/M1/paired.lock python -u -m garden_agency.paired 2>&1 | tee -a runs/M1/paired.log
echo "Publish artifacts/M1-paired/ and retain runs/M1/paired/ locally."
