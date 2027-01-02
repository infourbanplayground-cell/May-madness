// MUSCAT HEIST · Vol.10 — the shared components (handoff components.md).
// Plain JSX for Babel standalone, the way every volume's page is compiled.
// Every colour is a token in heist.css; nothing here carries a hex value.
// Images always come from data — player.photo, session.art — never a path
// written into a component, so real art replaces the placeholders with no
// code change (handoff rule 10).

const MH = window.MH_SEASON || {};

// ── derived rules (handoff data.md), as data ──────────────────────────────
// REP IS PER NIGHT PLAYED (owner, 22 Nov 2026): the threshold for a level is
// its per-night figure times the nights the season has played, so after five
// nights it is exactly the handoff's 80 / 90 / 100. Rep never goes down: a
// player's level is the highest they reached after ANY night, which is why
// this takes their running totals, not just today's.
const MH_REPS = (MH.rep && MH.rep.levels) || [];
function mhRepAt(points, nights) {
  return MH_REPS.find(l => points >= l.perNight * nights) || MH_REPS[MH_REPS.length - 1];
}
// totalsByNight: the player's series total after night 1, 2, ... n
function mhRepFor(totalsByNight) {
  let best = MH_REPS.length - 1;
  (totalsByNight || []).forEach((pts, i) => {
    const k = MH_REPS.indexOf(mhRepAt(pts, i + 1));
    if (k < best) best = k;
  });
  return MH_REPS[best];
}
function mhNextRep(rep) {
  const k = MH_REPS.indexOf(rep);
  return k > 0 ? MH_REPS[k - 1] : null;
}
// No rank (a roster player outside the table) is the ENTRY tier, never the
// first one: `undefined <= maxRank` is false for every tier, and falling
// through to tiers[0] dressed such a card as LEGEND.
const mhTierFor = rank => { const T = MH.tiers || []; return rank == null ? T[T.length - 1] : T.find(t => rank <= t.maxRank) || T[0]; };
const mhInitials = name => (name || "?").split(/\s+/).map(w => w[0]).join("").slice(0, 2).toUpperCase();

// ── the art treatment: one component, so every picture is graded alike ────
// The episode scenes ship as WebP at 480/1200/1600 beside the JPEG, so a phone
// fetches the size it draws (about 45% lighter) and the JPEG stays the fallback.
function mhSrcSet(src) {
  const m = /^(.*assets\/art\/[^/]+)\.jpg$/.exec(src || "");
  return m ? `${m[1]}-480.webp 480w, ${m[1]}-1200.webp 1200w, ${m[1]}-1600.webp 1600w` : undefined;
}
// On a shared card a player can take the dots off: /studio/<id>.jpg is printed in
// dots, /studio/c/<id>.jpg is the same player's plain photo (owner, 2 Jan 2027).
const MhPlainPhoto = React.createContext(false);
const mhPlainSrc = src => String(src || "").replace(/\/studio\/(?!c\/)/, "/studio/c/");
function MhArt({ src: given, alt = "", pos = "center 25%", name, sizes = "100vw", eager }) {
  const plain = React.useContext(MhPlainPhoto), src = plain && given ? mhPlainSrc(given) : given;
  return (
    <div className="mn-art">
      {src ? <img src={src} srcSet={mhSrcSet(src)} sizes={sizes} alt={alt} style={{ objectPosition: pos }}
                  loading={eager ? "eager" : "lazy"} fetchpriority={eager ? "high" : undefined} decoding="async" />
           : <div className="mn-initials" style={{ fontSize: "2.2em" }}>{mhInitials(name)}</div>}
    </div>
  );
}

// ── labels ────────────────────────────────────────────────────────────────
const MhLabel = ({ children, tone, style }) => (
  <div className="mn-label" style={{ color: tone ? `var(--mn-${tone})` : undefined, ...style }}>{children}</div>
);
const MhSerif = ({ children, size = 15, tone, style }) => (
  <div className="mn-serif" style={{ fontSize: size, color: tone ? `var(--mn-${tone})` : undefined, ...style }}>{children}</div>
);
const MhDisplay = ({ children, size = 28, weight = 900, tone, style }) => (
  <div className="mn-display" style={{ fontSize: size, fontWeight: weight, lineHeight: 1, color: tone ? `var(--mn-${tone})` : undefined, ...style }}>{children}</div>
);

