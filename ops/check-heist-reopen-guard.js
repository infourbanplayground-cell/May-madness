// Proves the season API's REOPEN GUARD on the live server (run there, .env sourced):
// 1. a stale copy (EP.04 completed:false, no newer reopenedAt) must NOT re-open it;
// 2. a deliberate re-open (reopenedAt newer) DOES, and is then completed again.
//   cd /opt/heist-season-api && set -a && . ./.env && set +a && DATE=2026-12-14 node check-heist-reopen-guard.js
const BASE = "http://127.0.0.1:" + (process.env.PORT || 3013), DATE = process.env.DATE;
const get = async () => (await fetch(BASE + "/state")).json();
const ses = st => st.sessions.find(x => x.date === DATE);
(async () => {
  const login = await (await fetch(BASE + "/login", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ pin: process.env.SCORER_PIN || process.env.ADMIN_PIN }) })).json();
  const save = async (state, version) => (await fetch(BASE + "/save", { method: "POST", headers: { "Content-Type": "application/json", Authorization: "Bearer " + login.token }, body: JSON.stringify({ state, baseVersion: version }) })).json();
  let { state, version } = await get();
  if (!ses(state).completed) throw new Error(DATE + " is not completed to start with");
  // 1 · stale copy
  ses(state).completed = false; delete ses(state).reopenedAt;
  await save(state, version);
  ({ state, version } = await get());
  console.log("stale copy  -> completed:", ses(state).completed, ses(state).completed ? "ok (guard held)" : "FAIL");
  // 2 · deliberate re-open, then complete again
  ses(state).completed = false; ses(state).reopenedAt = Date.now();
  await save(state, version);
  ({ state, version } = await get());
  console.log("deliberate  -> completed:", ses(state).completed, !ses(state).completed ? "ok (re-opened)" : "FAIL");
  ses(state).completed = true;
  await save(state, version);
  ({ state, version } = await get());
  console.log("re-complete -> completed:", ses(state).completed, ses(state).completed ? "ok" : "FAIL");
})().catch(e => { console.error(e.message); process.exit(1); });
