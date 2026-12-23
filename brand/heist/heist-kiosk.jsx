// ═════════════════════════════════════════════════════════════════════════
// THE KIOSK (?kiosk) — the big TOUCH screen at the club (owner, 29 Nov 2026:
// "the screen is a big one, interactive, where even players put in scores
// and see results, ranking and all").
//
// It IS the wall (heist-wall.jsx) — the painting, ON COURT, the rotating
// tables / bracket / tonight's points / season rankings, the result takeover —
// with a touch bar along the foot:
//   ENTER A SCORE  players pick their match by its faces, tap both scores on
//                  giant buttons, confirm, and the room sees the takeover
//   TABLES · BRACKET · TONIGHT · RANKINGS  hold that panel on screen
// After a minute untouched it goes back to rotating on its own.
//
// What it may write, and how:
//   - ONLY a match with no result. A correction is the organiser's job, from
//     the phone or ?classic, where the edit history is.
//   - Group results through the engine's own scoreToResult, the same write the
//     phone's Live Scoring makes. Knockout results the same way the inherited
//     BracketEditModal writes them.
//   - Seeding the quarter-finals and moving winners up is NOT done here: the
//     inherited BracketTab is mounted out of sight, and its own effects do it
//     exactly as they do when the organiser has the bracket open.
//   - FIX A SCORE (owner, 6 Dec 2026): any played GROUP result can be corrected
//     from the dock after the scorer PIN is typed in again — checked against
//     the server's own /login, never stored or compared on the screen — so a
//     passer-by at a signed-in kiosk cannot rewrite a table. A knockout result
//     stays the organiser's (the bracket has moved the winner on).
//   - A group score can be taken back for 30 seconds. A knockout score cannot:
//     the bracket may already have moved the winner up, so it is the
//     organiser's to correct.
// The device must be signed in as a scorer (the PIN, once — tokens last 30
// days). Signed out, the bar says so and opens the sign-in instead.
// ═════════════════════════════════════════════════════════════════════════
const MHK_IDLE = 60;       // seconds untouched before the kiosk goes back to rotating
const MHK_UNDO = 30;       // seconds a group score can be taken back

class MhkFence extends React.Component {
  constructor(p) { super(p); this.state = { down: false }; }
  static getDerivedStateFromError() { return { down: true }; }
  componentDidCatch(e) { try { console.warn("kiosk: hidden bracket failed", e); } catch (x) {} }
  render() { return this.state.down ? null : this.props.children; }
}

function mhKioskMode() {
  try { return new URLSearchParams(window.location.search).has("kiosk"); } catch (e) { return false; }
}

