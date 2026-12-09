// Put one night's TEAMS (pairs and groups) back to how they stood in a
// he_state_history row, through the API, leaving every score, check-in and
// court as it is now. Owner, 9 Dec 2026: a 21st team was added by mistake at
// 19:01 and the groups were re-dealt mid-night.
//   HIST=<json of the session from history> DATE=2026-12-09 [DRY=1] node heist-restore-teams.js
const fs = require("fs");
const BASE = "http://127.0.0.1:" + (process.env.PORT || 3013);
(async () => {
  const old = JSON.parse(fs.readFileSync(process.env.HIST, "utf8"));
  const { state, version } = await (await fetch(BASE + "/state")).json();
  const s = state.sessions.find(x => x.date === process.env.DATE);
  if (!s) throw new Error("no night on " + process.env.DATE);
  const keep = new Set(old.teams.map(t => t.id));
  for (const m of s.groupMatches || []) for (const id of [m.team1Id, m.team2Id])
    if (!keep.has(id)) throw new Error("a match uses team " + id + ", which the old draw does not have");
  console.log("teams", s.teams.length, "->", old.teams.length, "· groupMatches", (s.groupMatches || []).length, "kept");
  s.teams = old.teams;
  if (old.groupCount) s.groupCount = old.groupCount;
  if (process.env.DRY) return;
  const login = await (await fetch(BASE + "/login", { method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ pin: process.env.SCORER_PIN || process.env.ADMIN_PIN }) })).json();
  if (!login.ok) throw new Error("login refused");
  const j = await (await fetch(BASE + "/save", { method: "POST", headers: { "Content-Type": "application/json", Authorization: "Bearer " + login.token },
    body: JSON.stringify({ state, baseVersion: version }) })).json();
  if (!j.ok) throw new Error("save refused: " + JSON.stringify(j));
  console.log("saved, version", j.version);
})().catch(e => { console.error(e.message); process.exit(1); });
