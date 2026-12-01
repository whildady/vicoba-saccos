#!/bin/bash
# ==============================================================================
# KobaFlow - Automated Ubuntu VPS Deployment & Setup Script
# Run this on your Ubuntu 22.04 / 24.04 VPS as root or sudo:
# bash setup_vps.sh
# ==============================================================================

set -e

echo "🚀 [1/6] Inasasisha vifurushi vya mfumo (apt update & upgrade)..."
sudo apt update && sudo apt upgrade -y

echo "📦 [2/6] Inaweka Python3, pip, venv, Nginx, Certbot na Git..."
sudo apt install -y python3 python3-pip python3-venv nginx certbot python3-certbot-nginx git curl ufw

echo "🔒 [3/6] Inaweka ukuta wa ulinzi (UFW Firewall)..."
sudo ufw allow OpenSSH
sudo ufw allow 'Nginx Full'
sudo ufw --force enable

echo "📁 [4/6] Inaweka folda za mfumo na kumbukumbu (/var/log/kobaflow)..."
sudo mkdir -p /var/www/kobaflow
sudo mkdir -p /var/log/kobaflow
sudo chown -R www-data:www-data /var/log/kobaflow

echo "✅ [5/6] Tayari! Hatua zinazofuata:"
echo " 1. Hamisha kodi zako kwenda /var/www/kobaflow (via git clone au scp/rsync)"
echo " 2. Unda python3 -m venv /var/www/kobaflow/venv"
echo " 3. Endesha: /var/www/kobaflow/venv/bin/pip install -r /var/www/kobaflow/requirements.txt"
echo " 4. Weka faili la .env kwenye /var/www/kobaflow/.env"
echo " 5. Nakili deploy/kobaflow.service kwenda /etc/systemd/system/kobaflow.service"
echo " 6. Nakili deploy/kobaflow.nginx.conf kwenda /etc/nginx/sites-available/kobaflow"
echo " 7. sudo ln -s /etc/nginx/sites-available/kobaflow /etc/nginx/sites-enabled/"
echo " 8. sudo systemctl daemon-reload && sudo systemctl enable --now kobaflow"
echo " 9. sudo systemctl restart nginx"
echo " 10. Funga SSL: sudo certbot --nginx -d mfumo.kobaflow.co.tz"
echo "🎉 KobaFlow itakuwa LIVE mtandaoni 100%!"