function MhKiosk({ state, leaderboard, refreshNow, updateSession, canScore, openLogin, sync }) {
  const [want, setWant] = React.useState(null);
  const [flow, setFlow] = React.useState(null);     // null | {step:"pick"} | {step:"score", m, a, b} | {step:"confirm", m, a, b}
  const [undo, setUndo] = React.useState(null);
  const [, setTick] = React.useState(0);
  const last = React.useRef(Date.now());

  // untouched for a minute: back to the wall rotating on its own
  React.useEffect(() => {
    const touch = () => { last.current = Date.now(); };
    addEventListener("pointerdown", touch, true);
    const t = setInterval(() => {
      if (Date.now() - last.current > MHK_IDLE * 1000) { setFlow(null); setWant(null); }
      setTick(x => x + 1);
    }, 1000);
    return () => { removeEventListener("pointerdown", touch, true); clearInterval(t); };
  }, []);

  // a refresh must never replace scores that have not reached the server yet:
  // the same guard the phone shell keeps (window.__mhDirty stops refreshNow)
  const [pending, setPending] = React.useState(0);
  const seen = React.useRef(state);
  React.useEffect(() => { if (canScore && seen.current && state !== seen.current) setPending(n => state === _mhSynced ? 0 : n + 1); seen.current = state; }, [state]);
  React.useEffect(() => { if (sync === "saved") setPending(0); }, [sync]);
  React.useEffect(() => { window.__mhDirty = canScore && pending > 0; }, [canScore, pending, sync]);

  const undoLeft = undo ? Math.max(0, Math.ceil((undo.until - Date.now()) / 1000)) : 0;
  const takeBack = () => {
    if (!undo || undoLeft <= 0) return;
    const u = undo; setUndo(null);
    // a record the kiosk CREATED is removed; one it filled in goes back as it was
    updateSession(u.sid, ss => {
      let gm = u.prev ? (ss.groupMatches || []).map(x => x.id === u.mid ? u.prev : x) : (ss.groupMatches || []).filter(x => x.id !== u.mid);
      // the match put on court automatically after this result goes too, unless it has been scored since
      if (u.nextId) gm = gm.filter(x => !(x.id === u.nextId && !x.winner));
      return { ...ss, groupMatches: gm };
    });
  };

  const lock = (ctx, m, a, b) => {
    const r = scoreToResult(a, b);
    if (!r.winner) return;
    const sid = ctx.sv.sid;
    if (m.fix) {
      // a correction: the record keeps its id and resultAt, so the wall does not
      // announce it as a new result; the tables and the draw follow from it
      const sess = (state.sessions || []).find(x => x.id === sid);
      const prev = sess && (sess.groupMatches || []).find(x => x.id === m.id);
      if (!prev || !prev.winner) return setFlow(null);
      updateSession(sid, ss => ({ ...ss, groupMatches: (ss.groupMatches || []).map(x => x.id === m.id ? { ...x, ...r, fixedAt: Date.now() } : x) }));
      setUndo({ sid, mid: m.id, prev: JSON.parse(JSON.stringify(prev)), nextId: null, until: Date.now() + MHK_UNDO * 1000, label: `fix ${a}–${b}` });
      return setFlow(null);
    }
    if (!m.round && m.fresh) {
      // a fixture nobody has opened yet: create its record the way the
      // organiser's MatchEditorModal does ({ id, team1Id, team2Id, ...result,
      // resultAt }) — refused if the pair already has a result by now
      const sess = (state.sessions || []).find(x => x.id === sid);
      const dup = sess && (sess.groupMatches || []).some(x => x.winner &&
        ((x.team1Id === m.t1 && x.team2Id === m.t2) || (x.team1Id === m.t2 && x.team2Id === m.t1)));
      if (dup) return setFlow(null);
      const id = uid("m"), q = { nextId: null };
      updateSession(sid, ss => mhkQueueNext({ ...ss, groupMatches: [...(ss.groupMatches || []), { id, team1Id: m.t1, team2Id: m.t2, ...r, resultAt: Date.now() }] }, m.t1, m.t2, q));
      setUndo({ sid, mid: id, prev: null, nextId: q.nextId, until: Date.now() + MHK_UNDO * 1000, label: `${a}–${b}` });
    } else if (!m.round) {
      const sess = (state.sessions || []).find(x => x.id === sid);
      const prev = sess && (sess.groupMatches || []).find(x => x.id === m.id);
      if (!prev || prev.winner) return;                       // only a match with no result
      const q = { nextId: null };
      updateSession(sid, ss => mhkQueueNext({ ...ss, groupMatches: (ss.groupMatches || []).map(x => x.id === m.id ? { ...x, ...r, resultAt: Date.now() } : x) }, prev.team1Id, prev.team2Id, q));
      setUndo({ sid, mid: m.id, prev: JSON.parse(JSON.stringify(prev)), nextId: q.nextId, until: Date.now() + MHK_UNDO * 1000, label: `${a}–${b}` });
    } else {
      updateSession(sid, ss => {
        const nb = { ...(ss.bracket || {}) };
        const put = x => (x && x.id === m.id && !x.winner ? { ...x, ...r, resultAt: Date.now() } : x);
        if (m.round === "po") nb.r16 = (nb.r16 || []).map(put);
        else if (m.round === "qf") nb.qf = (nb.qf || []).map(put);
        else if (m.round === "sf") nb.sf = (nb.sf || []).map(put);
        else if (m.round === "final") nb.final = put(nb.final);
        return { ...ss, bracket: nb };
      });
      setUndo(null);
    }
    setFlow(null);
  };

  const sessFor = sv => sv && (state.sessions || []).find(x => x.id === sv.sid);

  // PUT ON COURT (owner, 2 Dec 2026: "how to put who's on court"): a group
  // fixture with a record and NO winner is "on court" — the same meaning the
  // organiser's editor gives it (NO SCORE) and the one the wall reads. The
  // record is created with the teams only; the score fills it in later.
  // COURTS (owner, 8 Dec 2026: "better who's on court UI, it's a while to find
  // the right match"): putting a match on court now names the court, stored as
  // court on the record (group) or on the bracket match (knockout). A result
  // frees the court by itself: only a match with no winner is on one.
  // MOVE / SWAP (owner, 16 Dec 2026: "allow changing the courts being played
  // in"): putting a match on a court somebody else is on SWAPS them — the
  // other match takes this one's old court, or loses its number if this one
  // had none. Done in one save, so the wall never shows two on one court.
  const putOnCourt = (ctx, m, court) => {
    const sid = ctx.sv.sid, now = Date.now();
    const t1 = m.t1 || (m.ta && m.ta.id), t2 = m.t2 || (m.tb && m.tb.id);
    const isMe = x => x && !x.winner && (m.round ? x.id === m.id
      : ((x.team1Id === t1 && x.team2Id === t2) || (x.team1Id === t2 && x.team2Id === t1)));
    updateSession(sid, ss => {
      const nb = { ...(ss.bracket || {}) };
      let gm = ss.groupMatches || [];
      const allKo = () => [...(nb.r16 || []), ...(nb.qf || []), ...(nb.sf || []), nb.final].filter(Boolean);
      const mine = m.round ? allKo().find(isMe) : gm.find(isMe);
      if (!m.round && gm.some(x => x.winner && ((x.team1Id === t1 && x.team2Id === t2) || (x.team1Id === t2 && x.team2Id === t1)))) return ss;   // played meanwhile
      const old = mine && mine.court ? +mine.court : null;
      const other = x => x && !x.winner && +x.court === +court && !isMe(x);
      const bump = x => { if (!other(x)) return x; if (old) return { ...x, court: old }; const { court: _c, ...r } = x; return r; };
      const set = x => (isMe(x) ? { ...x, court, onCourtAt: x.onCourtAt || now } : bump(x));
      gm = gm.map(set);
      if (!m.round && !gm.some(isMe)) gm = [...gm, { id: uid("m"), team1Id: t1, team2Id: t2, onCourtAt: now, court }];
      nb.r16 = (nb.r16 || []).map(set); nb.qf = (nb.qf || []).map(set); nb.sf = (nb.sf || []).map(set); nb.final = nb.final ? set(nb.final) : nb.final;
      return { ...ss, groupMatches: gm, bracket: nb };
    });
    setFlow(null);
  };
  // off court: a group record with no score was only ever "on court", so it
  // goes; a knockout tie just loses its court
  const offCourt = (ctx, m) => {
    const sid = ctx.sv.sid;
    updateSession(sid, ss => {
      if (m.round) {
        const nb = { ...(ss.bracket || {}) };
        const off = x => (x && x.id === m.id && !x.winner ? (({ court, onCourtAt, ...r }) => r)(x) : x);
        nb.r16 = (nb.r16 || []).map(off); nb.qf = (nb.qf || []).map(off); nb.sf = (nb.sf || []).map(off); nb.final = off(nb.final);
        return { ...ss, bracket: nb };
      }
      return { ...ss, groupMatches: (ss.groupMatches || []).filter(x => !(x.id === m.id && !x.winner && !x.score)) };
    });
    setFlow(null);
  };
  // CHECK-IN ON THE KIOSK (owner, 8 Dec 2026: "some people arrive late"):
  // players tap their own face as they arrive. Same store as the organiser's
  // CHECK-IN tab, session.checkIn {playerId: time}; nothing reads it to score.
  // KEEP THE FIRST TIME (16 Dec 2026, the +2 early bonus reads it): tapping out
  // and back in restores the time of the first tap that night (checkInWas), so a
  // slip of the finger cannot cost anybody the bonus.
  const checkIn = (ctx, pid, on) => updateSession(ctx.sv.sid, ss => {
    const c = { ...(ss.checkIn || {}) }, was = { ...(ss.checkInWas || {}) };
    if (on) c[pid] = Math.min(Date.now(), +was[pid] || Infinity);
    else { if (c[pid]) was[pid] = Math.min(+c[pid], +was[pid] || Infinity); delete c[pid]; }
    return { ...ss, checkIn: c, checkInWas: was };
  });

  const dock = (
    <div className="mhk-dock" role="toolbar" aria-label="Kiosk">
      {canScore
        ? <button type="button" className="mhk-go" onClick={() => { setFlow({ step: "pick" }); try { mhHaptic && mhHaptic(); } catch (e) {} }}>
            <span className="mhk-goicon" aria-hidden="true">●</span>Enter a score</button>
        : <button type="button" className="mhk-go" data-off="" onClick={() => openLogin()}>Scorer sign-in needed · tap</button>}
      {canScore && <button type="button" className="mhk-fix" data-in="" onClick={() => setFlow({ step: "checkin" })}>Check in</button>}
      {canScore && <button type="button" className="mhk-fix" onClick={() => setFlow({ step: "fixpin", pin: "", err: "" })}>Fix a score</button>}
      <div className="mhk-tabs">
        {[["tables", "Tables"], ["bracket", "Bracket"], ["points", "Tonight"], ["rankings", "Rankings"], ["crew", "Crew"]].map(([k, l]) => (
          <button type="button" key={k} className="mhk-tab" data-on={want === k ? "" : undefined}
            onClick={() => setWant(w => (w === k ? null : k))}>{l}</button>
        ))}
      </div>
      {undo && undoLeft > 0 && (
        <button type="button" className="mhk-undo" onClick={takeBack}>Undo {undo.label} <small>{undoLeft}s</small></button>
      )}
    </div>
  );

  const overlay = ctx0 => {
    const sess = sessFor(ctx0.sv);
    const ctx = { ...ctx0, sess };
    return (
      <>
        {/* the inherited bracket, out of sight: its own effects seed the
            quarter-finals when the groups finish and move winners up */}
        {canScore && sess && typeof BracketTab === "function" && (
          <div className="mhk-hidden" aria-hidden="true">
            {/* an error in a component nobody can see must never blank the
                screen everybody can: it is fenced off */}
            <MhkFence>
              <BracketTab session={{ ...sess, bracket: { qf: [], sf: [], final: null, ...(sess.bracket || {}) } }} state={state}
                updateSession={fn => updateSession(sess.id, fn)} isAdmin={false} canScore={true} canUploadPhotos={false} />
            </MhkFence>
          </div>
        )}
        {flow && <MhkFlow ctx={ctx} flow={flow} setFlow={setFlow} onLock={(m, a, b) => lock(ctx, m, a, b)} onCourt={(m, n) => putOnCourt(ctx, m, n)} offCourt={m => offCourt(ctx, m)} onCheckIn={(pid, on) => checkIn(ctx, pid, on)}
          onTarget={ctx.sess ? (v => updateSession(ctx.sv.sid, ss => ({ ...ss, gameTarget: v }))) : null} />}
      </>
    );
  };

  // A COURT CARD ON THE MAIN SCREEN OPENS ITS SCORE PAD (owner, 2 Dec 2026)
  const courtTap = ({ ko, g, m }) => {
    if (!canScore) return openLogin();
    try { mhHaptic && mhHaptic(); } catch (e) {}
    let mm;
    if (ko) mm = { ...m, tag: mhwRound[m.round] + (m.round !== "final" ? " " + m.n : ""), onCourt: true, max: m.round === "final" ? 9 : 7 };
    else if (m.id) mm = { ...m, tag: `Group ${g}`, onCourt: true, max: 7 };
    else mm = { id: null, fresh: true, t1: m.ta && m.ta.id, t2: m.tb && m.tb.id, n: `${g}${m.ta && m.ta.id}${m.tb && m.tb.id}`, ta: m.ta, tb: m.tb,
                a: m.ta && m.ta.team, b: m.tb && m.tb.team, tag: `Group ${g}`, onCourt: true, max: 7 };
    if (mm.fresh && !(mm.t1 && mm.t2)) return;
    setFlow({ step: "score", m: mm, a: null, b: null });
  };

  return <MhWall state={state} leaderboard={leaderboard} refreshNow={refreshNow} dock={dock} want={want} renderOverlay={overlay} covered={!!flow} onCourtTap={courtTap} />;
}

