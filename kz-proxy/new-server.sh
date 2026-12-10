#!/usr/bin/env bash
# Новый казахстанский сервер с нуля: все сайты сразу (страницы с этого сервера, обновление из GitHub каждую минуту).
# Ubuntu 22.04/24.04, от root:
#   curl -fsSL https://raw.githubusercontent.com/anuken-abdu/evakuator04.kz/main/kz-proxy/new-server.sh | bash
# Перед запуском A-записи доменов (@, www, stats) должны указывать на IP этого сервера.
set -euo pipefail
B=https://raw.githubusercontent.com/anuken-abdu/evakuator04.kz/main/kz-proxy
SITES="evakuator04.kz|anuken-abdu/evakuator04.kz|evakuator04.vercel.app
01evakuator.kz|anuken-abdu/-01|evakuator01.vercel.app"

export DEBIAN_FRONTEND=noninteractive
apt-get update -y
apt-get install -y nginx certbot git rsync dnsutils curl ufw python3
mkdir -p /var/www/html
# переменные города для старых конфигов (пустые — город определяет Vercel)
cat > /etc/nginx/conf.d/00-geo.conf <<'G'
map $host $geo_city { default ""; }
map $host $geo_country { default ""; }
G
rm -f /etc/nginx/sites-enabled/default
nginx -t && systemctl enable --now nginx && systemctl reload nginx
ufw allow OpenSSH >/dev/null; ufw allow 'Nginx Full' >/dev/null; ufw --force enable >/dev/null

echo "$SITES" | while IFS='|' read -r DOMAIN REPO ORIGIN; do
  [ -n "$DOMAIN" ] || continue
  echo; echo "===== $DOMAIN ====="
  curl -fsSL $B/add-site.sh | bash -s -- "$DOMAIN" "$ORIGIN"
  curl -fsSL $B/static.sh | bash -s -- "$DOMAIN" "$REPO" "$ORIGIN"
done
echo; echo "ВСЁ ГОТОВО. Проверьте check-host.net для каждого сайта."
