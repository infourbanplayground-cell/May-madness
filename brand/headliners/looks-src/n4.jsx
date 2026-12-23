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
  const K = N.knockout || {}, C = N.champion, q = K.qf || [], sf = K.sf || [], po = K.po || [], up = po.length ? 58 : 0, H = po.length ? 56 : 66;
  const plate = (m, t, x, y, w, k, h) => m && <div key={k} className="st-plate" style={{ left: x, top: y, width: w, height: h || H }}><h4>{t}</h4>{["a", "b"].map(j => <div key={j} data-lose={m.winner && m.winner !== j ? "" : undefined}><span className="mh-fitline">{(j === "a" ? m.ta : m.tb) ? mhPairName(j === "a" ? m.ta : m.tb) : m[j] || "To come"}</span><b>{m.winner ? (j === "a" ? m.ga : m.gb) : ""}</b></div>)}</div>;
  const y0 = 104 + up, y1 = y0 + H + 10, y2 = y1 + H + 18, y3 = y2 + H + 16, X = [24, 214], mid = [113, 303];
  return (
    <HlPost kind="strings" label={`${hlNight(s)} night: the knockout`}>
      <svg className="st-strings" viewBox="0 0 416 740" fill="none" aria-hidden="true">{[0, 1].map(i => [-26, -20, 20, 26].map(o => <g key={i + "" + o}><path d={`M${mid[i] + o} 18 L${mid[i] + o} ${y2 + H - 4} L${208 + (i ? 1 : -1) * 30 + o * .5} ${y3 + 30} L${208 + (i ? 1 : -1) * 18 + o * .3} 722`} stroke="#3a1a08" strokeOpacity=".4" strokeWidth="2" transform="translate(3 4)" /><path d={`M${mid[i] + o} 18 L${mid[i] + o} ${y2 + H - 4} L${208 + (i ? 1 : -1) * 30 + o * .5} ${y3 + 30} L${208 + (i ? 1 : -1) * 18 + o * .3} 722`} stroke="#FBF3DC" strokeWidth="1.6" /></g>))}</svg>
      <div className="st-head"><div className="hp-paint" dir="rtl">ليلة خليجية</div><small>The knockout, {mhDay(s.date)}</small></div>
      {po.map((m, i) => plate(m, `Play-off ${i + 1}`, X[i], 98, 178, "p" + i, 54))}
      {q.map((m, i) => plate(m, `Quarter ${i + 1}`, X[i >> 1], i % 2 ? y1 : y0, 178, i))}
      {sf.map((m, i) => plate(m, `Semi ${i + 1}`, X[i], y2, 178, "s" + i))}
      {K.final && plate(K.final, "The final", 98, y3, 220, "f", 74)}
      {C && <div className="st-win"><small>Champions</small><div className="mh-fitline">{C.team.players[0].first} &</div><div className="mh-fitline">{C.team.players[1].first}</div></div>}
      <HlFoot s={s} />
    </HlPost>
  );
}
(window.HL_POSTS = window.HL_POSTS || {})[4] = { tables: Tapes, bracket: Strings };
