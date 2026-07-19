#!/usr/bin/env bash
# Run this ONCE on a fresh Oracle Cloud "Always Free" Ubuntu VM, after the
# project folder has been copied to ~/build (e.g. via scp).
#
# Usage: ./setup.sh <hostname>
#   <hostname> is your public hostname, e.g. 123-45-67-89.sslip.io
#   (sslip.io / nip.io resolve "<ip-with-dashes>.sslip.io" to that IP for
#   free, so you get a real HTTPS cert without owning a domain.)
set -euo pipefail

HOSTNAME="${1:?Usage: ./setup.sh <hostname>, e.g. 123-45-67-89.sslip.io}"
PROJECT_DIR="$HOME/build"

echo "==> Installing system packages"
sudo apt-get update -y
sudo apt-get install -y python3-venv python3-pip nginx-light debian-keyring debian-archive-keyring apt-transport-https curl

echo "==> Installing Caddy (automatic HTTPS reverse proxy)"
if ! command -v caddy >/dev/null; then
  curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | sudo gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
  curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' | sudo tee /etc/apt/sources.list.d/caddy-stable.list
  sudo apt-get update -y
  sudo apt-get install -y caddy
fi
sudo systemctl stop nginx || true
sudo systemctl disable nginx || true

echo "==> Opening firewall ports (80, 443)"
sudo iptables -C INPUT -p tcp --dport 80 -j ACCEPT 2>/dev/null || sudo iptables -I INPUT 6 -p tcp --dport 80 -j ACCEPT
sudo iptables -C INPUT -p tcp --dport 443 -j ACCEPT 2>/dev/null || sudo iptables -I INPUT 6 -p tcp --dport 443 -j ACCEPT
sudo netfilter-persistent save 2>/dev/null || true

echo "==> Creating backend virtualenv"
cd "$PROJECT_DIR/backend"
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
deactivate

if [ ! -f "$PROJECT_DIR/backend/.env" ]; then
  cp "$PROJECT_DIR/backend/.env.example" "$PROJECT_DIR/backend/.env"
  echo "!! Created backend/.env from the example — edit it now and set GROQ_API_KEY, then re-run 'sudo systemctl restart rag-backend' !!"
fi

echo "==> Installing systemd service"
sudo cp "$PROJECT_DIR/deploy/rag-backend.service" /etc/systemd/system/rag-backend.service
sudo sed -i "s|__PROJECT_DIR__|$PROJECT_DIR|g; s|__USER__|$USER|g" /etc/systemd/system/rag-backend.service
sudo systemctl daemon-reload
sudo systemctl enable --now rag-backend

echo "==> Configuring Caddy (automatic HTTPS for $HOSTNAME)"
sudo tee /etc/caddy/Caddyfile > /dev/null <<EOF
$HOSTNAME {
    reverse_proxy 127.0.0.1:8000
}
EOF
sudo systemctl restart caddy

echo "==> Done. Backend should be live at: https://$HOSTNAME"
echo "==> Remember: also open TCP 80/443 in the Oracle Cloud VCN Security List (console), not just the OS firewall."
