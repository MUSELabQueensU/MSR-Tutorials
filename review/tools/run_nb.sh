#!/usr/bin/env bash
# Execute a notebook from a fresh kernel, export HTML, and shoot full-page PNGs.
# Build tooling for this series, not learner-facing material.
#
# Usage: review/tools/run_nb.sh notebooks/00-hello-jupyter.ipynb
set -uo pipefail

NB="$1"
NUM="$(basename "$NB" | cut -c1-2)"
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
VENV="$HOME/.venvs/msr-tutorials"
HTML_DIR="$ROOT/review/html"
SHOT_DIR="$ROOT/review/screenshots/$NUM"

mkdir -p "$HTML_DIR" "$SHOT_DIR"
cd "$ROOT"

echo "executing $NB from a fresh kernel"
# Every notebook must reach its last cell with no credentials. Forcing the
# offline path with an environment variable is race-free, where renaming .env
# out of the way is not when several agents share the tree.
export MSR_NO_TOKEN="${MSR_NO_TOKEN:-1}"
unset GITHUB_TOKEN
START=$(date +%s)
"$VENV/bin/jupyter" nbconvert --to notebook --execute --inplace \
  --ExecutePreprocessor.timeout=600 \
  --ExecutePreprocessor.kernel_name=msr-tutorials \
  "$NB" 2>&1 | tail -25
STATUS=${PIPESTATUS[0]}
END=$(date +%s)
echo "exit=$STATUS  wall=$((END-START))s"

if [ "$STATUS" -ne 0 ]; then
  echo "EXECUTION FAILED, stopping before screenshots"
  exit "$STATUS"
fi

echo "exporting html"
"$VENV/bin/jupyter" nbconvert --to html --output-dir "$HTML_DIR" "$NB" 2>&1 | tail -3

HTML="$HTML_DIR/$(basename "${NB%.ipynb}").html"
if [ ! -f "$HTML" ]; then
  echo "no html produced at $HTML"
  exit 1
fi

if "$VENV/bin/python" -c "import playwright" 2>/dev/null; then
  echo "shooting screenshots into $SHOT_DIR"
  "$VENV/bin/python" "$ROOT/review/tools/shoot.py" "$HTML" "$SHOT_DIR"
else
  echo "playwright unavailable, falling back to reviewing output cells directly"
fi

echo "done: $NB"
