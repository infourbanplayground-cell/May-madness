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
(window.HL_POSTS = window.HL_POSTS || {})[3] = { tables: Boom, bracket: Twin };
