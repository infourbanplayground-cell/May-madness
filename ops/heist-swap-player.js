// Tonight's team was made with the wrong record of a person: put the right one in, in ONE session only (teams and check-in time). Through the API.
//   SESSION=<date> FROM=<player id> TO=<player id> [DRY=1] node heist-swap-player.js
const BASE = `http://127.0.0.1:${process.env.PORT || 3013}`;
(async () => {
  const { SESSION, FROM, TO } = process.env;
  const login = await (await fetch(BASE + "/login", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ pin: process.env.SCORER_PIN || process.env.ADMIN_PIN }) })).json();
  if (!login.ok) throw new Error("login refused");
  for (let n = 0; n < 5; n++) {
    const { state, version } = await (await fetch(BASE + "/state")).json();
    const nm = i => (state.players.find(x => x.id === i) || (() => { throw new Error("no player " + i); })()).name, s = state.sessions.find(x => x.date === SESSION);
    const before = JSON.stringify(s); if (!before.includes(FROM)) return console.log("nothing to swap");
    if (s.teams.some(t => t.p1Id === TO || t.p2Id === TO)) throw new Error(nm(TO) + " is already in this night");
    if (n === 0) console.log(`${nm(FROM)} -> ${nm(TO)}, ${before.split(FROM).length - 1} places`);
    if (process.env.DRY) return;
    state.sessions[state.sessions.indexOf(s)] = JSON.parse(before.split(FROM).join(TO));
    const j = await (await fetch(BASE + "/save", { method: "POST", headers: { "Content-Type": "application/json", Authorization: "Bearer " + login.token }, body: JSON.stringify({ state, baseVersion: version }) })).json();
    if (j.ok) return console.log("saved, version", j.version);
    console.log("busy, again", JSON.stringify(j).slice(0, 120));
  }
  process.exit(1);
})().catch(e => { console.error(e.message); process.exit(1); });
