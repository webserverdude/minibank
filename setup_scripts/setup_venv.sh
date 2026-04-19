#!/usr/bin/env bash
set -e

APP_DIR="/opt/minibank"
VENV_DIR="$APP_DIR/venv"

echo "==> Creating Python virtual environment"

mkdir -p "$APP_DIR"
cd "$APP_DIR"

if [ ! -d "$VENV_DIR" ]; then
    python3 -m venv venv
    echo "Virtual environment created"
else
    echo "Virtual environment already exists"
fi

echo "==> Activating virtual environment"
source "$VENV_DIR/bin/activate"

echo "==> Upgrading pip"
pip install --upgrade pip

echo "==> Installing dependencies"
pip install flask gunicorn

echo "==> Done"
echo "Activate later with: source $VENV_DIR/bin/activate"