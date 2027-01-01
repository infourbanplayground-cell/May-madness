// ── HEADLINERS · Vol.11 ─────────────────────────────────────────────────
// What replaces Heist's own screens (build-headliners-app.py swaps these in
// by name). The rest of the app is Heist's code in this volume's colours.
const HL_MARK = /*MARK*/;
// THE WORDMARK IS AN EQUALISER: ten letters, each at its own level. `play`
// makes the levels move, once per screen, never on a loop except while loading.
// THE LOGO (owner, 31 Dec): the same letters with a padel ball on the short i. `club` adds
// URBAN PLAYGROUND under it: only where the logo is large enough to read it.
function HlMark({ className = "", height, play, style, club }) {
  return (
    <svg className={"hl-mark " + className} data-play={play || undefined} viewBox={`0 0 ${HL_MARK.w} ${club ? HL_MARK.club.h : HL_MARK.h}`} role="img" aria-label={club ? "HEADLINERS, Urban Playground" : "HEADLINERS"}
      fill="currentColor" style={{ height, ...style }}>
      {HL_MARK.letters.map((l, i) => <path key={i} d={l.d} style={{ "--i": i }} />)}
      <g className="hl-ball" style={{ "--i": 5 }}><circle cx={HL_MARK.ball.x} cy={HL_MARK.ball.y} r={HL_MARK.ball.r} fill="#CDF32A" /><path d={HL_MARK.ball.seam} fill="none" stroke="#0B0B0C" strokeWidth={HL_MARK.ball.r * .15} strokeLinecap="round" /></g>
      {club && <path className="hl-clubline" d={HL_MARK.club.d} />}
    </svg>
  );
}
// THE TOUR. The page is built knowing only ten numbered nights; /tour.js names
// the ones already revealed, and their artwork lives in /looks/n<N>/.
function hlSeason(S) {
  (window.HL_TOUR || []).forEach(t => { const e = S.episodes[t.n - 1]; if (e) { e.title = t.genre; e.album = t.album; e.revealed = true; e.art = t.look ? `${t.base || "/looks"}/n${t.n}/art.jpg` : e.art; e.heads = !!t.heads; e.prints = !!t.prints; e.hp = !!t.hp; e.big = !!t.big; e.base = t.base || "/looks";
    if (t.look && typeof document !== "undefined") { const l = document.createElement("link"); l.rel = "stylesheet"; l.href = `${t.base || "/looks"}/n${t.n}/look.css?v=${t.look}`; document.head.appendChild(l);
      if (t.js) { const j = document.createElement("script"); j.src = `${t.base || "/looks"}/n${t.n}/look.js?v=${t.js}`; j.onload = () => window.dispatchEvent(new Event("hl-look")); document.head.appendChild(j); } } } });
  return S;
}
function hlArt(base, a) { return !a ? "" : a[0] === "/" ? a : (base || "") + a; }
// A NIGHT'S LOOK is /looks/n<N>/look.css, scoped to [data-night="N"]: the big screen
// sets it for the night it shows, the phone only on that night's own pages and posts.
// Heads: on a look with a light ground the courts draw the players as printed heads.
const HL_NIGHT_PAGES = ["session", "live", "recap", "slides", "nightshare"];
const HlHead = ({ p, size }) => (
  <div className="mhw-face hl-head" style={{ width: `calc(var(--u) * ${size})`, height: `calc(var(--u) * ${size})` }}>
    {hlHasHead(p) ? <img src={(e => `${e.hp ? `${e.base}/n${HL_WALL.no}` : "/prints"}/h/${p.id}.webp?v=${HL_PRINTS[p.id]}`)(hlEp(HL_WALL.no))} alt={p.name || ""} /> : <b aria-hidden="true">?</b>}</div>
);
// the two players as the night's own prints, heads level, h = the head's height in the wall's unit
// two players side by side: l and r are [the player, the picture]. `front` is who stands in front unless that one holds a racket up towards the partner's face.
const hlReach = (p, side) => (p && typeof HL_REACH !== "undefined" && HL_REACH[p.id] || [0, 0])[side];
const HlTwo = ({ l, r, front, children }) => { const a = hlReach(l, 1), b = hlReach(r, 0), f = Math.max(a, b) < .72 ? front : a > b ? "r" : "l", [L, R] = children; return f === "l" ? <>{R}{L}</> : <>{L}{R}</>; };
const HlBig = ({ t, h }) => { const e = hlEp(HL_WALL.no); if (!e.big || !e.prints || !t) return null;
  return <div className="hl-big" style={{ "--hu": "calc(var(--u) * var(--hb, 1))", height: `calc(var(--hu) * ${h * 1.62})`, width: `calc(var(--hu) * ${h * 2.5})` }}><HlTwo l={(t.players || [])[0]} r={(t.players || [])[1]} front="r">{(t.players || []).concat([null, null]).slice(0, 2).map((p, i) => { if (!p) return null; const at = hlHasHead(p) && HL_HEADS[p.id], x = `50% + var(--hu) * ${(i ? .5 : -.5) * h * 1.06}`, k = at ? h / at[2] : 0;
    return at ? <img key={i} src={`${e.base}/n${HL_WALL.no}/p/${p.id}.webp?v=${HL_PRINTS[p.id]}`} alt={p.name || ""} style={{ width: `calc(var(--hu) * ${1000 * k})`, left: `calc(${x} - var(--hu) * ${at[0] * k})`, top: `calc(var(--hu) * ${h * .56 - at[1] * k})` }} />
      : <b key={i} style={{ left: `calc(${x})`, fontSize: `calc(var(--hu) * ${h * 1.2})` }}>?</b>; })}</HlTwo></div>; };
