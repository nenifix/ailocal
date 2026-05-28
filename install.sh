#!/usr/bin/env bash
# ailocal installer — Nenifix AI Agent (Python)
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo ""
echo "============================================"
echo "  AILOCAL INSTALLER"
echo "  Nenifix AI Agent"
echo "============================================"
echo ""

# Check Python
if command -v python3 &>/dev/null; then
    PYTHON_MAJOR=$(python3 -c "import sys; print(sys.version_info.major)" 2>/dev/null || echo "0")
    PYTHON_MINOR=$(python3 -c "import sys; print(sys.version_info.minor)" 2>/dev/null || echo "0")
    PYTHON_VERSION="${PYTHON_MAJOR}.${PYTHON_MINOR}"
    if [ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -ge 11 ]; then
        echo "[OK] Python $PYTHON_VERSION"
    else
        echo "[ERROR] Python $PYTHON_VERSION found, but >= 3.11 is required."
        echo "Install from https://www.python.org/downloads/"
        exit 1
    fi
elif command -v python &>/dev/null; then
    PYTHON_MAJOR=$(python -c "import sys; print(sys.version_info.major)" 2>/dev/null || echo "0")
    PYTHON_MINOR=$(python -c "import sys; print(sys.version_info.minor)" 2>/dev/null || echo "0")
    PYTHON_VERSION="${PYTHON_MAJOR}.${PYTHON_MINOR}"
    if [ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -ge 11 ]; then
        echo "[OK] Python $PYTHON_VERSION"
        # Alias python to python3 for the rest
        shopt -s expand_aliases
        alias python3=python
    else
        echo "[ERROR] Python $PYTHON_VERSION found, but >= 3.11 is required."
        echo "Install from https://www.python.org/downloads/"
        exit 1
    fi
else
    echo "[ERROR] Python 3.11+ not found."
    echo "  Install from https://www.python.org/downloads/"
    echo "  Make sure to check 'Add Python to PATH'"
    exit 1
fi

# Check git
if ! command -v git &>/dev/null; then
    echo "[ERROR] git not found. Install git first."
    exit 1
fi

# Clone or update
if [ -d "$SCRIPT_DIR/.git" ]; then
    echo "[INFO] Updating existing repository..."
    cd "$SCRIPT_DIR"
    git pull
else
    echo "[INFO] Cloning ailocal..."
    PARENT_DIR="$(dirname "$SCRIPT_DIR")"
    cd "$PARENT_DIR"
    if [ -d "ailocal" ]; then
        echo "[INFO] Directory exists, entering..."
        cd ailocal
        git pull
    else
        git clone https://github.com/nenifix/ailocal.git
    fi
fi

cd "$SCRIPT_DIR"

# Install via pip
echo "[INFO] Installing ailocal (pip install -e .)..."
pip3 install -e ".[dev]" 2>/dev/null || pip3 install -e . 2>/dev/null || pip install -e .

# Create .env from .env.example if missing
if [ ! -f "$SCRIPT_DIR/.env" ]; then
    if [ -f "$SCRIPT_DIR/.env.example" ]; then
        cp "$SCRIPT_DIR/.env.example" "$SCRIPT_DIR/.env"
        echo "[OK] Created .env from .env.example — please edit it with your credentials."
    else
        echo "[INFO] No .env.example found. You may need to create .env manually."
    fi
else
    echo "[OK] .env already exists."
fi

# Make bin/ launchers executable
if [ -d "$SCRIPT_DIR/bin" ]; then
    chmod +x "$SCRIPT_DIR/bin/"*
    echo "[OK] Bin launchers made executable."
fi

# Check for ailocal_cli.py
if [ -f "$SCRIPT_DIR/ailocal_cli.py" ]; then
    echo "[OK] ailocal_cli.py found."
    chmod +x "$SCRIPT_DIR/ailocal_cli.py" 2>/dev/null || true
fi

echo ""
echo "============================================"
echo "  INSTALLATION COMPLETE"
echo "============================================"
echo ""
echo "Run: python ailocal_cli.py"
echo ""
echo "Commands:"
echo "  ailocal start      Start the gateway"
echo "  ailocal chat       Interactive chat"
echo "  ailocal status     Gateway status"
echo "  ailocal doctor     Run diagnostics"
echo "  ailocal help       Show all commands"
echo ""
echo "Developed by https://nenifix.com"
