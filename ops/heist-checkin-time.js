// Correct one player's check-in time on a Heist night (a tap the kiosk lost).
//   DATE=yyyy-mm-dd ID=<player id> AT=HH:MM [DRY=1] node heist-checkin-time.js
const BASE = `http://127.0.0.1:${process.env.PORT || 3013}`;
const H = { "Content-Type": "application/json" };
(async () => {
  const { DATE, ID, AT } = process.env;
  const at = Date.parse(`${DATE}T${AT}:00+04:00`); if (!at) throw new Error("bad time");
  const login = await (await fetch(BASE + "/login", { method: "POST", headers: H, body: JSON.stringify({ pin: process.env.SCORER_PIN || process.env.ADMIN_PIN }) })).json();
  if (!login.ok) throw new Error("login refused");
  const { state, version } = await (await fetch(BASE + "/state")).json();
  const s = state.sessions.find(x => x.date === DATE);
  if (!s || !s.teams.some(t => t.p1Id === ID || t.p2Id === ID)) throw new Error("not in a team that night");
  console.log((state.players.find(p => p.id === ID) || {}).name, (s.checkIn || {})[ID], "->", at);
  if (process.env.DRY) return;
  s.checkIn = { ...(s.checkIn || {}), [ID]: at }; s.checkInFixed = { ...(s.checkInFixed || {}), [ID]: Date.now() };
  const j = await (await fetch(BASE + "/save", { method: "POST", headers: { ...H, Authorization: "Bearer " + login.token }, body: JSON.stringify({ state, baseVersion: version }) })).json();
  if (!j.ok) throw new Error("save refused"); console.log("saved", j.version);
})().catch(e => { console.error(e.message); process.exit(1); });
