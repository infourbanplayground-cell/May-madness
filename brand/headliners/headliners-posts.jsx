// ── HEADLINERS · THE NIGHT'S POSTS ARE THINGS A BAND MAKES ───────────────
// (owner, 22 Dec 2026: "it just looks like a reskinned heist post, it should be
// more rock or song album"). Not cards with a score under them:
//   champions  the ALBUM: a sleeve with their faces on it, the record sliding
//              out, and their matches as the track list, scores as track times
//   single     every pair's 45, named after their best score
//   line-up    a gig poster            draw     a festival bill
//   tables     set lists taped up, whoever is out crossed off
//   bracket    the back of a tour shirt     tonight  the singles chart
// The shapes are here; a night's look (looks-src/n<N>.css) brings the ink, the
// faces, the stage behind the sleeve and the way the players are printed.
// Every name and figure is the adapter's, as before.
const hlNo = s => hlEp(s.no);
const hlNight = s => { const e = hlNo(s); return e.revealed ? e.title : `Night ${s.no}`; };
const hlAlbum = s => { const e = hlNo(s); return e.album || `Night ${s.no}`; };
const HL_NUM = ["Nil", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine"];

// a player's print, placed by the HEAD: x, y its centre and h its height, in px
function HlCut({ p, s, x, y, h, flip, dim }) {
  const e = hlNo(s), v = p && typeof HL_PRINTS !== "undefined" && HL_PRINTS[p.id], at = v && HL_HEADS[p.id];
  if (!at) return <div className="hp-nohead" style={{ left: x - h * .5, top: y - h * .62, width: h, height: h * 1.24, fontSize: h * 1.1 }}>?</div>;
  const k = h / at[2], w = 1000 * k, cx = flip ? 1000 - at[0] : at[0];
  return <img className="hp-cut" data-dim={dim ? "" : undefined} alt={p.name || ""} src={e.prints ? `${e.base}/n${s.no}/p/${p.id}.webp?v=${v}` : `/prints/${p.id}.webp?v=${v}`}
    style={{ left: x - cx * k, top: y - at[1] * k, width: w, transform: flip ? "scaleX(-1)" : undefined }} />;
}
const HlTape = ({ children, r = -1, className = "", style }) => <div className={"hp-tape " + className} style={{ transform: `rotate(${r}deg)`, ...style }}><span>{children}</span></div>;
const HlFoot = ({ s, left }) => <div className="hp-foot"><HlMark /><span>{left || `${mhDay(s.date)}, ${MH.venue}`}</span></div>;
// EVERY PICTURE SITS ON A REAL ELEMENT: the export drops one in ::before, ::after or border-image (ops/check-headliners-app.mjs EXPORT=1)
const HlPost = ({ label, kind, children }) => <MhStoryFrame label={label}><div className="hp" data-kind={kind}><div className="hp-ground" aria-hidden="true"><i className="hp-gband" /></div>{children}<i className="hp-prop" aria-hidden="true" /><i className="hp-shade" aria-hidden="true" /><i className="hp-film" aria-hidden="true" /></div></MhStoryFrame>;

// the record: grooves, a light across them, the label
function HlVinyl({ size, label, hole = 9, style }) {
  return (
    <svg className="hp-vinyl" width={size} height={size} viewBox="0 0 200 200" style={style} aria-hidden="true">
      <circle cx="100" cy="100" r="99.5" fill="#0B0A0A" />
      {Array.from({ length: 15 }, (_, i) => <circle key={i} cx="100" cy="100" r={42 + i * 3.8} fill="none" stroke="#fff" strokeOpacity={i % 4 === 3 ? .26 : .1} strokeWidth=".7" />)}
      <path d="M100 100 L176 34 A100 100 0 0 1 196 74Z M100 100 L24 166 A100 100 0 0 1 4 126Z" fill="#fff" opacity=".13" />
      <circle cx="100" cy="100" r="37" className="hp-label" />
      <text x="100" y={hole > 6 ? 82 : 88} textAnchor="middle" className="hp-labeltext">{label}</text>
      <circle cx="100" cy="100" r={hole} className="hp-hole" />
    </svg>
  );
}
// the sleeve: two faces, a painted title across them, worn at the edges
function HlSleeve({ s, pair, title, size, names, photo, sticker, r = -3 }) {
  const u = size / 340, n = title.length;
  return (
    <div className="hp-sleeve" style={{ width: size, height: size, transform: `rotate(${r}deg)` }}>
      {photo ? <img className="hp-sleevephoto" src={photo} alt="" /> : <>
        <div className="hp-sleeveband" />
        <HlTwo l={pair[0]} r={pair[1]} front="l"><HlCut p={pair[0]} s={s} x={112 * u} y={128 * u} h={146 * u} /><HlCut p={pair[1]} s={s} x={236 * u} y={136 * u} h={128 * u} /></HlTwo></>}
      <div className="hp-sleevetitle" style={{ fontSize: Math.min(118, 660 / Math.max(5, n)) * u }}>{title}</div>
      <HlTape r={-3} className="hp-sleevename" style={{ fontSize: 14 * u }}>{names}</HlTape>
      <div className="hp-worn" aria-hidden="true" />
      {sticker && <div className="hp-sticker" style={{ width: 82 * u, height: 82 * u, fontSize: 12.5 * u }}>{sticker}</div>}
    </div>
  );
}
// a pair's matches tonight in the order they were played, from the pair's side
function hlTracks(N, id) {
  const out = [], K = N.knockout || {};
  const add = (m, r) => { if (!m || !m.winner || m.tbd || !m.ta || !m.tb) return; const a = m.ta.id === id; if (!a && m.tb.id !== id) return;
    out.push({ r, opp: mhPairName(a ? m.tb : m.ta), me: a ? m.ga : m.gb, them: a ? m.gb : m.ga, won: m.winner === (a ? "a" : "b") }); };
  Object.entries(N.groups || {}).forEach(([g, G]) => G.matches.forEach(m => add(m, "Group")));
  (K.po || []).forEach(m => add(m, "Play-off")); (K.qf || []).forEach(m => add(m, "Quarter")); (K.sf || []).forEach(m => add(m, "Semi")); add(K.final, "Final");
  return out;
}

function HlAlbumPost({ D, s, N, ns, bg }) {
  const C = N.champion; if (!C) return null;
  const T = hlTracks(N, C.team.id);
  return (
    <HlPost kind="album" label={`Champions: ${mhPairName(C.team)}`}>
      <div className="hp-toplineA"><span>{hlNight(s)} night</span><span>Album {s.no} of {D.sessions.length}</span></div>
      <HlVinyl size={318} label={hlAlbum(s)} hole={3.5} style={{ right: -58, top: 72 }} />
      <div className="hp-sleeveat"><HlSleeve s={s} pair={C.team.players} title={hlAlbum(s)} names={mhPairName(C.team)} size={326} photo={bg} sticker={<>Champions<b>{MH.voucher} OMR</b>voucher each</>} /></div>
      <div className="hp-credit"><small>The new album by</small><div className="mh-fitline">{mhPairName(C.team)}</div></div>
      <ol className="hp-tracks" data-n={T.length}>{T.map((t, i) => <li key={i} data-final={t.r === "Final" ? "" : undefined}><i>{i + 1}</i><span>{t.r === "Group" || t.opp.length > 19 ? "" : t.r + ": "}{t.opp}</span>{!ns && <b>{t.me}:{t.them}</b>}</li>)}</ol>
      <HlFoot s={s} />
    </HlPost>
  );
}

function HlSinglePost({ D, s, N, t, ns }) {
  if (!t) return null;
  const T = hlTracks(N, t.id), wins = T.filter(x => x.won), best = (wins.length ? wins : T).slice().sort((a, b) => (b.me - b.them) - (a.me - a.them))[0];
  const title = !best || ns ? (t.players[0].first + " + " + t.players[1].first) : `${HL_NUM[best.me] || best.me} ${HL_NUM[best.them] || best.them}`;
  return (
    <HlPost kind="single" label={`The single by ${mhPairName(t)}`}>
      <div className="hp-toplineA"><span>{hlNight(s)} night</span><span>The single</span></div>
      <HlVinyl size={286} label={hlNight(s)} hole={11} style={{ left: 65, top: 326 }} />
      <div className="hp-sleeveat"><HlSleeve s={s} pair={t.players} title={title} names={mhPairName(t)} size={344} r={2} /></div>
      <div className="hp-credit"><small>{best ? `${best.won ? "Beat" : "Played"} ${best.opp}${ns ? "" : ` ${best.me}-${best.them}`}` : "Out tonight"}</small><div className="mh-fitline">{mhPairName(t)}</div></div>
      <HlFoot s={s} />
    </HlPost>
  );
}

// two gig posters pasted over each other, the top one ripped to show the pair underneath
const HL_RIP = Array.from({ length: 53 }, (_, i) => [i * 8, 384 - i * .62 + ((i * 37) % 11) - 5 + (i % 7 === 3 ? 7 : 0) - (i % 9 === 5 ? 6 : 0)]);
const hlRip = d => `polygon(0 0, 416px 0, ${HL_RIP.slice().reverse().map(([x, y], i) => `${x}px ${(y + (d ? d + (i * 23) % 7 : 0)).toFixed(1)}px`).join(", ")})`;
function HlGigPost({ D, s, m, bg, N, ns }) {
  if (!m) return null;
  const done = !!m.winner, label = m.round ? `${MH_ROUND_NAME[m.round]}${m.round !== "final" ? " " + m.n : ""}` : `Group ${m.group}`;
  const next = { po: "Into the quarters", qf: "Into the semis", sf: "Into the final", final: "Champions" }[m.round] || "Winners";
  const side = (t, k) => <div className="hp-ripside" data-side={k}>
    <HlTwo l={t.players[0]} r={t.players[1]} front="l"><HlCut p={t.players[0]} s={s} x={k === "a" ? 116 : 102} y={k === "a" ? 156 : 502} h={k === "a" ? 190 : 178} /><HlCut p={t.players[1]} s={s} x={k === "a" ? 300 : 316} y={k === "a" ? 162 : 508} h={k === "a" ? 172 : 164} /></HlTwo>
    <div className="hp-ripname"><span className="mh-fitline">{mhPairName(t)}</span></div></div>;
  return (
    <HlPost kind="gig" label={`${label}: ${mhPairName(m.ta)} v ${mhPairName(m.tb)}`}>
      {side(m.tb, "b")}
      <div className="hp-ripedge" aria-hidden="true"><i style={{ clipPath: hlRip(7) }} /></div>
      <div className="hp-riptop" style={{ clipPath: hlRip(0) }}><div className="hp-ripground" aria-hidden="true" />{side(m.ta, "a")}</div>
      <div className="hp-toplineA"><span>{label}{s.doublePoints ? ", double points" : ""}</span><span>{hlNight(s)} night</span></div>
      <div className="hp-ripres">{done && !ns ? `${m.ga}-${m.gb}` : "vs"}</div>
      {done && !ns && <HlTape r={-7} className="hp-ripnext" style={m.winner === "a" ? { top: 268, left: 10 } : { top: 398, right: 10 }}>{next}</HlTape>}
      <HlFoot s={s} left={done ? `${mhDay(s.date)}, ${MH.venue}` : `${mhDay(s.date)}, ${s.time}, ${MH.venue}`} />
    </HlPost>
  );
}

function HlBillPost({ D, s, N }) {
  const gs = Object.keys(N.groups || {});
  return (
    <HlPost kind="bill" label={`${hlNight(s)} night: the draw`}>
      <div className="hp-billhead"><small>Live at {MH.venue}, {mhDay(s.date)}</small><div className="hp-paint">{hlNight(s)}</div></div>
      <div className="hp-bill" data-n={gs.length}>{gs.map((g, i) => (
        <div key={g}><HlTape r={i % 2 ? 1.2 : -1.2}>Stage {g}</HlTape>
          {N.groups[g].standings.slice().sort((a, b) => a.team.localeCompare(b.team)).reduce((L, r, j) => { if (j % 2) L[L.length - 1].push(r); else L.push([r]); return L; }, []).map((L, j) =>
            <p key={j} className="mh-fitline">{L.map((r, q) => <React.Fragment key={r.id}>{q ? <i> / </i> : null}{r.players[0].first} & {r.players[1].first}</React.Fragment>)}</p>)}</div>))}</div>
      <HlFoot s={s} left={`${(N.teams || []).length} pairs. ${s.doublePoints ? "Double points." : "One album."}`} />
    </HlPost>
  );
}

// A night can bring its own object for the tables and the knockout (owner, 23 Dec: they "need to change for each").
// It ships with the look, in looks/n<N>/look.js, so nothing here gives an unrevealed night away.
function hlOwn(no, k) {
  const [, set] = React.useState(0);
  React.useEffect(() => { const f = () => set(x => x + 1); window.addEventListener("hl-look", f); return () => window.removeEventListener("hl-look", f); }, []);
  return ((window.HL_POSTS || {})[no] || {})[k];
}
function MhNightTables(p) { const X = hlOwn(p.s.no, "tables"); return X ? <X {...p} /> : <HlSetLists {...p} />; }
// (owner, 23 Dec: "customized towards every session and its theme, i dont want a reppetive style"): the other five are the night's own too
function MhNightChampions(p) { const X = hlOwn(p.s.no, "champions"); return !p.N.champion ? null : X ? <X {...p} /> : <HlAlbumPost {...p} />; }
function HlNightSingle(p) { const X = hlOwn(p.s.no, "single"); return !p.t ? null : X ? <X {...p} {...hlBest(p)} /> : <HlSinglePost {...p} />; }
function MhNightLineup(p) { const X = hlOwn(p.s.no, "lineup"); return !p.m ? null : p.bg ? <MhNightLineupArt {...p} N={p.N || {}} /> : X ? <X {...p} {...hlMatch(p)} /> : <HlGigPost {...p} />; }
function MhNightDraw(p) { const X = hlOwn(p.s.no, "draw"); return X ? <X {...p} gs={Object.keys(p.N.groups || {}).map(g => [g, p.N.groups[g].standings.slice().sort((a, b) => a.team.localeCompare(b.team))])} /> : <HlBillPost {...p} />; }
function MhNightPoints(p) { const X = hlOwn(p.s.no, "points"), T = (p.N.tonight ? p.N.tonight() : []).slice(0, 8); return !T[0] ? null : X ? <X {...p} T={T.map((x, i) => ({ ...x, rank: i && T[i - 1].points === x.points ? "=" : i + 1 }))} note={`Points from ${hlNight(p.s)} night. Streak bonus not included.`} /> : <HlChartPost {...p} />; }
// what a night's own post needs worked out: a pair's best match, a match's words
function hlBest({ N, t, ns }) { const T = hlTracks(N, t.id), w = T.filter(x => x.won), b = (w.length ? w : T).slice().sort((x, y) => (y.me - y.them) - (x.me - x.them))[0];
  return { best: b, wins: w.length, played: T.length, title: !b || ns ? `${t.players[0].first} + ${t.players[1].first}` : `${HL_NUM[b.me] || b.me} ${HL_NUM[b.them] || b.them}`, line: b ? `${b.won ? "Beat" : "Played"} ${b.opp}${ns ? "" : ` ${b.me}-${b.them}`}` : "Out tonight" }; }
function hlMatch({ m, ns }) { const done = !!m.winner; return { done, label: m.round ? `${MH_ROUND_NAME[m.round]}${m.round !== "final" ? " " + m.n : ""}` : `Group ${m.group}`, score: done && !ns ? `${m.ga}-${m.gb}` : "vs", next: done && !ns ? ({ po: "Into the quarters", qf: "Into the semis", sf: "Into the final", final: "Champions" }[m.round] || "Winners") : null }; }
// two faces in a window of any shape (or the owner's own picture of them); k = head height as a share of the window's
function HlDuo({ s, pair, x, y, w, h, k = .46, at = .42, gap = .36, bg, className = "", children }) {
  const H = h * k; return <div className={"hp-duo " + className} style={{ left: x, top: y, width: w, height: h }}>{bg ? <img className="hp-duophoto" src={bg} alt="" /> : <><HlTwo l={pair[0]} r={pair[1]} front="l"><HlCut p={pair[0]} s={s} x={w * (.5 - gap / 2)} y={h * at} h={H} /><HlCut p={pair[1]} s={s} x={w * (.5 + gap / 2)} y={h * (at + .04)} h={H * .9} /></HlTwo></>}{children}</div>;
}
const HlSolo = ({ s, p, x, y, w, h, k = .56, at = .46, className = "" }) => <div className={"hp-duo " + className} style={{ left: x, top: y, width: w, height: h }}><HlCut p={p} s={s} x={w / 2} y={h * at} h={h * k} /></div>;
const HlAt = ({ x, y, w, h, c = "", children, style }) => <div className={"hp-at " + c} style={{ left: x, top: y, width: w, height: h, ...style }}>{children}</div>;
const HlTracks = ({ N, id, ns, bare }) => <>{hlTracks(N, id).map((t, i) => <div key={i}><i>{i + 1}</i><span className="mh-fitline">{t.r === "Group" || bare || t.opp.length > 19 ? "" : t.r + ": "}{t.opp}</span><b>{ns ? "" : `${t.me}-${t.them}`}</b></div>)}</>;
const HlTop = ({ T }) => <>{T.map(p => <div key={p.id}><i>{p.rank}</i><span className="mh-fitline">{p.name}</span><b>+{p.points}</b></div>)}</>;
const HlPairs = ({ L }) => <>{L.map(r => <div key={r.id} className="mh-fitline">{r.players[0].first} & {r.players[1].first}</div>)}</>;
const hlVoucher = () => `Champions. ${MH.voucher} OMR voucher each.`;
const HlFit = ({ children, c = "" }) => <div className={"mh-fitline " + c}>{children}</div>;
function MhNightBracket(p) { const X = hlOwn(p.s.no, "bracket"); return X ? <X {...p} /> : <HlTourShirt {...p} />; }

function HlSetLists({ D, s, N }) {
  const gs = Object.keys(N.groups || {}), done = gs.every(g => N.groups[g].done);
  return (
    <HlPost kind="sets" label={`${hlNight(s)} night: the groups`}>
      <div className="hp-setshead"><div className="hp-paint">Set lists</div><small>{done ? "Crossed off is out" : "Where the groups stand"}</small></div>
      <div className="hp-sets" data-n={gs.length}>{gs.map((g, i) => (
        <div key={g} className="hp-sheet" style={{ transform: `rotate(${[-1.8, 1.4, 1.6, -1.3, -1][i % 5]}deg)` }}>
          <h4>Group {g}</h4>
          {N.groups[g].standings.map(r => <div key={r.id} data-out={done && !r.q ? "" : undefined} data-q={N.started && r.q ? "" : undefined}><i>{r.pos}</i><span>{r.players[0].first}<br />{r.players[1].first}</span><b>{r.w}</b></div>)}
        </div>))}</div>
      <HlFoot s={s} left="Number on the right: matches won" />
    </HlPost>
  );
}

function HlTourShirt({ D, s, N }) {
  const K = N.knockout || {}, C = N.champion;
  const row = (m, i) => { const w = m.winner; return <div key={i} className="hp-date"><span data-lose={w === "b" ? "" : undefined}>{m.ta ? mhPairName(m.ta) : m.a || "To come"}</span><b>{w ? `${m.ga}-${m.gb}` : "v"}</b><span data-lose={w === "a" ? "" : undefined}>{m.tb ? mhPairName(m.tb) : m.b || "To come"}</span></div>; };
  return (
    <HlPost kind="shirt" label={`${hlNight(s)} night: the knockout`}>
      <svg className="hp-shirt" viewBox="0 0 416 740" aria-hidden="true"><path d="M136 62 C160 84 256 84 280 62 L334 82 L436 168 L392 262 L352 236 L358 716 C300 730 116 730 58 716 L64 236 L24 262 L-20 168 L82 82Z" className="hp-cloth" />
        <path d="M136 62 C160 84 256 84 280 62 L272 58 C250 74 166 74 144 58Z" className="hp-collar" /><path d="M-14 160 L30 252 M430 160 L386 252 M59 706 C116 720 300 720 357 706" fill="none" stroke="#fff" strokeOpacity=".16" strokeWidth="1.5" strokeDasharray="4 3" /></svg>
      <div className="hp-back">
        <div className="hp-paint">{hlNight(s)}</div><small>The knockout tour, {mhDay(s.date)}</small>
        {(K.po || []).length > 0 && <><h4>Play-offs</h4>{K.po.map(row)}</>}
        {(K.qf || []).length > 0 && <><h4>Quarter-finals</h4>{K.qf.map(row)}</>}
        {(K.sf || []).length > 0 && <><h4>Semi-finals</h4>{K.sf.map(row)}</>}
        {K.final && <><h4>The final</h4>{row(K.final, 0)}</>}
        {C && <div className="hp-winners"><small>Champions</small><div className="mh-fitline">{mhPairName(C.team)}</div></div>}
      </div>
      <HlFoot s={s} />
    </HlPost>
  );
}

function HlChartPost({ D, s, N }) {
  const T = (N.tonight ? N.tonight() : []).slice(0, 8), top = T[0]; if (!top) return null;
  return (
    <HlPost kind="chart" label={`${hlNight(s)} night: points earned`}>
      <div className="hp-one"><b className="hp-onen">1</b><HlCut p={top} s={s} x={262} y={150} h={196} /></div>
      <div className="hp-onebar"><div className="mh-fitline">{top.name}</div><b>+{top.points}</b></div>
      <div className="hp-chart">{T.slice(1).map((p, i) => <div key={p.id}><i>{T[i].points === p.points ? "=" : i + 2}</i><span className="hp-tiny"><HlCut p={p} s={s} x={19} y={18} h={33} /></span><span className="mh-fitline">{p.name}</span><b>+{p.points}</b></div>)}</div>
      <HlFoot s={s} left={`Points from ${hlNight(s)} night. Streak bonus not included.`} />
    </HlPost>
  );
}
