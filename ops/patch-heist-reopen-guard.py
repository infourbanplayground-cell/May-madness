#!/usr/bin/env python3
"""Add the REOPEN GUARD to the Heist season API (/opt/heist-season-api/api.js).

Owner, 17 Dec 2026: EP.04 closed itself twice and was re-opened both times by a
device saving its older copy (completed: false). /save now keeps a completed
night completed unless the incoming copy carries a reopenedAt NEWER than the
stored one — which only the organiser's Mark Complete toggle writes. Idempotent;
backs the file up to /root/heist-season-api.js.bak-<time> first.
  scp ops/patch-heist-reopen-guard.py urbanpadel:/tmp/ && ssh urbanpadel 'python3 /tmp/patch-heist-reopen-guard.py && systemctl restart heist-season-api'
"""
import shutil, time
P = "/opt/heist-season-api/api.js"
s = open(P).read()
if "REOPEN GUARD" in s:
    print("already patched"); raise SystemExit(0)
anchor = "    const newVersion = curVersion + 1;\n"
assert s.count(anchor) == 1, "anchor not found exactly once"
guard = """    // REOPEN GUARD (17 Dec 2026): a completed night stays completed unless this
    // save carries a reopenedAt newer than the stored one (the organiser's toggle).
    if (Array.isArray(curData.sessions) && Array.isArray(toStore.sessions)) {
      const was = Object.fromEntries(curData.sessions.map(x => [x.id, x]));
      toStore = { ...toStore, sessions: toStore.sessions.map(x => {
        const w = was[x.id];
        if (!w || !w.completed || x.completed) return x;
        if ((+x.reopenedAt || 0) > (+w.reopenedAt || 0)) return x;
        console.log(`reopen guard: kept ${x.name || x.id} completed (save by ${payload.role})`);
        return { ...x, completed: true };
      }) };
    }
"""
shutil.copy(P, f"/root/heist-season-api.js.bak-{int(time.time())}")
open(P, "w").write(s.replace(anchor, guard + anchor))
print("patched")
