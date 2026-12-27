// Add pairs to a night through the API: groups are dealt at random from the free places, so a pair added later fills
// what is left and nobody already drawn moves. PAIRS=[["id","id"],...] DATE=2026-12-28 [DRY=1] node heist-add-pairs.js
// "new:Name" instead of an id creates that player first.
const B = "http://127.0.0.1:" + (process.env.PORT || 3013), H = { "Content-Type": "application/json" };
(async () => {
  const { state, version } = await (await fetch(B + "/state")).json(), s = state.sessions.find(x => x.date === process.env.DATE), P = Object.fromEntries(state.players.map(p => [p.id, p.name]));
  if (!s || s.completed || (s.groupMatches || []).length) throw new Error("no such night, or it has started");
  const size = 16 / s.groupCount, G = ["A", "B", "C", "D", "E"].slice(0, s.groupCount), on = new Set(s.teams.flatMap(t => [t.p1Id, t.p2Id]));
  const mk = i => { if (!i.startsWith("new:")) return i;
    const id = "p_" + Date.now().toString(36) + "_" + Math.random().toString(36).slice(2, 7); state.players.push({ id, name: i.slice(4), photoUrl: "", prevSeriesPts: {} }); P[id] = i.slice(4); return id; };
  for (const [a, b] of JSON.parse(process.env.PAIRS).map(x => x.map(mk))) {
    for (const i of [a, b]) { if (!P[i]) throw new Error("unknown " + i); if (on.has(i)) throw new Error(P[i] + " is already in"); on.add(i); }
    const n = g => s.teams.filter(t => t.group === g).length, lo = Math.min(...G.map(n)), free = G.filter(g => n(g) === lo && n(g) < size);
    if (!free.length) throw new Error("full");
    const group = free[Math.floor(Math.random() * free.length)];
    s.teams.push({ id: "t_" + Date.now().toString(36) + "_" + Math.random().toString(36).slice(2, 7), name: "", p1Id: a, p2Id: b, group });
    console.log(group, P[a], "&", P[b]);
  }
  if (process.env.DRY) return console.log("DRY");
  const l = await (await fetch(B + "/login", { method: "POST", headers: H, body: JSON.stringify({ pin: process.env.SCORER_PIN || process.env.ADMIN_PIN }) })).json();
  const j = await (await fetch(B + "/save", { method: "POST", headers: { ...H, Authorization: "Bearer " + l.token }, body: JSON.stringify({ state, baseVersion: version }) })).json();
  if (!j.ok) throw new Error("save refused " + JSON.stringify(j).slice(0, 200)); console.log("saved", j.version, "teams", s.teams.length);
})().catch(e => { console.error(e.message); process.exit(1); });