// ── glass card ────────────────────────────────────────────────────────────
function MhGlass({ accent, as: Tag = "div", children, style, ...rest }) {
  return <Tag className="mn-glass" data-accent={accent} style={style} {...rest}>{children}</Tag>;
}

// ── pills ─────────────────────────────────────────────────────────────────
function MhPills({ items, value, onChange, round, label }) {
  return (
    <div className="mn-pills" role="group" aria-label={label}>
      {items.map(it => {
        const [k, text] = Array.isArray(it) ? it : [it, it];
        return (
          <button key={k} type="button" className="mn-pill" data-round={round ? "" : undefined}
            aria-pressed={value === k} onClick={() => onChange && onChange(k)}><span>{text}</span></button>
        );
      })}
    </div>
  );
}

// ── buttons ───────────────────────────────────────────────────────────────
function MhButton({ kind = "primary", live, children, style, ...rest }) {
  return <button type="button" className={"mn-btn mn-btn-" + kind} data-size={live ? "live" : undefined}
    style={style} {...rest}>{children}</button>;
}

// ── top bar: the UP logo and the volume line, over every screen ──────────
// The club mark is the way into staff sign-in on every volume: five taps.
function MhTopBar({ logo, line, onLogo }) {
  const taps = React.useRef({ n: 0, t: 0 });
  const tap = () => { const now = Date.now(), r = taps.current; r.n = now - r.t < 2500 ? r.n + 1 : 1; r.t = now;
    if (r.n >= 5) { r.n = 0; onLogo && onLogo(); } };
  return (
    <div className="mn-topbar">
      {onLogo ? <button type="button" className="mn-logobtn" onClick={tap} aria-label="Urban Playground"><img src={logo} alt="" /></button>
              : <img src={logo} alt="Urban Playground" />}
      <div className="mn-serif">{line}</div>
    </div>
  );
}

// ── bottom nav ────────────────────────────────────────────────────────────
const MH_TABS = [["home", "Home"], ["jobs", "Jobs"], ["wanted", "Wanted"], ["me", "Me"], ["crew", "Crew"]];
function MhBottomNav({ tab, onTab }) {
  return (
    <nav className="mn-nav" aria-label="Sections">
      {MH_TABS.map(([k, label]) => (
        <button key={k} type="button" className="mn-navtab" aria-current={tab === k ? "page" : undefined}
          onClick={() => onTab && onTab(k)}><span>{label}</span></button>
      ))}
    </nav>
  );
}

// ── hero cut ──────────────────────────────────────────────────────────────
// The keyline is an SVG line in the hero's own coordinates, so it lands on
// the cut at any width. The static design positions a rotated div by
// measured pixels, which is right at 375 and wrong at every other phone.
// cut = [right edge %, left edge %] of the bottom edge, top to bottom.
// fade names a --mn-fade-<name> token (session, live, recap); default is Home's.
// ── scenes ────────────────────────────────────────────────────────────────
// Each page owns a SLOT, and the slot is offset by the day, so the pictures
// change every day and two pages never open on the same one (while there are
// more scenes than slots). Session pages keep their own episode's art.
const MH_SLOTS = ["loading", "home", "take", "wanted", "jobs", "me", "crew"];
function mhSceneIndex(D, slot) {
  const sc = (D && D.scenes) || [], n = sc.length; if (!n) return 0;
  const k = MH_SLOTS.indexOf(slot);
  let i = (Math.floor(Date.now() / 864e5) + (k < 0 ? 0 : k) * 3) % n;
  // Now Loading cycles through the owner's posters (loadingArt), and the
  // collage is in BOTH lists: on 29 Nov Loading turned to the collage and Home
  // opened on it seconds later. Every other page steps past ANY loading poster.
  const posters = new Set(slot === "loading" ? [] : ((D && D.loadingArt) || []).map(x => x.src));
  for (let t = 0; t < n && sc[i] && posters.has(sc[i].src); t++) i = (i + 1) % n;
  return i;
}
function mhScene(D, slot) { return (D && D.scenes || [])[mhSceneIndex(D, slot)] || {}; }
const mhStill = () => typeof matchMedia !== "undefined" && matchMedia("(prefers-reduced-motion: reduce)").matches;