// THE NEXT MATCH GOES ON COURT BY ITSELF (owner, 2 Dec 2026: "assign the next
// match in the same sequence"). After a group result, if nothing else in that
// group is on court, the next unplayed fixture in play order (mhwPlayOrder) is
// put on court — a record with teams and onCourtAt, no winner, exactly what
// PUT ON COURT writes. A pair that has just played is passed over while any
// other fixture is left, so nobody walks straight back on. q.nextId reports the
// record so the 30s undo can take it back with the result.
// NO AUTOMATIC QUEUE (owner, 7 Dec 2026, mid-night: "don't auto assign who's
// on court, let me decide after a match ends"). A result no longer puts the
// group's next fixture on court; the organiser does it with PUT ON COURT. The
// wall still SHOWS the next fixture as "up next", which assigns nothing.
const MHK_AUTO_QUEUE = false;
function mhkQueueNext(ss, t1, t2, q) {
  if (!MHK_AUTO_QUEUE) return ss;
  try {
    const team = (ss.teams || []).find(t => t.id === t1);
    const g = team && team.group;
    if (!g || typeof groupFixtures !== "function" || typeof mhwPlayOrder !== "function") return ss;
    const ids = new Set((ss.teams || []).filter(t => t.group === g).map(t => t.id));
    const busy = (ss.groupMatches || []).some(x => !x.winner && ids.has(x.team1Id) && ids.has(x.team2Id));
    if (busy) return ss;
    const open = mhwPlayOrder(ss, g, groupFixtures(ss, g).pairs).filter(p => !p.played && !p.match);
    if (!open.length) return ss;
    const rested = open.find(p => ![p.a.id, p.b.id].some(x => x === t1 || x === t2));
    const p = rested || open[0];
    const id = uid("m");
    q.nextId = id;
    return { ...ss, groupMatches: [...(ss.groupMatches || []), { id, team1Id: p.a.id, team2Id: p.b.id, onCourtAt: Date.now() }] };
  } catch (e) { return ss; }
}

