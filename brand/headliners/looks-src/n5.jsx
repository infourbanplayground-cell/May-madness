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
function Champs({ D, s, N, ns, bg }) {
  const C = N.champion.team;
  return <HlPost kind="stage" label={`Champions: ${mhPairName(C)}`}><HlAt x={0} y={14} w={416} h={24} c="sg5-top">Main stage, {hlNight(s)} night</HlAt><HlDuo s={s} pair={C.players} x={44} y={84} w={328} h={228} k={.62} at={.52} bg={bg} className="led" />
    <HlAt x={44} y={306} w={328} h={74} c="sg5-name"><HlFit>{mhPairName(C)}</HlFit><small>{hlAlbum(s)}. {hlVoucher()}</small></HlAt><HlAt x={60} y={384} w={296} h={114} c="hp-rows sg5-rows"><HlTracks N={N} id={C.id} ns={ns} /></HlAt><HlFoot s={s} /></HlPost>;
}
function Single({ D, s, N, t, title, line }) {
  const T = hlTracks(N, t.id), W = Array.from({ length: 58 }, (_, i) => { const m = T[Math.floor(i / 58 * T.length)] || { me: 3, them: 3 }; return 14 + (m.me * 9 + ((i * 37) % 23)) * (.55 + .45 * Math.abs(Math.sin(i * .9))); });
  return <HlPost kind="cdj" label={`The single by ${mhPairName(t)}`}><HlAt x={18} y={28} w={380} h={368} c="cj-screen"><HlDuo s={s} pair={t.players} x={16} y={16} w={346} h={226} k={.6} at={.52} /><div className="cj-now"><span>Now playing</span><b>{title}</b></div><div className="cj-wave">{W.map((h, i) => <i key={i} style={{ height: `${Math.min(100, h)}%` }} data-on={i < 34 ? "" : undefined} />)}</div></HlAt>
    <HlAt x={18} y={410} w={232} h={232} c="cj-jog" /><HlAt x={258} y={424} w={140} h={200} c="cj-say"><HlFit>{t.players[0].first}</HlFit><HlFit>& {t.players[1].first}</HlFit><small>{line}</small></HlAt><HlFoot s={s} /></HlPost>;
}
function Lineup({ D, s, m, label, score, next }) {
  return <HlPost kind="towers" label={`${label}: ${mhPairName(m.ta)} v ${mhPairName(m.tb)}`}><HlAt x={20} y={12} w={376} h={24} c="tw-top"><span>{label}</span><span>{hlNight(s)} night</span></HlAt>
    {[m.ta, m.tb].map((t, i) => <HlAt key={i} x={18 + i * 204} y={74} w={176} h={446} c="tw-led"><HlCut p={t.players[1]} s={s} x={i ? 74 : 102} y={92} h={112} /><HlCut p={t.players[0]} s={s} x={i ? 98 : 76} y={232} h={126} /><div className="tw-name" data-i={i}><HlFit>{t.players[0].first}</HlFit><HlFit>& {t.players[1].first}</HlFit></div></HlAt>)}
    <HlAt x={148} y={526} w={120} h={74} c="tw-score">{score}</HlAt>{next && <HlAt x={m.winner === "a" ? 14 : 270} y={540} w={132} h={44} c="tw-next">{next}</HlAt>}<HlFoot s={s} /></HlPost>;
}
function Draw({ D, s, N, gs }) {
  return <HlPost kind="times" label={`${hlNight(s)} night: the draw`}><HlAt x={14} y={22} w={388} h={652} c="tt"><div className="tt-hole" /><div className="hp-paint">{hlNight(s)}</div><small>{(N.teams || []).length} pairs, {gs.length} stages. {mhDay(s.date)}, {s.time}</small>
    <div className="tt-grid" style={{ gridTemplateColumns: `repeat(${gs.length}, minmax(0, 1fr))` }}>{gs.map(([g, L], i) => <div key={g} data-c={i}><h4>{g}</h4>{L.map((r, j) => <p key={r.id} style={{ flexGrow: [1.25, .9, 1.1, 1][(j + i) % 4] }}><span className="mh-fitline">{r.players[0].first}</span><em>+</em><span className="mh-fitline">{r.players[1].first}</span></p>)}</div>)}</div><div className="tt-fold" /></HlAt><HlFoot s={s} /></HlPost>;
}
function Points({ D, s, T, note }) {
  const max = T[0].points || 1;
  return <HlPost kind="eq" label={`${hlNight(s)} night: points earned`}><HlAt x={20} y={24} w={376} h={92} c="eq-head"><div className="hp-paint">Levels</div><small>Points from<br />{hlNight(s)} night</small></HlAt>
    <HlAt x={10} y={116} w={396} h={562} c="eq-cols">{T.map(p => { const n = Math.max(4, Math.round(17 * p.points / max)); return <div key={p.id}><b>+{p.points}</b><span className="eq-face"><HlCut p={p} s={s} x={24} y={26} h={42} /></span>{Array.from({ length: n }, (_, i) => <i key={i} data-t={i ? "n" : "c"} />)}<small>{p.first || p.name.split(" ")[0]}</small></div>; })}</HlAt><HlFoot s={s} left="Streak bonus not included." /></HlPost>;
}
(window.HL_POSTS = window.HL_POSTS || {})[5] = { tables: Booth, bracket: Bands, champions: Champs, single: Single, lineup: Lineup, draw: Draw, points: Points };
