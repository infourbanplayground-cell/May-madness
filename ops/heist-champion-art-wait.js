// Upload a night's champion art the moment its final is won — and only if the
// pair it was made for won it. The art can be made before the final (owner,
// 9 Dec 2026), but /api/loot refuses anyone who is not yet a champion, and a
// Champions pair photo of the losing finalists would be a lie on the post.
//   NO=3 TEAM="<p1 id>,<p2 id>" ART="<p1 id>=<jpg>,<p2 id>=<jpg>" PAIR=<jpg> node heist-champion-art-wait.js
// Run on the server from /opt/heist-api with its .env sourced. Polls 3013 every 20s for 3h.
const fs = require("fs");
const NO = +process.env.NO, TEAM = process.env.TEAM.split(","), ART = process.env.ART.split(",").map(x => x.split("="));
const night = JSON.parse(fs.readFileSync("heist-season.json", "utf8")).nights[NO - 1];
const sleep = ms => new Promise(r => setTimeout(r, ms));
const say = m => console.log(new Date().toISOString(), m);
(async () => {
  for (let i = 0; i < 540; i++) {
    const d = await (await fetch("http://127.0.0.1:3013/state")).json().catch(() => null);
    const s = d && (d.state || d).sessions.find(x => x.date === night);
    const f = s && s.bracket && s.bracket.final;
    if (f && f.winner) {
      const t = (s.teams || []).find(x => x.id === (f.winner === "team1" ? f.team1Id : f.team2Id));
      if (!t || !TEAM.every(id => [t.p1Id, t.p2Id].includes(id))) return say("final won by another pair: nothing uploaded");
      await sleep(5000);
      const login = await (await fetch("http://127.0.0.1:3012/api/login", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ pin: process.env.ADMIN_PIN }) })).json();
      const H = { "Content-Type": "application/json", Authorization: "Bearer " + login.token };
      const up = async (url, file) => { const r = await fetch(url, { method: "POST", headers: H, body: JSON.stringify({ image: "data:image/jpeg;base64," + fs.readFileSync(file).toString("base64") }) }); say(url + " " + r.status + " " + await r.text()); };
      for (const [id, file] of ART) await up(`http://127.0.0.1:3012/api/loot/${NO}/${id}`, file);
      if (process.env.PAIR) await up(`http://127.0.0.1:3012/api/lineup/${NO}/champions`, process.env.PAIR);
      return;
    }
    await sleep(20000);
  }
  say("gave up: no final result in 3 hours");
})().catch(e => { say(e.message); process.exit(1); });
