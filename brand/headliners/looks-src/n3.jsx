// HIP-HOP: the groups are a beat pattern (a red pad is a win), the knockout is screens patched together with cables.
const first = r => `${r.players[0].first} & ${r.players[1].first}`;
function Pattern({ D, s, N }) {
  const gs = Object.keys(N.groups || {}), done = gs.every(g => N.groups[g].done);
  return (
    <HlPost kind="beat" label={`${hlNight(s)} night: the groups`}>
      <div className="bt-head"><div className="hp-paint">The beat</div><small>{done ? "A red pad is a win. Faded is out." : "A red pad is a win"}</small></div>
      <div className="bt-body">{gs.map(g => { const G = N.groups[g], n = G.standings.length - 1; return (
        <div key={g} className="bt-screen"><h4>{g}</h4><div>
          {G.standings.map(r => <div key={r.id} className="bt-row" data-out={done && !r.q ? "" : undefined}><p><span className="mh-fitline">{first(r)}</span></p><span className="bt-pads">{Array.from({ length: n }, (_, i) => <i key={i} data-on={i < r.w ? "" : undefined} />)}</span></div>)}</div></div>); })}</div>
      <HlFoot s={s} />
    </HlPost>
  );
}
function Patch({ D, s, N }) {
  // the screens, sockets and cables are in the picture (patch.webp); only what they say is live
  const K = N.knockout || {}, C = N.champion, q = K.qf || [], sf = K.sf || [], po = K.po || [];
  const scr = (m, t, x, y, w, h, key) => m && <div key={key} className="pt-screen" style={{ left: x, top: y, width: w, height: h }}><h4>{t}</h4>{["a", "b"].map(k => <div key={k} data-lose={m.winner && m.winner !== k ? "" : undefined}><span className="mh-fitline">{(k === "a" ? m.ta : m.tb) ? mhPairName(k === "a" ? m.ta : m.tb) : m[k] || "To come"}</span><b>{m.winner ? (k === "a" ? m.ga : m.gb) : ""}</b></div>)}</div>;
  const say = (a, b, i) => <div key={"t" + i} className="pt-screen pt-say" style={{ left: 14 + i * 198, top: 92, width: 190, height: 54 }}><h4>{a}</h4><p>{b}</p></div>;
  return (
    <HlPost kind="patch" label={`${hlNight(s)} night: the knockout`}>
      <div className="bt-head"><div className="hp-paint">{hlNight(s)}</div><small>The knockout, {mhDay(s.date)}</small></div>
      {po.length ? po.map((m, i) => scr(m, `Play-off ${i + 1}`, 14 + i * 198, 92, 190, 54, "p" + i)) : [say("Pairs", (N.teams || []).length || 16, 0), say("One album", "One night", 1)]}
      {q.map((m, i) => scr(m, `Quarter ${i + 1}`, 12, 158 + i * 96, 176, 86, i))}{sf.map((m, i) => scr(m, `Semi ${i + 1}`, 230, 206 + i * 192, 166, 86, "s" + i))}
      {K.final && scr(K.final, "The final", 12, 572, 214, 98, "f")}
      <div className="pt-pad"><small>Champions</small>{C ? <><div className="mh-fitline">{C.team.players[0].first} &</div><div className="mh-fitline">{C.team.players[1].first}</div></> : <div>?</div>}</div>
      <HlFoot s={s} />
    </HlPost>
  );
}
(window.HL_POSTS = window.HL_POSTS || {})[3] = { tables: Pattern, bracket: Patch };
