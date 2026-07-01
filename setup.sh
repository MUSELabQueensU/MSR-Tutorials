#!/usr/bin/env bash
# Creates the Python environment for this series and registers it with Jupyter.
# The environment lives on your internal disk, never on the external drive:
# exFAT drives cannot hold the symlinks a virtualenv needs.
set -euo pipefail

VENV="${MSR_VENV:-$HOME/.venvs/msr-tutorials}"
PY="${MSR_PYTHON:-python3.13}"

if ! command -v "$PY" >/dev/null 2>&1; then
  echo "Cannot find $PY on your PATH."
  echo "Install it with:  brew install python@3.13"
  echo "Or point this script at another interpreter:  MSR_PYTHON=python3.12 ./setup.sh"
  exit 1
fi

echo "Creating environment at $VENV using $($PY -V)"
"$PY" -m venv "$VENV"
"$VENV/bin/pip" install --quiet --upgrade pip setuptools wheel

echo "Installing packages, this takes about two minutes"
"$VENV/bin/pip" install --quiet -r "$(dirname "$0")/requirements.txt"

echo "Registering the Jupyter kernel"
"$VENV/bin/python" -m ipykernel install --user \
  --name msr-tutorials --display-name "MSR Tutorials (Python 3.13)"

echo "Running the smoke test"
"$VENV/bin/python" - <<'PYEOF'
import numpy, pandas, scipy, sklearn, matplotlib, seaborn, requests
from tslearn.clustering import TimeSeriesKMeans
print("pandas", pandas.__version__, "| numpy", numpy.__version__, "| scipy", scipy.__version__)
print("tslearn imported, Soft-DTW available")
PYEOF

if [ ! -f "$(dirname "$0")/.env" ]; then
  cp "$(dirname "$0")/.env.example" "$(dirname "$0")/.env"
  echo "Created .env from the template. Put your GitHub token in it when you reach notebook 02."
fi

cat <<'MSG'

Setup finished. Start the series with:

    jupyter notebook notebooks/00-hello-jupyter.ipynb

In the notebook, choose Kernel > Change kernel > "MSR Tutorials (Python 3.13)".
MSG