// every match a player could be standing in front of: the groups' unplayed
// matches in order (the first in each group is the one on court), then the
// open knockout ties
function mhkOpen(ctx) {
  const out = [];
  // GROUP FIXTURES ARE DERIVED, NOT STORED (owner, 2 Dec 2026, night one: "I
  // can't enter scores, it says no matches"). The engine's groupFixtures pairs
  // every team in a group; a record exists only once somebody scores it, so on
  // a fresh night there were no matches to pick. Every unplayed pair is listed;
  // one with no record yet is created on lock.
  ctx.groups.forEach(([g, G]) => {
    const team = Object.fromEntries((G.standings || []).map(r => [r.id, r]));
    const recs = Object.fromEntries(G.matches.map(m => [m.id, m]));
    const fx = ctx.sess && typeof groupFixtures === "function" ? groupFixtures(ctx.sess, g).pairs : null;
    if (!fx) { G.matches.filter(m => !m.winner).forEach((m, i) => out.push({ ...m, tag: `Group ${g}`, onCourt: i === 0, max: 7 })); return; }
    const rows = mhwPlayOrder(ctx.sess, g, fx).filter(p => !p.played).map(p => {
      const rec = p.match && recs[p.match.id];
      return rec ? { ...rec, tag: `Group ${g}`, onCourt: !!(p.match && p.match.onCourtAt) || !!(ctx.N && ctx.N.started), max: 7 }
        : { id: null, fresh: true, t1: p.a.id, t2: p.b.id, n: `${g}${p.a.id}${p.b.id}`, ta: team[p.a.id], tb: team[p.b.id],
            a: (team[p.a.id] || {}).team, b: (team[p.b.id] || {}).team, tag: `Group ${g}`, onCourt: false, max: 7 };
    });
    // matches put on court first, then the rest in play order
    rows.sort((x, y) => (y.onCourt ? 1 : 0) - (x.onCourt ? 1 : 0)).forEach(r => out.push(r));
  });
  const K = ctx.K;
  if (K) [...(K.po || []), ...K.qf, ...K.sf, K.final].filter(m => m && !m.tbd && !m.winner && m.ta && m.tb).forEach(m =>
    out.push({ ...m, tag: mhwRound[m.round] + (m.round !== "final" ? " " + m.n : ""), onCourt: !!m.court, max: m.round === "final" ? 9 : 7 }));
  return out;
}

function MhkFlow({ ctx, flow, setFlow, onLock, onCourt, offCourt, onCheckIn, onTarget }) {
  const close = () => setFlow(null);
  const open = mhkOpen(ctx);
  const ko = open.some(m => m.round);
  const [gf, setGf] = React.useState("all");
  const courts = Math.max(1, Math.min(6, +(ctx.sess && ctx.sess.courts) || 4));
  const here = mhkHere(ctx.sess);
  return (
    <div className="mhk-flow" role="dialog" aria-modal="true" aria-label="Enter a score">
      <div className="mhk-flowhead">
        <div>
          <div className="mhw-label">{ctx.sv.code} · {{ pick: "Courts first, then who is ready", score: "Tap the games each side won", fixpin: "Scorer PIN", fixpick: "Which result is wrong?", court: "Which court?", checkin: "Tap your face when you arrive" }[flow.step] || "Check it"}</div>
          <div className="mn-display mhk-h1">{{ pick: "Find a match", fixpin: "Fix a score", fixpick: "Fix a score", court: flow.m && flow.m.court ? "Move court" : "Put on court", checkin: "Check in" }[flow.step] || (flow.step === "score" ? flow.m.tag : flow.m && flow.m.fix ? "Correct this result?" : "Lock this result?")}</div>
        </div>
        <button type="button" className="mhk-x" onClick={close} aria-label="Close">✕</button>
      </div>

      {flow.step === "pick" && <MhkFinder ctx={ctx} open={open} courts={courts} here={here} gf={gf} setGf={setGf} ko={ko}
        onPick={m => setFlow({ step: "score", m, a: null, b: null })} onPut={onCourt} />}
      {flow.step === "court" && <MhkCourtPick m={flow.m} open={open} courts={courts}
        onPick={n => onCourt(flow.m, n)} onBack={() => setFlow({ ...flow, step: "score" })} />}
      {flow.step === "checkin" && <MhkCheckIn ctx={ctx} onCheckIn={onCheckIn} />}

      {flow.step === "fixpin" && <MhkPin flow={flow} setFlow={setFlow} />}
      {/* GROUPS FIRST TO 5 OR 6, behind the scorer PIN (owner, 7 Dec 2026: a
          20-team night as 4 groups of 5, decided at the club). Knockouts stay at 6. */}
      {flow.step === "fixpick" && onTarget && ctx.sess && (() => {
        const t = +ctx.sess.gameTarget === 5 ? 5 : 6;
        return (
          <div className="mhk-target">
            <span>Group matches tonight</span>
            {[6, 5].map(v => (
              <button type="button" key={v} className="mhk-tgt" data-on={t === v ? "" : undefined} onClick={() => onTarget(v)}>First to {v}</button>
            ))}
          </div>
        );
      })()}
      {flow.step === "fixpick" && (() => {
        const raw = ctx.sess && Object.fromEntries((ctx.sess.groupMatches || []).map(x => [x.id, x]));
        const done = [];
        ctx.groups.forEach(([g, G]) => G.matches.forEach(m => { if (m.winner && m.id) done.push({ ...m, tag: `Group ${g}`, at: (raw && raw[m.id] && raw[m.id].resultAt) || 0 }); }));
        done.sort((x, y) => y.at - x.at);
        return done.length ? (
          <div className="mhk-picks">
            {done.map(m => (
              <button type="button" key={m.id} className="mhk-pick"
                onClick={() => setFlow({ step: "score", m: { ...m, fix: true, tag: `Fix · ${m.tag}`, max: 7, was: `${m.ga}–${m.gb}` }, a: m.ga, b: m.gb })}>
                <div className="mhw-ctag">{m.tag}<span className="mhk-was">{m.ga}–{m.gb}</span></div>
                <div className="mhk-pickvs">
                  <div className="mhw-side"><MhwPairFaces t={m.ta} size="var(--kf)" /><MhwStack t={m.ta} /></div>
                  <div className="mhw-vsword mn-display">vs</div>
                  <div className="mhw-side"><MhwPairFaces t={m.tb} size="var(--kf)" /><MhwStack t={m.tb} /></div>
                </div>
              </button>
            ))}
          </div>
        ) : <div className="mhw-wait mn-display">no group result to fix yet</div>;
      })()}
      {flow.step === "score" && <MhkScore flow={flow} setFlow={setFlow} onCourt={onCourt} offCourt={offCourt} target={ctx && ctx.sess && +ctx.sess.gameTarget} />}

      {flow.step === "confirm" && (() => {
        const { m, a, b } = flow;
        const w = a > b ? m.ta : m.tb, l = a > b ? m.tb : m.ta;
        return (
          <div className="mhk-confirm">
            <MhwPairFaces t={w} size="var(--kc)" ring="gold" />
            <div className="mn-display mhk-cscore">{Math.max(a, b)}<span>–</span>{Math.min(a, b)}</div>
            <div className="mhk-cline"><b>{mhwPair(w)}</b> beat {mhwPair(l)}</div>
            <div className="mhk-cnote">{m.fix
              ? `Replaces ${m.was}. ` + (ctx.K && [...(ctx.K.po || []), ...ctx.K.qf, ...ctx.K.sf, ctx.K.final].some(x => x && x.winner)
                  ? "The knockout has started — this changes the table, not the bracket." : "The tables and the draw update.")
              : m.round ? "A knockout result moves the winners on — get it right." : "Wrong? You can undo it for 30 seconds."}</div>
            <div className="mhk-cbtns">
              <button type="button" className="mhk-yes" onClick={() => onLock(m, a, b)}>{m.fix ? "Yes, correct it" : "Yes, lock it"}</button>
              <button type="button" className="mhk-no" onClick={() => setFlow({ ...flow, step: "score" })}>No, fix it</button>
            </div>
          </div>
        );
      })()}
    </div>
  );
}

