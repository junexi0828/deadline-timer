#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ -x .venv/bin/python ]; then
  PYTHON=${PYTHON:-.venv/bin/python}
elif [ -x .venv/Scripts/python.exe ]; then
  PYTHON=${PYTHON:-.venv/Scripts/python.exe}
else
  PYTHON=${PYTHON:-python3}
fi
ICON_ARGS=
case "$(uname -s)" in
  Darwin) ICON_ARGS="--icon assets/deadline-timer.icns" ;;
  Linux) ICON_ARGS="--icon assets/deadline-timer.png" ;;
esac
"$PYTHON" -m PyInstaller --clean --noconfirm --onefile --console --name deadline-timer $ICON_ARGS launcher.py
