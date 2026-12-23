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
function Champs({ D, s, N, ns, bg }) {
  const C = N.champion.team;
  return <HlPost kind="gallery" label={`Champions: ${mhPairName(C)}`}><HlDuo s={s} pair={C.players} x={63} y={93} w={290} h={326} k={.42} at={.44} bg={bg} className="ga-oil" /><HlAt x={112} y={468} w={192} h={46} c="ga-plate"><HlFit>{hlAlbum(s)}</HlFit><small>{hlNight(s)}, {mhDay(s.date)}</small></HlAt>
    <HlAt x={20} y={522} w={376} h={80} c="ga-name"><HlFit>{mhPairName(C)}</HlFit><small>{hlVoucher()}</small></HlAt><HlAt x={24} y={604} w={368} h={78} c="ga-tracks"><HlTracks N={N} id={C.id} ns={ns} /></HlAt><HlFoot s={s} /></HlPost>;
}
function Single({ D, s, N, t, title, line }) {
  return <HlPost kind="invite" label={`The single by ${mhPairName(t)}`}><HlAt x={64} y={62} w={288} h={410} c="iv"><small>You are invited to hear</small><HlDuo s={s} pair={t.players} x={34} y={34} w={220} h={196} k={.5} at={.46} /><div className="iv-t"><HlFit>{title}</HlFit></div><p>performed by</p><div className="iv-n"><HlFit>{mhPairName(t)}</HlFit></div><p>{line}</p></HlAt><HlFoot s={s} /></HlPost>;
}
function Lineup({ D, s, m, label, score, next }) {
  return <HlPost kind="spot" label={`${label}: ${mhPairName(m.ta)} v ${mhPairName(m.tb)}`}><HlAt x={0} y={60} w={416} h={330} c="sp-a"><HlCut p={m.ta.players[1]} s={s} x={186} y={126} h={122} /><HlCut p={m.ta.players[0]} s={s} x={78} y={132} h={134} /></HlAt><HlAt x={0} y={320} w={416} h={330} c="sp-b"><HlCut p={m.tb.players[0]} s={s} x={232} y={134} h={122} /><HlCut p={m.tb.players[1]} s={s} x={340} y={140} h={134} /></HlAt>
    <HlAt x={16} y={296} w={262} h={52} c="sp-name"><HlFit>{mhPairName(m.ta)}</HlFit></HlAt><HlAt x={138} y={574} w={262} h={52} c="sp-name"><HlFit>{mhPairName(m.tb)}</HlFit></HlAt><HlAt x={12} y={414} w={140} h={90} c="sp-score">{score}</HlAt>
    <HlAt x={270} y={66} w={130} h={90} c="sp-top"><b>{label}</b><span>{hlNight(s)} night</span></HlAt>{next && <HlAt x={m.winner === "a" ? 20 : 226} y={m.winner === "a" ? 346 : 624} w={170} h={24} c="sp-next">{next}</HlAt>}<HlFoot s={s} /></HlPost>;
}
function Draw({ D, s, N, gs }) {
  const arc = r => `M ${208 - r} 640 A ${r} ${r} 0 0 1 ${208 + r} 640`, R = [140, 228, 316, 404, 492], id = "hltier" + s.no;
  return <HlPost kind="tiers" label={`${hlNight(s)} night: the draw`}><HlAt x={20} y={20} w={376} h={66} c="ti-head"><div className="hp-paint">Seating plan</div><small>{hlNight(s)} night<br />{mhDay(s.date)}</small></HlAt>
    <svg className="ti-svg" viewBox="0 0 416 740" aria-hidden="true">{gs.map(([g, L], i) => { const r = R[i], row = [L.slice(0, Math.ceil(L.length / 2)), L.slice(Math.ceil(L.length / 2))]; return <g key={g}>{[r + 18, r - 5, r - 25].map((q, j) => <React.Fragment key={j}><path id={`${id}${i}${j}`} d={arc(q)} fill="none" /><text className={j ? "ti-p" : "ti-g"} textAnchor="middle"><textPath href={`#${id}${i}${j}`} startOffset="50%">{j ? row[j - 1].map(x => `${x.players[0].first} & ${x.players[1].first}`).join("   ·   ") : `Group ${g}`}</textPath></text></React.Fragment>)}</g>; })}</svg>
    <HlAt x={128} y={584} w={160} h={70} c="ti-podium">{(N.teams || []).length} pairs{s.doublePoints ? <br /> : null}{s.doublePoints ? "Double points" : ""}</HlAt><HlFoot s={s} /></HlPost>;
}
function Points({ D, s, T, note }) {
  return <HlPost kind="honour" label={`${hlNight(s)} night: points earned`}><HlSolo s={s} p={T[0]} x={136} y={92} w={144} h={168} k={.58} at={.48} className="ho-face" /><HlAt x={44} y={266} w={328} h={84} c="ho-one"><small>First chair</small><HlFit>{T[0].name} <em>+{T[0].points}</em></HlFit></HlAt>
    <HlAt x={56} y={356} w={304} h={272} c="hp-rows ho-rows"><HlTop T={T.slice(1)} /></HlAt><HlFoot s={s} left={note} /></HlPost>;
}
(window.HL_POSTS = window.HL_POSTS || {})[10] = { tables: Score, bracket: Opera, champions: Champs, single: Single, lineup: Lineup, draw: Draw, points: Points };
