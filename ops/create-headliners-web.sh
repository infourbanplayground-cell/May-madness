#!/usr/bin/env bash
# HEADLINERS: the vhost, the artwork service (3015) and the reveal cron.
# Run from the repo, after ops/create-headliners.sh. Idempotent.
#
# Player portraits stay Heist's (heist-api, 3012): one portrait store, so a photo
# uploaded once shows in both. Champion art and line-up art are per season, so
# they get their own copy of the same service with its own folders and its own
# season file, WHICH CARRIES NO GENRES: /api/loot prints it to anybody.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 - <<'PY'
import json, re
s = json.load(open("headliners-season.json"))
json.dump({"nights": s["nights"], "episodes": [{"code": f"Night {i+1}", "title": ""} for i in range(len(s["nights"]))]}, open("/tmp/hl-public-season.json", "w"))
a = open("heist-api/api.js").read()
def sub(x, y, n=None):
    global a
    k = a.count(x); assert k and (n is None or k == n), (x, k); a = a.replace(x, y)
sub('"/var/www/heist.urbanpadel.om/public/loot"', '"/var/www/headliners.urbanpadel.om/public/loot"', 1)
sub('"/var/www/heist.urbanpadel.om/public/lineup"', '"/var/www/headliners.urbanpadel.om/public/lineup"', 1)
sub("get(3013,", "get(3014,")
sub("heist-season.json", "season.json")
sub("Muscat Heist API", "HEADLINERS art API")
open("/tmp/hl-art-api.js", "w").write(a)
PY
ssh urbanpadel 'mkdir -p /opt/headliners-art /opt/headliners-api/tour/looks /var/www/headliners.urbanpadel.om/public/{loot,lineup,looks,assets}'
scp -q /tmp/hl-art-api.js urbanpadel:/opt/headliners-art/api.js
scp -q /tmp/hl-public-season.json urbanpadel:/opt/headliners-art/season.json
scp -q ops/headliners-reveal.js headliners-season.json urbanpadel:/opt/headliners-api/tour/
ssh urbanpadel bash -s <<'REMOTE'
set -euo pipefail
cd /opt/headliners-art
[ -d node_modules/express ] || cp -rl /opt/heist-api/node_modules . 
[ -f .env ] || { sed 's/^PORT=.*/PORT=3015/' /opt/heist-api/.env > .env; chmod 600 .env; }
grep -q '^PORT=3015' .env
cat > /etc/systemd/system/headliners-art.service <<'U'
[Unit]
Description=HEADLINERS champion and line-up art
After=network.target headliners-api.service
[Service]
WorkingDirectory=/opt/headliners-art
EnvironmentFile=/opt/headliners-art/.env
ExecStart=/usr/bin/node api.js
Restart=always
RestartSec=3
[Install]
WantedBy=multi-user.target
U
systemctl daemon-reload; systemctl enable headliners-art >/dev/null 2>&1; systemctl restart headliners-art
echo '* * * * * root /usr/bin/node /opt/headliners-api/tour/headliners-reveal.js >> /var/log/headliners-reveal.log 2>&1' > /etc/cron.d/headliners-reveal
VH=/etc/nginx/sites-available/headliners.urbanpadel.om
sed -e 's/heist\.urbanpadel\.om/headliners.urbanpadel.om/g' -e 's/127\.0\.0\.1:3013/127.0.0.1:3014/' -e 's/127\.0\.0\.1:3012/127.0.0.1:3015/' /etc/nginx/sites-available/heist.urbanpadel.om > $VH
python3 - $VH <<'PY'
import sys
p = sys.argv[1]; s = open(p).read()
a = "    location /api/ {"; assert s.count(a) == 1
s = s.replace(a, """    # one portrait store for every season: Heist's
    location = /api/roster { proxy_pass http://127.0.0.1:3012; proxy_set_header Host $host; add_header Cache-Control "no-store" always; }
    location = /tour.js { add_header Cache-Control "no-store"; try_files $uri =404; }
    location /looks/ { add_header Cache-Control "no-cache"; try_files $uri =404; }
""" + a)
a = "    location /players/ {"; assert s.count(a) == 1
s = s.replace(a, a + " alias /var/www/heist.urbanpadel.om/public/players/;")
s = s.replace('immutable"; try_files $uri =404; }\n    location /loot/', 'immutable"; }\n    location /loot/')
s = s.replace("    location /loot/ {", "    location /lineup/ { add_header Cache-Control \"public, max-age=31536000, immutable\"; try_files $uri =404; }\n    location /loot/ {")
open(p, "w").write(s)
PY
ln -sf $VH /etc/nginx/sites-enabled/headliners.urbanpadel.om
nginx -t 2>&1 | tail -1 && systemctl reload nginx
node /opt/headliners-api/tour/headliners-reveal.js
sleep 1; systemctl is-active headliners-art headliners-api heist-api heist-season-api
REMOTE
H=https://headliners.urbanpadel.om
P=$(curl -s $H/api/roster | python3 -c "import json,sys;print(next(p['heist'] for p in json.load(sys.stdin)['players'] if p['heist']))")
for u in /state /tour.js /api/roster "/api/lineup?nights" /api/loot "$P" /looks/n1/look.css; do printf '%-44s %s\n' "$u" "$(curl -s -o /dev/null --max-time 20 -w '%{http_code} %{content_type}' "$H$u")"; done
echo "tour.js: $(curl -s $H/tour.js)"
curl -s "$H/state" "$H/api/loot" "$H/api/lineup?nights" | grep -ciE 'disco|khaliji|hip-hop|vibora' && { echo "!! a genre is public"; exit 1; } || echo "no genre is public"
bash ops/deploy-headliners-photos.sh   # the finalists' photo page hangs on this service
