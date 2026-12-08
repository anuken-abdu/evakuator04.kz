#!/usr/bin/env bash
# Казахстанский сервер-прокладка для evakuator04.kz -> Vercel.
# Запуск на чистом Ubuntu 22.04/24.04 от root:
#   curl -fsSL https://raw.githubusercontent.com/anuken-abdu/evakuator04.kz/main/kz-proxy/install.sh | bash
set -euo pipefail
APEX=evakuator04.kz
WWW=www.evakuator04.kz
STATS=stats.evakuator04.kz
ORIGIN=evakuator04.vercel.app
EMAIL=${EMAIL:-admin@evakuator04.kz}

export DEBIAN_FRONTEND=noninteractive
apt-get update -y
apt-get install -y nginx certbot python3-certbot-nginx libnginx-mod-http-geoip2 curl dnsutils ufw

# База городов по IP (бесплатная DB-IP Lite), обновляется раз в месяц
mkdir -p /var/lib/geoip
cat > /usr/local/bin/geo-update <<'G'
#!/bin/sh
set -e
for m in 0 1; do
  d=$(date -d "-$m month" +%Y-%m)
  if curl -fsSL "https://download.db-ip.com/free/dbip-city-lite-$d.mmdb.gz" -o /tmp/city.mmdb.gz; then
    gunzip -f /tmp/city.mmdb.gz && mv /tmp/city.mmdb /var/lib/geoip/city.mmdb && break
  fi
done
[ -f /var/lib/geoip/city.mmdb ] && systemctl reload nginx 2>/dev/null || true
G
chmod +x /usr/local/bin/geo-update
/usr/local/bin/geo-update || true
echo "17 4 3 * * root /usr/local/bin/geo-update" > /etc/cron.d/geo-update

GEO=""
if [ -f /var/lib/geoip/city.mmdb ]; then
GEO='geoip2 /var/lib/geoip/city.mmdb {
  $geo_city city names en;
  $geo_country country iso_code;
}'
else
GEO='map $host $geo_city { default ""; }
map $host $geo_country { default ""; }'
fi

cat > /etc/nginx/conf.d/00-proxy-common.conf <<C
$GEO
proxy_cache_path /var/cache/nginx/ev04 levels=1:2 keys_zone=ev04:20m max_size=500m inactive=7d use_temp_path=off;
C

cat > /etc/nginx/snippets/ev04-proxy.conf <<'P'
proxy_pass https://evakuator04.vercel.app;
proxy_http_version 1.1;
proxy_ssl_server_name on;
proxy_ssl_name evakuator04.vercel.app;
proxy_set_header Host evakuator04.vercel.app;
proxy_set_header X-Client-IP $remote_addr;
proxy_set_header X-Geo-City $geo_city;
proxy_set_header X-Geo-Country $geo_country;
proxy_set_header X-Forwarded-Proto https;
proxy_set_header Accept-Encoding "";
proxy_redirect https://evakuator04.vercel.app/ /;
proxy_read_timeout 60s;
P

cat > /etc/nginx/sites-available/ev04 <<N
server {
  listen 80; listen [::]:80;
  server_name $APEX $WWW $STATS;
  location /.well-known/acme-challenge/ { root /var/www/html; }
  location / { return 301 https://\$host\$request_uri; }
}
N
ln -sf /etc/nginx/sites-available/ev04 /etc/nginx/sites-enabled/ev04
rm -f /etc/nginx/sites-enabled/default
nginx -t && systemctl reload nginx

ufw allow OpenSSH >/dev/null; ufw allow 'Nginx Full' >/dev/null; ufw --force enable >/dev/null

# Ждём, пока записи домена укажут на этот сервер
MYIP=$(curl -fsS4 https://api.ipify.org || hostname -I | awk '{print $1}')
echo "IP этого сервера: $MYIP"
for i in $(seq 1 60); do
  ok=1
  for h in $APEX $WWW $STATS; do
    [ "$(dig +short A $h @8.8.8.8 | tail -1)" = "$MYIP" ] || ok=0
  done
  [ $ok = 1 ] && break
  echo "Жду, пока A-записи $APEX, $WWW, $STATS укажут на $MYIP ... ($i/60)"; sleep 30
done

certbot certonly --webroot -w /var/www/html -d $WWW -d $APEX -d $STATS \
  --non-interactive --agree-tos -m "$EMAIL" --keep-until-expiring

CERT=/etc/letsencrypt/live/$WWW
cat > /etc/nginx/sites-available/ev04 <<N
server {
  listen 80; listen [::]:80;
  server_name $APEX $WWW $STATS;
  location /.well-known/acme-challenge/ { root /var/www/html; }
  location / { return 301 https://\$host\$request_uri; }
}
server {
  listen 443 ssl http2; listen [::]:443 ssl http2;
  server_name $APEX;
  ssl_certificate $CERT/fullchain.pem; ssl_certificate_key $CERT/privkey.pem;
  return 301 https://$WWW\$request_uri;
}
server {
  listen 443 ssl http2; listen [::]:443 ssl http2;
  server_name $WWW;
  ssl_certificate $CERT/fullchain.pem; ssl_certificate_key $CERT/privkey.pem;
  add_header Strict-Transport-Security "max-age=63072000" always;
  gzip on; gzip_types text/css application/javascript application/json image/svg+xml text/plain application/manifest+json;
  location /api/ { include snippets/ev04-proxy.conf; }
  location /assets/ {
    include snippets/ev04-proxy.conf;
    proxy_cache ev04; proxy_cache_valid 200 7d; proxy_ignore_headers Set-Cookie;
    add_header X-Cache \$upstream_cache_status;
  }
  location / { include snippets/ev04-proxy.conf; }
}
server {
  listen 443 ssl http2; listen [::]:443 ssl http2;
  server_name $STATS;
  ssl_certificate $CERT/fullchain.pem; ssl_certificate_key $CERT/privkey.pem;
  add_header X-Robots-Tag "noindex, nofollow" always;
  location = / { return 302 /stats/; }
  location / { include snippets/ev04-proxy.conf; }
}
N
nginx -t && systemctl reload nginx
echo "renew_hook = systemctl reload nginx" >> /etc/letsencrypt/renewal/$WWW.conf || true

echo
echo "ГОТОВО. Проверка:"
curl -s -o /dev/null -w "www: %{http_code}\n" https://$WWW/ || true
curl -s -o /dev/null -w "apex: %{http_code}\n" https://$APEX/ || true
curl -s -o /dev/null -w "stats: %{http_code}\n" https://$STATS/stats/ || true
