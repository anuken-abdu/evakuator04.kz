#!/usr/bin/env bash
# Добавить ещё один сайт на казахстанский сервер-прокладку (после install.sh).
# Запуск: curl -fsSL https://raw.githubusercontent.com/anuken-abdu/evakuator04.kz/main/kz-proxy/add-site.sh | bash -s -- ДОМЕН ПРОЕКТ.vercel.app
# Пример: ... | bash -s -- evakuator01.kz evakuator01.vercel.app
# Подключает: домен (перенаправление на www), www и stats (панель статистики /stats/).
set -euo pipefail
APEX=${1:?укажите домен, например evakuator01.kz}
ORIGIN=${2:?укажите адрес Vercel, например evakuator01.vercel.app}
WWW=www.$APEX; STATS=stats.$APEX
N=$(echo "$APEX" | tr -c 'a-z0-9\n' '-')
EMAIL=${EMAIL:-admin@$APEX}

mkdir -p /var/cache/nginx/$N /var/www/html
cat > /etc/nginx/conf.d/20-$N-cache.conf <<C
proxy_cache_path /var/cache/nginx/$N levels=1:2 keys_zone=$N:10m max_size=300m inactive=7d use_temp_path=off;
C
cat > /etc/nginx/snippets/proxy-$N.conf <<P
resolver 8.8.8.8 1.1.1.1 valid=300s ipv6=off;
set \$up_$(echo $N | tr '-' '_') $ORIGIN;
proxy_pass https://\$up_$(echo $N | tr '-' '_');
proxy_http_version 1.1;
proxy_ssl_server_name on;
proxy_ssl_name $ORIGIN;
proxy_set_header Host $ORIGIN;
proxy_set_header X-Client-IP \$remote_addr;
proxy_set_header X-Geo-City \$geo_city;
proxy_set_header X-Geo-Country \$geo_country;
proxy_set_header X-Forwarded-Proto https;
proxy_set_header Accept-Encoding "";
proxy_redirect https://$ORIGIN/ /;
proxy_read_timeout 60s;
P
cat > /etc/nginx/sites-available/$N <<H
server {
  listen 80;
  server_name $APEX $WWW $STATS;
  location /.well-known/acme-challenge/ { root /var/www/html; }
  location / { return 301 https://\$host\$request_uri; }
}
H
ln -sf /etc/nginx/sites-available/$N /etc/nginx/sites-enabled/$N
nginx -t && systemctl reload nginx

MYIP=$(curl -fsS4 https://api.ipify.org || hostname -I | awk '{print $1}')
for i in $(seq 1 60); do
  ok=1; for h in $APEX $WWW $STATS; do [ "$(dig +short A $h @8.8.8.8 | tail -1)" = "$MYIP" ] || ok=0; done
  [ $ok = 1 ] && break
  echo "Жду, пока A-записи $APEX, www и stats укажут на $MYIP ... ($i/60)"; sleep 30
done

certbot certonly --webroot -w /var/www/html -d $WWW -d $APEX -d $STATS --non-interactive --agree-tos -m "$EMAIL" --keep-until-expiring
CERT=/etc/letsencrypt/live/$WWW
cat >> /etc/nginx/sites-available/$N <<H
server {
  listen 443 ssl http2;
  server_name $APEX;
  ssl_certificate $CERT/fullchain.pem; ssl_certificate_key $CERT/privkey.pem;
  return 301 https://$WWW\$request_uri;
}
server {
  listen 443 ssl http2;
  server_name $WWW;
  ssl_certificate $CERT/fullchain.pem; ssl_certificate_key $CERT/privkey.pem;
  add_header Strict-Transport-Security "max-age=63072000" always;
  gzip on; gzip_types text/css application/javascript application/json image/svg+xml text/plain application/manifest+json;
  location /api/ { include snippets/proxy-$N.conf; }
  location /assets/ { include snippets/proxy-$N.conf; proxy_cache $N; proxy_cache_valid 200 7d; proxy_ignore_headers Set-Cookie; }
  location / { include snippets/proxy-$N.conf; }
}
server {
  listen 443 ssl http2;
  server_name $STATS;
  ssl_certificate $CERT/fullchain.pem; ssl_certificate_key $CERT/privkey.pem;
  add_header X-Robots-Tag "noindex, nofollow" always;
  location = / { return 302 /stats/; }
  location / { include snippets/proxy-$N.conf; }
}
H
nginx -t && systemctl reload nginx
grep -q renew_hook /etc/letsencrypt/renewal/$WWW.conf 2>/dev/null || echo "renew_hook = systemctl reload nginx" >> /etc/letsencrypt/renewal/$WWW.conf

echo; echo "ГОТОВО: $APEX"
curl -s -o /dev/null -w "www: %{http_code}\n" https://$WWW/ || true
curl -s -o /dev/null -w "stats: %{http_code}\n" https://$STATS/stats/ || true
curl -s -o /dev/null -w "отчёт: %{http_code}\n" -X POST -H 'content-type: application/json' -A 'Mozilla/5.0 (Linux; Android 14) Mobile' --data '{"t":"pv","p":"/proverka/"}' https://$WWW/api/hit/ || true
