// HIP-HOP: the groups are a boombox (every light is a win), the knockout is its yellow twin with the champions on the big speaker.
const first = r => `${r.players[0].first} & ${r.players[1].first}`, LED = ["ledg", "ledg", "ledy", "ledr"];
const Leds = ({ n, on }) => <span className="bx-leds">{Array.from({ length: n }, (_, i) => <i key={i} data-c={i >= on ? "off" : i === n - 1 ? "r" : i >= Math.floor((n - 1) * .6) ? "y" : "g"} />)}</span>;
function Boom({ D, s, N }) {
  const gs = Object.keys(N.groups || {}), done = gs.every(g => N.groups[g].done);
  return (
    <HlPost kind="boom" label={`${hlNight(s)} night: the groups`}>
      <div className="bx-dial"><div className="hp-paint">The boombox</div><small>{done ? "Every light is a win. Faded is out." : "Every light is a win"}</small></div>
      <div className="bx-body" data-n={gs.length}>{gs.map(g => { const G = N.groups[g], n = G.standings.length - 1; return (
        <div key={g} className="bx-win"><h4>Group {g}</h4>
          {G.standings.map(r => <div key={r.id} className="bx-row" data-out={done && !r.q ? "" : undefined}><p>{gs.length > 4 ? <span className="mh-fitline">{first(r)}</span> : <><span className="mh-fitline">{r.players[0].first} &</span><span className="mh-fitline">{r.players[1].first}</span></>}</p><Leds n={n} on={r.w} /></div>)}</div>); })}</div>
      <HlFoot s={s} />
    </HlPost>
  );
}
function Twin({ D, s, N }) {
  const K = N.knockout || {}, C = N.champion, q = K.qf || [], sf = K.sf || [], po = K.po || [];
  const win = (m, t, k, big) => <div key={k} className="bx-win bx-ko" data-big={big ? "" : undefined}><h4>{t}</h4>{["a", "b"].map(z => { const T = m && (z === "a" ? m.ta : m.tb), v = m && m.winner ? +(z === "a" ? m.ga : m.gb) || 0 : 0; return (
    <div key={z} className="bx-side" data-lose={m && m.winner && m.winner !== z ? "" : undefined}><p><span className="mh-fitline">{T ? mhPairName(T) : (m && m[z]) || "To come"}</span><b>{m && m.winner ? v : ""}</b></p><Leds n={big ? 9 : 6} on={Math.min(v, big ? 9 : 6)} /></div>); })}</div>;
  return (
    <HlPost kind="twin" label={`${hlNight(s)} night: the knockout`}>
      <div className="bx-top"><div className="hp-paint">{hlNight(s)}</div><small>The knockout<br />{mhDay(s.date)}</small></div>
      <div className="bx-ladder" data-po={po.length ? "" : undefined}>
        {po.length > 0 && <div className="bx-pair">{po.map((m, i) => win(m, `Play-off ${i + 1}`, "p" + i))}</div>}
        <div className="bx-pair">{win(q[0], "Quarter 1", 0)}{win(q[2], "Quarter 3", 2)}</div>
        <div className="bx-pair">{win(q[1], "Quarter 2", 1)}{win(q[3], "Quarter 4", 3)}</div>
        <div className="bx-pair">{win(sf[0], "Semi 1", "s0")}{win(sf[1], "Semi 2", "s1")}</div>
        {win(K.final, "The final", "f", 1)}</div>
      <div className="bx-champ"><small>Champions</small>{C ? <><div className="mh-fitline">{C.team.players[0].first} &</div><div className="mh-fitline">{C.team.players[1].first}</div></> : <div>?</div>}</div>
      <HlFoot s={s} />
    </HlPost>
  );
}
function Champs({ D, s, N, ns, bg }) {
  const C = N.champion.team;
  return <HlPost kind="mag" label={`Champions: ${mhPairName(C)}`}><HlAt x={22} y={28} w={372} h={650} c="mg"><div className="mg-paper" /><div className="mg-head">{hlNight(s)}</div><small className="mg-no">Issue {s.no}. {mhDay(s.date)}.</small>
      <HlDuo s={s} pair={C.players} x={0} y={112} w={372} h={390} k={.46} at={.44} bg={bg} />
      <div className="mg-lines"><b>{hlAlbum(s)}</b><span>The new album,<br />match by match</span></div>
      <div className="mg-name"><HlFit>{mhPairName(C)}</HlFit></div><div className="mg-tracks"><HlTracks N={N} id={C.id} ns={ns} /></div>
      <div className="mg-code"><i /><small>{MH.voucher} OMR voucher each</small></div><div className="mg-gloss" /></HlAt><HlFoot s={s} /></HlPost>;
}
function Single({ D, s, N, t, title, line }) {
  return <HlPost kind="cd" label={`The single by ${mhPairName(t)}`}><HlAt x={16} y={52} w={384} h={350} c="cd-case"><HlDuo s={s} pair={t.players} x={37} y={10} w={334} h={328} k={.46} at={.42} /><div className="cd-tape">{title}</div><div className="cd-glass" /></HlAt>
    <HlAt x={24} y={408} w={368} h={186} c="cd-say"><small>The mixtape by</small><HlFit>{t.players[0].first}</HlFit><HlFit>& {t.players[1].first}</HlFit><p>{line}</p></HlAt>
    <HlAt x={24} y={592} w={368} h={90} c="cd-list"><h4>Also on the tape</h4><div><HlTracks N={N} id={t.id} bare /></div></HlAt><HlFoot s={s} /></HlPost>;
}
function Lineup({ D, s, m, label, score, next }) {
  const bill = (t, x, y, r, c) => <HlAt x={x} y={y} w={190} h={430} c={"bk-bill " + c} style={{ transform: `rotate(${r}deg)` }}><div className="bk-in"><HlCut p={t.players[1]} s={s} x={112} y={92} h={112} /><HlCut p={t.players[0]} s={s} x={84} y={226} h={124} /></div><div className="bk-name"><HlFit>{t.players[0].first}</HlFit><HlFit>& {t.players[1].first}</HlFit></div></HlAt>;
  return <HlPost kind="brick" label={`${label}: ${mhPairName(m.ta)} v ${mhPairName(m.tb)}`}><HlAt x={20} y={18} w={376} h={34} c="bk-top"><span>{label}</span><span>{hlNight(s)} night</span></HlAt>{bill(m.ta, 12, 70, -1.8, "y")}{bill(m.tb, 214, 94, 1.6, "r")}
    <HlAt x={0} y={516} w={416} h={140} c="bk-spray">{score}</HlAt>{next && <HlAt x={m.winner === "a" ? 14 : 232} y={58} w={170} h={34} c="bk-next">{next}</HlAt>}<HlFoot s={s} /></HlPost>;
}
function Draw({ D, s, N, gs }) {
  return <HlPost kind="shoes" label={`${hlNight(s)} night: the draw`}><HlAt x={20} y={20} w={376} h={66} c="sh-head"><div className="hp-paint">The drop</div><small>{hlNight(s)} night<br />{mhDay(s.date)}</small></HlAt>
    <HlAt x={8} y={94} w={400} h={588} c="sh-stack">{gs.map(([g, L], i) => <section key={g} data-c={i % 2} style={{ marginLeft: [0, 9, -4, 6, 0][i] }}><h4>{g}</h4><div><HlPairs L={L} /></div></section>)}</HlAt><HlFoot s={s} left={`${(N.teams || []).length} pairs. ${MH.venue}`} /></HlPost>;
}
function Points({ D, s, T, note }) {
  return <HlPost kind="chain" label={`${hlNight(s)} night: points earned`}><HlSolo s={s} p={T[0]} x={115} y={145} w={186} h={186} k={.74} at={.54} className="ch-face" /><HlAt x={20} y={352} w={376} h={58} c="ch-one"><HlFit>{T[0].name}</HlFit><b>+{T[0].points}</b></HlAt>
    <HlAt x={34} y={418} w={348} h={262} c="hp-rows ch-rows"><HlTop T={T.slice(1)} /></HlAt><HlFoot s={s} left={note} /></HlPost>;
}
(window.HL_POSTS = window.HL_POSTS || {})[3] = { tables: Boom, bracket: Twin, champions: Champs, single: Single, lineup: Lineup, draw: Draw, points: Points };
