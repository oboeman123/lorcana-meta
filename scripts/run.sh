#!/usr/bin/env bash
# Full nightly pipeline. Usage: scripts/run.sh   (from repo root)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; mkdir -p "$ROOT/work" "$ROOT/site"
cd "$ROOT/work"
[ -n "${SKIP_FETCH:-}" ] || python3 "$ROOT/scripts/fetch.py"
for q in bo1 bo3; do python3 "$ROOT/scripts/analyze.py" $q >/dev/null; done
python3 "$ROOT/scripts/inkborn.py" "$ROOT/site" "$ROOT/data/inkborn" || echo "inkborn step failed; continuing"
python3 "$ROOT/scripts/playhub.py" "$ROOT/site" "$ROOT/data/playhub" || echo "playhub step failed; continuing"
python3 "$ROOT/scripts/lorcast.py" "$ROOT/data/lorcast.json" || echo "lorcast step failed; continuing without card images"
python3 "$ROOT/scripts/cardart.py" || echo "cardart step failed; game review keeps old card images"
for q in bo1 bo3; do python3 "$ROOT/scripts/render.py" $q; done
python3 "$ROOT/scripts/snapshot.py" "$ROOT/data/snapshots"
python3 "$ROOT/scripts/community.py" "$ROOT/site" "$ROOT/data/community"
python3 "$ROOT/scripts/history.py" "$ROOT/data/snapshots" "$ROOT/site"
(cd "$ROOT" && python3 scripts/lab/ladder_lab.py && python3 scripts/lab/forecast.py ladder && python3 scripts/lab/forecast.py score >/dev/null && node scripts/lab/mull_lab.js >/dev/null && python3 scripts/lab/report.py) || echo "coach lab failed (non-fatal)"
python3 "$ROOT/scripts/build_site.py" "$ROOT/site"
if [ -z "${SKIP_SHOT:-}" ]; then (cd "$ROOT/scripts" && node shot.js "$ROOT/site"); fi
echo "built $ROOT/site"
