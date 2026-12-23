// GROOVE: the groups are a jukebox, the knockout is a record label with two sides.
function Juke({ D, s, N }) {
  const gs = Object.keys(N.groups || {}), done = gs.every(g => N.groups[g].done);
  return (
    <HlPost kind="juke" label={`${hlNight(s)} night: the groups`}>
      <div className="jk-head"><div className="hp-paint">The jukebox</div><small>{done ? "Lit buttons go through" : "Where the groups stand"}</small></div>
      <div className="jk-body" data-n={gs.length}>{gs.map(g => (
        <div key={g} className="jk-group"><h4>Group {g}</h4>
          {N.groups[g].standings.map(r => <div key={r.id} className="jk-row" data-on={N.started && r.q ? "" : undefined} data-out={done && !r.q ? "" : undefined}><i>{g}{r.pos}</i><p><span className="mh-fitline">{r.players[0].first} &</span><span className="mh-fitline">{r.players[1].first}</span></p><b>{r.w}</b></div>)}</div>))}</div>
      <HlFoot s={s} left="Number on the right: matches won" />
    </HlPost>
  );
}
function Label({ D, s, N }) {
  const K = N.knockout || {}, C = N.champion, q = K.qf || [], sf = K.sf || [];
  const row = (m, i) => { const w = m.winner; return <div key={i} className="lb-row"><span data-lose={w === "b" ? "" : undefined}>{m.ta ? mhPairName(m.ta) : m.a || "To come"}</span><b>{w ? `${m.ga}-${m.gb}` : "v"}</b><span data-lose={w === "a" ? "" : undefined}>{m.tb ? mhPairName(m.tb) : m.b || "To come"}</span></div>; };
  const side = (n, a, b) => <div className="lb-side"><h4>Side {n}</h4>{a.map(row)}{b && <><small>Semi-final</small>{row(b, "s")}</>}</div>;
  return (
    <HlPost kind="label" label={`${hlNight(s)} night: the knockout`}>
      <svg className="lb-disc" viewBox="0 0 416 740" aria-hidden="true">{Array.from({ length: 26 }, (_, i) => <circle key={i} cx="208" cy="360" r={296 + i * 8} fill="none" stroke="#fff" strokeOpacity={i % 5 ? .07 : .2} />)}<path d="M208 360 L420 -60 L520 60Z M208 360 L-4 780 L-104 660Z" fill="#fff" opacity=".1" /><circle cx="208" cy="360" r="288" fill="#F2541B" /><circle cx="208" cy="360" r="280" fill="none" stroke="#FFE9C2" strokeWidth="2" /><circle cx="208" cy="360" r="13" fill="#14060B" /></svg>
      <div className="lb-top"><div className="hp-paint">{hlNight(s)}</div><small>The knockout, {mhDay(s.date)}</small></div>
      <div className="lb-a" data-po={(K.po || []).length ? "" : undefined}>{(K.po || []).length > 0 && <div className="lb-side lb-po"><h4>Play-offs</h4>{K.po.map(row)}</div>}{side("A", q.slice(0, 2), sf[0])}</div>
      <div className="lb-b">{side("B", q.slice(2), sf[1])}
        {K.final && <div className="lb-side"><h4>The final</h4>{row(K.final, 0)}</div>}
        {C && <div className="lb-win"><small>Champions</small><div className="mh-fitline">{mhPairName(C.team)}</div></div>}</div>
      <HlFoot s={s} />
    </HlPost>
  );
}
(window.HL_POSTS = window.HL_POSTS || {})[2] = { tables: Juke, bracket: Label };
