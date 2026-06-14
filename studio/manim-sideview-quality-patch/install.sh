#!/usr/bin/env sh
# Manim Sideview quality-switcher patch — macOS/Linux installer.
# Usage:
#   ./install.sh                 # auto-detect & patch
#   ./install.sh --uninstall     # revert
#   ./install.sh --dir=/path/to/rickaym.manim-sideview-0.3.1
set -e
if ! command -v node >/dev/null 2>&1; then
  echo "Node.js was not found on PATH. Install Node.js, then re-run (or run: node patch.js)." >&2
  exit 1
fi
DIR=$(cd "$(dirname "$0")" && pwd)
node "$DIR/patch.js" "$@"
