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
function Champs({ D, s, N, ns, bg }) {
  const C = N.champion.team;
  return <HlPost kind="poster" label={`Champions: ${mhPairName(C)}`}><HlAt x={66} y={76} w={284} h={64} c="po-head"><small>{hlNight(s)} Night presents</small><b>{hlAlbum(s)}</b></HlAt><HlDuo s={s} pair={C.players} x={66} y={138} w={284} h={226} k={.56} at={.48} bg={bg} />
    <HlAt x={66} y={360} w={284} h={62} c="po-name"><HlFit>{mhPairName(C)}</HlFit></HlAt><HlAt x={80} y={432} w={256} h={122} c="hp-rows po-rows"><HlTracks N={N} id={C.id} ns={ns} /></HlAt><HlAt x={66} y={558} w={284} h={24} c="po-say">{hlVoucher()}</HlAt><HlFoot s={s} /></HlPost>;
}
function Single({ D, s, N, t, title, line }) {
  return <HlPost kind="ticket" label={`The single by ${mhPairName(t)}`}><HlAt x={44} y={40} w={328} h={632} c="tk"><div className="tk-top"><b>Admit two</b><span>No. {String(s.no).padStart(2, "0")}</span></div><HlDuo s={s} pair={t.players} x={26} y={78} w={276} h={246} k={.52} at={.46} /><div className="tk-name"><HlFit>{mhPairName(t)}</HlFit><small>{hlNight(s)} Night, {mhDay(s.date)}</small></div><div className="tk-stub"><small>One night only</small><HlFit>{title}</HlFit><span>{line}</span></div></HlAt><HlFoot s={s} /></HlPost>;
}
function Lineup({ D, s, m, label, score, next }) {
  return <HlPost kind="book" label={`${label}: ${mhPairName(m.ta)} v ${mhPairName(m.tb)}`}><HlAt x={20} y={26} w={376} h={40} c="bo6-top"><span>{label}</span><span>{hlNight(s)} Night</span></HlAt>
    {[m.ta, m.tb].map((t, i) => <HlAt key={i} x={18 + i * 200} y={108} w={180} h={466} c="bo6"><small>{i ? "Side two" : "Side one"}</small><HlDuo s={s} pair={t.players} x={4} y={30} w={172} h={218} k={.42} at={.46} gap={.4} /><div className="bo6-name"><HlFit>{t.players[0].first} &</HlFit><HlFit>{t.players[1].first}</HlFit>{next && m.winner === (i ? "b" : "a") && <small>{next}</small>}</div></HlAt>)}
    <HlAt x={108} y={478} w={200} h={92} c="bo6-score">{score}</HlAt><HlFoot s={s} /></HlPost>;
}
function Draw({ D, s, N, gs }) {
  const at = [[106, 222], [310, 222], [106, 462], [310, 462], [208, 634]];
  return <HlPost kind="club" label={`${hlNight(s)} night: the draw`}><HlAt x={20} y={18} w={376} h={70} c="cb-head"><div className="hp-paint">Your table</div><small>{hlNight(s)} Night<br />{mhDay(s.date)}</small></HlAt>
    {gs.map(([g, L], i) => <HlAt key={g} x={at[i][0] - 78} y={at[i][1] - 46} w={156} h={112} c={"cb-t" + (i > 3 ? " card" : "")}><h4>Table {g}</h4><HlPairs L={L} /></HlAt>)}<HlFoot s={s} left={`${(N.teams || []).length} pairs. ${MH.venue}`} /></HlPost>;
}
function Points({ D, s, T, note }) {
  return <HlPost kind="chalk" label={`${hlNight(s)} night: points earned`}><HlSolo s={s} p={T[0]} x={236} y={42} w={144} h={196} k={.56} at={.46} /><HlAt x={54} y={56} w={196} h={180} c="ck-head"><b>Tonight's<br />specials</b><small>{mhDay(s.date)}</small></HlAt>
    <HlAt x={54} y={238} w={308} h={384} c="hp-rows ck-rows"><HlTop T={T} /></HlAt><HlFoot s={s} left={note} /></HlPost>;
}
(window.HL_POSTS = window.HL_POSTS || {})[6] = { tables: Sign, bracket: Piano, champions: Champs, single: Single, lineup: Lineup, draw: Draw, points: Points };
