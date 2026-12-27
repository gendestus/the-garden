#!/usr/bin/env bash
# Run from any directory with bash path/to/collect.sh G001-B [--stage].
set -euo pipefail
cd -- "$(dirname -- "$0")"
study=${1:-G001-B}
if [[ $# -gt 2 || ( $study != G001 && $study != G001-B && $study != G001-C && $study != G001-D && $study != G001-E && $study != G001-F && $study != G001-G && $study != G002 && $study != G002-B && $study != G002-C && $study != G002-D && $study != G003 && $study != G003-pilot && $study != G003-B && $study != G003-C && $study != G003-D && $study != G003-E && $study != G003-F && $study != G003-G && $study != G003-H && $study != G003-I && $study != G003-J && $study != G003-K && $study != G003-L && $study != G003-M && $study != G003-N && $study != G003-O && $study != G004 && $study != G005 && $study != G006 && $study != G007 && $study != G008 && $study != G009 && $study != G010 && $study != G011 ) || ( -n ${2:-} && $2 != --stage ) ]]; then
    echo 'Usage: bash collect.sh [G001|G001-B|G001-C|G001-D|G001-E|G001-F|G001-G|G002|G002-B|G002-C|G002-D|G003-pilot|G003|G003-B|G003-C|G003-D|G003-E|G003-F|G003-G|G003-H|G003-I|G003-J|G003-K|G003-L|G003-M|G003-N|G003-O|G004|G005|G006|G007|G008|G009|G010|G011] [--stage]' >&2
    exit 2
fi
mkdir -p artifacts
dest=artifacts/$study
if [[ -L artifacts || -L $dest ]]; then
    echo 'Refusing a symlinked artifact destination.' >&2
    exit 1
fi
tmp=$(mktemp -d artifacts/.collect.XXXXXXXX)
trap 'rm -rf -- "$tmp"' EXIT
bundle=$tmp/bundle
if [[ $study == G001-B ]]; then
    python transfer.py --output "$bundle"
elif [[ $study == G001-E ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python context_study.py --output "$bundle"
elif [[ $study == G001-F ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python noise_study.py --output "$bundle"
elif [[ $study == G001-G ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python contact_study.py --output "$bundle"
elif [[ $study == G002 ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python island_study.py --workers "${GARDEN_WORKERS:-4}" --output "$bundle"
elif [[ $study == G002-B ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python winter_study.py --workers "${GARDEN_WORKERS:-4}" --output "$bundle"
elif [[ $study == G002-C ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python company_study.py --workers "${GARDEN_WORKERS:-4}" --output "$bundle"
elif [[ $study == G002-D ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python compass_study.py --workers "${GARDEN_WORKERS:-4}" --output "$bundle"
elif [[ $study == G003-pilot || $study == G003 ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python commons_study.py "$study" --workers "${GARDEN_WORKERS:-4}" --output "$bundle"
elif [[ $study == G003-B ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python apprenticeship_study.py --workers "${GARDEN_WORKERS:-4}" --output "$bundle"
elif [[ $study == G003-C ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python silence_study.py --workers "${GARDEN_WORKERS:-4}" --output "$bundle"
elif [[ $study == G003-D ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python rosetta_study.py --workers "${GARDEN_WORKERS:-4}" --output "$bundle"
elif [[ $study == G003-E ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python first_word_study.py --workers "${GARDEN_WORKERS:-4}" --output "$bundle"
elif [[ $study == G003-F ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python restless_study.py --workers "${GARDEN_WORKERS:-4}" --output "$bundle"
elif [[ $study == G003-G ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python four_ticks_study.py --workers "${GARDEN_WORKERS:-4}" --output "$bundle"
elif [[ $study == G003-H ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python which_way_study.py --workers "${GARDEN_WORKERS:-4}" --output "$bundle"
elif [[ $study == G003-I ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python second_knock_study.py --workers "${GARDEN_WORKERS:-4}" --output "$bundle"
elif [[ $study == G003-J ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python return_signal_study.py --workers "${GARDEN_WORKERS:-4}" --output "$bundle"
elif [[ $study == G003-K ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python reply_study.py --workers "${GARDEN_WORKERS:-4}" --output "$bundle"
elif [[ $study == G003-L ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python quiet_study.py --workers "${GARDEN_WORKERS:-4}" --output "$bundle"
elif [[ $study == G003-M ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python audience_study.py --workers "${GARDEN_WORKERS:-4}" --output "$bundle"
elif [[ $study == G003-N ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python wild_study.py --workers "${GARDEN_WORKERS:-4}" --output "$bundle"
elif [[ $study == G003-O ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python partners_study.py --workers "${GARDEN_WORKERS:-4}" --output "$bundle"
elif [[ $study == G004 ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python season_study.py --workers "${GARDEN_WORKERS:-4}" --output "$bundle"
elif [[ $study == G005 ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python generations_study.py --workers "${GARDEN_WORKERS:-4}" --output "$bundle"
elif [[ $study == G006 ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python crossing_study.py --workers "${GARDEN_WORKERS:-4}" --output "$bundle"
elif [[ $study == G007 ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python granary_study.py --workers "${GARDEN_WORKERS:-4}" --output "$bundle"
elif [[ $study == G008 ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python contributors_study.py --workers "${GARDEN_WORKERS:-4}" --output "$bundle"
elif [[ $study == G009 ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python inheritance_study.py --workers "${GARDEN_WORKERS:-4}" --output "$bundle"
elif [[ $study == G010 ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python last_harvest_study.py --workers "${GARDEN_WORKERS:-4}" --output "$bundle"
elif [[ $study == G011 ]]; then
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python forecast_study.py --workers "${GARDEN_WORKERS:-4}" --output "$bundle"
elif [[ $study == G001-C || $study == G001-D ]]; then
    python followup.py "$study" --output "$bundle"
else
    # Publish a compact subset. Never glob the run directory or include checkpoints.
    mkdir "$bundle"
    cp runs/G001/{confirm,pilot}.csv "$bundle/"
    python report.py "$bundle/confirm.csv" > "$bundle/field-note-03.md"
    for seed in {1001..1024}; do
        for arm in connected cut; do
            src=runs/G001/$seed/$arm
            dst=$bundle/populations/$seed/$arm
            mkdir -p "$dst"
            cp "$src"/{manifest.json,metrics.csv,tables.json} "$dst/"
            if [[ $arm == connected ]]; then
                cp "$src/mechanism.json" "$dst/"
            fi
        done
    done
    python - "$bundle" <<'PY'
import sys
from pathlib import Path
from transfer import load_study
load_study(Path(sys.argv[1]))
PY
fi

# Compare the whole allowlist first. Never replace a different publication.
files=()
while IFS= read -r -d '' src; do
    path=$dest/${src#"$bundle/"}
    if [[ -L $path ]] || { [[ -e $path ]] && ! cmp -s "$src" "$path"; }; then
        echo "Conflict at $path. Review the existing release before republishing." >&2
        exit 1
    fi
    files+=("$path")
done < <(find "$bundle" -type f -print0)
if [[ ! -e $dest ]]; then
    mv "$bundle" "$dest"
else
    for path in "${files[@]}"; do
        if [[ ! -e $path ]]; then
            mkdir -p "$(dirname "$path")"
            cp "$bundle/${path#"$dest/"}" "$path"
        fi
    done
fi
if [[ ${2:-} == --stage ]]; then
    git add -- "${files[@]}"
    git diff --cached --stat -- "$dest"
fi
echo "Collected ${#files[@]} files in $dest. Review before committing."
