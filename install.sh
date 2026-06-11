#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
EXTENSION_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/nautilus-python/extensions"
CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/share-to-telegram"

mkdir -p "$EXTENSION_DIR" "$CONFIG_DIR"

cp "$SCRIPT_DIR/share_to_telegram.py" "$EXTENSION_DIR/"

if [[ ! -f "$CONFIG_DIR/config.ini" ]]; then
    cp "$SCRIPT_DIR/config.example.ini" "$CONFIG_DIR/config.ini"
    echo "Created $CONFIG_DIR/config.ini — edit telegram_path if Telegram is not auto-detected."
fi

echo "Installed Share via Telegram extension to $EXTENSION_DIR"
echo "Restart Nautilus to load the extension:"
echo "  nautilus -q"
