#!/usr/bin/env bash
# Старый .kz домен на казахстанском сервере -> 301 на новый домен (тот же путь и параметры).
# Запуск: curl -fsSL https://raw.githubusercontent.com/anuken-abdu/evakuator04.kz/main/kz-proxy/redirect.sh | bash -s -- СТАРЫЙ НОВЫЙ
# Пример: ... | bash -s -- evakuator04.kz evakuator04.com
set -euo pipefail
OLD=${1:?старый домен}; NEW=${2:?новый домен}
N=$(echo "$OLD" | tr -c 'a-z0-9\n' '-'); CERT=/etc/letsencrypt/live/www.$OLD
[ -f $CERT/fullchain.pem ] || { echo "нет сертификата $CERT"; exit 1; }
for f in /etc/nginx/sites-enabled/*; do grep -q "server_name.*www.$OLD" "$f" 2>/dev/null && rm -f "$f"; done
rm -f /etc/cron.d/site-$N
cat > /etc/nginx/sites-available/$N-redirect <<H
server {
  listen 80;
  server_name $OLD www.$OLD stats.$OLD;
  location /.well-known/acme-challenge/ { root /var/www/html; }
  location / { return 301 https://\$host\$request_uri; }
}
server {
  listen 443 ssl http2;
  server_name $OLD www.$OLD;
  ssl_certificate $CERT/fullchain.pem; ssl_certificate_key $CERT/privkey.pem;
  return 301 https://www.$NEW\$request_uri;
}
server {
  listen 443 ssl http2;
  server_name stats.$OLD;
  ssl_certificate $CERT/fullchain.pem; ssl_certificate_key $CERT/privkey.pem;
  return 301 https://stats.$NEW\$request_uri;
}
H
ln -sf /etc/nginx/sites-available/$N-redirect /etc/nginx/sites-enabled/$N-redirect
nginx -t && systemctl reload nginx
echo "ГОТОВО: $OLD -> $NEW"
curl -s -o /dev/null -w "%{http_code} -> %{redirect_url}\n" https://www.$OLD/kontakty/
curl -s -o /dev/null -w "%{http_code} -> %{redirect_url}\n" https://$OLD/