// A crossfading stack. Only scenes already shown (and the next one, warming)
// are in the DOM, so opening the page costs one picture, not ten.
function MhScenes({ list, start = 0, every = 3200, onIndex }) {
  const n = (list || []).length;
  const [i, setI] = React.useState(n ? start % n : 0);
  const [seen, setSeen] = React.useState(() => new Set([n ? start % n : 0]));
  React.useEffect(() => {
    if (n < 2 || mhStill()) return;
    const t = setInterval(() => setI(x => (x + 1) % n), every);
    return () => clearInterval(t);
  }, [n, every]);
  React.useEffect(() => {
    if (onIndex) onIndex(i);
    setSeen(s => { if (s.has(i) && s.has((i + 1) % n)) return s; const c = new Set(s); c.add(i); c.add((i + 1) % n); return c; });
  }, [i]);
  if (!n) return null;
  return (
    <div className="mh-scenes">
      {list.map((sc, k) => seen.has(k) && (
        <div key={sc.src + k} className="mh-scene" data-on={k === i ? "" : undefined} aria-hidden={k !== i}>
          <div className="mn-art"><img src={sc.src} srcSet={mhSrcSet(sc.src)} sizes="100vw" alt="" style={{ objectPosition: sc.pos || "center 30%" }}
            fetchpriority={k === start % n ? "high" : undefined} decoding="async" /></div>
        </div>))}
    </div>
  );
}

function MhHeroCut({ height, src, pos, cut = [82, 96], gold, fade, children, style, scenes, sceneStart, every, onScene }) {
  const poly = `polygon(0 0,100% 0,100% ${cut[0]}%,0 ${cut[1]}%)`;
  return (
    <div className="mn-hero" data-gold={gold ? "" : undefined} style={{ height, ...style }}>
      <div className="mn-hero-img" style={{ clipPath: poly }}>{scenes && scenes.length
        ? <MhScenes list={scenes} start={sceneStart || 0} every={every} onIndex={onScene} />
        : <MhArt src={src} pos={pos} />}</div>
      <div className="mn-hero-fade" style={{ clipPath: poly, background: fade ? `var(--mn-fade-${fade})` : undefined }} aria-hidden="true" />
      <svg className="mn-keyline" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
        <line x1="0" y1={cut[1]} x2="100" y2={cut[0]} vectorEffect="non-scaling-stroke" />
      </svg>
      {children}
    </div>
  );
}

// ── shrink-to-fit names ───────────────────────────────────────────────────
// The logo's block face (Bowlby One, 25 Nov 2026) is far wider than the
// condensed Archivo it replaced: "MUNTHER RAHBI" ellipsised on the crew card
// and wrapped in The Take. Anything marked .mh-fitline (and every crew-card
// name) is shrunk, in steps, until its whole text fits its one line — down to
// 60% of its set size, and the ellipsis stays as the last resort. One observer
// on the body re-fits after every render, so no screen has to remember to.
const MH_FIT_SEL = ".mh-fitline, .mn-card .mn-name, .mh-nstitle, .mh-nchword, .mh-nchname";
function mhFitAll() {
  for (const el of document.querySelectorAll(MH_FIT_SEL)) {
    if (!el.offsetWidth) continue;
    el.style.fontSize = "";
    let fs = parseFloat(getComputedStyle(el).fontSize); const min = Math.max(fs * .6, Math.min(fs, 11));   // never under the 11px floor: an ellipsis beats illegible
    while (mhOver(el) && fs > min) { fs = Math.max(min, fs - .5); el.style.fontSize = fs + "px"; }
  }
}
// scrollWidth and clientWidth are whole numbers: text 0.4px too wide for a
// 92.66px box reads as 93 = 93 while text-overflow draws the ellipsis ("inside
// m…" on a 104px knockout card). And a range over ellipsised text measures the
// TRIMMED run, so the ellipsis is switched off while the text is measured.
function mhOver(el) {
  if (el.scrollWidth > el.clientWidth + .5) return true;
  const box = el.getBoundingClientRect().width, s = el.style, d = s.display, t = s.textOverflow;
  s.display = "inline-block"; s.textOverflow = "clip";
  const r = document.createRange(); r.selectNodeContents(el);
  const w = r.getBoundingClientRect().width;
  s.display = d; s.textOverflow = t;
  return w > box + .05;
}
if (typeof window !== "undefined" && !window.__mhFit) {
  window.__mhFit = true;
  let raf = 0;
  const kick = () => { if (!raf) raf = requestAnimationFrame(() => { raf = 0; mhFitAll(); }); };
  const start = () => { new MutationObserver(kick).observe(document.body, { childList: true, subtree: true, characterData: true }); kick(); };
  if (document.body) start(); else addEventListener("DOMContentLoaded", start);
  // the face arrives AFTER the first render: a swap changes widths without
  // touching the DOM, so the observer alone never re-fits (it left "munther ra…")
  if (document.fonts) { document.fonts.ready.then(kick); document.fonts.addEventListener("loadingdone", kick); }
  addEventListener("resize", kick);
}