function MhkScore({ flow, setFlow, onCourt, offCourt, target }) {
  const { m, a, b } = flow;
  // a GROUP match on a first-to-5 night (sess.gameTarget 5); knockouts stay at 6
  const tgt = !m.round && target === 5 ? 5 : 6;
  const nums = Array.from({ length: m.max + 1 }, (_, i) => i);
  const valid = a != null && b != null && a !== b && Math.max(a, b) >= tgt && !(m.fix && m.was === `${a}–${b}`);
  const why = a == null || b == null ? "Tap a score for both pairs"
    : a === b ? "A set cannot end level"
    : Math.max(a, b) < tgt ? `Not finished yet: a set is first to ${tgt}`
    : m.fix && m.was === `${a}–${b}` ? "That is the score already there" : "";
  const side = (k, t, v) => (
    <div className="mhk-side" data-win={valid && ((k === "a" && a > b) || (k === "b" && b > a)) ? "" : undefined}>
      <MhwPairFaces t={t} size="var(--ks)" />
      <MhwStack t={t} />
      <div className="mn-display mhk-big" aria-live="polite">{v == null ? "–" : v}</div>
      <div className="mhk-pad" data-n={nums.length}>
        {nums.map(n => (
          <button type="button" key={n} className="mhk-num" data-on={v === n ? "" : undefined}
            onClick={() => setFlow({ ...flow, [k]: n })}>{n}</button>
        ))}
      </div>
    </div>
  );
  return (
    <div className="mhk-score">
      <div className="mhk-sides">
        {side("a", m.ta, a)}
        <div className="mhw-vsword mn-display mhk-vs">vs</div>
        {side("b", m.tb, b)}
      </div>
      <div className="mhk-scorefoot">
        <button type="button" className="mhk-no" onClick={() => setFlow({ step: m.fix ? "fixpick" : "pick" })}>Back</button>
        {onCourt && !m.fix && !m.court && a == null && b == null
          ? <button type="button" className="mhk-no mhk-court" onClick={() => setFlow({ ...flow, step: "court" })}>▶ Put on court</button>
          : offCourt && !m.fix && m.court && a == null && b == null
          ? <div className="mhk-courtbtns">
              <button type="button" className="mhk-no mhk-court" onClick={() => setFlow({ ...flow, step: "court" })}>⇄ Move court</button>
              <button type="button" className="mhk-no mhk-court" data-off="" onClick={() => offCourt(m)}>Off court {m.court}</button>
            </div>
          : <div className="mhk-why">{why}</div>}
        <button type="button" className="mhk-yes" disabled={!valid} onClick={() => setFlow({ ...flow, step: "confirm" })}>Lock result</button>
      </div>
    </div>
  );
}

// the PIN, typed again before a correction, checked by the server's own /login
// (the same call the sign-in sheet makes). Nothing is compared or kept here.
function MhkPin({ flow, setFlow }) {
  const [busy, setBusy] = React.useState(false);
  const pin = flow.pin || "";
  const press = d => setFlow({ ...flow, pin: (pin + d).slice(0, 8), err: "" });
  const check = async () => {
    if (!pin || busy) return;
    setBusy(true);
    let ok = false;
    try {
      const base = typeof WORKER_URL === "string" ? WORKER_URL : "";
      const r = await fetch(base + "/login", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ pin }) });
      const j = r.ok ? await r.json().catch(() => ({})) : {};
      ok = !!(j.ok && (j.role === "admin" || j.role === "scorer"));
    } catch (e) {}
    setBusy(false);
    setFlow(ok ? { step: "fixpick" } : { ...flow, pin: "", err: "Wrong PIN" });
  };
  return (
    <div className="mhk-pin">
      <div className="mhk-pindots" aria-label={`${pin.length} digits entered`}>{pin ? "●".repeat(pin.length) : "····"}</div>
      <div className="mhk-pinerr" role="alert">{flow.err || ""}</div>
      <div className="mhk-pinpad">
        {[1, 2, 3, 4, 5, 6, 7, 8, 9].map(d => <button type="button" key={d} onClick={() => press(String(d))}>{d}</button>)}
        <button type="button" onClick={() => setFlow({ ...flow, pin: pin.slice(0, -1), err: "" })} aria-label="Delete">⌫</button>
        <button type="button" onClick={() => press("0")}>0</button>
        <button type="button" className="mhk-yes" disabled={!pin || busy} onClick={check}>{busy ? "…" : "OK"}</button>
      </div>
    </div>
  );
}

