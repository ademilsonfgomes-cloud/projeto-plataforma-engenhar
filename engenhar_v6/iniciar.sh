#!/usr/bin/env bash
# Engenhar CAD AI V6 - Linux / macOS
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ]; then
  echo "Preparando o programa pela primeira vez..."
  python3 -m venv .venv || { echo "Instale o Python 3.11+"; exit 1; }
fi
.venv/bin/python -m pip install -q --disable-pip-version-check -r requirements.txt
exec .venv/bin/python -m app.server
