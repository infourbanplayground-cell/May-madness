// An organiser's correction of one check-in time (the early bonus reads it): DATE=<session date> ID=<player id> AT=<HH:MM Muscat | now> [DRY=1] node heist-fix-checkin.js
const BASE = `http://127.0.0.1:${process.env.PORT || 3013}`;
(async () => {
  const { DATE, ID, AT = "now", DRY } = process.env, H = { "Content-Type": "application/json" };
  const [y, m, d] = DATE.split("-").map(Number), [hh, mm] = AT.split(":").map(Number), at = AT === "now" ? Date.now() : Date.UTC(y, m - 1, d, hh - 4, mm);
  const login = await (await fetch(BASE + "/login", { method: "POST", headers: H, body: JSON.stringify({ pin: process.env.SCORER_PIN || process.env.ADMIN_PIN }) })).json();
  if (!login.ok) throw new Error("login refused");
  const t = x => x ? new Date(x + 4 * 3600e3).toISOString().slice(11, 19) : "none";
  for (let n = 0; n < 5; n++) {
    const { state, version } = await (await fetch(BASE + "/state")).json(), s = state.sessions.find(x => x.date === DATE), p = state.players.find(x => x.id === ID);
    if (!s || !p) throw new Error("no such night or player");
    console.log(p.name, "in", t((s.checkIn || {})[ID]), "was", t((s.checkInWas || {})[ID]), "->", t(at)); if (DRY) return;
    for (const k of ["checkIn", "checkInWas", "checkInFixed"]) s[k] = { ...(s[k] || {}), [ID]: k === "checkInFixed" ? Date.now() : at };
    const j = await (await fetch(BASE + "/save", { method: "POST", headers: { ...H, Authorization: "Bearer " + login.token }, body: JSON.stringify({ state, baseVersion: version }) })).json();
    if (j.ok) return console.log("saved, version", j.version);
  }
  process.exit(1);
})().catch(e => { console.error(e.message); process.exit(1); });
