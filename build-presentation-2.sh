#!/usr/bin/env bash

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFIG_FILE="$SCRIPT_DIR/.marprc.yml"

if [ -s "$HOME/.nvm/nvm.sh" ]; then
  source "$HOME/.nvm/nvm.sh"
  nvm use 24 >/dev/null 2>&1 || nvm use 18 >/dev/null 2>&1 || true
fi

npx @marp-team/marp-cli --config-file "$CONFIG_FILE" --pdf --allow-local-files "$SCRIPT_DIR/prezentacja-2.md" -o "$SCRIPT_DIR/prezentacja-2.pdf"
