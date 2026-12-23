// KHALIJI: the groups are tapes in their cases, the knockout runs down an oud's strings to its rosette.
const first = r => `${r.players[0].first} & ${r.players[1].first}`;
function Tapes({ D, s, N }) {
  const gs = Object.keys(N.groups || {}), done = gs.every(g => N.groups[g].done);
  return (
    <HlPost kind="tapes" label={`${hlNight(s)} night: the groups`}>
      <div className="tp-head"><div className="hp-paint" dir="rtl">الأشرطة</div><small>{done ? "The tapes. Faded is out." : "The tapes, so far"}</small></div>
      <div className="tp-body" data-n={gs.length}>{gs.map((g, i) => (
        <div key={g} className="tp-case" data-i={i % 4}><div className="tp-tape"><b>Group {g}</b></div>
          <div className="tp-card">{N.groups[g].standings.map(r => <div key={r.id} data-q={N.started && r.q ? "" : undefined} data-out={done && !r.q ? "" : undefined}><i>{r.pos}</i><p><span className="mh-fitline">{first(r)}</span></p><b>{r.w}</b></div>)}</div></div>))}</div>
      <HlFoot s={s} left="Number on the right: matches won" />
    </HlPost>
  );
}
function Strings({ D, s, N }) {
  // the oud is the picture (oudtop.webp): ebony plaques for the matches, the medallion for the champions, the bridge for the final
  const K = N.knockout || {}, C = N.champion, q = K.qf || [], sf = K.sf || [], po = K.po || [], X = [22, 236];
  const plate = (m, t, x, y, w, h, k) => m && <div key={k} className="st-plate" data-big={k === "f" ? "" : undefined} style={{ left: x, top: y, width: w, height: h }}><h4>{t}</h4>{["a", "b"].map(j => <div key={j} data-lose={m.winner && m.winner !== j ? "" : undefined}><span className="mh-fitline">{(j === "a" ? m.ta : m.tb) ? mhPairName(j === "a" ? m.ta : m.tb) : m[j] || "To come"}</span><b>{m.winner ? (j === "a" ? m.ga : m.gb) : ""}</b></div>)}</div>;
  return (
    <HlPost kind="strings" label={`${hlNight(s)} night: the knockout`}>
      <div className="st-title" dir="rtl">ليلة خليجية</div><div className="st-sub">The knockout</div>
      {po.length ? po.map((m, i) => plate(m, `Play-off ${i + 1}`, X[i], 86, 158, 46, "p" + i)) : [mhDay(s.date), MH.venue].map((t, i) => <div key={t} className="st-plate st-say" style={{ left: X[i], top: 86, width: 158, height: 46 }}>{t}</div>)}
      {q.map((m, i) => plate(m, `Quarter ${i + 1}`, X[i >> 1], i % 2 ? 214 : 142, 158, 64, i))}
      {sf.map((m, i) => plate(m, `Semi ${i + 1}`, X[i], 292, 158, 64, "s" + i))}
      {K.final && plate(K.final, "The final", 56, 588, 304, 62, "f")}
      <div className="st-win"><small>Champions</small>{C ? <><div className="mh-fitline">{C.team.players[0].first} &</div><div className="mh-fitline">{C.team.players[1].first}</div></> : <div>?</div>}</div>
      <HlFoot s={s} />
    </HlPost>
  );
}
(window.HL_POSTS = window.HL_POSTS || {})[4] = { tables: Tapes, bracket: Strings };
