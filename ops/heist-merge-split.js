// Merge a duplicate player into the kept one on the LIVE Heist state, for a
// SPLIT history (the two ids played different nights): every volume's points
// are ADDED, not maxed. Refuses if the duplicate appears anywhere but the
// roster (a team, a match, a vote), so a live night is never rewritten.
// Goes through the season API (scorer PIN, baseVersion) like a phone's save.
//   cd /opt/heist-season-api && set -a && . ./.env && set +a && \
//     DUP=<id> KEEP=<id> [DRY=1] node heist-merge-split.js
const fs = require("fs");
const BASE = `http://127.0.0.1:${process.env.PORT || 3013}`;
(async () => {
  const { DUP, KEEP } = process.env;
  if (!DUP || !KEEP || DUP === KEEP) throw new Error("DUP=<id> KEEP=<id>");
  const st = await (await fetch(BASE + "/state")).json();
  const state = st.state, version = st.version;
  const dup = state.players.find(p => p.id === DUP), keep = state.players.find(p => p.id === KEEP);
  if (!dup || !keep) throw new Error("player not found");
  const rest = JSON.stringify({ ...state, players: state.players.filter(p => p.id !== DUP) });
  if (rest.includes(DUP)) throw new Error(DUP + " is referenced outside the roster — use merge-players.js after the night");
  const prev = { ...(keep.prevSeriesPts || {}) };
  Object.entries(dup.prevSeriesPts || {}).forEach(([k, v]) => { prev[k] = (prev[k] || 0) + (v || 0); });
  console.log(dup.name, "->", keep.name);
  console.log("before", JSON.stringify(keep.prevSeriesPts || {}));
  console.log("after ", JSON.stringify(prev));
  if (process.env.DRY) return;
  fs.writeFileSync(`/root/merge-backup-${Date.now()}.json`, JSON.stringify(st));
  const next = { ...state, players: state.players.filter(p => p.id !== DUP).map(p => p.id === KEEP ? { ...p, prevSeriesPts: prev } : p) };
  const login = await (await fetch(BASE + "/login", { method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ pin: process.env.SCORER_PIN || process.env.ADMIN_PIN }) })).json();
  if (!login.ok) throw new Error("login refused");
  const j = await (await fetch(BASE + "/save", { method: "POST", headers: { "Content-Type": "application/json", Authorization: "Bearer " + login.token },
    body: JSON.stringify({ state: next, baseVersion: version }) })).json();
  if (!j.ok) throw new Error("save refused: " + JSON.stringify(j));
  console.log("saved, version", j.version);
})().catch(e => { console.error(e.message); process.exit(1); });
