#!/usr/bin/env bash
set -euo pipefail

if [[ ${EUID} -ne 0 ]]; then
  echo "Run this installer with sudo." >&2
  exit 1
fi

APP_DIR=/opt/pi-gpio-network-gateway
SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)

apt-get update
apt-get install -y python3 python3-venv
install -d -m 0755 "$APP_DIR"
install -m 0644 "$SCRIPT_DIR/app.py" "$APP_DIR/app.py"
install -m 0644 "$SCRIPT_DIR/requirements.txt" "$APP_DIR/requirements.txt"
if [[ ! -e "$APP_DIR/config.json" ]]; then
  install -m 0644 "$SCRIPT_DIR/config.example.json" "$APP_DIR/config.json"
fi
python3 -m venv "$APP_DIR/.venv"
"$APP_DIR/.venv/bin/pip" install --upgrade pip
"$APP_DIR/.venv/bin/pip" install -r "$APP_DIR/requirements.txt"
install -m 0644 "$SCRIPT_DIR/pi-gpio-network-gateway.service" /etc/systemd/system/pi-gpio-network-gateway.service
touch /var/log/pi-gpio-network-gateway.log
chmod 0644 /var/log/pi-gpio-network-gateway.log
systemctl daemon-reload
systemctl enable --now pi-gpio-network-gateway.service
echo "Installed. Open http://$(hostname -I | awk '{print $1}'):8080"

