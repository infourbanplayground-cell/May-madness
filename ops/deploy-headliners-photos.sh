#!/usr/bin/env bash
# The finalists' photo page (headliners.urbanpadel.om/photos/) and its private store, on headliners-art (3015). Idempotent.
set -euo pipefail; cd "$(dirname "$0")/.."; H=https://headliners.urbanpadel.om
grep -qiE 'disco|khaliji|hip-hop|vibora|jazz|funk' headliners-photos/index.html headliners-photos/finalists.js && { echo "!! a genre is named"; exit 1; }
node --check headliners-photos/finalists.js
scp -q headliners-photos/finalists.js urbanpadel:/opt/headliners-art/finalists.js
ssh urbanpadel 'mkdir -p /var/www/headliners.urbanpadel.om/public/photos'
scp -q headliners-photos/index.html urbanpadel:/var/www/headliners.urbanpadel.om/public/photos/index.html
ssh urbanpadel 'bash -s' <<'R'
set -e; cd /opt/headliners-art
grep -q 'require("./finalists")' api.js || { cp api.js history/api.js.bak-$(date +%s); python3 - <<'P'
s=open("api.js").read(); a="app.listen(PORT"; assert s.count(a)==1
open("api.js","w").write(s.replace(a,'require("./finalists")(app, { get, authed, jpegSize, LOOT, HIST, LOG });\n'+a))
P
}
node --check api.js; chmod 644 /var/www/headliners.urbanpadel.om/public/photos/index.html; systemctl restart headliners-art; sleep 1; systemctl is-active headliners-art
R
for u in /photos/ /api/finalists /api/loot; do printf '%-16s %s\n' $u "$(curl -s -o /dev/null -w '%{http_code}' $H$u)"; done
echo "no sign-in: $(curl -s -X POST $H/api/raw/x -H 'Content-Type: application/json' -d '{}')"
