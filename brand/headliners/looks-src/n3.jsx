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
  const K = N.knockout || {}, C = N.champion, q = K.qf || [], sf = K.sf || [], po = K.po || [], up = po.length ? 78 : 0;
  const scr = (m, t, x, y, w, h, key) => m && <div key={key} className="pt-screen" style={{ left: x, top: y, width: w, height: h }}><h4>{t}</h4>{["a", "b"].map(k => <div key={k} data-lose={m.winner && m.winner !== k ? "" : undefined}><span className="mh-fitline">{(k === "a" ? m.ta : m.tb) ? mhPairName(k === "a" ? m.ta : m.tb) : m[k] || "To come"}</span><b>{m.winner ? (k === "a" ? m.ga : m.gb) : ""}</b></div>)}</div>;
  const H = po.length ? 80 : 98, y = i => 104 + up + i * (H + 9), sy = i => y(i * 2) + (H + 9) / 2, fy = y(4) + 8, fh = po.length ? 92 : 108;
  const cable = (x1, y1, x2, y2, c, k) => <g key={k}><path d={`M${x1} ${y1} C${x1 + 34} ${y1 + 16} ${x2 - 34} ${y2 + 16} ${x2} ${y2}`} stroke="#000" strokeOpacity=".3" strokeWidth="6" transform="translate(2 5)" /><path d={`M${x1} ${y1} C${x1 + 34} ${y1 + 16} ${x2 - 34} ${y2 + 16} ${x2} ${y2}`} stroke={c} strokeWidth="5" />{[[x1, y1], [x2, y2]].map(([a, b], i) => <circle key={i} cx={a} cy={b} r="6" fill="#1C1C1E" stroke={c} strokeWidth="2.5" />)}</g>;
  return (
    <HlPost kind="patch" label={`${hlNight(s)} night: the knockout`}>
      <div className="bt-head"><div className="hp-paint">{hlNight(s)}</div><small>The knockout, {mhDay(s.date)}</small></div>
      {po.map((m, i) => scr(m, `Play-off ${i + 1}`, 14 + i * 197, 98, 191, 72, "p" + i))}
      {q.map((m, i) => scr(m, `Quarter ${i + 1}`, 14, y(i), 180, H, i))}{sf.map((m, i) => scr(m, `Semi ${i + 1}`, 222, sy(i), 180, H, "s" + i))}
      {K.final && scr(K.final, "The final", 14, fy, C ? 206 : 388, fh, "f")}
      {C && <div className="pt-pad" style={{ left: 226, top: fy, width: 176, height: fh }}><small>Champions</small><div className="mh-fitline">{C.team.players[0].first} &</div><div className="mh-fitline">{C.team.players[1].first}</div></div>}
      <svg className="pt-wires" data-under="" viewBox="0 0 416 740" fill="none" strokeLinecap="round" aria-hidden="true">{K.final && sf.map((m, i) => <g key={"w" + i}>{[["#000", 6, 4, .3], [["#2E8C82", "#E4382B"][i], 5, 0, 1]].map(([c, w, o, a], j) => <path key={j} transform={`translate(${o / 2} ${o})`} d={`M${398 - i * 0} ${sy(i) + H * .5} C${i ? 424 : 436} ${sy(i) + H} ${i ? 420 : 416} ${fy - 30} ${i ? 214 : 170} ${fy - 1}`} stroke={c} strokeOpacity={a} strokeWidth={w} />)}<circle cx="398" cy={sy(i) + H * .5} r="6" fill="#1C1C1E" stroke={["#2E8C82", "#E4382B"][i]} strokeWidth="2.5" /><circle cx={i ? 214 : 170} cy={fy - 1} r="6" fill="#1C1C1E" stroke={["#2E8C82", "#E4382B"][i]} strokeWidth="2.5" /></g>)}</svg>
      <svg className="pt-wires" viewBox="0 0 416 740" fill="none" strokeLinecap="round" aria-hidden="true">{q.map((m, i) => cable(190, y(i) + H * .5, 228, sy(i >> 1) + H * (i % 2 ? .72 : .34), ["#E4382B", "#F2EFE6", "#F2B21B", "#2E8C82"][i], i))}</svg>
      <HlFoot s={s} />
    </HlPost>
  );
}
(window.HL_POSTS = window.HL_POSTS || {})[3] = { tables: Pattern, bracket: Patch };