// who has arrived: session.checkIn {playerId: time}. Until anybody checks in
// at all, everybody counts as here, so a night that does not use check-in
// behaves exactly as before.
function mhkHere(sess) {
  const c = (sess && sess.checkIn) || {};
  const any = Object.keys(c).length > 0;
  return pid => !any || !!c[pid];
}
const mhkFirsts = t => (t ? t.players : []).map(p => p.first || mhFirstOf(p.name)).join(" & ");

// one match as a big button (the faces are how players find themselves)
function MhkMatch({ m, onPick, note, court }) {
  return (
    <button type="button" className="mhk-pick" data-oncourt={m.onCourt ? "" : undefined} onClick={() => onPick(m)}>
      <div className="mhw-ctag">{court ? <span className="mhk-cnum">Court {court}</span> : null}{m.tag}{m.onCourt && !court && <span className="mhk-live">On court</span>}</div>
      <div className="mhk-pickvs">
        <div className="mhw-side"><MhwPairFaces t={m.ta} size="var(--kf)" /><MhwStack t={m.ta} /></div>
        <div className="mhw-vsword mn-display">vs</div>
        <div className="mhw-side"><MhwPairFaces t={m.tb} size="var(--kf)" /><MhwStack t={m.tb} /></div>
      </div>
      {note && <div className="mhk-note">{note}</div>}
    </button>
  );
}

// FIND A MATCH (owner, 8 Dec 2026): the courts first — what is on each, or
// FREE — then the matches READY to go on (all four have checked in, neither
// pair is playing), then the ones WAITING, saying for whom. A group filter
// narrows all three. Tapping any of them opens its score pad, where PUT ON
// COURT now asks which court.
function MhkFinder({ ctx, open, courts, here, gf, setGf, ko, onPick, onPut }) {
  const groupsOf = [...new Set(open.filter(m => !m.round).map(m => m.tag.replace("Group ", "")))];
  const keep = m => gf === "all" || (gf === "ko" ? !!m.round : m.tag === "Group " + gf);
  const onC = open.filter(m => m.onCourt);
  const busy = new Map();
  onC.forEach(m => [m.ta, m.tb].forEach(t => t && busy.set(t.id, m.court)));
  const missing = m => [m.ta, m.tb].flatMap(t => (t ? t.players : [])).filter(p => !here(p.id)).map(p => p.first || mhFirstOf(p.name));
  const busyNote = m => [m.ta, m.tb].filter(t => t && busy.has(t.id)).map(t => `${mhkFirsts(t)} on ${busy.get(t.id) ? "Court " + busy.get(t.id) : "court"}`);
  const rest = open.filter(m => !m.onCourt && keep(m));
  const order = mhkOrder(ctx, open);
  const byPrio = (x, y) => order(y).score - order(x).score;
  const ready = rest.filter(m => !missing(m).length && !busyNote(m).length).sort(byPrio);
  const waiting = rest.filter(m => missing(m).length || busyNote(m).length).sort(byPrio);
  const freeCourts = Array.from({ length: courts }, (_, i) => i + 1).filter(n => !onC.some(m => +m.court === n));
  // NEXT UP: one suggestion per free court, never two from the same pair, and
  // spread over the groups first (a group already on court, or already
  // suggested, waits until every other group has had its turn)
  const next = [], usedT = new Set(), usedG = new Set(onC.filter(m => !m.round).map(m => m.tag));
  for (const spread of [true, false]) for (const m of ready) {
    if (next.length >= freeCourts.length) break;
    const ids = [m.ta && m.ta.id, m.tb && m.tb.id];
    if (next.includes(m) || ids.some(i => usedT.has(i))) continue;
    if (spread && !m.round && usedG.has(m.tag)) continue;
    ids.forEach(i => usedT.add(i)); usedG.add(m.tag); next.push(m);
  }
  // the suggested ones lead the list, in the order they were picked
  ready.sort((x, y) => (next.indexOf(x) < 0 ? 99 : next.indexOf(x)) - (next.indexOf(y) < 0 ? 99 : next.indexOf(y)));
  const numbered = n => onC.find(m => +m.court === n);
  const loose = onC.filter(m => !m.court && keep(m));
  if (!open.length) return <div className="mhw-wait mn-display">no match waiting for a score</div>;
  return (
    <div className="mhk-board">
      <div className="mhk-chips" role="group" aria-label="Filter">
        {[["all", "All"], ...groupsOf.map(g => [g, "Group " + g]), ...(ko ? [["ko", "Knockout"]] : [])].map(([k, l]) => (
          <button type="button" key={k} className="mhk-chip" data-on={gf === k ? "" : undefined} onClick={() => setGf(k)}>{l}</button>
        ))}
      </div>
      <div className="mhk-sec">Courts</div>
      <div className="mhk-courtgrid" data-n={courts}>
        {Array.from({ length: courts }, (_, i) => i + 1).map(n => {
          const m = numbered(n);
          return m ? <MhkMatch key={n} m={m} court={n} onPick={onPick} />
            : <div key={n} className="mhk-free"><span className="mhk-cnum">Court {n}</span><b className="mn-display">Free</b></div>;
        })}
      </div>
      {loose.length > 0 && <><div className="mhk-sec">On court · no court number</div>
        <div className="mhk-picks">{loose.map(m => <MhkMatch key={(m.round || "g") + (m.id || m.n)} m={m} onPick={onPick} />)}</div></>}
      <div className="mhk-sec" data-ok="">Ready to play <i>{ready.length}</i><span className="mhk-sechint">best order first</span></div>
      {ready.length ? <div className="mhk-picks">{ready.map(m => {
          const k = next.indexOf(m), n = k >= 0 ? freeCourts[k] : null;
          return (
            <div key={(m.round || "g") + (m.id || m.n)} className="mhk-rec" data-next={n ? "" : undefined}>
              <MhkMatch m={m} onPick={onPick} note={(n ? "Next up · " : "") + order(m).why} />
              {n && onPut && <button type="button" className="mhk-putnow" onClick={() => onPut(m, n)}>▶ Put on Court {n}</button>}
            </div>
          );
        })}</div>
        : <div className="mhk-empty">Nothing ready{waiting.length ? " — see who is missing below" : ""}</div>}
      {waiting.length > 0 && <><div className="mhk-sec" data-wait="">Waiting <i>{waiting.length}</i></div>
        <div className="mhk-picks">{waiting.map(m => {
          const ms = missing(m), bs = busyNote(m);
          const note = [ms.length ? "Not here: " + ms.join(", ") : "", ...bs].filter(Boolean).join(" · ");
          return <MhkMatch key={(m.round || "g") + (m.id || m.n)} m={m} onPick={onPick} note={note} />;
        })}</div></>}
    </div>
  );
}

