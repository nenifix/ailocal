#!/bin/bash
# uninstall.sh — ailocal uninstaller
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
echo "=== ailocal uninstaller ==="
echo "Developed by nenifix.com"
echo ""
echo "This will remove ailocal from: $SCRIPT_DIR"
read -p "Are you sure? [y/N] " confirm
[[ "$confirm" =~ ^[Yy]$ ]] || { echo "Aborted."; exit 0; }
pkill -f "ailocal" 2>/dev/null || true
[ -L /usr/local/bin/ailocal ] && sudo rm /usr/local/bin/ailocal 2>/dev/null || true
echo "[stopped] running processes"
echo "To fully delete: rm -rf \"$SCRIPT_DIR\""
echo "ailocal uninstalled."
