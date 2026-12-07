// EP.02 (7 Dec 2026), owner's coin toss between the two group winners drawn
// together in QF2: Hassan & Wathab (A1) won it; Nawaf & Majdi (E1) drop into a
// play-off against a runner-up, so every quarter-final is a winner v a
// runner-up or a play-off winner. Refuses if any knockout match has a result
// or the bracket is not the one drawn at 17:00. Saves through the API.
const BASE = "http://127.0.0.1:3013";
const T = { A1: "t_mxday55h_wdl0l", B1: "t_mxday55h_bus80", C1: "t_mxday55g_chj19", D1: "t_mxday55h_3s5w8", E1: "t_mxday55h_am9d8",
  A2: "t_mxday55g_na7pl", B2: "t_mxday55g_zut8g", C2: "t_mxday55h_p9vhz", D2: "t_mxday55h_8xpfg", E2: "t_mxday55h_mn0o5" };
(async () => {
  const { state, version } = await (await fetch(BASE + "/state")).json();
  const s = state.sessions.find(x => x.date === "2026-12-07");
  const b = s.bracket;
  if ([...b.r16, ...b.qf].some(m => m.winner || m.score)) throw new Error("a knockout match already has a result");
  const REVERT = !!process.env.REVERT;  // back to the 17:00 draw: its play-offs were already on court
  if (!REVERT && (b.qf[1].team1Id !== T.A1 || b.qf[1].team2Id !== T.E1)) throw new Error("bracket is not the 17:00 draw");
  const set = (m, a, c) => Object.assign(m, { team1Id: T[a], s1: a, team2Id: T[c], s2: c });
  if (REVERT) {
    set(b.r16[0], "D2", "E2"); set(b.r16[1], "C2", "A2"); set(b.qf[1], "A1", "E1"); set(b.qf[2], "C1", "B2");
  } else {
    set(b.r16[0], "E1", "A2");          // play-off 1 -> QF1 v B1
    set(b.r16[1], "C2", "E2");          // play-off 2 -> QF4 v D1
    set(b.qf[1], "A1", "B2");           // QF2
    set(b.qf[2], "C1", "D2");           // QF3
  }
  const tg = Object.fromEntries(s.teams.map(t => [t.id, t.group]));
  const grp = id => tg[id] || null;
  const po = [b.r16[0], b.r16[1]].map(m => [grp(m.team1Id), grp(m.team2Id)]);
  for (const m of b.r16) if (grp(m.team1Id) === grp(m.team2Id)) throw new Error("play-off rematch");
  for (const m of b.qf) {
    const opp = m.r16Slot ? po[m.r16Slot - 1] : [grp(m.team2Id)];
    if (opp.includes(grp(m.team1Id))) throw new Error("QF rematch in slot " + m.slot);
  }
  if (process.env.DRY) return console.log(JSON.stringify(b, null, 1));
  const login = await (await fetch(BASE + "/login", { method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ pin: process.env.SCORER_PIN || process.env.ADMIN_PIN }) })).json();
  if (!login.ok) throw new Error("login refused");
  const j = await (await fetch(BASE + "/save", { method: "POST", headers: { "Content-Type": "application/json", Authorization: "Bearer " + login.token },
    body: JSON.stringify({ state, baseVersion: version }) })).json();
  if (!j.ok) throw new Error("save refused: " + JSON.stringify(j));
  console.log("saved, version", j.version);
})().catch(e => { console.error(e.message); process.exit(1); });
