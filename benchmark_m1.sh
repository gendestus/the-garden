#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p runs/M1
out=$(mktemp -d runs/M1/bench.XXXXXXXX)
echo "Benchmark report will be at $out/results/report.json"
python -m garden_agency.benchmark --output "$out/results" "$@"
