#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="${1:-.}"

if ! command -v rg >/dev/null 2>&1; then
  echo "rg (ripgrep) is required." >&2
  exit 1
fi

rg --files "$ROOT_DIR" \
  -g '*.py' \
  -g '*.sh' \
  -g '*.md' \
  -g '*.txt' \
  -g '*.toml' \
  -g '*.yaml' \
  -g '*.yml' \
  -g '*.json' \
  | rg -v '/(\.git|\.venv|__pycache__|downloads)/' \
  | rg -v '/ocr/' \
  | tr '\n' '\0' \
  | xargs -0 wc -l \
  | awk '$2 != "total" && $1 > 400 {print $1, $2; found=1} END{exit found?1:0}'
