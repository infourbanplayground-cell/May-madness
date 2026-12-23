// ── Concurrent-edit merge for July Heat tournament state ──────────────
// Problem: the whole tournament is one JSON blob saved with last-write-wins.
// Two scorers editing different groups at once clobber each other.
// Solution: when a save arrives based on a stale version, merge the incoming
// state onto the current (newer) server state at the match level — a "union
// of progress". Concurrent scorers filling DIFFERENT matches never lose data;
// a true same-match conflict resolves to the incoming (latest) entry.

function byId(arr) {
  const m = new Map();
  (arr || []).forEach(x => { if (x && x.id != null) m.set(x.id, x); });
  return m;
}

// Decide which version of a single match to keep when merging.
// 1) If both carry a resultAt timestamp, the newer edit wins (handles a
//    correction to an already-scored match regardless of save order).
// 2) Otherwise prefer whichever actually has a result.
// 3) If both/neither, prefer the incoming (client just acted).
function mergeMatch(serverM, clientM) {
  if (!serverM) return clientM;
  if (!clientM) return serverM;
  const sAt = typeof serverM.resultAt === "number" ? serverM.resultAt : null;
  const cAt = typeof clientM.resultAt === "number" ? clientM.resultAt : null;
  if (sAt !== null && cAt !== null) return cAt >= sAt ? clientM : serverM;
  if (sAt !== null && cAt === null) return serverM;   // server has a stamped result, client doesn't
  if (cAt !== null && sAt === null) return clientM;   // client has a stamped result, server doesn't
  const sWin = !!serverM.winner, cWin = !!clientM.winner;
  if (cWin) return clientM;
  if (sWin) return serverM;
  return clientM;
}

function mergeMatchArray(serverArr, clientArr) {
  const s = byId(serverArr), c = byId(clientArr);
  // Re-seed detection: if neither side is empty and they share NO match ids,
  // the incoming array is a fresh (re)seed of this round, not concurrent
  // scoring of the same matches. Union-by-id would duplicate every match, so
  // take the incoming array wholesale instead.
  if (s.size > 0 && c.size > 0) {
    let shared = false;
    for (const id of c.keys()) { if (s.has(id)) { shared = true; break; } }
    if (!shared) return (clientArr || []).slice();
  }
  const out = [];
  // preserve incoming order first, then any server-only matches
  const seen = new Set();
  (clientArr || []).forEach(cm => {
    if (cm && cm.id != null) { out.push(mergeMatch(s.get(cm.id), cm)); seen.add(cm.id); }
  });
  (serverArr || []).forEach(sm => {
    if (sm && sm.id != null && !seen.has(sm.id)) out.push(sm);
  });
  return out;
}

function mergeSession(serverS, clientS) {
  if (!serverS) return clientS;
  if (!clientS) return serverS;
  const merged = { ...serverS, ...clientS };  // client wins for scalar fields (name/date/flags)
  // teams: union by id (keep server's + any new client teams), client version wins on conflict
  const st = byId(serverS.teams), ct = byId(clientS.teams);
  const teamIds = new Set([...st.keys(), ...ct.keys()]);
  merged.teams = [...teamIds].map(id => ct.get(id) || st.get(id));
  // group matches + bracket: match-level union-of-progress
  merged.groupMatches = mergeMatchArray(serverS.groupMatches, clientS.groupMatches);
  const sb = serverS.bracket || {}, cb = clientS.bracket || {};
  merged.bracket = {
    ...sb, ...cb,
    qf: mergeMatchArray(sb.qf, cb.qf),
    sf: mergeMatchArray(sb.sf, cb.sf),
    final: mergeMatch(sb.final, cb.final),
  };
  // check-ins (23 Dec 2026): taps from both devices count, the earliest time
  // wins, and somebody is only taken out by the device that took them out.
  // An organiser's correction (checkInFixed) beats any tap.
  const sc = serverS.checkIn || {}, cc = clientS.checkIn || {};
  const sw = serverS.checkInWas || {}, cw = clientS.checkInWas || {};
  if (serverS.checkIn || clientS.checkIn) {
    const fx = { ...(serverS.checkInFixed || {}), ...(clientS.checkInFixed || {}) }, ci = {};
    new Set([...Object.keys(sc), ...Object.keys(cc)]).forEach(id => {
      if (!cc[id] && cw[id] && !sw[id]) return;                 // this device just removed them
      if (!sc[id] && sw[id] && !cw[id]) return;                 // the other one did
      ci[id] = fx[id] && (sc[id] || cc[id]) && serverS.checkInFixed && serverS.checkInFixed[id] ? sc[id] || cc[id]
        : Math.min(+sc[id] || Infinity, +cc[id] || Infinity);
    });
    merged.checkIn = ci; merged.checkInWas = { ...sw, ...cw };
    if (Object.keys(fx).length) merged.checkInFixed = fx;
  }
  // mvp votes: sum is wrong; take whichever object is larger (more votes recorded)
  const sv = serverS.mvpVotes || {}, cv = clientS.mvpVotes || {};
  merged.mvpVotes = Object.keys(cv).length >= Object.keys(sv).length ? cv : sv;
  return merged;
}

// server = current (newer) stored state; client = incoming (based on older version)
function mergeStates(server, client) {
  if (!server || !server.players) return client;
  if (!client || !client.players) return server;
  const merged = { ...server, ...client };  // client wins for season-level scalars
  // players: union by id; client version wins on conflict (name edits), keep all
  const sp = byId(server.players), cp = byId(client.players);
  const pIds = new Set([...sp.keys(), ...cp.keys()]);
  merged.players = [...pIds].map(id => cp.get(id) || sp.get(id));
  // sessions: match by id, merge each; keep union
  const ss = byId(server.sessions), cs = byId(client.sessions);
  const sIds = [];
  (client.sessions || []).forEach(s => { if (s?.id != null && !sIds.includes(s.id)) sIds.push(s.id); });
  (server.sessions || []).forEach(s => { if (s?.id != null && !sIds.includes(s.id)) sIds.push(s.id); });
  merged.sessions = sIds.map(id => mergeSession(ss.get(id), cs.get(id)));
  return merged;
}

module.exports = { mergeStates, mergeSession, mergeMatchArray, mergeMatch };
