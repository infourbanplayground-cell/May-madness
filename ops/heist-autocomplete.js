// Complete a Heist night FIVE MINUTES after its final is won (owner, 3 Dec
// 2026: "once the champions are crowned wait 5 mins then complete it
// automatically"). Runs every minute from cron on the server:
//
//   /etc/cron.d/heist-autocomplete
//   * * * * * root cd /opt/heist-season-api && set -a && . ./.env && set +a && node heist-autocomplete.js >> /var/log/heist-autocomplete.log 2>&1
//
// It goes THROUGH the season API (login with the scorer PIN, /state, /save
// with baseVersion), so history, versioning and the merge all apply exactly as
// they do to a phone's save. It completes a night once:
//   - the final has a winner and resultAt is at least 5 minutes old;
//   - the night is not already completed;
//   - it has never auto-completed it before (`autoCompletedAt`). If the
//     organiser re-opens a night afterwards to correct something, it stays open.
// The MVP tally is the inherited auto-close's own: a clear leader is set, a tie
// is left for the organiser.
//   NOW=1 completes a decided final without waiting (used for night one).
//   DRY=1 prints what it would do.
const PORT = process.env.PORT || 3013, BASE = `http://127.0.0.1:${PORT}`;
const WAIT = 5 * 60 * 1000;
const stamp = () => new Date().toISOString();

(async () => {
  const st = await (await fetch(BASE + "/state")).json();
  const state = st.state || {}, version = st.version;
  const due = (state.sessions || []).filter(s => {
    const f = s.bracket && s.bracket.final;
    if (!f || !f.winner || s.completed || s.autoCompletedAt) return false;
    if (process.env.NOW) return true;
    return Number.isFinite(f.resultAt) && Date.now() - f.resultAt >= WAIT;
  });
  if (!due.length) return;
  const ids = new Set(due.map(s => s.id));
  if (process.env.DRY) { console.log(stamp(), "DRY would complete", due.map(s => `${s.date} ${s.name}`).join(", ")); return; }
  const next = { ...state, sessions: state.sessions.map(s => {
    if (!ids.has(s.id)) return s;
    const n = { ...s, completed: true, autoClosed: true, autoCompletedAt: Date.now() };
    const tally = Object.entries(s.mvpVotes || {}).sort((a, b) => b[1] - a[1]);
    const tied = tally.length > 1 && tally[0][1] === tally[1][1];
    if (tally.length && !s.mvpId && !tied) { n.mvpId = tally[0][0]; n.mvpVotingOpen = false; }
    return n;
  }) };
  const login = await (await fetch(BASE + "/login", { method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ pin: process.env.SCORER_PIN || process.env.ADMIN_PIN }) })).json();
  if (!login.ok) throw new Error("login refused");
  const r = await fetch(BASE + "/save", { method: "POST", headers: { "Content-Type": "application/json", Authorization: "Bearer " + login.token },
    body: JSON.stringify({ state: next, baseVersion: version }) });
  const j = await r.json();
  if (!j.ok) throw new Error("save refused: " + JSON.stringify(j));
  // a merged save adopted somebody else's copy: check the completion survived
  if (j.merged) {
    const after = (await (await fetch(BASE + "/state")).json()).state;
    const lost = (after.sessions || []).filter(s => ids.has(s.id) && !s.completed);
    if (lost.length) console.log(stamp(), "WARNING merge kept these open:", lost.map(s => s.date).join(", "));
  }
  console.log(stamp(), `completed ${due.map(s => `${s.date} ${s.name}`).join(", ")} -> v${j.version}${j.merged ? " (merged)" : ""}`);
})().catch(e => { console.log(stamp(), "ERROR", e.message); process.exit(1); });