const hlHasHead = p => !!(p && p.id && typeof HL_PRINTS !== "undefined" && HL_PRINTS[p.id]);
const hlEp = no => (MH.episodes || [])[no - 1] || {};

function MhTitleLockup({ size = "S", center, meta }) {
  const base = MH_LOCKUP[size] || size, w = Math.round(base * 3.1);
  return (
    <div className="mn-lockup hl-lockup" data-center={center ? "" : undefined} style={{ width: w }}>
      <HlMark club style={{ width: w, height: "auto" }} />
      {meta !== false && <div className="mn-meta">{meta || `Vol.${MH.volume}`}</div>}
    </div>
  );
}

// a picture printed in one ink on the ground behind it, the way the posters are
// (ops/headliners-prints.py); a player with no print yet gets their photo in the same ink
const HlPrint = ({ id, src, name }) => {
  const v = typeof HL_PRINTS !== "undefined" && HL_PRINTS[id];
  return <div className="hl-print" data-raw={v ? undefined : ""}>{(v || src) && <img src={v ? `/prints/${id}.webp?v=${v}` : src} alt={name || ""} />}</div>;
};

// points as a waveform: how much of the way to the next place is played
function HlWave({ k }) {
  const n = 44, bars = Array.from({ length: n }, (_, i) => .16 + .84 * Math.abs(Math.sin(i * .71) * Math.cos(i * .23 + .5)));
  return <div className="hl-wave" aria-hidden="true">{bars.map((h, i) => <i key={i} data-on={i / n < k ? "" : undefined} style={{ height: Math.round(h * 100) + "%" }} />)}</div>;
}

function HlTicket({ s, now, go }) {
  const ep = hlEp(s.no), live = s.state === "live", left = !live && mhCountdown(mhStart(s.date, s.time), now);
  const [h, m] = String(s.time || "17:30").split(":").map(Number);
  return (
    <button type="button" className="hl-ticket mh-tap" data-live={live ? "" : undefined} onClick={() => go("session", s.no)}>
      <div className="hl-tmain">
        <div className="hl-tk">{live ? "On stage now" : "Next show"}{s.doublePoints ? " · double points" : ""}</div>
        <div className="mn-display hl-tname">{ep.revealed ? `${ep.title} night` : `Night ${s.no}`}</div>
        <div className="hl-tsub">{mhDay(s.date)}, {((h + 11) % 12) + 1}:{String(m).padStart(2, "0")} PM</div>
        <div className="hl-tsub">{live && s.progress ? `${s.progress.played} of ${s.progress.total} matches played` : ep.revealed ? "Soundcheck by 6 PM: +2 points" : "The genre is revealed the day before"}</div>
      </div>
      <div className="hl-tstub"><span className="mn-display">{live ? "Open" : left ? left.toLowerCase() : "Tonight"}</span>{!live && left && <small>to go</small>}</div>
    </button>
  );
}

