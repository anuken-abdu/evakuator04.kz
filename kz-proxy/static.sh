#!/usr/bin/env bash
# Сайт целиком на казахстанском сервере: страницы собираются из GitHub и отдаются nginx напрямую (без Vercel),
# /api/ и /_vercel/ по-прежнему идут в Vercel. Обновление из GitHub — каждую минуту.
# Запуск: curl -fsSL https://raw.githubusercontent.com/anuken-abdu/evakuator04.kz/main/kz-proxy/static.sh | bash -s -- ДОМЕН РЕПОЗИТОРИЙ ПРОЕКТ.vercel.app
# Пример: ... | bash -s -- 01evakuator.kz anuken-abdu/-01 evakuator01.vercel.app
set -euo pipefail
APEX=${1:?домен}; REPO=${2:?репозиторий GitHub}; ORIGIN=${3:?адрес Vercel}
WWW=www.$APEX; STATS=stats.$APEX
N=$(echo "$APEX" | tr -c 'a-z0-9\n' '-'); V=up_$(echo "$N" | tr '-' '_')
D=/srv/sites/$N; CERT=/etc/letsencrypt/live/$WWW
[ -f $CERT/fullchain.pem ] || { echo "Нет сертификата $CERT — сначала add-site.sh"; exit 1; }
export DEBIAN_FRONTEND=noninteractive
command -v git >/dev/null && command -v rsync >/dev/null || { apt-get update -y; apt-get install -y git rsync python3; }
mkdir -p $D/www
[ -d $D/repo/.git ] || git clone -q --depth 1 https://github.com/$REPO.git $D/repo

cat > /usr/local/bin/site-update-$N <<U
#!/bin/sh
# обновление $APEX из GitHub
cd $D/repo || exit 1
git fetch -q --depth 1 origin HEAD || exit 0
if [ "\$(git rev-parse HEAD)" != "\$(git rev-parse FETCH_HEAD)" ] || [ ! -f $D/www/index.html ] || [ "\$1" = "force" ]; then
  git reset -q --hard FETCH_HEAD
  python3 src/build.py >/tmp/build-$N.log 2>&1 && rsync -a --delete dist/ $D/www/ && echo "обновлено: \$(git log -1 --format=%h)"
fi
U
chmod +x /usr/local/bin/site-update-$N
/usr/local/bin/site-update-$N force
echo "* * * * * root flock -n /tmp/site-$N.lock /usr/local/bin/site-update-$N >/dev/null 2>&1" > /etc/cron.d/site-$N

cat > /etc/nginx/snippets/api-$N.conf <<P
resolver 8.8.8.8 1.1.1.1 valid=300s ipv6=off;
set \$$V $ORIGIN;
proxy_pass https://\$$V;
proxy_http_version 1.1;
proxy_ssl_server_name on;
proxy_ssl_name $ORIGIN;
proxy_set_header Host $ORIGIN;
proxy_set_header X-Client-IP \$remote_addr;
proxy_set_header Accept-Encoding "";
proxy_redirect https://$ORIGIN/ /;
P
cat > /etc/nginx/snippets/static-$N.conf <<S
root $D/www;
index index.html;
charset utf-8;
gzip on; gzip_types text/css application/javascript application/json image/svg+xml text/plain application/manifest+json application/xml;
error_page 404 /404.html;
location / { try_files \$uri \$uri/ =404; }
location ~ "^[^.]*[^/]\$" { try_files \$uri @slash; }
location @slash { if (-d \$request_filename) { return 301 https://\$host\$uri/\$is_args\$args; } return 404; }
location ^~ /assets/ { add_header Cache-Control "public, max-age=31536000, immutable"; try_files \$uri =404; }
location = /sw.js { add_header Cache-Control "no-cache"; try_files \$uri =404; }
location = /site.webmanifest { default_type application/manifest+json; add_header Cache-Control "no-cache"; try_files \$uri =404; }
location ^~ /stats/ { add_header X-Robots-Tag "noindex, nofollow"; add_header Cache-Control "no-cache"; try_files \$uri \$uri/ @slash; }
location ^~ /api/ { include snippets/api-$N.conf; }
location ^~ /_vercel/ { include snippets/api-$N.conf; }
add_header X-Content-Type-Options nosniff;
add_header Referrer-Policy strict-origin-when-cross-origin;
S

# убрать прежние конфиги этого домена (прокладку)
for f in /etc/nginx/sites-enabled/*; do [ "$(basename $f)" = "$N" ] && continue; grep -q "server_name.*$WWW" "$f" 2>/dev/null && rm -f "$f" && echo "отключён старый конфиг: $f"; done
cat > /etc/nginx/sites-available/$N <<H
server {
  listen 80;
  server_name $APEX $WWW $STATS;
  location /.well-known/acme-challenge/ { root /var/www/html; }
  location / { return 301 https://\$host\$request_uri; }
}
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
  include snippets/static-$N.conf;
}
server {
  listen 443 ssl http2;
  server_name $STATS;
  ssl_certificate $CERT/fullchain.pem; ssl_certificate_key $CERT/privkey.pem;
  add_header X-Robots-Tag "noindex, nofollow" always;
  location = / { return 302 /stats/; }
  include snippets/static-$N.conf;
}
H
ln -sf /etc/nginx/sites-available/$N /etc/nginx/sites-enabled/$N
nginx -t && systemctl reload nginx

echo; echo "ГОТОВО: $APEX работает прямо с этого сервера"
for u in https://$WWW/ https://$WWW/kontakty https://$WWW/assets/img/og/home.jpg https://$STATS/; do
  curl -s -o /dev/null -A "TelegramBot (like TwitterBot)" -w "%{http_code}  $u\n" "$u"; done
