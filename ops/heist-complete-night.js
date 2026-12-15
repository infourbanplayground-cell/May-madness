// Mark one Heist night completed through the season API (scorer PIN, baseVersion).
// For a night whose final is decided but a stale device re-opened it.
//   DATE=yyyy-mm-dd [DRY=1] node heist-complete-night.js   (on the server, .env sourced)
const BASE = `http://127.0.0.1:${process.env.PORT || 3013}`;
(async () => {
  const { state, version } = await (await fetch(BASE + "/state")).json();
  const s = state.sessions.find(x => x.date === process.env.DATE);
  if (!s) throw new Error("no night on " + process.env.DATE);
  const f = (s.bracket || {}).final || {};
  if (!f.winner) throw new Error("the final has no winner — not completing");
  if (s.completed) return console.log("already completed");
  console.log(`completing ${s.name}`);
  if (process.env.DRY) return;
  s.completed = true;
  const login = await (await fetch(BASE + "/login", { method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ pin: process.env.SCORER_PIN || process.env.ADMIN_PIN }) })).json();
  if (!login.ok) throw new Error("login refused");
  const j = await (await fetch(BASE + "/save", { method: "POST", headers: { "Content-Type": "application/json", Authorization: "Bearer " + login.token },
    body: JSON.stringify({ state, baseVersion: version }) })).json();
  if (!j.ok) throw new Error("save refused: " + JSON.stringify(j));
  console.log("saved, version", j.version);
})().catch(e => { console.error(e.message); process.exit(1); });