// ── title lockup ──────────────────────────────────────────────────────────
// THE OWNER'S LOGO (25 Nov 2026: "I like this logo instead of the one we've
// used"): URBAN PLAYGROUND in the block face over "Muscat Heist" in pink
// script, cut out of their own poster (brand/heist/heist-logo.png, source
// art-source-logo-poster.webp). It replaces the typeset MUSCAT + coral HEIST
// band everywhere this component is used. Widths keep the old lockup's
// footprint: S 76 -> 236px, M 84 -> 260px, L 104 -> 322px.
const MH_LOCKUP = { S: 76, M: 84, L: 104 };
const MH_LOGO_RATIO = 844 / 502;   // the owner's new pink logo, 1 Dec 2026 (brand/heist/logo-v2/)
const mhLogoSrc = () => (window.MH_LOGO || "heist-logo");
function MhTitleLockup({ size = "S", center, presents, meta }) {
  const base = MH_LOCKUP[size] || size;
  const w = Math.round(base * 3.1);
  return (
    <div className="mn-lockup" data-center={center ? "" : undefined}>
      {center && <div className="mn-sun" aria-hidden="true" style={{ width: base * 1.05, height: base * 1.05 }} />}
      {presents && <div className="mn-presents" style={{ fontSize: Math.round(base * .2) }}>{presents}</div>}
      {/* a plain <img>, not <picture>: the story export (html-to-image) inlines an
          img's src and leaves a <source> unfetched, so a <picture> exported blank */}
      <span className="mn-logo">
        <img src={mhLogoSrc() + ".webp" + (window.MH_LOGO_V ? "?v=" + window.MH_LOGO_V : "")} alt={`Urban Playground ${MH.nameLine1 || "Muscat"} ${MH.nameLine2 || "Heist"}`}
          width={w} height={Math.round(w / MH_LOGO_RATIO)} style={{ width: w, height: "auto" }} />
      </span>
      {meta !== false && <div className="mn-meta">{meta || `${MH.volumeLabel} · Muscat · ${MH.monthShort} ${MH.year}`}</div>}
    </div>
  );
}

// ── scene tag ─────────────────────────────────────────────────────────────
const MhSceneTag = ({ children, gold, style }) => (
  <span className="mn-scenetag" data-gold={gold ? "" : undefined} style={style}>{children}</span>
);

// ── billing (stories) ─────────────────────────────────────────────────────
// parts: strings, and {link:"presents a"} for the dimmed linking words
function MhBilling({ parts, style }) {
  // parts: strings, {link} for the dimmed words, and elements (a <br />) as they are
  return <div className="mn-billing" style={style}>{parts.map((p, i) =>
    typeof p === "string" ? <React.Fragment key={i}>{p} </React.Fragment>
    : React.isValidElement(p) ? <React.Fragment key={i}>{p}</React.Fragment> : <i key={i}>{p.link} </i>)}</div>;
}

// ── avatar ────────────────────────────────────────────────────────────────
// zoom = [side, x%, y%]: the static design crops ONE face out of a
// two-person painting by blowing it up 220% x 160% and sliding it. Real
// photos are one person and never need it.
function MhAvatar({ player, size = 34, ring, zoom }) {
  const art = <MhArt src={player && player.photo} name={player && player.name} pos={player && player.photoPos} />;
  return (
    <div className="mn-avatar" style={{ width: size, height: size, fontSize: size * .18,
      boxShadow: ring ? `0 0 0 2px var(--mn-${ring})` : undefined }}>
      {zoom ? <div style={{ position: "absolute", [zoom[0]]: zoom[1] + "%", top: zoom[2] + "%", width: "220%", height: "160%" }}>{art}</div> : art}
    </div>
  );
}

