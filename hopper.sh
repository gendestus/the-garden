#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
case "${1:-run}" in
  run)
    if [[ $# -gt 0 ]]; then shift; fi
    exec python3 -I hopper/run.py "$@"
    ;;
  publish)
    [[ $# == 2 && $2 =~ ^runs/hopper/a00[123467]-[a-z0-9_]+/report\.json$ ]] || {
      echo 'Usage: bash hopper.sh publish runs/hopper/a007-xxxxxxxx/report.json' >&2
      exit 2
    }
    report=$2
    job=$(basename "$(dirname "$report")")
    branch=hopper/$job
    base=$(git rev-parse HEAD)
    python3 -I - "$report" "$base" <<'PY'
import json,sys
from pathlib import Path
p = Path(sys.argv[1])
if p.resolve()!=p.absolute():
    raise SystemExit('Unexpected report path')
r = json.loads(p.read_text())
if r['base']!=sys.argv[2] or r['job']!=p.parent.name.split('-')[0].upper() or r['status'] not in ('review','blocked','failed'):
    raise SystemExit('Use the original checkout and a completed report')
PY
    # Build a single data-only commit without touching the user's index or branch.
    tmp=$(mktemp -d)
    trap 'rm -f "$tmp/index" "$tmp/index.lock"; rmdir "$tmp"' EXIT
    export GIT_INDEX_FILE="$tmp/index"
    git read-tree "$base"
    path="engineering/$job.json"
    blob=$(git hash-object -w --no-filters "$report")
    git update-index --add --cacheinfo "100644,$blob,$path"
    commit=$(git commit-tree "$(git write-tree)" -p "$base" -m "Hopper engineering report $job")
    unset GIT_INDEX_FILE
    git push origin "$commit:refs/heads/$branch"
    echo "https://github.com/gendestus/the-garden/compare/main...$branch"
    if command -v gh >/dev/null && gh auth status >/dev/null 2>&1; then
      gh pr create --repo gendestus/the-garden --base main --head "$branch" --draft \
        --title "Hopper · $job" --body "Engineering proposal for independent review. Source and test results are recorded as JSON. No simulation changes."
    fi
    ;;
  *) echo 'Use run or publish' >&2; exit 2 ;;
esac