function HlRow({ p, n, pts, mv, mine, go }) {
  return (
    <button type="button" className="hl-row mh-tap" data-me={mine ? "" : undefined} onClick={() => go("card", p.id)}>
      <span className="mn-display hl-rn">{n}</span>
      <span className="hl-rm" data-d={/^▲/.test(mv || "") ? "up" : /^▼/.test(mv || "") ? "down" : undefined}>{mv && mv !== "—" ? mv.replace(/(\d)/, " $1") : ""}</span>
      <span className="hl-rf">{p.photo && <img src={p.photo} alt="" style={{ objectPosition: p.pos || "center 0%" }} />}</span>
      <span className="hl-rname">{p.name}</span>
      <span className="mn-display hl-rp">{pts}</span>
    </button>
  );
}

// the ten nights as a record shelf: a number until the genre is out, then its
// art, and the champions' names once the album is theirs
function HlShelf({ D, go }) {
  return (
    <div className="hl-shelf">
      {D.sessions.map(s => { const ep = hlEp(s.no); const cover = (D.lootArt || {})[`${s.no}/champions`];
        return (
          <button key={s.no} type="button" className="mh-tap" onClick={() => go(s.state === "done" ? "recap" : "session", s.no)}>
            <span className="hl-cover"><MhArt src={cover || s.art} pos={cover ? "center 20%" : "center 50%"} sizes="160px" /></span>
            <b>{ep.revealed ? ep.title : `Night ${s.no}`}</b>
            <small>{s.state === "done" && s.champions ? s.champions.map(mhFirst).join(" & ") : s.state === "live" ? "On now" : mhDay(s.date)}</small>
          </button>); })}
    </div>
  );
}

