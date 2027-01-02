#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
APP="$SCRIPT_DIR/horyhours_notes.py"

if [[ ! -f "$APP" ]]; then
    printf 'erro: horyhours_notes.py não encontrado em %s\n' "$SCRIPT_DIR" >&2
    exit 1
fi

if [[ -x "$SCRIPT_DIR/.venv/bin/python" ]]; then
    PYTHON="$SCRIPT_DIR/.venv/bin/python"
elif command -v python3 >/dev/null 2>&1; then
    PYTHON="python3"
elif command -v python >/dev/null 2>&1; then
    PYTHON="python"
else
    printf 'erro: python3 não encontrado\n' >&2
    exit 1
fi

if ! "$PYTHON" -c 'import PyQt6' >/dev/null 2>&1; then
    printf 'erro: PyQt6 não encontrado em %s\n' "$PYTHON" >&2
    printf 'crie o ambiente com: python3 -m venv .venv && .venv/bin/pip install -r requirements.txt\n' >&2
    exit 1
fi

exec "$PYTHON" "$APP" "$@"