// ── crew card ─────────────────────────────────────────────────────────────
// Sizes measured off the static design (width / image / tag / rank / name /
// points / body padding). The handoff's prose says image = 62% of a 1.42
// card; the drawn cards are image = .875 x width, and the drawing wins.
const MH_CARD = {
  S: { w: 120, img: 105, tag: 11, rank: 18, name: 14, pts: 13, pad: "6px 8px 8px" },
  M: { w: 150, img: 132, tag: 12, rank: 22, name: 18, pts: 15, pad: "7px 10px 10px" },
  L: { w: 240, img: 210, tag: 19, rank: 36, name: 28, pts: 24, pad: "12px 16px 16px" },
};
const MH_STATS = [["smash", "SMASH"], ["wall", "WALL"], ["speed", "SPEED"], ["clutch", "CLUTCH"]];
function MhCrewCard({ player, rank, points, rep, size = "M", stats, foil = true, tilt = true, onClick }) {
  const d = MH_CARD[size];
  const tier = mhTierFor(rank);
  const shine = foil && (tier.id === "legend" || tier.id === "elite");
  const card = (
    <div className="mn-card" data-tier={tier.id} data-tilt={tilt && size === "L" && tier.id === "legend" ? "" : undefined}
      style={{ width: d.w }}>
      <div>
        <div className="mn-card-img" style={{ height: d.img, fontSize: d.name }}>
          <MhArt src={player.photo} name={player.name} pos={player.photoPos} />
          {shine && <div className="mn-foil" aria-hidden="true" />}
          <div className="mn-card-fade" aria-hidden="true" />
          <div className="mn-tiertag" style={{ fontSize: d.tag }}>{tier.label}</div>
          {rank != null && <div className="mn-rank" style={{ fontSize: d.rank }}>#{rank}</div>}
        </div>
        <div style={{ padding: d.pad }}>
          <div className="mn-name" style={{ fontSize: d.name }}>{player.name}</div>
          <div className="mn-repline">
            <div className="mn-rep" style={{ color: `var(--mn-rep-${rep.id})` }}>REP · {rep.label.toUpperCase()}</div>
            <div className="mn-pts" style={{ fontSize: d.pts }}>{points}</div>
          </div>
          {size === "L" && stats && (
            <div className="mn-stats">
              {MH_STATS.map(([k, label]) => {
                const v = stats[k];
                return (
                  <div key={k} className="mn-stat">
                    <span>{label}</span>
                    <span><span className="mn-fill" style={{ width: (v == null ? 0 : v) + "%", background: `var(--mn-rep-${rep.id})` }} /></span>
                    <b>{v == null ? "—" : v}</b>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      </div>
    </div>
  );
  return onClick
    ? <button type="button" className="mn-cardbtn" onClick={onClick} aria-label={`${player.name}, rank ${rank}`}>{card}</button>
    : card;
}

// ── a number that counts up to its value, once, when the screen opens ─────
// 900ms ease-out; reduced motion and a value of 0 show the number straight away.
// The figure is always the real one: only the frames on the way change.
const MhCount = ({ n }) => <>{mhUseCount(n)}</>;
function mhUseCount(target, ms = 900) {
  const still = typeof matchMedia !== "undefined" && matchMedia("(prefers-reduced-motion: reduce)").matches;
  const [v, setV] = React.useState(still || !target ? target : 0);
  React.useEffect(() => {
    if (still || !target) { setV(target); return; }
    let raf, t0;
    const step = t => { t0 = t0 || t; const k = Math.min(1, (t - t0) / ms); setV(Math.round(target * (1 - Math.pow(1 - k, 3))));
      if (k < 1) raf = requestAnimationFrame(step); };
    raf = requestAnimationFrame(step);
    return () => cancelAnimationFrame(raf);
  }, [target]);
  return v;
}

// ── film grain, as the static design lays over every screen ──────────────
const MhGrain = () => (
  <svg className="mn-grain" aria-hidden="true">
    <filter id="mn-grain"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" stitchTiles="stitch" />
      <feColorMatrix type="saturate" values="0" /></filter>
    <rect width="100%" height="100%" filter="url(#mn-grain)" />
  </svg>
);
