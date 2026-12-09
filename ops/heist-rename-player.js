// Rename one player through the season API (scorer PIN, baseVersion).
//   ID=<player id> NAME="New Name" [DRY=1] node heist-rename-player.js
const BASE = `http://127.0.0.1:${process.env.PORT || 3013}`;
(async () => {
  const { ID, NAME } = process.env;
  const { state, version } = await (await fetch(BASE + "/state")).json();
  const p = state.players.find(x => x.id === ID); if (!p) throw new Error("no player " + ID);
  if (p.name === NAME) return console.log("already " + NAME);
  console.log(`${p.name} -> ${NAME}`);
  if (process.env.DRY) return;
  p.name = NAME;
  const login = await (await fetch(BASE + "/login", { method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ pin: process.env.SCORER_PIN || process.env.ADMIN_PIN }) })).json();
  if (!login.ok) throw new Error("login refused");
  const j = await (await fetch(BASE + "/save", { method: "POST", headers: { "Content-Type": "application/json", Authorization: "Bearer " + login.token },
    body: JSON.stringify({ state, baseVersion: version }) })).json();
  if (!j.ok) throw new Error("save refused: " + JSON.stringify(j));
  console.log("saved, version", j.version);
})().catch(e => { console.error(e.message); process.exit(1); });
