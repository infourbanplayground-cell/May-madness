// Set a Heist night's GROUP matches to first to 5 (or back to 6), and/or its
// number of groups (NGROUPS=4|5, 7 Dec 2026), through the
// season API, the same path a phone's save takes (scorer PIN, baseVersion).
//   cd /opt/heist-season-api && set -a && . ./.env && set +a && \
//     DATE=2026-12-07 TARGET=5 node heist-set-target.js        (DRY=1 to preview)
const PORT = process.env.PORT || 3013, BASE = `http://127.0.0.1:${PORT}`;
(async () => {
  const date = process.env.DATE, target = +(process.env.TARGET || 0), groups = +(process.env.NGROUPS || 0);
  if (!date || (target && ![5, 6].includes(target)) || (groups && ![4, 5].includes(groups)) || (!target && !groups)) throw new Error("DATE=yyyy-mm-dd TARGET=5|6 and/or NGROUPS=4|5");
  const st = await (await fetch(BASE + "/state")).json();
  const state = st.state, version = st.version;
  const s = state.sessions.find(x => x.date === date);
  if (!s) throw new Error("no night on " + date);
  console.log(s.name, "teams", (s.teams || []).length, "results", (s.groupMatches || []).filter(m => m.winner).length, "target", s.gameTarget || 6, "->", target || "-", "groups", s.groupCount || 4, "->", groups || "-");
  if (process.env.DRY) return;
  // REDEAL=1: deal the night's teams round the groups again, in the order they
  // were entered (the partner draw's own order) — refused once a result exists
  let teams = s.teams || [];
  if (process.env.REDEAL) {
    if ((s.groupMatches || []).some(m => m.winner)) throw new Error("results already entered — not re-dealing");
    const G = ["A", "B", "C", "D", "E"].slice(0, groups || s.groupCount || 4);
    teams = teams.map((t, i) => ({ ...t, group: G[i % G.length] }));
    console.log("re-dealt:", G.map(g => g + teams.filter(t => t.group === g).length).join(" "));
  }
  const next = { ...state, sessions: state.sessions.map(x => x.id === s.id ? { ...x, teams, ...(target ? { gameTarget: target } : {}), ...(groups ? { groupCount: groups } : {}) } : x) };
  const login = await (await fetch(BASE + "/login", { method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ pin: process.env.SCORER_PIN || process.env.ADMIN_PIN }) })).json();
  if (!login.ok) throw new Error("login refused");
  const j = await (await fetch(BASE + "/save", { method: "POST", headers: { "Content-Type": "application/json", Authorization: "Bearer " + login.token },
    body: JSON.stringify({ state: next, baseVersion: version }) })).json();
  if (!j.ok) throw new Error("save refused: " + JSON.stringify(j));
  console.log("saved, version", j.version);
})().catch(e => { console.error(e.message); process.exit(1); });
