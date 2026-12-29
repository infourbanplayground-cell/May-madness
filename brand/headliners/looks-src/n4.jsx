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
function Champs({ D, s, N, ns, bg }) {
  const C = N.champion.team;
  return <HlPost kind="window" label={`Champions: ${mhPairName(C)}`}><HlDuo s={s} pair={C.players} x={90} y={66} w={236} h={376} k={.32} at={.52} gap={.4} bg={bg} className="wi-night" />
    <HlAt x={14} y={462} w={388} h={222} c="wi-sheet" /><HlAt x={24} y={470} w={368} h={84} c="wi-name"><HlFit>{mhPairName(C)}</HlFit><small>{hlAlbum(s)} · {hlVoucher()}</small></HlAt><HlAt x={34} y={566} w={348} h={106} c="wi-tracks"><HlTracks N={N} id={C.id} ns={ns} /></HlAt><HlFoot s={s} /></HlPost>;
}
function Single({ D, s, N, t, title, line }) {
  return <HlPost kind="tapecard" label={`The single by ${mhPairName(t)}`}><HlAt x={36} y={34} w={344} h={372} c="tc-card"><HlDuo s={s} pair={t.players} x={20} y={20} w={304} h={284} k={.46} at={.44} /><div className="tc-title">{title}</div></HlAt>
    <HlAt x={46} y={404} w={324} h={224} c="tc-tape"><HlFit>{mhPairName(t)}</HlFit></HlAt><HlAt x={20} y={634} w={376} h={28} c="tc-line">{line}</HlAt><HlFoot s={s} /></HlPost>;
}
function Lineup({ D, s, m, label, score, next }) {
  return <HlPost kind="arches" label={`${label}: ${mhPairName(m.ta)} v ${mhPairName(m.tb)}`}><HlAt x={20} y={18} w={376} h={36} c="ar-top"><span>{label}</span><span>{hlNight(s)} night</span></HlAt>
    {[m.ta, m.tb].map((t, i) => <HlAt key={i} x={24 + i * 196} y={84} w={172} h={436} c="ar-in"><HlCut p={t.players[1]} s={s} x={i ? 66 : 106} y={150} h={104} /><HlCut p={t.players[0]} s={s} x={i ? 100 : 70} y={290} h={122} /></HlAt>)}
    <HlAt x={158} y={436} w={100} h={100} c="ar-coin">{score}</HlAt>{[m.ta, m.tb].map((t, i) => <HlAt key={"n" + i} x={14 + i * 196} y={552} w={192} h={92} c="ar-name"><HlFit>{t.players[0].first} &</HlFit><HlFit>{t.players[1].first}</HlFit></HlAt>)}
    {next && <HlAt x={m.winner === "a" ? 14 : 210} y={644} w={192} h={26} c="ar-next">{next}</HlAt>}<HlFoot s={s} /></HlPost>;
}
function Draw({ D, s, N, gs }) {
  // the groups are written on paper cards laid on the tray: ink on the brass itself could not be read
  const at = gs.length > 4 ? [[14, 186], [214, 186], [14, 352], [214, 352], [114, 518]] : [[14, 214], [214, 214], [14, 448], [214, 448]];
  return <HlPost kind="tray" label={`${hlNight(s)} night: the draw`}><HlAt x={20} y={36} w={376} h={130} c="ty-head"><div className="hp-paint">{hlAlbum(s)}</div><small>{hlNight(s)} night: the draw, {mhDay(s.date)}</small></HlAt>
    {gs.map(([g, L], i) => <HlAt key={g} x={at[i][0]} y={at[i][1]} w={188} h={gs.length > 4 ? 150 : 172} c="ty-q" style={{ transform: `rotate(${[-1.6, 1.2, 1.4, -1.1, .6][i]}deg)` }}><h4>Group {g}</h4><HlPairs L={L} /></HlAt>)}<HlFoot s={s} left={`${(N.teams || []).length} pairs. ${MH.venue}`} /></HlPost>;
}
function Points({ D, s, T, note }) {
  return <HlPost kind="drum" label={`${hlNight(s)} night: points earned`}><HlSolo s={s} p={T[0]} x={58} y={46} w={300} h={300} k={.56} at={.5} className="dr-face" /><HlAt x={20} y={370} w={376} h={56} c="dr-one"><HlFit>{T[0].name} +{T[0].points}</HlFit></HlAt>
    <HlAt x={34} y={430} w={348} h={252} c="hp-rows dr-rows"><HlTop T={T.slice(1)} /></HlAt><HlFoot s={s} left={note} /></HlPost>;
}
(window.HL_POSTS = window.HL_POSTS || {})[4] = { tables: Tapes, bracket: Strings, champions: Champs, single: Single, lineup: Lineup, draw: Draw, points: Points };