// WHICH COURT: every court, with what is on it; a busy one cannot be taken
function MhkCourtPick({ m, open, courts, onPick, onBack }) {
  const on = n => open.find(x => x.onCourt && +x.court === n);
  const moving = !!m.court;
  return (
    <div className="mhk-board">
      <div className="mhk-cpm"><MhwPairFaces t={m.ta} size="var(--kf)" /><b>{mhkFirsts(m.ta)}</b><i>v</i><b>{mhkFirsts(m.tb)}</b><MhwPairFaces t={m.tb} size="var(--kf)" /></div>
      <div className="mhk-courtpick" data-n={courts}>
        {Array.from({ length: courts }, (_, i) => i + 1).map(n => {
          const x = on(n), here = moving && +m.court === n;
          return (
            <button type="button" key={n} className="mhk-cbtn" data-swap={x && moving && !here ? "" : undefined} disabled={here || (!!x && !moving)} onClick={() => onPick(n)}>
              <span className="mn-display">Court {n}</span>
              <small>{here ? "Playing here now" : x ? (moving ? `Swap with ${mhkFirsts(x.ta)} v ${mhkFirsts(x.tb)}` : `${mhkFirsts(x.ta)} v ${mhkFirsts(x.tb)}`) : "Free"}</small>
            </button>
          );
        })}
      </div>
      <div className="mhk-scorefoot"><button type="button" className="mhk-no" onClick={onBack}>Back</button><div className="mhk-why">{moving ? "Pick a free court, or a busy one to swap" : "A result frees the court by itself"}</div><span /></div>
    </div>
  );
}

