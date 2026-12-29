#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p runs/M1
flock -n runs/M1/pilot.lock python -m garden_agency.pilot
echo "Review artifacts/M1-pilot/summary.json and retain runs/M1/pilot/ locally."
