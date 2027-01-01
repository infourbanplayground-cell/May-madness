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
  const row = (m, i) => { const w = m.winner; return <div key={i} className="lb-row"><span className="mh-fitline" data-lose={w === "b" ? "" : undefined}>{m.ta ? mhPairName(m.ta) : m.a || "To come"}</span><b>{w ? `${m.ga}-${m.gb}` : "v"}</b><span className="mh-fitline" data-lose={w === "a" ? "" : undefined}>{m.tb ? mhPairName(m.tb) : m.b || "To come"}</span></div>; };
  const side = (n, a, b) => <div className="lb-side"><h4>Side {n}</h4>{a.map(row)}{b && <><small>Semi-final</small>{row(b, "s")}</>}</div>;
  return (
    <HlPost kind="label" label={`${hlNight(s)} night: the knockout`}>
      <div className="lb-top"><div className="hp-paint">{hlNight(s)}</div><small>The knockout, {mhDay(s.date)}</small></div>
      <div className="lb-a" data-po={(K.po || []).length ? "" : undefined}>{(K.po || []).length > 0 && <div className="lb-side lb-po"><h4>Play-offs</h4>{K.po.map(row)}</div>}{side("A", q.slice(0, 2), sf[0])}</div>
      <div className="lb-b">{side("B", q.slice(2), sf[1])}
        {K.final && <div className="lb-side"><h4>The final</h4>{row(K.final, 0)}</div>}
        {C && <div className="lb-win"><small>Champions</small><div className="mh-fitline">{mhPairName(C.team)}</div></div>}</div>
      <HlFoot s={s} />
    </HlPost>
  );
}
function Champs({ D, s, N, ns, bg }) {
  const C = N.champion.team;
  return <HlPost kind="gold" label={`Champions: ${mhPairName(C)}`}>
    <HlAt x={171} y={152} w={74} h={52} c="gd-label"><b>{hlAlbum(s)}</b><small>{hlNight(s)}</small></HlAt>
    {bg ? <HlDuo s={s} pair={C.players} x={80} y={302} w={256} h={114} bg={bg} /> : C.players.map((p, i) => <HlSolo key={i} s={s} p={p} x={80 + i * 138} y={302} w={118} h={114} k={.62} at={.5} />)}
    <HlAt x={98} y={436} w={220} h={74} c="gd-plate"><small>Presented to</small><HlFit>{mhPairName(C)}</HlFit><small>for the album {hlAlbum(s)}</small></HlAt>
    <HlAt x={24} y={556} w={368} h={24} c="gd-say">{hlVoucher()}</HlAt>
    <HlAt x={24} y={588} w={368} h={92} c="gd-tracks"><HlTracks N={N} id={C.id} ns={ns} /></HlAt><HlFoot s={s} /></HlPost>;
}
function Single({ D, s, N, t, title, line }) {
  return <HlPost kind="big45" label={`The single by ${mhPairName(t)}`}><HlVinyl size={690} label="" hole={2} style={{ left: -137, top: -62 }} />
    <HlDuo s={s} pair={t.players} x={76} y={151} w={264} h={264} k={.44} at={.46} className="b45" /><HlAt x={20} y={20} w={376} h={24} c="b45-top"><span>{hlNight(s)} night</span><span>45 rpm</span></HlAt>
    <HlAt x={34} y={478} w={348} h={166} c="b45-strip"><HlFit c="big">{title}</HlFit><HlFit c="who">{mhPairName(t)}</HlFit><small>{line}</small></HlAt><HlFoot s={s} /></HlPost>;
}
function Lineup({ D, s, m, label, score, next }) {
  const four = [[m.ta.players[1], 156, 326, 104], [m.tb.players[0], 262, 326, 104], [m.ta.players[0], 66, 344, 116], [m.tb.players[1], 352, 344, 116]].sort((a, b) => { const r = ([p]) => Math.max(hlReach(p, 0), hlReach(p, 1)) < .72 ? 0 : 1; return r(b) - r(a); });
  return <HlPost kind="floor" label={`${label}: ${mhPairName(m.ta)} v ${mhPairName(m.tb)}`}><HlAt x={0} y={0} w={416} h={560} c="df-cast">{four.map(([p, x, y, h], i) => <HlCut key={i} p={p} s={s} x={x} y={y} h={h} />)}</HlAt>
    <HlAt x={128} y={76} w={160} h={90} c="df-score">{score}</HlAt><HlAt x={20} y={20} w={376} h={22} c="df-top"><span>{label}</span><span>{hlNight(s)} night</span></HlAt>
    {[m.ta, m.tb].map((t, i) => <HlAt key={i} x={8 + i * 204} y={486} w={196} h={92} c="df-strip"><HlFit>{t.players[0].first} &</HlFit><HlFit>{t.players[1].first}</HlFit></HlAt>)}
    {next && <HlAt x={m.winner === "a" ? 8 : 212} y={586} w={196} h={30} c="df-next">{next}</HlAt>}<HlFoot s={s} /></HlPost>;
}
function Draw({ D, s, N, gs }) {
  return <HlPost kind="tvs" label={`${hlNight(s)} night: the draw`}><HlAt x={20} y={24} w={376} h={70} c="tv-head"><div className="hp-paint">What's on</div><small>{hlNight(s)} night<br />{mhDay(s.date)}</small></HlAt>
    <HlAt x={8} y={104} w={400} h={572} c="tv-wall" ><div data-n={gs.length}>{gs.map(([g, L]) => <section key={g}><h4>Channel {g}</h4><HlPairs L={L} /></section>)}</div></HlAt><HlFoot s={s} left={`${(N.teams || []).length} pairs, live at ${MH.venue}`} /></HlPost>;
}
function Points({ D, s, T, note }) {
  const max = T[0].points || 1;
  return <HlPost kind="stripes" label={`${hlNight(s)} night: points earned`}><HlSolo s={s} p={T[0]} x={176} y={16} w={240} h={262} k={.62} at={.52} /><HlAt x={22} y={34} w={200} h={150} c="st-head"><div className="hp-paint">Top of<br />the night</div><small>{hlNight(s)} night,<br />{mhDay(s.date)}</small></HlAt>
    <HlAt x={0} y={278} w={416} h={400} c="st-bars">{T.map((p, i) => <div key={p.id} style={{ width: `${46 + 54 * p.points / max}%` }} data-c={i % 5}><i>{p.rank}</i><span className="mh-fitline">{p.name}</span><b>+{p.points}</b></div>)}</HlAt><HlFoot s={s} left={note} /></HlPost>;
}
(window.HL_POSTS = window.HL_POSTS || {})[2] = { tables: Juke, bracket: Label, champions: Champs, single: Single, lineup: Lineup, draw: Draw, points: Points };
