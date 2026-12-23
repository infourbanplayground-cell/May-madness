// Put a different player in a team on a Heist night, through the season API
// (scorer PIN, baseVersion), as the organiser's team editor would.
// Refuses if the new player is already in a team that night.
//   cd /opt/heist-season-api && set -a && . ./.env && set +a && \
//     DATE=yyyy-mm-dd OLD=<player id> NEW=<player id> [DRY=1] node heist-swap-player.js
const BASE = `http://127.0.0.1:${process.env.PORT || 3013}`;
(async () => {
  const { DATE, OLD, NEW } = process.env;
  const st = await (await fetch(BASE + "/state")).json();
  const state = st.state, version = st.version;
  const s = state.sessions.find(x => x.date === DATE); if (!s) throw new Error("no night on " + DATE);
  const name = id => (state.players.find(p => p.id === id) || {}).name;
  if (!name(NEW)) throw new Error("no player " + NEW);
  if (s.teams.some(t => t.p1Id === NEW || t.p2Id === NEW)) throw new Error(name(NEW) + " is already in a team that night");
  const hits = s.teams.filter(t => t.p1Id === OLD || t.p2Id === OLD);
  if (hits.length !== 1) throw new Error(`${name(OLD)} is in ${hits.length} teams that night, wanted exactly 1`);
  const t = hits[0];
  console.log(`${t.group}: ${name(t.p1Id)} & ${name(t.p2Id)} -> ${OLD === t.p1Id ? name(NEW) : name(t.p1Id)} & ${OLD === t.p2Id ? name(NEW) : name(t.p2Id)}`);
  if (process.env.DRY) return;
  const teams = s.teams.map(x => x.id !== t.id ? x : { ...x, p1Id: x.p1Id === OLD ? NEW : x.p1Id, p2Id: x.p2Id === OLD ? NEW : x.p2Id });
  // the check-in belongs to the person, so it moves with them
  const mv = o => { if (!o || !o[OLD]) return o; const c = { ...o, [NEW]: o[NEW] || o[OLD] }; delete c[OLD]; return c; };
  const ci = {}; for (const k of ["checkIn", "checkInWas"]) if (s[k]) ci[k] = mv(s[k]);
  const next = { ...state, sessions: state.sessions.map(x => x.id === s.id ? { ...x, teams, ...ci } : x) };
  const login = await (await fetch(BASE + "/login", { method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ pin: process.env.SCORER_PIN || process.env.ADMIN_PIN }) })).json();
  if (!login.ok) throw new Error("login refused");
  const j = await (await fetch(BASE + "/save", { method: "POST", headers: { "Content-Type": "application/json", Authorization: "Bearer " + login.token },
    body: JSON.stringify({ state: next, baseVersion: version }) })).json();
  if (!j.ok) throw new Error("save refused: " + JSON.stringify(j));
  console.log("saved, version", j.version);
})().catch(e => { console.error(e.message); process.exit(1); });
