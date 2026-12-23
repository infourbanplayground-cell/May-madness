#!/bin/bash
# Lend one photo to an image service through an unguessable, never-cached link.
#   ops/photo-handoff.sh setup          once: nginx location + the 20-minute sweeper
#   ops/photo-handoff.sh put <file>     prints the link
#   ops/photo-handoff.sh rm <link>      deletes it and proves it is gone
# Anything left behind is deleted by cron after 20 minutes.
set -euo pipefail
H=https://headliners.urbanpadel.om/handoff; D=/var/lib/photo-handoff
case "${1:-}" in
setup) ssh urbanpadel 'bash -s' <<'R'
set -e
mkdir -p /var/lib/photo-handoff && chmod 755 /var/lib/photo-handoff
F=/etc/nginx/sites-available/headliners.urbanpadel.om
if ! grep -q "location ^~ /handoff/" $F; then
  B=/root/headliners-vhost.bak-$(date +%s); cp $F $B
  python3 - "$F" <<'P'
import sys
f=sys.argv[1]; s=open(f).read(); a="    location /players/ {"
assert s.count(a)==1
s=s.replace(a,'    # photos lent to an image service for a few minutes (ops/photo-handoff.sh)\n    location ^~ /handoff/ { alias /var/lib/photo-handoff/; add_header Cache-Control "private, no-store" always; add_header X-Robots-Tag "noindex" always; }\n'+a)
open(f,"w").write(s)
P
  nginx -t || { cp $B $F; exit 1; }
  systemctl reload nginx
fi
echo '*/5 * * * * root find /var/lib/photo-handoff -type f -mmin +20 -delete' > /etc/cron.d/photo-handoff
echo ready
R
;;
put) n=$(python3 -c 'import secrets;print(secrets.token_urlsafe(24))').jpg
  scp -q "$2" "urbanpadel:$D/$n"; ssh urbanpadel "chmod 644 '$D/$n'"; echo "$H/$n";;
rm) n=$(basename "$2"); ssh urbanpadel "rm -f -- '$D/$n'"
  c=$(curl -s -o /dev/null -w '%{http_code}' "$H/$n"); [ "$c" = 404 ] && echo "gone (404)" || { echo "STILL SERVED: $c"; exit 1; };;
*) sed -n 2,7p "$0"; exit 1;;
esac
