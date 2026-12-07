#!/usr/bin/env bash
# Deploy the Muscat Heist app (heist-index.html) and the assets it reads.
#
#   python3 build-heist-app.py && bash ops/deploy-heist.sh          -> /preview/
#   python3 build-heist-app.py && ROOT=1 bash ops/deploy-heist.sh   -> the front page (from Tue 1 Dec)
#
# version.txt must carry the build id the page was STAMPED with (every volume's
# rule): the update check fetches /version.txt from the SITE ROOT, so it is
# written there in both modes, or a preview build would reload itself forever.
# Never on a night being played — check the clock against heist-season.json.
set -euo pipefail
cd "$(dirname "$0")/.."
HOST=heist.urbanpadel.om
WEB=/var/www/$HOST/public
DIR=$WEB/preview; [ "${ROOT:-}" = 1 ] && DIR=$WEB
PAGE=heist-index.html
test -f "$PAGE" || { echo "no $PAGE — run: python3 build-heist-app.py"; exit 1; }
BID=$(cat "$PAGE.version")
grep -q "\"$BID\"" "$PAGE" || { echo "!! the page is not stamped with $BID — rebuild"; exit 1; }

# a night being played: 17:00-23:00 Muscat on any date in the season's nights
NOW=$(TZ=Asia/Muscat date +%Y-%m-%dT%H)
python3 - "$NOW" <<'PY' || { echo "!! a Heist night is being played right now — not deploying"; exit 1; }
import json, os, sys  # NIGHT_OK=1: the owner has said to deploy into the night
d, h = sys.argv[1].split("T")
nights = json.load(open("heist-season.json"))["nights"]
sys.exit(1 if d in nights and 17 <= int(h) < 23 and not os.environ.get("NIGHT_OK") else 0)
PY

echo "==> build $BID -> $DIR"
# PAGE_ONLY=1: ship just the page, gzipped (~370KB instead of 1.4MB plus every
# painting and font). Added 2 Dec 2026, when the VPS link fell to ~16-40KB/s and
# the full deploy died mid-scp nine times running while only the page had changed.
if [ "${PAGE_ONLY:-}" = 1 ]; then
  gzip -9c "$PAGE" > /tmp/heist-page.gz
  scp -q -C /tmp/heist-page.gz urbanpadel:/tmp/heist-page.gz
  ssh urbanpadel "set -e; gunzip -c /tmp/heist-page.gz > $DIR/index.html.new
    grep -q '\"$BID\"' $DIR/index.html.new
    mv $DIR/index.html.new $DIR/index.html; echo $BID > $WEB/version.txt; chmod 644 $DIR/index.html $WEB/version.txt"
  LIVE=$(curl -s --max-time 30 "https://$HOST/version.txt?v=$RANDOM" | tr -d '\n')
  [ "$LIVE" = "$BID" ] && { echo "page only: live $BID"; exit 0; } || { echo "!! live says '$LIVE', want $BID"; exit 1; }
fi
ssh urbanpadel "mkdir -p $DIR/assets/art $DIR/assets/fonts/brand $DIR/assets/fonts/heist"
scp -q "$PAGE" urbanpadel:$DIR/index.html.new
scp -q brand/heist/art/*.jpg brand/heist/art/*.webp urbanpadel:$DIR/assets/art/
scp -q brand/heist/up-logo-tight.png brand/heist/heist-logo.png brand/heist/heist-logo.webp brand/heist/heist-noface.jpg brand/national/history.json urbanpadel:$DIR/assets/
# the link preview, the icons and the home-screen manifest live at the SITE ROOT
# in both modes, so a link shared before launch day unfurls with its picture
scp -q brand/heist/posts/og-card.jpg brand/heist/favicon-64.png brand/heist/apple-touch-icon.png brand/heist/icon-192.png \
  brand/heist/icon-512.png brand/heist/icon-maskable-512.png brand/heist/manifest.webmanifest urbanpadel:$WEB/
# before launch the site root is a holding page: refresh it (it carries the link
# preview) — but only while it IS the holding page, never over the live app
if [ "${ROOT:-}" != 1 ]; then
  scp -q heist-holding.html urbanpadel:/tmp/heist-holding.html
  ssh urbanpadel "grep -q 'id=\"root\"' $WEB/index.html 2>/dev/null || install -m 644 /tmp/heist-holding.html $WEB/index.html"
fi
# the inherited all-time plate fetches /assets/history.json from the SITE ROOT
ssh urbanpadel "mkdir -p $WEB/assets"; scp -q brand/national/history.json urbanpadel:$WEB/assets/
scp -q brand/fonts/*.woff2 brand/fonts/fonts.css urbanpadel:$DIR/assets/fonts/brand/
scp -q brand/heist/fonts/*.woff2 brand/heist/fonts/fonts.css urbanpadel:$DIR/assets/fonts/heist/
ssh urbanpadel "set -e
  mv $DIR/index.html.new $DIR/index.html
  echo $BID > $WEB/version.txt
  chmod 644 $DIR/index.html $WEB/version.txt"

# as a visitor sees it, through Cloudflare
PATHP=/; [ "${ROOT:-}" = 1 ] || PATHP=/preview/
for u in "$PATHP" /version.txt /state "${PATHP}assets/up-logo-tight.png" "${PATHP}assets/heist-logo.webp" "${PATHP}assets/fonts/heist/fonts.css"; do
  printf '%-40s %s\n' "$u" "$(curl -s -o /dev/null --max-time 20 -w '%{http_code} %{content_type}' "https://$HOST$u" || echo unreachable)"
done
LIVE=$(curl -s --max-time 20 "https://$HOST/version.txt" | tr -d '\n')
[ "$LIVE" = "$BID" ] && echo "version.txt matches the page: $BID" || { echo "!! version.txt says '$LIVE', the page is $BID"; exit 1; }
