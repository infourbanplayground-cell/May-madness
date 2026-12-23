// A NEW player takes a wrongly picked player's place on one Heist night, with
// that night's check-in time, in one save through the season API.
//   DATE=yyyy-mm-dd OLD=<id> NAME="New Name" [DRY=1] node heist-new-player-swap.js
const BASE = `http://127.0.0.1:${process.env.PORT || 3013}`;
const H = { "Content-Type": "application/json" };
(async () => {
  const { DATE, OLD, NAME } = process.env;
  const login = process.env.DRY ? null : await (await fetch(BASE + "/login", { method: "POST", headers: H,
    body: JSON.stringify({ pin: process.env.SCORER_PIN || process.env.ADMIN_PIN }) })).json();
  if (login && !login.ok) throw new Error("login refused");
  const { state, version } = await (await fetch(BASE + "/state")).json();
  const same = state.players.find(p => p.name.trim().toLowerCase() === NAME.toLowerCase());
  if (same) throw new Error(`${NAME} already exists: ${same.id}`);
  const s = state.sessions.find(x => x.date === DATE); if (!s) throw new Error("no night on " + DATE);
  const hits = s.teams.filter(t => t.p1Id === OLD || t.p2Id === OLD);
  if (hits.length !== 1) throw new Error(`OLD is in ${hits.length} teams, wanted 1`);
  const id = `p_${Date.now().toString(36)}_${Math.random().toString(36).slice(2, 7)}`;
  state.players.push({ id, name: NAME, prevSeriesPts: {} });
  const t = hits[0]; if (t.p1Id === OLD) t.p1Id = id; else t.p2Id = id;
  for (const k of ["checkIn", "checkInWas"]) if (s[k] && s[k][OLD]) { s[k][id] = s[k][OLD]; delete s[k][OLD]; }
  const n = x => (state.players.find(p => p.id === x) || {}).name;
  console.log(id, `${t.group}: ${n(t.p1Id)} & ${n(t.p2Id)}`, "check-in", (s.checkIn || {})[id], "results", (s.groupMatches || []).filter(m => m.winner).length);
  if (process.env.DRY) return;
  const j = await (await fetch(BASE + "/save", { method: "POST", headers: { ...H, Authorization: "Bearer " + login.token },
    body: JSON.stringify({ state, baseVersion: version }) })).json();
  if (!j.ok) throw new Error("save refused: " + JSON.stringify(j).slice(0, 300));
  console.log("saved, version", j.version);
})().catch(e => { console.error(e.message); process.exit(1); });
