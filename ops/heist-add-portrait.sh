#!/bin/bash
# One portrait onto the live app: bash ops/heist-add-portrait.sh <picture> <player id> <name> <scratch>  (4:5, 1080x1350; also cuts the player out for the night's films)  TOP=<px cut off the top>, 60 unless the hair is close to it
set -e; S=$4; F=$S/portraits/$2.jpg
python3 -I - "$1" "$F" "${TOP:-60}" <<P
import sys
from PIL import Image
i=Image.open(sys.argv[1]).convert('RGB'); w,h=i.size; nh=min(h,round(w*1.25)); t=min(int(sys.argv[3]),h-nh)
i.crop((0,t,w,t+nh)).resize((1080,1350),Image.LANCZOS).save(sys.argv[2],quality=92)
P
scp -q "$F" urbanpadel:/tmp/$2.jpg
ssh urbanpadel "D=/var/www/heist.urbanpadel.om/public/players; [ -f \$D/$2.jpg ] && mv \$D/$2.jpg /opt/heist-api/history/$2-\$(date +%s).jpg; mv /tmp/$2.jpg \$D/$2.jpg; chmod 644 \$D/$2.jpg; printf '%s\tadmin-ssh\tphoto\t%s\t%s\t%s\n' \$(date -u +%FT%TZ) $2 '$3' \$(stat -c%s \$D/$2.jpg) >> /opt/heist-api/uploads.log"
curl -s "https://heist.urbanpadel.om/players/$2.jpg?x=$RANDOM" | cmp - "$F" && echo "live: $3"
rm -f "$S/g8/cut/$2.png"; python3 "$(dirname "$0")/heist-cutouts.py" $S/isnet.onnx $S/portraits $S/g8/cut $2
