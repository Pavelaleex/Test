#!/usr/bin/env bash
# Install the Russia-split toolkit on the VPS (Debian/Ubuntu assumed).
# Copies the tool to /opt, installs the systemd timer, runs it once.
set -euo pipefail

DEST=/opt/russia-split-vpn
OUT_DIR=/var/www/vpn

if [[ $EUID -ne 0 ]]; then
    echo "Run as root (sudo $0)" >&2
    exit 1
fi

command -v python3 >/dev/null || { echo "python3 is required"; exit 1; }

SRC="$(cd "$(dirname "$0")/.." && pwd)"

echo "Installing to $DEST ..."
mkdir -p "$DEST" "$OUT_DIR"
cp -r "$SRC/generate.py" "$SRC/templates" "$DEST/"

echo "Installing systemd units ..."
cp "$SRC/systemd/ru-split-update.service" /etc/systemd/system/
cp "$SRC/systemd/ru-split-update.timer" /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now ru-split-update.timer

echo "Running an initial generation ..."
systemctl start ru-split-update.service

echo
echo "Done. Output:"
ls -la "$OUT_DIR"
echo
echo "Serve $OUT_DIR over HTTPS (nginx) so clients can pull allowed-ips.txt,"
echo "or just scp it. Then paste it into your client's AllowedIPs line."