// CHECK IN (owner, 8 Dec; rebuilt 16 Dec 2026, "enhance the check-in process",
// with the +2 early bonus): the countdown to 6 PM and how many have earned it
// on top; a group filter; whoever is NOT here first; one tap on a face checks
// that player in (a gold +2 stamp if it is before six), WE'RE BOTH HERE does the
// pair; taking an early player out asks first. Same store as before.
function MhkCheckIn({ ctx, onCheckIn }) {
  const [gf, setGf] = React.useState("all");
  const [ask, setAsk] = React.useState(null);      // a player whose early check-in would be removed
  const [stamp, setStamp] = React.useState(null);  // { name, at, early }
  const [, tick] = React.useState(0);
  React.useEffect(() => { const t = setInterval(() => tick(x => x + 1), 1000); return () => clearInterval(t); }, []);
  React.useEffect(() => { if (!stamp) return; const t = setTimeout(() => setStamp(null), 2600); return () => clearTimeout(t); }, [stamp]);
  const sess = ctx.sess || {}, c = sess.checkIn || {}, was = sess.checkInWas || {}, date = ctx.sv.date;
  const early = t => (typeof mhEarlyIs === "function" ? mhEarlyIs(date, t) : false);
  const on = typeof mhEarlyOn === "function" && mhEarlyOn(date);
  const cut = on ? mhEarlyCut(date) : 0, left = cut - Date.now();
  const rows = [];
  ctx.groups.forEach(([g, G]) => {
    const byId = Object.fromEntries((G.standings || []).map(r => [r.id, r]));
    (sess.teams || []).filter(t => t.group === g).forEach(t => byId[t.id] && rows.push({ g, t: byId[t.id] }));
  });
  const all = rows.flatMap(r => r.t.players);
  const inN = all.filter(p => c[p.id]).length, earlyN = all.filter(p => early(c[p.id])).length;
  const groupsOf = [...new Set(rows.map(r => r.g))];
  const show = rows.filter(r => gf === "all" || r.g === gf)
    .sort((a, b) => (a.t.players.every(p => c[p.id]) ? 1 : 0) - (b.t.players.every(p => c[p.id]) ? 1 : 0));
  const at = ts => { try { return new Date(+ts).toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit", timeZone: "Asia/Muscat" }); } catch (e) { return ""; } };
  const first = p => p.first || mhFirstOf(p.name);
  const arrive = p => {
    const t = Math.min(Date.now(), +was[p.id] || Infinity);
    onCheckIn(p.id, true);
    setStamp({ name: first(p), at: at(t), early: early(t) });
    try { mhHaptic && mhHaptic(); } catch (e) {}
    try { early(t) && typeof mhwChime === "function" && mhwChime(); } catch (e) {}
  };
  const leave = p => { if (early(c[p.id])) return setAsk(p); onCheckIn(p.id, false); };
  const mm = Math.max(0, Math.floor(left / 60e3)), sc = Math.max(0, Math.floor(left / 1e3) % 60);
  return (
    <div className="mhk-board mhk-checkin">
      {on && (
        <div className="mhk-earlybar" data-closed={left <= 0 ? "" : undefined} data-hot={left > 0 && left < 10 * 60e3 ? "" : undefined}>
          <b className="mn-display">+2</b>
          <span>{left > 0 ? <>Early arrival · check in by 6 PM · <em>{mm >= 60 ? `${Math.floor(mm / 60)}h ${String(mm % 60).padStart(2, "0")}m` : `${mm}:${String(sc).padStart(2, "0")}`} left</em></> : "Early bonus closed for tonight"}</span>
          <i>{earlyN} of {all.length} earned +2</i>
        </div>
      )}
      <div className="mhk-chips">
        <div className="mhk-count"><b>{inN}</b> of {all.length} here</div>
        {[["all", "All"], ...groupsOf.map(g => [g, "Group " + g])].map(([k, l]) => (
          <button type="button" key={k} className="mhk-chip" data-on={gf === k ? "" : undefined} onClick={() => setGf(k)}>{l}</button>
        ))}
      </div>
      <div className="mhk-ciglist">
        {show.map(({ g, t }) => {
          const both = t.players.every(p => c[p.id]);
          return (
            <div key={t.id} className="mhk-ci" data-done={both ? "" : undefined}>
              <div className="mhk-cig">Group {g}{!both && t.players.length === 2 && !t.players.some(p => c[p.id]) &&
                <button type="button" className="mhk-both" onClick={() => t.players.forEach((p, k) => (k ? onCheckIn(p.id, true) : arrive(p)))}>We're both here</button>}</div>
              <div className="mhk-cipair">
                {t.players.map(p => (
                  <button type="button" key={p.id} className="mhk-ciface" data-pid={p.id} data-in={c[p.id] ? "" : undefined} data-early={early(c[p.id]) ? "" : undefined}
                    onClick={() => (c[p.id] ? leave(p) : arrive(p))}>
                    <MhwFace p={p} size="var(--kf)" />
                    {early(c[p.id]) && <span className="mhk-plus2">+2</span>}
                    <b>{first(p)}</b>
                    <small>{c[p.id] ? "✓ " + at(c[p.id]) : "Tap when here"}</small>
                  </button>
                ))}
              </div>
            </div>
          );
        })}
        {!show.length && <div className="mhk-empty">Nobody in this group</div>}
      </div>
      {ask && (
        <div className="mhk-ask" role="alertdialog" aria-label="Remove check-in">
          <div className="mhk-askbox">
            <b>Take {first(ask)} out?</b>
            <p>{first(ask)} checked in at {at(c[ask.id])} and has the +2 early bonus. If they tap in again tonight the first time is kept.</p>
            <div className="mhk-cbtns">
              <button type="button" className="mhk-no" onClick={() => setAsk(null)}>Keep them in</button>
              <button type="button" className="mhk-yes" onClick={() => { onCheckIn(ask.id, false); setAsk(null); }}>Take out</button>
            </div>
          </div>
        </div>
      )}
      {stamp && (
        <div className="mhk-stamp" data-early={stamp.early ? "" : undefined} aria-live="polite">
          {stamp.early ? <><b className="mn-display">+2</b><span>Early arrival</span></> : <span className="mhk-stampok">✓ Checked in</span>}
          <i>{stamp.name} · {stamp.at}</i>
        </div>
      )}
    </div>
  );
}

// WHO SHOULD PLAY NEXT (owner, 9 Dec 2026: "recommendations on who to play
// next, sort them so it's a smoother night"). A score per match, highest first:
//   knockout ties before anything (the bracket waits on them), then
//   the pair that has RESTED the longest (minutes since its last result,
//     capped, so nobody walks off one court onto the next),
//   the group furthest BEHIND (share of its fixtures still to play), so the
//     groups finish together and the knockout can start,
//   a group with nothing on court ahead of one already playing,
//   and the pairs with fewer matches played.
// It only ORDERS the list and names a reason; nothing is put on court until
// somebody taps.
function mhkOrder(ctx, open) {
  const sess = ctx.sess || {};
  const now = Date.now();
  const last = {}, played = {};
  (sess.groupMatches || []).forEach(x => {
    if (!x.winner) return;
    [x.team1Id, x.team2Id].forEach(t => { played[t] = (played[t] || 0) + 1; last[t] = Math.max(last[t] || 0, x.resultAt || 0); });
  });
  const left = {}, total = {}, busy = {};
  ctx.groups.forEach(([g]) => {
    const fx = typeof groupFixtures === "function" ? groupFixtures(sess, g) : null;
    total[g] = fx ? fx.total : 0;
  });
  open.forEach(m => { if (m.round) return; const g = m.tag.replace("Group ", ""); left[g] = (left[g] || 0) + 1; if (m.onCourt) busy[g] = (busy[g] || 0) + 1; });
  const cache = new Map();
  return m => {
    if (cache.has(m)) return cache.get(m);
    let r;
    if (m.round) {
      const rank = { po: 4, qf: 3, sf: 2, final: 1 }[m.round] || 0;
      r = { score: 1000 + rank * 10 - (m.n || 0), why: "Knockout · the bracket is waiting" };
    } else {
      const g = m.tag.replace("Group ", "");
      const a = m.ta && m.ta.id, b = m.tb && m.tb.id;
      const fresh = !last[a] && !last[b];
      const restMin = fresh ? 40 : Math.min(40, (now - Math.max(last[a] || 0, last[b] || 0)) / 60000);
      const behind = total[g] ? (left[g] || 0) / total[g] : 0;
      const pl = (played[a] || 0) + (played[b] || 0);
      const score = restMin * 1.0 + behind * 30 - (busy[g] || 0) * 12 - pl * 4;
      const bits = [];
      // name the pair that rested LEAST: that is the one the organiser needs to know about
      if (fresh) bits.push("First match for both");
      else {
        const t = (last[a] || 0) >= (last[b] || 0) ? m.ta : m.tb;
        bits.push(`${mhkFirsts(t)} rested ${Math.round(restMin)} min`);
      }
      if (!busy[g]) bits.push(`Group ${g} has nobody on court`);
      else if (behind > .5) bits.push(`Group ${g} is behind`);
      r = { score, why: bits.join(" · ") };
    }
    cache.set(m, r);
    return r;
  };
}
