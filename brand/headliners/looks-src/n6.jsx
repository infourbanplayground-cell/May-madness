// JAZZ: the groups are up in lights on a theatre sign, the knockout is a piano: seven matches, seven white keys.
function Sign({ D, s, N }) {
  const gs = Object.keys(N.groups || {}), done = gs.every(g => N.groups[g].done);
  return (
    <HlPost kind="sign" label={`${hlNight(s)} night: the groups`}>
      <div className="jz-top"><small>Tonight at Urban Playground</small><div className="hp-paint">{hlNight(s)} Night</div></div>
      <div className="jz-body" data-n={gs.length}>{gs.map(g => <div key={g} className="jz-board"><h4>Group {g}</h4>
        {N.groups[g].standings.map(r => <div key={r.id} className="jz-row" data-out={done && !r.q ? "" : undefined}><p><span className="mh-fitline">{r.players[0].first} &</span><span className="mh-fitline">{r.players[1].first}</span></p><b>{r.w}</b></div>)}</div>)}</div>
      <HlFoot s={s} left={`${mhDay(s.date)}. The number is wins.`} />
    </HlPost>
  );
}
function Piano({ D, s, N }) {
  const K = N.knockout || {}, C = N.champion, q = K.qf || [], sf = K.sf || [], po = K.po || [];
  const L = [...po.map((m, i) => [m, `Play-off ${i + 1}`]), ...[0, 1, 2, 3].map(i => [q[i], `Quarter ${i + 1}`]), [sf[0], "Semi 1"], [sf[1], "Semi 2"], [K.final, "The final"]];
  return (
    <HlPost kind="piano" label={`${hlNight(s)} night: the knockout`}>
      <div className="pn-head"><div className="hp-paint">{hlNight(s)}</div><small>The knockout<br />{mhDay(s.date)}</small></div>
      <div className="pn-keys" data-n={L.length}>{L.map(([m, t], i) => <div key={t} className="pn-key"><h4>{t}</h4>
        <div className="pn-pair">{["a", "b"].map(z => { const T = m && (z === "a" ? m.ta : m.tb); return <div key={z} data-lose={m && m.winner && m.winner !== z ? "" : undefined}><span className="mh-fitline">{T ? mhPairName(T) : (m && m[z]) || "To come"}</span><b>{m && m.winner ? (z === "a" ? m.ga : m.gb) : ""}</b></div>; })}</div>
        {i < L.length - 1 && ![2, 6].includes(i % 7) && <i className="pn-black" />}</div>)}</div>
      <div className="pn-brass"><small>Champions</small>{C ? <div className="mh-fitline">{mhPairName(C.team)}</div> : <div>?</div>}</div>
      <HlFoot s={s} />
    </HlPost>
  );
}
(window.HL_POSTS = window.HL_POSTS || {})[6] = { tables: Sign, bracket: Piano };
