#!/usr/bin/env bash
# Deploy the club's front door, urbanpadel.om.
#
# The page lives in the repo at landing/index.html. It used to live only on the
# server, which meant the one page every visitor sees first had no history and
# no way to review a change before it went out.
#
# Run `node ops/check-landing.mjs` first: it renders the page at 1440/390/360
# and with reduced motion, and fails on clipped text, poor contrast, a hidden
# section, an empty clips row or a stretched image.
set -euo pipefail

cd "$(dirname "$0")/.."
WEB=/var/www/urbanpadel.om/public

test -f landing/index.html || { echo "no landing/index.html"; exit 1; }

# Every image the page loads, and where it lives in the repo. The archived
# volumes' art (national-stack, blackout-*) stays on the server untouched:
# those sites load their own art from here.
ASSETS="brand/landing/hero-court.jpg brand/landing/hero-court.webp
        brand/landing/headliners-feature.jpg brand/landing/headliners-feature.webp
        brand/landing/headliners-card.jpg brand/landing/headliners-card.webp
        brand/landing/uprising-lockup.webp brand/landing/up-mark-cream.png
        brand/landing/savemyplay-logo.png
        brand/landing/headliners-logo.webp"

echo "==> assets"
scp -q $ASSETS urbanpadel:/tmp/
NAMES=$(for f in $ASSETS; do printf '/tmp/%s ' "$(basename "$f")"; done)
ssh urbanpadel "cp $NAMES $WEB/assets/"

echo "==> page"
scp -q landing/index.html urbanpadel:/tmp/landing.html
ssh urbanpadel "cp /tmp/landing.html $WEB/index.html && \
                echo '    ' \$(stat -c%s $WEB/index.html) bytes"

echo "==> verify"
# Byte-for-byte, not just 200: Cloudflare happily serves a cached copy of the
# art from before it was fixed, which looks identical to a successful deploy.
# Checked at the BARE url, which is the one the page asks for.
V=$(date +%s)
BAD=0
for f in $ASSETS; do
  L=$(sha256sum "$f" | cut -c1-16)
  R=$(curl -s "https://urbanpadel.om/assets/$(basename "$f")" | sha256sum | cut -c1-16)
  if [ "$L" = "$R" ]; then printf "    %-34s matches local\n" "$(basename "$f")"
  else printf "    %-34s STALE (%s vs %s)\n" "$(basename "$f")" "$R" "$L"; BAD=1; fi
done

BODY=$(curl -s "https://urbanpadel.om/?v=$V")
# The strings that prove THIS page landed, not just that a page did: the
# running volume, the club's own headline, the UPRISING markers the weekly
# build writes into, and the last finished volume with its champion.
for need in "headliners.urbanpadel.om" "Padel nights" "headliners-feature.webp" "<!--UP:WHEN-->" \
            "Muscat Heist" "Aamir Al Saadi" "id=\"clips-strip\""; do
  if grep -qF "$need" <<<"$BODY"; then printf "    %-34s yes\n" "contains '$need'"
  else printf "    %-34s NO\n" "contains '$need'"; BAD=1; fi
done
[ "$BAD" = 0 ] && echo "    front door deployed" || { echo "!! something above did not land"; exit 1; }
