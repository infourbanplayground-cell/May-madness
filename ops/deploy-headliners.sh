#!/usr/bin/env bash
# HEADLINERS: ship the built app. Private at /preview/ until ROOT=1 (from Sun 3 Jan).
#   python3 build-headliners-app.py && bash ops/deploy-headliners.sh        PAGE_ONLY=1 = just the page
# Refuses 17:00-23:00 Muscat on a HEADLINERS or a Heist night (one server) unless NIGHT_OK=1.
# Looks of unrevealed nights go to the private tour folder, never to the web root.
set -euo pipefail
cd "$(dirname "$0")/.."
H=headliners.urbanpadel.om; WEB=/var/www/$H/public; P=headliners-index.html; BID=$(cat $P.version); B=brand/headliners
grep -q "\"$BID\"" $P
python3 - "$(TZ=Asia/Muscat date +%Y-%m-%dT%H)" <<'PY' || { echo "!! a night is being played: not deploying"; exit 1; }
import json, os, sys
d, h = sys.argv[1].split("T"); n = json.load(open("headliners-season.json"))["nights"] + json.load(open("heist-season.json"))["nights"]
sys.exit(d in n and 17 <= int(h) < 23 and not os.environ.get("NIGHT_OK"))
PY
DIR=$WEB/preview; [ "${ROOT:-}" = 1 ] && DIR=$WEB
T=$(mktemp -d); trap 'rm -rf $T' EXIT; mkdir -p $T/page/assets/fonts $T/web
cp $P $T/page/index.html
if [ "${PAGE_ONLY:-}" != 1 ]; then
  cp -r $B/art $T/page/assets/art; cp -r brand/fonts $T/page/assets/fonts/brand; cp -r $B/fonts $T/page/assets/fonts/headliners
  cp $B/logo.webp $B/noface.jpg brand/heist/up-logo-tight.png $T/page/assets/
  cp -r $B/prints $T/web/prints; mkdir -p $T/web/assets; cp brand/national/history.json $T/web/assets/
  cp $B/og-card.jpg $B/favicon-64.png $B/apple-touch-icon.png $B/icon-*.png $B/manifest.webmanifest $T/web/
  # the season is announced on Fri 1 Jan: before that the front page says nothing (HOLD=1 puts the "opens" page up)
  [ -z "${HOLD:-}" ] || cp headliners-holding.html $T/web/index.html
fi
echo "$BID" > $T/web/version.txt
tar -C $T -czf - page web | ssh urbanpadel "set -e; X=\$(mktemp -d); tar -C \$X -xzf -; chmod -R a+rX \$X; mkdir -p $DIR; cp -r \$X/web/. $WEB/; mv \$X/page/index.html $DIR/index.html.new; cp -r \$X/page/. $DIR/; mv $DIR/index.html.new $DIR/index.html; rm -rf \$X"
scp -q ops/headliners-reveal.js headliners-season.json urbanpadel:/opt/headliners-api/tour/
if [ -d $B/looks ]; then tar -C $B -czf - looks | ssh urbanpadel 'tar -C /opt/headliners-api/tour -xzf -'; fi
U=https://$H; PP=/preview/; [ "${ROOT:-}" = 1 ] && PP=/
# Cloudflare adds its own <meta> tags to HTML on the way out, so the bytes are compared on the server and the visitor's copy by its build id
[ "$(ssh urbanpadel "sha256sum < $DIR/index.html")" = "$(sha256sum < $P)" ] && [ "$(curl -s "$U$PP?x=$RANDOM" | grep -c "\"$BID\"")" -ge 1 ] && echo "live page is this build ($BID): $U$PP" || { echo "!! the live page is not this build"; exit 1; }
for u in ${PP}assets/fonts/headliners/fonts.css ${PP}assets/art/art-n01-480.webp /prints/index.json /assets/history.json /og-card.jpg /tour.js; do curl -s -o /dev/null -w "%{http_code} $u\n" $U$u; done