function MhHome({ D, go }) {
  const X = mhDerive(D);
  const [, setTick] = React.useState(0);
  React.useEffect(() => { if (D.now) return; const t = setInterval(() => setTick(x => x + 1), 60000); return () => clearInterval(t); }, [D.now]);
  const now = D.now ? new Date(D.now) : new Date();
  const live = D.sessions.find(s => s.state === "live");
  const next = D.sessions.find(s => s.no === D.homeNext) || D.sessions.find(s => s.state === "soon");
  const me = X.me && !D.preseason ? X.me : null, who = X.me || (D.roster || []).find(p => p.id === D.meId);
  const above = me && X.above(me), below = me && X.players.find(p => p.rank === me.rank + 1);
  const top = D.preseason ? (D.roster || []).filter(p => p.allTime > 0).sort((a, b) => b.allTime - a.allTime).slice(0, 5) : X.players.slice(0, 5);
  const show = live || next;
  return (
    <div className="mh-page hl-home">
      <main className="mh-body" style={{ padding: 0 }}>
        <header className="hl-hero" data-who={who ? "" : undefined}>
          {who ? <HlPrint id={who.id} src={who.photo} name={who.name} /> : <div className="hl-heroart"><MhArt src={hlArt(D.artBase, "art-t1.jpg")} pos="center 30%" eager /></div>}
          <div className="hl-herotop"><HlMark play="once" /><button type="button" className="hl-club" onClick={D.onLogo && (e => { const t = e.currentTarget; t._n = (Date.now() - (t._t || 0) < 2500 ? (t._n || 0) : 0) + 1; t._t = Date.now(); if (t._n >= 5) { t._n = 0; D.onLogo(); } })} aria-label="Urban Playground"><img src={D.logo} alt="" /></button></div>
          <div className="hl-herofoot">
            <h1 className="mn-display hl-big">{who ? mhFirst(who.name) : <>Ten nights.<br />Ten sounds.</>}</h1>
          </div>
        </header>
        {D.organiser && <button type="button" className="mh-orgchip" onClick={D.organiser}>Organiser</button>}
        <div className="mh-col hl-col">
          {me ? (
            <button type="button" className="hl-me mh-tap" onClick={() => go("card", me.id)}>
              <div className="mh-split"><b>Number {me.rank} in the charts</b><span className="hl-rm" data-d={/^▲/.test(me.movement) ? "up" : /^▼/.test(me.movement) ? "down" : undefined}>{me.movement !== "—" ? me.movement : ""}</span></div>
              <HlWave k={above ? me.points / Math.max(1, above.points) : 1} />
              <div className="mh-split"><span>{mhPts(me.points)}</span><span>{above ? (above.points === me.points ? `level with number ${above.rank}` : `${above.points - me.points} to number ${above.rank}`) : below ? `${me.points - below.points} clear` : ""}</span></div>
            </button>
          ) : who ? <p className="hl-lead">Everyone starts on zero on {mhDay(D.sessions[0].date)}. {who.allTime ? `You bring ${who.allTime} all-time points.` : ""}</p>
            : D.setMe && <button type="button" className="hl-lead hl-link" onClick={() => go("who")}>Pick your name to put yourself on the poster</button>}
          {show && <HlTicket s={show} now={now} go={go} />}
          {live && typeof MhLiveMine === "function" && <MhLiveMine D={D} live={live} go={go} />}
          {typeof MhEarlyHome === "function" && <MhEarlyHome D={D} />}
          {typeof MhHomeClips === "function" && <MhHomeClips D={D} go={go} />}
          <div className="hl-sec"><h2 className="mn-display">{D.preseason ? "All-time charts" : "The charts"}</h2><button type="button" onClick={() => go("wanted")}>See all</button></div>
          <div>{top.map((p, i) => <HlRow key={p.id} p={p} n={i + 1} pts={D.preseason ? p.allTime : p.points} mv={p.movement} mine={p.id === D.meId} go={go} />)}</div>
          <div className="hl-sec"><h2 className="mn-display">The albums</h2><button type="button" onClick={() => go("jobs")}>All shows</button></div>
          <HlShelf D={D} go={go} />
          <p className="hl-lead">Win the night and you are on the cover.</p>
          {typeof MhInstall === "function" && <MhInstall />}
          {typeof MhSecretScreens === "function" && <MhSecretScreens />}
        </div>
      </main>
      <MhBottomNav tab="home" onTab={go} />
    </div>
  );
}

// doors opening: the mark plays while the page gets ready
function MhLoading({ D, go, progress, ready = true, tip }) {
  const X = mhDerive(D), tips = mhTips(D, X);
  const line = tips.length ? tips[(tip != null ? tip : Math.floor(Date.now() / 864e5)) % tips.length] : "";
  const [t, setT] = React.useState(progress != null ? progress : 0);
  React.useEffect(() => {
    if (progress != null) { setT(progress); return; }
    const t0 = performance.now(); let raf;
    const f = now => { const k = Math.min(1, (now - t0) / MH_LOAD_MIN); setT(k); if (k < 1) raf = requestAnimationFrame(f); };
    raf = requestAnimationFrame(f); return () => cancelAnimationFrame(raf);
  }, [progress]);
  const done = ready && t >= 1;
  return (
    <div className="mh-page mh-loading hl-load">
      <button type="button" disabled={!done} onClick={() => go("home")} aria-label={done ? "Continue to Home" : "Loading"}>
        <HlMark club play={done ? "once" : "loop"} />
        <p className="hl-loadtip">{line}</p>
        <span className="hl-loadgo">{done ? "Tap to come in" : "Doors opening"}</span>
        <div className="hl-loadbar" role="progressbar" aria-valuemin={0} aria-valuemax={100} aria-valuenow={Math.round(t * 100)} aria-label="Doors opening"><i style={{ transform: `scaleX(${t})` }} /></div>
      </button>
    </div>
  );
}
