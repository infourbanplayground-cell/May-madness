// ELECTRONIC: the groups are a DJ's faders (further right, more wins), the knockout is a wristband a match, and a pass for the champions.
function Booth({ D, s, N }) {
  const gs = Object.keys(N.groups || {}), done = gs.every(g => N.groups[g].done), five = gs.length > 4;
  return (
    <HlPost kind="booth" label={`${hlNight(s)} night: the groups`}>
      <div className="bo-head"><div className="hp-paint">The booth</div><small>Fader up, more wins.<br />{done ? "Faded is out." : "Where it stands."}</small></div>
      <div className="bo-body" data-n={gs.length}>{gs.map(g => { const G = N.groups[g], n = G.standings.length - 1; return (
        <div key={g} className="bo-win"><h4>Group {g}</h4>
          {G.standings.map(r => <div key={r.id} className="bo-row" data-out={done && !r.q ? "" : undefined}><p>{five ? <span className="mh-fitline">{r.players[0].first} & {r.players[1].first}</span> : <><span className="mh-fitline">{r.players[0].first} &</span><span className="mh-fitline">{r.players[1].first}</span></>}</p>
            <span className="bo-fd"><i className="bo-slot" /><i className="bo-cap" style={{ left: `${10 + 80 * r.w / n}%` }} /></span><b>{r.w}</b></div>)}</div>); })}</div>
      <HlFoot s={s} />
    </HlPost>
  );
}
function Bands({ D, s, N }) {
  const K = N.knockout || {}, C = N.champion, q = K.qf || [], sf = K.sf || [], po = K.po || [];
  const band = (m, c, k) => <div key={k} className="wb-band" data-c={c}><span className="mh-fitline" data-lose={m && m.winner === "b" ? "" : undefined}>{m && m.ta ? mhPairName(m.ta) : (m && m.a) || "To come"}</span><b>{m && m.winner ? `${m.ga}-${m.gb}` : "v"}</b><span className="mh-fitline" data-lose={m && m.winner === "a" ? "" : undefined}>{m && m.tb ? mhPairName(m.tb) : (m && m.b) || "To come"}</span></div>;
  return (
    <HlPost kind="bands" label={`${hlNight(s)} night: the knockout`}>
      <div className="wb-head"><div className="hp-paint">{hlNight(s)}</div><small>The knockout<br />{mhDay(s.date)}</small></div>
      <div className="wb-list" data-po={po.length ? "" : undefined}>
        {po.length > 0 && <div className="wb-round"><h4>Play-offs</h4>{po.map((m, i) => band(m, 4, i))}</div>}
        <div className="wb-round"><h4>Quarter-finals</h4>{[0, 1, 2, 3].map(i => band(q[i], i, i))}</div>
        <div className="wb-round"><h4>Semi-finals</h4>{[0, 1].map(i => band(sf[i], 4 + i, i))}</div>
        <div className="wb-round"><h4>The final</h4>{band(K.final, 6, "f")}</div></div>
      <div className="wb-pass"><small>Champions</small>{C ? <><div className="mh-fitline">{C.team.players[0].first} &</div><div className="mh-fitline">{C.team.players[1].first}</div></> : <div>?</div>}</div>
      <HlFoot s={s} />
    </HlPost>
  );
}
(window.HL_POSTS = window.HL_POSTS || {})[5] = { tables: Booth, bracket: Bands };
