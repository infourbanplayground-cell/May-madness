// ORCHESTRA: the groups are sheet music (a note for every win), the knockout is an opera house: climb from the lower boxes to the royal one.
function Score({ D, s, N }) {
  const gs = Object.keys(N.groups || {}), done = gs.every(g => N.groups[g].done);
  return (
    <HlPost kind="score" label={`${hlNight(s)} night: the groups`}>
      <div className="sc-head"><div className="hp-paint">The score</div><small>Every note is a win.<br />{done ? "Faded is out." : "Where it stands."}</small></div>
      <div className="sc-body" data-n={gs.length}>{gs.map(g => <div key={g} className="sc-sheet"><h4>Group {g}</h4>
        {N.groups[g].standings.map(r => <div key={r.id} className="sc-row" data-out={done && !r.q ? "" : undefined}><p><span className="mh-fitline">{r.players[0].first} & {r.players[1].first}</span></p>
          <span className="sc-stave">{Array.from({ length: r.w }, (_, i) => <i key={i} style={{ left: `${26 + i * 18}%`, bottom: `${[12, 28, 20, 36][i % 4]}%` }} />)}</span></div>)}</div>)}</div>
      <HlFoot s={s} />
    </HlPost>
  );
}
function Opera({ D, s, N }) {
  const K = N.knockout || {}, C = N.champion, q = K.qf || [], sf = K.sf || [], po = K.po || [];
  const box = (m, t, k, w) => <div key={k} className="op-box" data-w={w}><h4>{t}</h4>{["a", "b"].map(z => { const T = m && (z === "a" ? m.ta : m.tb); return <div key={z} data-lose={m && m.winner && m.winner !== z ? "" : undefined}><span className="mh-fitline">{T ? mhPairName(T) : (m && m[z]) || "To come"}</span><b>{m && m.winner ? (z === "a" ? m.ga : m.gb) : ""}</b></div>; })}</div>;
  return (
    <HlPost kind="opera" label={`${hlNight(s)} night: the knockout`}>
      <div className="op-head"><div className="hp-paint">{hlNight(s)}</div><small>The knockout<br />{mhDay(s.date)}</small></div>
      <div className="op-house" data-po={po.length ? "" : undefined}>
        <div className="op-box" data-w="royal"><h4>The royal box</h4><small>Champions</small><div className="mh-fitline">{C ? mhPairName(C.team) : "?"}</div></div>
        {box(K.final, "The final", "f", "wide")}
        <div className="op-pair">{box(sf[0], "Semi 1", 0)}{box(sf[1], "Semi 2", 1)}</div>
        <div className="op-pair">{box(q[0], "Quarter 1", 0)}{box(q[2], "Quarter 3", 2)}</div>
        <div className="op-pair">{box(q[1], "Quarter 2", 1)}{box(q[3], "Quarter 4", 3)}</div>
        {po.length > 0 && <div className="op-pair">{po.map((m, i) => box(m, `Play-off ${i + 1}`, i))}</div>}</div>
      <HlFoot s={s} />
    </HlPost>
  );
}
(window.HL_POSTS = window.HL_POSTS || {})[10] = { tables: Score, bracket: Opera };
