#!/bin/zsh
set -e
APP_DIR="${0:A:h}"
if [[ -x "$APP_DIR/dist/deadline-timer" ]]; then
  exec "$APP_DIR/dist/deadline-timer"
fi
if [[ ! -x "$APP_DIR/.venv/bin/python" ]]; then
  print -u2 -- 'Python environment missing. Run the setup steps in README.md.'
  exit 1
fi
exec "$APP_DIR/.venv/bin/python" "$APP_DIR/launcher.py"
