// ═════════════════════════════════════════════════════════════════════════
// THE WALL — the big screen beside the courts (?tv=), in the Heist's own
// clothes (owner, 26 Nov 2026: "everyone sees the session on the big screen,
// I don't want it to be bland").
//
// The inherited wall (Blackout's WallPage) stays in the page unreferenced; the
// route, the session pick (wallSession, &s=<id>) and the poll are its. What
// changes is what the room sees:
//   - the night's own painting, full-bleed and slowly pushing in
//   - the owner's logo, the episode code and title, 2X on a double night
//   - ON COURT: each group's match being played, face to face, and the next
//   - a rotating panel: the group tables, the bracket, tonight's points
//   - THE MOMENT A SCORE IS LOCKED on the scorer's phone, the wall takes it
//     over for eight seconds: the winners' faces, the score, and what it did
//     ("top of Group B", "into the final"). A final ends on the champions.
//   - a ticker of the night's results along the foot
// Every figure is heistData's, which is the inherited engine's. Nothing here
// writes, so the wall can never break the phone entering the scores.
//
// Sizes are one unit, --u = min(1vh, 1.78vw): one page serves a 1080x1920
// panel, a 4K portrait display and a landscape TV, which gets two columns.
// ═════════════════════════════════════════════════════════════════════════
// ── a big screen that goes BLACK must say why (owner, 29 Nov: "after the
// loading screen it just goes black" on an iPhone, Safari and Chrome — both
// WebKit, which the build container cannot run). Any script error, and two
// probes of what is on screen, go to /api/client-log; if the wall has gone
// from the page the error is drawn over the black, and it reloads itself.
(function mhwWatch() {
  if (!/[?&](tv|kiosk)\b/.test(location.search)) return;
  // LITE: an iPhone running iOS 26 had the whole wall IN the page (the probe
  // read every word) and drew none of it: dark navy. Blurred glass over a
  // moving full-screen picture, masks and endless animations at 3x is the
  // compositing load WebKit drops. On iPhone/iPad the wall is drawn still and
  // solid; &lite=0 forces the full wall, &lite=1 forces lite anywhere.
  const q = location.search, ios = /iPhone|iPad|iPod/.test(navigator.userAgent) || (/Macintosh/.test(navigator.userAgent) && navigator.maxTouchPoints > 1);
  const lite = /[?&]lite=1/.test(q) || (ios && !/[?&]lite=0/.test(q));
  if (lite) document.documentElement.classList.add("mhw-lite");
  const send = o => { try { fetch("/api/client-log", { method: "POST", headers: { "Content-Type": "application/json" }, keepalive: true,
    body: JSON.stringify(Object.assign({ page: location.search, ua: navigator.userAgent, w: innerWidth, h: innerHeight, dpr: devicePixelRatio,
      build: typeof V === "string" ? V : "", lite }, o)) }); } catch (e) {} };
  let shown = false;
  const show = (msg, stack) => {
    if (shown || document.querySelector(".mhw")) return;
    shown = true;
    const d = document.createElement("div");
    d.setAttribute("role", "alert");
    d.style.cssText = "position:fixed;inset:0;z-index:99999;background:#0F1B2B;color:#FFF4E8;padding:24px;font:15px/1.5 system-ui,sans-serif;overflow:auto";
    d.innerHTML = '<b style="font-size:22px;display:block;margin-bottom:8px">The big screen hit an error</b>' +
      '<div style="color:#FFC9A3;margin-bottom:12px">It has been reported. Reloading in 30 seconds.</div>';
    const pre = document.createElement("pre"); pre.style.cssText = "white-space:pre-wrap;font:12px/1.45 ui-monospace,monospace;color:#B9C6D3";
    pre.textContent = String(msg || "") + "\n\n" + String(stack || "").slice(0, 1500); d.appendChild(pre);
    document.body.appendChild(d);
    setTimeout(() => location.reload(), 30000);
  };
  const fail = (msg, stack) => { send({ kind: "error", msg: String(msg || "").slice(0, 500), stack: String(stack || "").slice(0, 2500) }); setTimeout(() => show(msg, stack), 400); };
  addEventListener("error", e => { if (e.message) fail(e.message + (e.filename ? ` @${e.lineno}:${e.colno}` : ""), e.error && e.error.stack); });
  addEventListener("unhandledrejection", e => fail("unhandled promise: " + ((e.reason && e.reason.message) || e.reason), e.reason && e.reason.stack));
  // what is ACTUALLY on the page: if .mhw is there and the phone shows black,
  // the fault is drawing (the GPU), not the script
  const probe = at => setTimeout(() => {
    const m = document.querySelector(".mhw"), r = m && m.getBoundingClientRect();
    send({ kind: "probe", at, mhw: !!m, box: r ? [Math.round(r.width), Math.round(r.height)] : null,
      rootLen: (document.getElementById("root") || {}).innerHTML ? document.getElementById("root").innerHTML.length : 0,
      text: m ? m.innerText.replace(/\s+/g, " ").slice(0, 160) : document.body.innerText.replace(/\s+/g, " ").slice(0, 160),
      root: (() => { const r = document.getElementById("root"); if (!r) return null; const b = r.getBoundingClientRect(); return [Math.round(b.top), Math.round(b.width), Math.round(b.height)]; })(),
      at: [.25, .5, .75].map(y => { const e = document.elementFromPoint(innerWidth / 2, innerHeight * y); return e ? (e.tagName + "." + String(e.className || "").slice(0, 30)) : null; }) });
    if (!m && at >= 8) show("The wall is not on the page (" + at + "s after load) and no script error was reported.", "");
  }, at * 1000);
  probe(4); probe(12);
})();

const MHW_POLL = 10;          // seconds between pulls of /state
const MHW_ROTATE = 16;        // seconds a panel stays up
const MHW_FLASH = 8;          // seconds a result holds the wall
const MHW_CALL = 6;           // seconds a call-up ("next on court") holds the wall
// THE KIOSK DOES NOT MAKE THE SCORER WAIT (owner, 16 Dec 2026: "we sometimes
// wait for the animation after each result"): on the touch screen a result
// holds 4s (a final 6s), a call-up 3s, and ANY TAP skips to the next one. The
// big screen nobody touches keeps the full length — it is there to be watched.
const MHK_FLASH = 4, MHK_FINAL = 6, MHK_CALL = 3;
const MHW_SCENE = 24;         // seconds a painting holds the background
const MHW_SPOT = 5.4;         // seconds one face holds the crew spotlight

// a Heist PORTRAIT (made on /photos/, 4:5, face in the top third) — not a
// volume's snapshot, which is a full-body action shot and crops badly large
const mhwIsPortrait = p => !!(p && p.photo && /\/(players|studio)\//.test(p.photo));

const mhwRound = { po: "Play-off", qf: "Quarter-final", sf: "Semi-final", final: "The final" };
const mhwPair = t => t ? t.players.map(p => p.first || mhFirstOf(p.name)).join(" & ") : "—";

// SMALL FACES ARE DOWNSCALED HERE, ONCE, WITH A HIGH-QUALITY FILTER (owner,
// 2 Dec 2026: "the screen pixelated small pictures, large are fine"). A
// 1080x1350 portrait drawn at ~100px was shrunk by the kiosk's Android GPU
// with a cheap filter and came out speckled and posterised. A same-origin
// photo is resampled to 320px via createImageBitmap(resizeQuality "high")
// and cached by URL; anything that cannot be (cross-origin, old browser)
// keeps the original — never worse than before.
const mhwSmallCache = new Map();
// Resampled to the size the face is DRAWN at (x1.25), not a fixed 320px: the
// club's kiosk (Chrome 138, Android 10, dpr 1) draws a table face ~45px wide,
// and 320 -> 45 on its GPU speckled exactly as 1350 -> 45 had. Halving steps
// first, then a high-quality last step, so no single step shrinks more than 2x.
function mhwSmall(src, px) {
  if (!src || /^data:/.test(src) || !px) return Promise.resolve(src);
  const key = src + "|" + px;
  if (mhwSmallCache.has(key)) return mhwSmallCache.get(key);
  const job = new Promise(res => {
    const im = new Image();
    im.decoding = "async";
    im.onload = () => {
      try {
        let w = im.naturalWidth, h = im.naturalHeight;
        const tw = px, th = Math.round(px * h / w);
        if (w <= tw * 1.1) return res(src);
        let c = document.createElement("canvas"), x;
        c.width = w; c.height = h; x = c.getContext("2d"); x.drawImage(im, 0, 0);
        while (w / 2 >= tw) {
          const n = document.createElement("canvas"); n.width = Math.round(w / 2); n.height = Math.round(h / 2);
          const nx = n.getContext("2d"); nx.imageSmoothingEnabled = true; nx.imageSmoothingQuality = "high";
          nx.drawImage(c, 0, 0, n.width, n.height); c = n; w = n.width; h = n.height;
        }
        const f = document.createElement("canvas"); f.width = tw; f.height = th;
        const fx = f.getContext("2d"); fx.imageSmoothingEnabled = true; fx.imageSmoothingQuality = "high";
        fx.drawImage(c, 0, 0, tw, th);
        res(f.toDataURL("image/jpeg", 0.92));
      } catch (e) { res(src); }
    };
    im.onerror = () => res(src);
    im.src = src;
  });
  mhwSmallCache.set(key, job);
  return job;
}
function MhwFace({ p, size, ring, dim }) {
  const full = p && p.photo;
  const box = React.useRef(null);
  const [src, setSrc] = React.useState(full);
  React.useEffect(() => {
    let on = true;
    const el = box.current;
    const w = el ? el.getBoundingClientRect().width * (window.devicePixelRatio || 1) : 0;
    // buckets of 16px so a face that moves a pixel does not resample again
    const px = w ? Math.min(512, Math.max(48, Math.ceil((w * 1.25) / 16) * 16)) : 0;
    setSrc(full);
    mhwSmall(full, px).then(s => on && setSrc(s));
    return () => { on = false; };
  }, [full]);
  return (
    <div ref={box} className="mn-avatar mhw-face" data-dots={/\/studio\//.test(full || "") ? "" : undefined} data-ring={ring || undefined} data-dim={dim ? "" : undefined}
      style={{ width: `calc(var(--u) * ${size})`, height: `calc(var(--u) * ${size})`, fontSize: `calc(var(--u) * ${size} * .14)` }}>
      <MhArt src={src} name={p && p.name} eager />
    </div>
  );
}
const MhwStack = ({ t }) => (
  <span className="mhw-stack">{(t ? t.players : []).map((p, i) => <span key={i} className="mh-fitline">{p.first || mhFirstOf(p.name)}</span>)}</span>
);
const MhwPairFaces = ({ t, size, ring, dim }) => (
  <div className="mhw-pairfaces">{(t ? t.players : [null, null]).map((p, i) => <MhwFace key={i} p={p} size={size} ring={ring} dim={dim} />)}</div>
);

// every decided match on the night, keyed so a new one can be told from an old one
function mhwDecided(N) {
  const out = [];
  Object.entries(N.groups || {}).forEach(([g, G]) => G.matches.forEach(m => {
    if (m.winner) out.push({ key: "g:" + m.id, kind: "group", group: g, m, label: "Group " + g });
  }));
  const K = N.knockout;
  if (K) [...(K.po || []), ...K.qf, ...K.sf, K.final].filter(Boolean).forEach(m => {
    if (m.winner) out.push({ key: `k:${m.round}:${m.n}`, kind: m.round, m, label: mhwRound[m.round] + (m.round !== "final" ? " " + m.n : "") });
  });
  return out;
}
// THE CALL-UP (owner, 6 Dec 2026): every match that has just been put on court
// — by hand on the kiosk, by the queue after a result, or a knockout tie just
// drawn — keyed so a new one can be told from one already announced. A group
// match is "on court" when its record has onCourtAt and no winner (the meaning
// the organiser's editor and the wall's ON COURT already give it).
function mhwCalls(N, raw) {
  const out = [];
  const on = new Set(((raw && raw.groupMatches) || []).filter(x => x.onCourtAt && !x.winner).map(x => x.id));
  Object.entries(N.groups || {}).forEach(([g, G]) => G.matches.forEach(m => {
    if (on.has(m.id) && m.ta && m.tb) out.push({ key: "c:" + m.id, kind: "call", label: "Group " + g, m });
  }));
  const K = N.knockout;
  if (K) [...(K.po || []), ...K.qf, ...K.sf, K.final].filter(m => m && !m.tbd && !m.winner && m.ta && m.tb).forEach(m =>
    out.push({ key: `kc:${m.round}:${m.n}:${m.court || ""}`, kind: "call", ko: m.round, label: mhwRound[m.round] + (m.round !== "final" ? " " + m.n : ""), m }));
  return out;
}
// a two-tone chime for a call-up. Browsers keep audio locked until the screen
// is touched once, so the context is resumed on the first touch; on a wall
// nobody touches it simply stays silent.
let mhwAudio = null;
function mhwChime() {
  try {
    if (!mhwAudio) return;
    const c = mhwAudio, t = c.currentTime;
    [[784, 0], [1046.5, 0.22]].forEach(([f, d]) => {
      const o = c.createOscillator(), g = c.createGain();
      o.type = "sine"; o.frequency.value = f;
      g.gain.setValueAtTime(0, t + d); g.gain.linearRampToValueAtTime(0.25, t + d + 0.02); g.gain.exponentialRampToValueAtTime(0.001, t + d + 0.9);
      o.connect(g).connect(c.destination); o.start(t + d); o.stop(t + d + 1);
    });
  } catch (e) {}
}
try {
  addEventListener("pointerdown", () => {
    try { if (!mhwAudio) mhwAudio = new (window.AudioContext || window.webkitAudioContext)(); mhwAudio.resume && mhwAudio.resume(); } catch (e) {}
  }, true);
} catch (e) {}

// what a result did, in one line, read off the tables it changed
function mhwWhat(N, r) {
  const w = r.m.winner === "a" ? r.m.ta : r.m.tb;
  if (r.kind === "final") return "tonight's champions";
  if (r.kind === "sf") return "into the final";
  if (r.kind === "qf") return "into the semi-finals";
  const G = (N.groups || {})[r.group]; const row = G && w && G.standings.find(x => x.id === w.id);
  if (!row) return "";
  if (row.pos === 1) return G.done ? `win Group ${r.group}` : `top of Group ${r.group}`;
  return `${["", "1st", "2nd", "3rd", "4th", "5th"][row.pos] || row.pos + "th"} in Group ${r.group}`;
}

// The display lines (the episode title, the champions, a result's winners) are
// set big and shrunk in proportion until they fit their box — width scales with
// the size, so one step is exact. mhFitAll stops at 60%, which "the double
// cross" in Bowlby One still overran beside the logo and the clock.
function mhwFit() {
  for (const el of document.querySelectorAll(".mhw-fit")) {
    el.style.fontSize = "";
    if (!el.clientWidth) continue;
    // a range over ellipsised text measures the TRIMMED run, so the ellipsis is
    // off while it is measured ("hassan & tal…" fitted as if it already fitted)
    el.style.textOverflow = "clip";
    const r = document.createRange(); r.selectNodeContents(el);
    const w = r.getBoundingClientRect().width, cs = getComputedStyle(el), room = el.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight) - 2;
    el.style.textOverflow = "";
    if (w > room) el.style.fontSize = (parseFloat(getComputedStyle(el).fontSize) * room / w * .98) + "px";
  }
}

// dock / want / renderOverlay are the KIOSK's (heist-kiosk.jsx): a touch bar
// along the foot, the panel a player picked, and the score-entry overlay.
function MhWall({ state, leaderboard, refreshNow, dock, want, renderOverlay, covered, onCourtTap }) {
  const [portraits, setPortraits] = React.useState({});
  const [now, setNow] = React.useState(() => new Date());
  const [panel, setPanel] = React.useState(0);
  const [flash, setFlash] = React.useState(null);
  const queue = React.useRef([]);
  const seen = React.useRef(null);

  // the wall pulls for itself: the App's own poll is skipped when signed in,
  // and the screen beside the courts is very often the scoring device
  React.useEffect(() => {
    const pull = () => { try { refreshNow(); } catch (e) {} };
    const t = setInterval(pull, MHW_POLL * 1000);
    addEventListener("mh-wall-poll", pull);
    return () => { clearInterval(t); removeEventListener("mh-wall-poll", pull); };
  }, [refreshNow]);
  React.useEffect(() => { const t = setInterval(() => setNow(new Date()), 15000); return () => clearInterval(t); }, []);
  React.useEffect(() => {
    let live = true;
    fetch(MH_HOST_PHOTOS).then(r => r.json()).then(j => {
      if (live && j.ok) setPortraits(Object.fromEntries(j.players.filter(p => p.heist).map(p => [p.id, p.heist])));
    }).catch(() => {});
    return () => { live = false; };
  }, []);
  React.useLayoutEffect(mhwFit);
  React.useEffect(() => {
    const f = () => requestAnimationFrame(mhwFit);
    addEventListener("resize", f); document.fonts && document.fonts.addEventListener("loadingdone", f); document.fonts && document.fonts.ready.then(f);
    return () => { removeEventListener("resize", f); document.fonts && document.fonts.removeEventListener("loadingdone", f); };
  }, []);
  React.useEffect(() => { document.documentElement.classList.add("mhw-on"); return () => document.documentElement.classList.remove("mhw-on"); }, []);

  const D = React.useMemo(() => heistData(state, { leaderboard, portraits, artBase: "assets/art/" }), [state, leaderboard, portraits]);
  // WHICH NIGHT: a night pinned with &s=<id>, else TONIGHT by the local date,
  // else one in play, else the next one coming, else the last. The inherited
  // wallSession() takes the newest night not completed — right when nights were
  // created one at a time, wrong once all nine exist: on launch day the wall
  // opened on EP.09, the finale, a month early.
  const pin = new URLSearchParams(location.search).get("s");
  const today = mhwMuscat(new Date()).date;
  const sv = (pin && D.sessions.find(x => x.sid === pin)) || D.sessions.find(x => x.date === today)
    || D.sessions.find(x => x.state === "live") || D.sessions.find(x => x.state === "soon" && x.date >= today)
    || D.sessions.find(x => x.state === "soon") || D.sessions[D.sessions.length - 1];
  const N = (sv && D.nights[sv.no]) || {};
  // how far off the night is: "TONIGHT" three days early was the wall lying (29 Nov)
  const daysTo = sv && sv.date ? Math.round((new Date(sv.date + "T12:00:00") - new Date(today + "T12:00:00")) / 864e5) : 0;
  const groups = Object.entries(N.groups || {});
  const K = N.knockout;
  const decided = sv ? mhwDecided(N) : [];
  const calls = sv ? mhwCalls(N, (state.sessions || []).find(x => x.id === sv.sid)) : [];

  // a result that was not there on the last pull takes the wall over; a match
  // newly put on court is called up after it (the result first, then who is next)
  React.useEffect(() => {
    const keys = new Set(decided.map(r => r.key)), ckeys = new Set(calls.map(r => r.key));
    if (seen.current && seen.current.sid === (sv && sv.sid)) {
      const fresh = decided.filter(r => !seen.current.keys.has(r.key)).map(r => ({ ...r, what: mhwWhat(N, r) }));
      const called = calls.filter(r => !seen.current.ckeys.has(r.key));
      if (fresh.length || called.length) { queue.current.push(...fresh, ...called); if (!flash) setFlash(mhwNext(queue.current)); }
    }
    seen.current = { sid: sv && sv.sid, keys, ckeys };
  }, [state]);
  const kioskTimes = !!dock;
  React.useEffect(() => {
    if (!flash) return;
    if (flash.kind === "call") mhwChime();
    const hold = kioskTimes
      ? (flash.kind === "call" ? MHK_CALL : flash.kind === "final" ? MHK_FINAL : flash.kind === "multi" ? MHK_FLASH + 1 : MHK_FLASH)
      : (flash.kind === "call" ? MHW_CALL : flash.kind === "final" ? 1.5 * MHW_FLASH : MHW_FLASH);
    const t = setTimeout(() => setFlash(mhwNext(queue.current)), hold * 1000);
    return () => clearTimeout(t);
  }, [flash]);
  const skip = kioskTimes ? (e => { if (e) { e.stopPropagation(); e.preventDefault(); } setFlash(mhwNext(queue.current)); }) : null;

  // the panels this night has, rotated
  // Before a night the draw is only worth showing once somebody has signed up;
  // an empty "sign-ups open" box was most of what the kiosk showed before
  // night one (owner, 29 Nov: "kiosk mode shows an empty screen").
  const panels = [];
  // ...and on the NIGHT itself until the first result: the teams are drawn into
  // their groups before a ball is hit, and the tables do not exist until a
  // result does (owner, 2 Dec 2026, night one at 17:56: "I can't see the groups")
  if (sv && (N.teams || []).length && !N.started) panels.push("draw");
  if (groups.length && N.started) panels.push("tables");
  if (K) panels.push("bracket");
  if (N.started) panels.push("points");
  // the season table, with faces: the one thing everybody at the club asks.
  // Before night one nobody has a season point, so it is the ALL-TIME table.
  if (D.players.length) panels.push("rankings");
  // the owner's portraits: one face at a time, big, with the rest as a wall
  const crew = D.players.filter(mhwIsPortrait);
  if (crew.length >= 4) panels.push("crew");
  if (!panels.length) panels.push("draw");
  React.useEffect(() => {
    const step = () => setPanel(p => p + 1);
    const t = setInterval(step, MHW_ROTATE * 1000);
    addEventListener("mh-wall-next", step);   // the harness turns the panel without waiting it out
    return () => { clearInterval(t); removeEventListener("mh-wall-next", step); };
  }, []);
  // a kiosk tab for a panel this night does not have yet says WHY, instead of
  // the tap doing nothing
  // before the first result, the TABLES tab is the draw — the groups as drawn
  const want2 = want === "tables" && !N.started && panels.includes("draw") ? "draw" : want;
  const which = want2 ? (panels.includes(want2) ? want2 : "notyet") : panels[panel % panels.length];

  // THE TABLES AND THE DRAW ALWAYS SHOW EVERY ROW (owner, 2 Dec 2026: "tables
  // only show 3 teams in group C & D"). Sizes follow the viewport, and the
  // club's kiosk reports a narrower, shorter one than its pixels (browser bar,
  // Android buttons), so the fourth row of the bottom groups fell outside the
  // panel and was clipped. After every render the block is measured and, if
  // it overflows, scaled down with `zoom` until it fits (never below 55%).
  React.useLayoutEffect(() => {
    const fit = () => document.querySelectorAll(".mhw-panel .mhw-tables").forEach(el => {
      el.style.zoom = "";
      const panel = el.closest(".mhw-panel"); if (!panel) return;
      const pb = panel.getBoundingClientRect(), eb = el.getBoundingClientRect();
      const pad = parseFloat(getComputedStyle(panel).paddingBottom) || 0;
      const room = pb.bottom - pad - eb.top, need = el.scrollHeight;
      if (need > room + 1 && room > 0) el.style.zoom = String(Math.max(0.55, Math.floor((room / need) * 1000) / 1000));
    });
    fit();
    try { document.fonts.ready.then(fit); } catch (e) {}
    addEventListener("resize", fit);
    return () => removeEventListener("resize", fit);
  });
  if (!sv) return <div className="mhw"><div className="mhw-empty mn-display">no night scheduled</div></div>;

  // ── what is on court ─────────────────────────────────────────────────────
  // Group fixtures are DERIVED (groupFixtures): a record exists only once a
  // match is put on court (no winner yet) or scored. Reading records alone
  // showed nothing before the first result and "group played" as soon as every
  // RECORD had a score (2 Dec 2026). So: matches put on court first, then the
  // rest of the group's unplayed fixtures in round-robin play order.
  const sessRaw = (state.sessions || []).find(x => x.id === sv.sid);
  const groupOpen = groups.map(([g, G]) => {
    const fx = sessRaw && typeof groupFixtures === "function" ? groupFixtures(sessRaw, g).pairs : null;
    if (!fx) { const open = G.matches.filter(m => !m.winner); return { g, now: open[0], next: open[1], left: open.length, total: G.matches.length, onc: !!open[0] }; }
    const team = Object.fromEntries((G.standings || []).map(r => [r.id, r]));
    const recs = Object.fromEntries(G.matches.map(m => [m.id, m]));
    // WHO IS HERE (owner, 9 Dec 2026: "it shows people who haven't checked in"):
    // once anybody has checked in, a fixture is only offered as up next when all
    // four are in; until then everybody counts as here, as on the kiosk.
    const ci = sessRaw.checkIn || {}, anyCi = Object.keys(ci).length > 0;
    const rawTeam = Object.fromEntries((sessRaw.teams || []).map(t => [t.id, t]));
    const isHere = (a, b) => !anyCi || [a, b].every(id => { const t = rawTeam[id]; return t && ci[t.p1Id] && ci[t.p2Id]; });
    const list = mhwPlayOrder(sessRaw, g, fx).filter(p => !p.played).map(p => {
      const rec = p.match && recs[p.match.id];
      // before the first result only an explicit PUT ON COURT counts (onCourtAt
      // on the raw record); after it, any open record does, as NO SCORE always has
      const op = !!rec && (!!(p.match && p.match.onCourtAt) || N.started);
      const here = isHere(p.a.id, p.b.id);
      return rec ? { ...rec, opened: op, here, oca: !!(p.match && (p.match.onCourtAt || p.match.court)) } : { ta: team[p.a.id], tb: team[p.b.id], opened: false, here };
    }).sort((x, y) => ((y.opened ? 2 : 0) + (y.here ? 1 : 0)) - ((x.opened ? 2 : 0) + (x.here ? 1 : 0)));
    // NEXT is the first fixture that shares no pair with the one on court —
    // the pair coming off cannot walk straight back on
    const tid = t => t && t.id, nw = list[0];
    const clash = m => [tid(m.ta), tid(m.tb)].some(x => x && (x === tid(nw.ta) || x === tid(nw.tb)));
    const free = nw ? (list.slice(1).find(m => m.here && !clash(m)) || list.slice(1).find(m => !clash(m))) : null;
    return { g, list, now: nw, next: free || list[1], left: list.length, total: fx.length, onc: !!(nw && nw.opened), wait: !!(nw && !nw.opened && !nw.here) };
  });
  const anyOnCourt = groupOpen.some(o => o.onc);
  // BY COURT, NOT BY GROUP (owner, 16 Dec 2026: "the main page sometimes doesn't
  // show the team playing"). A card per group showed only that group's FIRST
  // match, so a second Group A match on another court was never on the screen.
  // Now every court has a card: what is on it, else the best match waiting for
  // it (a group with nobody on court first, all four checked in), else FREE.
  // Matches on court with no number follow. Built for groups and knockouts alike.
  const nCourts = Math.max(1, Math.min(6, +(sessRaw && sessRaw.courts) || 4));
  const koLabel = m => mhwRound[m.round] + (m.round !== "final" ? " " + m.n : "");
  // on court = put there on the kiosk (a court or onCourtAt); a group with
  // neither keeps the old reading, its first open record (the organiser's NO SCORE)
  const liveG = groupOpen.flatMap(o => {
    const put = (o.list || []).filter(m => m.opened && (m.court || m.oca));
    return (put.length ? put : (o.onc && o.now ? [o.now] : [])).map(m => ({ m, g: o.g }));
  });
  const liveK = (K ? [...(K.po || []), ...K.qf, ...K.sf, K.final] : []).filter(m => m && !m.tbd && !m.winner && m.ta && m.tb);
  const courtCards = (() => {
    const out = [], usedT = new Set(), usedG = new Set();
    const mark = m => [m.ta, m.tb].forEach(t => t && usedT.add(t.id));
    const onCourtK = liveK.filter(m => m.court);
    for (let n = 1; n <= nCourts; n++) {
      const g = liveG.find(x => +x.m.court === n), k = onCourtK.find(m => +m.court === n);
      if (g) { out.push({ key: "c" + n, tag: `Court ${n} · Group ${g.g}`, m: g.m, g: g.g }); mark(g.m); usedG.add(g.g); }
      else if (k) { out.push({ key: "c" + n, tag: `Court ${n} · ${koLabel(k)}`, m: k, ko: true, hot: k.round === "final" }); mark(k); }
      else out.push({ key: "c" + n, free: n });
    }
    // on court but never given a number
    // on court with no number: into a free court's card if there is one, else after them
    const place = card => { const slot = out.find(x => x.free && !x.m); if (slot) Object.assign(slot, card, { key: slot.key }); else out.push(card); };
    liveG.filter(x => !x.m.court).forEach(x => { place({ key: "g" + (x.m.id || x.g), tag: `Group ${x.g} · on court`, m: x.m, g: x.g }); mark(x.m); usedG.add(x.g); });
    if (K) liveK.filter(m => !m.court && (m.onCourtAt)).forEach(m => { place({ key: "k" + m.round + m.n, tag: koLabel(m) + " · on court", m, ko: true, hot: m.round === "final" }); mark(m); });
    // fill the free courts with what should go on next
    const cand = K ? liveK.filter(m => !m.court && !m.onCourtAt).map(m => ({ m, ko: true }))
      : groupOpen.flatMap(o => (o.list || []).filter(m => m.here && !liveG.some(x => x.m === m)).map(m => ({ m, g: o.g })));
    for (const spread of [true, false]) for (const c of cand) {
      const slot = out.find(x => x.free && !x.m); if (!slot) break;
      const ids = [c.m.ta && c.m.ta.id, c.m.tb && c.m.tb.id];
      if (ids.some(i => !i || usedT.has(i))) continue;
      if (spread && c.g && usedG.has(c.g)) continue;
      slot.m = c.m; slot.up = true; slot.ko = !!c.ko; slot.g = c.g;
      slot.tag = `Court ${slot.free} · next · ${c.ko ? ({ po: "PO", qf: "QF", sf: "SF", final: "Final" }[c.m.round] || "") + (c.m.round !== "final" ? " " + c.m.n : "") : "Group " + c.g}`;
      ids.forEach(i => usedT.add(i)); if (c.g) usedG.add(c.g);
    }
    // each playing group's NEXT line, as before: a fixture sharing no pair with
    // the one on court, all four checked in first
    out.forEach(c => {
      if (!c.g || c.up || !c.m) return;
      const o = groupOpen.find(x => x.g === c.g); if (!o) return;
      const tid = t => t && t.id, ids = [tid(c.m.ta), tid(c.m.tb)];
      const pool = (o.list || []).filter(m => m !== c.m && !liveG.some(x => x.m === m) && ![tid(m.ta), tid(m.tb)].some(i => ids.includes(i)));
      c.next = pool.find(m => m.here) || pool[0] || null;
    });
    return out;
  })();
  const koOpen = K ? [...(K.po || []), ...K.qf, ...K.sf, K.final].filter(m => m && !m.tbd && !m.winner && m.ta && m.tb) : [];
  const stage = !N.started && !anyOnCourt ? "soon" : N.champion ? "done" : K ? "ko" : "groups";
  const all = [...groups.flatMap(([, G]) => G.matches), ...(K ? [...(K.po || []), ...K.qf, ...K.sf, K.final].filter(Boolean) : [])];
  const played = all.filter(m => m.winner).length;
  // THE NIGHT'S REAL SIZE, not the records so far (owner, 2 Dec 2026: "why does
  // it say 9 / 13 matches"): every group fixture (groupFixtures — a record only
  // exists once scored or put on court) plus the knockout the format will play:
  // the drawn bracket once there is one, else qualifiers - 1 (8 -> 7: QF, SF, final).
  const groupTotal = sessRaw && typeof groupFixtures === "function"
    ? groups.reduce((n, [g]) => n + groupFixtures(sessRaw, g).total, 0) : groups.reduce((n, [, G]) => n + G.matches.length, 0);
  const qualifiers = sessRaw && typeof getQualifyCount === "function"
    ? (groups.length === 3 ? 8 : groups.length * getQualifyCount(sessRaw)) : 0;
  const koDrawn = K ? [...(K.po || []), ...K.qf, ...K.sf, K.final].filter(m => m && !m.tbd).length : 0;
  const koTotal = Math.max(koDrawn, qualifiers > 1 ? qualifiers - 1 : 0);
  const total = Math.max(groupTotal + koTotal, played) || 1;
  const stageWord = { soon: daysTo > 1 ? `In ${daysTo} days` : daysTo === 1 ? "Tomorrow" : "Tonight", groups: "Group stage", ko: K && K.final && K.final.ta && K.final.tb ? "The final" : K && K.sf.some(m => m.ta) ? "Semi-finals" : "Knockouts", done: "Full time" }[stage];
  const clock = mhwMuscat(now).clock;
  const ticker = decided.slice().reverse().slice(0, 10);
  // +2 · <name> in early: tonight's early check-ins along the foot until 18:15
  const earlyTick = (() => {
    if (!sessRaw || !mhEarlyOn(sv && sv.date) || now.getTime() > mhEarlyCut(sv.date) + 15 * 60e3) return [];
    const nameOf = {}; (N.teams || []).forEach(t => (t.players || []).forEach(p => { nameOf[p.id] = p.first || mhFirstOf(p.name); }));
    return Object.entries(sessRaw.checkIn || {}).filter(([, t]) => mhEarlyIs(sv.date, t)).sort((a, b) => b[1] - a[1]).slice(0, 12).map(([id]) => nameOf[id]).filter(Boolean);
  })();

  return (
    <div className="mhw" data-stage={stage} data-flash={flash ? "" : undefined} data-kiosk={dock ? "" : undefined} data-covered={covered ? "" : undefined}>
      <MhwBg sv={sv} D={D} />
      <div className="mhw-shade" aria-hidden="true" />

      <div className="mhw-head">
        <img className="mhw-logo" src={mhLogoSrc() + ".webp"} alt="Urban Playground Muscat Heist" />
        <div className="mhw-ep">
          <div className="mhw-code">{sv.code}{sv.doublePoints && <span className="mhw-2x">2X</span>}</div>
          <div className="mn-display mhw-title mhw-fit">{sv.title}</div>
          <div className="mhw-meta">{mhDay(sv.date)} · {MH.venue || "Al Hail North"}</div>
        </div>
        <div className="mhw-clock">
          <div className="mhw-live" data-on={stage === "groups" || stage === "ko" ? "" : undefined}>{stage === "groups" || stage === "ko" ? "LIVE" : stage === "done" ? "FINAL" : MH.time || ""}</div>
          <div className="mhw-time">{clock}</div>
        </div>
      </div>

      <div className="mhw-prog">
        <div className="mhw-progword">{stageWord}</div>
        <div className="mhw-bar"><i style={{ width: (stage === "soon" ? 0 : 100 * played / total) + "%" }} /></div>
        <div className="mhw-progn">{stage === "soon" ? `${(N.teams || []).length} pairs in` : `${played} / ${total}`}</div>
      </div>

      <MhwEarly sv={sv} raw={sessRaw} now={now} />

      <div className="mhw-main">
        <div className="mhw-now">
          {stage === "done" && N.champion ? <MhwChampions c={N.champion} sv={sv} />
          : stage === "soon" ? <MhwSoon sv={sv} N={N} daysTo={daysTo} />
          : <>
              <div className="mhw-label">{stage === "ko" ? "On court · knockouts" : "On court now"}</div>
              <div className="mhw-courts" data-n={Math.min(courtCards.length, 6)}>
                {courtCards.slice(0, 6).map(c => c.m
                  ? <MhwCourt key={c.key} tag={c.tag} m={c.m} hot={c.hot} up={c.up} next={c.next}
                      onTap={onCourtTap ? () => onCourtTap(c.ko ? { ko: true, m: c.m } : { ko: false, g: c.g, m: c.m }) : null} />
                  : <MhwCourt key={c.key} tag={`Court ${c.free}`} free={stage === "ko" && !koOpen.length ? "next round being drawn" : "free"} />)}
              </div>
            </>}
        </div>

        <div className="mhw-panel" key={which}>
          {which === "tables" && <MhwTables groups={groups} />}
          {which === "bracket" && <MhwBracket K={K} />}
          {which === "points" && <MhwPoints list={N.tonight ? N.tonight().slice(0, 10) : []} double={sv.doublePoints} />}
          {which === "draw" && <MhwDraw N={N} />}
          {which === "rankings" && <MhwRankings players={D.players.slice(0, 10)} allTime={D.preseason} />}
          {which === "notyet" && <MhwNotYet want={want} sv={sv} />}
          {which === "crew" && <MhwCrew crew={crew} turn={panel} />}
          {panels.length > 1 && <div className="mhw-dots">{panels.map((p, i) => <i key={p} data-on={p === which ? "" : undefined} />)}</div>}
        </div>
      </div>

      {dock}
      <div className="mhw-foot">
        <div className="mhw-tick">
          {ticker.length || earlyTick.length ? <div className="mhw-tickrun" style={{ animationDuration: Math.max(24, (ticker.length + earlyTick.length) * 6) + "s" }}>
            {[0, 1].map(k => <span key={k} aria-hidden={k ? "true" : undefined}>{earlyTick.map(n => <em key={"e" + n} className="mhw-tickearly"><b>+2</b> {n} in early</em>)}{ticker.map(r => {
              const w = r.m.winner === "a"; const sc = w ? `${r.m.ga}–${r.m.gb}` : `${r.m.gb}–${r.m.ga}`;
              return <em key={r.key}><b>{r.label}</b> {mhwPair(w ? r.m.ta : r.m.tb)} <strong>{sc}</strong> {mhwPair(w ? r.m.tb : r.m.ta)}</em>;
            })}</span>)}
          </div> : <div className="mhw-tickidle">Results land here the moment the scorer locks them</div>}
        </div>
        <div className="mhw-url">heist.urbanpadel.om</div>
      </div>

      {renderOverlay && renderOverlay({ D, sv, N, groups, K, panels, which })}
      {flash && (flash.kind === "call" ? <MhwCall key={flash.key} r={flash} sv={sv} onSkip={skip} />
        : flash.kind === "multi" ? <MhwMulti key={flash.key} r={flash} sv={sv} onSkip={skip} />
        : <MhwFlash key={flash.key} r={flash} N={N} sv={sv} onSkip={skip} />)}
    </div>
  );
}

// onTap is the KIOSK's: a court card is the quickest way to its score pad
// (owner, 2 Dec 2026: "click on the main page to put a score")
function MhwCourt({ tag, m, next, done, left, hot, onTap, free, up }) {
  if (free) return (
    <div className="mhw-court" data-done="" data-free="">
      <div className="mhw-ctag">{tag}</div>
      <div className="mhw-cdone mn-display">{free}</div>
    </div>
  );
  if (done) return (
    <div className="mhw-court" data-done="">
      <div className="mhw-ctag">{tag}</div>
      <div className="mhw-cdone mn-display">group played</div>
    </div>
  );
  return (
    <div className="mhw-court" data-hot={hot ? "" : undefined} data-up={up ? "" : undefined} data-tap={onTap ? "" : undefined}
      role={onTap ? "button" : undefined} tabIndex={onTap ? 0 : undefined} onClick={onTap || undefined}
      onKeyDown={onTap ? e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); onTap(); } } : undefined}>
      <div className="mhw-ctag">{tag}{onTap ? <span className="mhw-tapcue">Tap to score</span> : left > 1 && <span>{left} to play</span>}</div>
      <div className="mhw-vs">
        <div className="mhw-side"><MhwPairFaces t={m.ta} size="var(--cf)" /><MhwStack t={m.ta} /></div>
        <div className="mhw-vsword mn-display">vs</div>
        <div className="mhw-side"><MhwPairFaces t={m.tb} size="var(--cf)" /><MhwStack t={m.tb} /></div>
      </div>
      {next && <div className="mhw-next"><b>Next</b> <span className="mhw-fit">{mhwPair(next.ta)} <i>v</i> {mhwPair(next.tb)}</span></div>}
    </div>
  );
}

// Where every row last stood, kept across mounts: the panel rotates away and
// back, and the moment worth showing is the table COMING BACK after a result
// with the teams sliding to their new places (FLIP, transform only).
const MHW_ROWPOS = {};
function mhwFlipRows(box) {
  if (!box) return;
  const still = document.documentElement.classList.contains("mhw-lite") ||
    (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  box.querySelectorAll(".mhw-group").forEach(G => {
    const rows = [...G.querySelectorAll(".mhw-grow[data-k]")];
    const pitch = rows.length > 1 ? rows[1].offsetTop - rows[0].offsetTop : 0;
    rows.forEach((el, i) => {
      const k = el.getAttribute("data-k"), was = MHW_ROWPOS[k];
      MHW_ROWPOS[k] = i;
      if (was == null || was === i || still || !pitch || !el.animate) return;
      el.animate([{ transform: `translateY(${(was - i) * pitch}px)` }, { transform: "none" }],
        { duration: 800, delay: 350, easing: "cubic-bezier(.2,.8,.2,1)", fill: "backwards" });
      el.setAttribute("data-moved", "");
      setTimeout(() => el.removeAttribute("data-moved"), 2400);
    });
  });
}
function MhwTables({ groups }) {
  const box = React.useRef(null);
  React.useLayoutEffect(() => mhwFlipRows(box.current));
  return (
    <>
      <div className="mhw-label">The tables<span className="mhw-key"><i /> qualifying right now</span></div>
      <div className="mhw-tables" data-n={groups.length} ref={box}>
        {groups.map(([g, G]) => (
          <div className="mhw-group" key={g}>
            <div className="mhw-ghead"><span className="mn-display">group {g.toLowerCase()}</span><em>P</em><em>W</em><em>GD</em><em>PTS</em></div>
            {G.standings.map(r => (
              <div className="mhw-grow" key={r.id} data-k={g + ":" + r.id} data-q={r.q ? "" : undefined}>
                <span className="mhw-gpos">{r.pos}</span>
                <MhwPairFaces t={r} size="var(--rf)" />
                <MhwStack t={r} />
                <em>{r.p}</em><em>{r.w}</em><em>{r.gd > 0 ? "+" + r.gd : r.gd}</em><em className="mhw-gpts">{r.pts}</em>
              </div>
            ))}
          </div>
        ))}
      </div>
    </>
  );
}

function MhwBracket({ K }) {
  const row = (m, i) => (
    <div className="mhw-kmatch" key={i} data-final={m.round === "final" ? "" : undefined}>
      {[["a", m.ta, m.ga, m.sa], ["b", m.tb, m.gb, m.sb]].map(([k, t, g, s]) => (
        <div className="mhw-kside" key={k} data-win={m.winner === k ? "" : undefined} data-lose={m.winner && m.winner !== k ? "" : undefined}>
          <MhwPairFaces t={t} size={m.round === "final" ? "calc(var(--rf) * 1.3)" : "var(--rf)"} />
          <span className="mhw-kname mh-fitline" data-tbd={!t && m.tbd ? "" : undefined}>{t ? mhwPair(t) : (m.tbd && (k === "a" ? m.a : m.b)) || s || "—"}</span>
          <b>{g != null ? g : ""}</b>
        </div>
      ))}
    </div>
  );
  return (
    <>
      <div className="mhw-label">The knockout</div>
      <div className="mhw-bracket">
        {(K.po || []).length > 0 && <div className="mhw-kround"><div className="mhw-kr">Play-offs</div><div className="mhw-kgrid" data-two="">{K.po.map(row)}</div></div>}
        {K.qf.length > 0 && <div className="mhw-kround"><div className="mhw-kr">Quarter-finals</div><div className="mhw-kgrid">{K.qf.map(row)}</div></div>}
        {K.sf.length > 0 && <div className="mhw-kround"><div className="mhw-kr">Semi-finals</div><div className="mhw-kgrid" data-two="">{K.sf.map(row)}</div></div>}
        {K.final && <div className="mhw-kround"><div className="mhw-kr">The final</div>{row(K.final, 0)}</div>}
      </div>
    </>
  );
}

// ROUND-ROBIN PLAY ORDER for a group's fixtures (circle method on the
// group's teams in draw order): 1v2 3v4, 1v3 2v4, 1v4 2v3 for four, so a
// pair is never listed twice in a row while another pair waits.
function mhwPlayOrder(sess, g, fx) {
  const ids = (sess.teams || []).filter(t => t.group === g).map(t => t.id);
  const ring = ids.length % 2 ? [...ids, null] : ids.slice();
  const n = ring.length, rank = {};
  let k = 0;
  for (let r = 0; r < n - 1; r++) {
    for (let i = 0; i < n / 2; i++) {
      const a = ring[i], b = ring[n - 1 - i];
      if (a && b) rank[[a, b].sort().join("|")] = k++;
    }
    ring.splice(1, 0, ring.pop());
  }
  const key = p => [p.a.id, p.b.id].sort().join("|");
  return fx.slice().sort((x, y) => (rank[key(x)] ?? 999) - (rank[key(y)] ?? 999));
}

// THE WALL KEEPS MUSCAT TIME whatever the screen is set to: the club's kiosk
// ran its tablet on UTC and showed 13:56 at 17:56 (2 Dec 2026), and the date it
// picks tonight's night by would roll over at 04:00 Muscat, not midnight.
function mhwMuscat(d) {
  try {
    const p = Object.fromEntries(new Intl.DateTimeFormat("en-GB", { timeZone: "Asia/Muscat", year: "numeric", month: "2-digit",
      day: "2-digit", hour: "2-digit", minute: "2-digit", hourCycle: "h23" }).formatToParts(d).map(x => [x.type, x.value]));
    return { date: `${p.year}-${p.month}-${p.day}`, clock: `${p.hour}:${p.minute}` };
  } catch (e) {
    const pad = n => String(n).padStart(2, "0");
    return { date: `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`, clock: `${pad(d.getHours())}:${pad(d.getMinutes())}` };
  }
}

// EARLY ARRIVAL (owner, 16 Dec 2026): +2 for checking in on the kiosk by 18:00.
// The rule itself is mhEarlyBonus in the page (the scoring); these only SHOW it.
function mhEarlyOn(date) { return typeof MH_EARLY_FROM === "string" && !!date && date >= MH_EARLY_FROM; }
function mhEarlyCut(date) {
  const [y, mo, d] = String(date).split("-").map(Number);
  const by = typeof MH_EARLY_BY !== "undefined" ? MH_EARLY_BY : [18, 0];
  return Date.UTC(y, mo - 1, d, by[0] - 4, by[1]);
}
function mhEarlyIs(date, t) { return mhEarlyOn(date) && !!t && +t <= mhEarlyCut(date); }
// the bar on the big screen and the kiosk: counting down to 18:00, then CLOSED
// for 15 minutes with how many made it
function MhwEarly({ sv, raw, now }) {
  if (!sv || !mhEarlyOn(sv.date) || mhwMuscat(now).date !== sv.date) return null;
  const cut = mhEarlyCut(sv.date), left = cut - now.getTime();
  if (left < -15 * 60e3) return null;
  const ci = (raw && raw.checkIn) || {}, made = Object.values(ci).filter(t => +t <= cut).length;
  const mm = Math.max(0, Math.floor(left / 60e3)), ss = Math.max(0, Math.floor(left / 1e3) % 60);
  const clock = left > 3600e3 ? `${Math.floor(mm / 60)}h ${String(mm % 60).padStart(2, "0")}m` : `${mm}:${String(ss).padStart(2, "0")}`;
  return (
    <div className="mhw-early" data-hot={left > 0 && left < 10 * 60e3 ? "" : undefined} data-closed={left <= 0 ? "" : undefined}>
      <b className="mn-display">+2</b>
      <span>{left > 0 ? "Early arrival · check in on the kiosk by 6 PM" : "Early bonus closed"}</span>
      <i>{left > 0 ? `${clock} left · ${made} in` : `${made} earned +2`}</i>
    </div>
  );
}

function MhwNotYet({ want, sv }) {
  const say = {
    tables: ["The tables", "the group tables fill in from the first result"],
    bracket: ["The knockout", "the bracket is drawn when the groups are played"],
    points: ["Tonight's points", "points land here from the first result"],
    rankings: ["Most wanted", "the table opens after night one"],
    crew: ["The crew", "portraits are on the way"],
    draw: ["The draw", "the pairs appear as they sign up"],
  }[want] || ["", ""];
  return (
    <>
      <div className="mhw-label">{say[0]}</div>
      <div className="mhw-wait mn-display">{say[1]}<div className="mhw-waitsub">{sv.code} {sv.title} · {mhDay(sv.date)} · {MH.time || "17:30"}</div></div>
    </>
  );
}

function MhwRankings({ players, allTime }) {
  const list = allTime ? players.slice().sort((a, b) => (b.allTime || 0) - (a.allTime || 0)).map((p, i) => ({ ...p, rank: i + 1, points: p.allTime || 0 })) : players;
  return (
    <>
      <div className="mhw-label">{allTime ? "Most wanted · all-time" : "Most wanted · the season"}{allTime && <span className="mhw-key">every volume since June · the season starts at zero</span>}</div>
      <div className="mhw-points" data-rank="">
        {list.map(p => (
          <div className="mhw-prow" key={p.id} data-top={p.rank <= 3 ? "" : undefined}>
            <span className="mhw-gpos">{p.rank}</span>
            <MhwFace p={p} size="var(--rf)" />
            <span className="mhw-gname mh-fitline">{p.name}</span>
            <b>{p.points}</b>
          </div>
        ))}
      </div>
    </>
  );
}

function MhwPoints({ list, double }) {
  return (
    <>
      <div className="mhw-label">Tonight's points{double && <span className="mhw-2x">2X</span>}<span className="mhw-key">streak bonus not included</span></div>
      <div className="mhw-points">
        {list.map((p, i) => (
          <div className="mhw-prow" key={p.id} data-top={i < 3 ? "" : undefined}>
            <span className="mhw-gpos">{list.findIndex(x => x.points === p.points) + 1}</span>
            <MhwFace p={p} size="var(--rf)" />
            <span className="mhw-gname mh-fitline">{p.name}</span>
            <b>+{p.points}</b>
          </div>
        ))}
        {!list.length && <div className="mhw-wait mn-display">first points on the way</div>}
      </div>
    </>
  );
}

function MhwDraw({ N }) {
  const teams = N.teams || [];
  const byG = {};
  teams.forEach(t => { (byG[t.group || "—"] = byG[t.group || "—"] || []).push(t); });
  const gs = Object.entries(byG);
  return (
    <>
      <div className="mhw-label">{gs.length > 1 ? "The draw" : "The crew tonight"}</div>
      <div className="mhw-tables" data-n={gs.length}>
        {gs.map(([g, ts]) => (
          <div className="mhw-group" key={g}>
            {g !== "—" && <div className="mhw-ghead"><span className="mn-display">group {g.toLowerCase()}</span></div>}
            {ts.map(t => (
              <div className="mhw-grow" key={t.id}><MhwPairFaces t={t} size="var(--rf)" /><MhwStack t={t} /></div>
            ))}
          </div>
        ))}
        {!teams.length && <div className="mhw-wait mn-display">sign-ups open</div>}
      </div>
    </>
  );
}

function MhwSoon({ sv, N, daysTo = 0 }) {
  const n = (N.teams || []).length;
  if (daysTo > 0) return (
    <div className="mhw-soon">
      <div className="mhw-label">{sv.no === 1 ? "Night one" : "The next job"}</div>
      <div className="mn-display mhw-soonword mhw-fit">{daysTo === 1 ? "tomorrow" : `${daysTo} days`}</div>
      <div className="mhw-soonsub">{mhDay(sv.date)} · first serve {MH.time || "17:30"}{n ? ` · ${n} pairs signed up` : ""}{sv.doublePoints ? " · every point counts double" : ""}</div>
    </div>
  );
  return (
    <div className="mhw-soon">
      <div className="mhw-label">Tonight's job</div>
      <div className="mn-display mhw-soonword mhw-fit">{(MH.time || "17:30")}</div>
      <div className="mhw-soonsub">first serve · {n} pairs signed in{sv.doublePoints ? " · every point counts double" : ""}</div>
    </div>
  );
}

function MhwChampions({ c, sv }) {
  return (
    <div className="mhw-champs">
      <div className="mhw-label" data-gold="">{sv.finale ? "The big score" : "Tonight's champions"}</div>
      <div className="mhw-champfaces">{c.team.players.map((p, i) => <MhwFace key={i} p={p} size="var(--chf)" ring="gold" />)}</div>
      <div className="mn-display mhw-champname mhw-fit">{mhwPair(c.team)}</div>
      <div className="mhw-champscore"><b>{c.score.replace("-", "–")}</b> in the final against {mhwPair(c.beat)}</div>
    </div>
  );
}

// The background is the night's own painting first, then the owner's posters
// and the other episodes' scenes, crossfading every MHW_SCENE seconds, each
// pushing in a different direction. Two layers at most are in the DOM.
function MhwBg({ sv, D }) {
  const list = React.useMemo(() => {
    const seen = new Set();
    return [{ src: sv.art, pos: sv.artPos || "center" }, ...(D.loadingArt || []), ...(D.scenes || [])]
      .filter(x => x && x.src && !seen.has(x.src) && seen.add(x.src));
  }, [sv.art, (D.scenes || []).length, (D.loadingArt || []).length]);
  const [i, setI] = React.useState(0);
  React.useEffect(() => {
    if (list.length < 2 || (window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches)) return;
    const step = () => setI(x => x + 1);
    const t = setInterval(step, MHW_SCENE * 1000);
    addEventListener("mh-wall-scene", step);
    return () => { clearInterval(t); removeEventListener("mh-wall-scene", step); };
  }, [list.length]);
  React.useEffect(() => setI(0), [sv.art]);
  return (
    <div className="mhw-bg" aria-hidden="true" data-scene={i % (list.length || 1)}>
      {(i ? [i - 1, i] : [0]).map(k => {
        const x = list[k % list.length] || {};
        return <div key={k} className="mhw-scene" data-new={k === i && i ? "" : undefined}>
          <div className="mhw-kb" data-dir={k % 3}><MhArt src={x.src} pos={x.pos || "center"} eager /></div>
        </div>;
      })}
    </div>
  );
}

// THE CREW: the uploaded portraits, one big at a time with the season beside
// it, the rest as a wall of faces. Three faces a panel, a new three each time
// the panel comes round, so a night shows the whole crew.
function MhwCrew({ crew, turn }) {
  const [k, setK] = React.useState(0);
  React.useEffect(() => { const t = setInterval(() => setK(x => x + 1), MHW_SPOT * 1000); return () => clearInterval(t); }, []);
  React.useLayoutEffect(mhwFit, [k, turn]);   // a new face is a new name to fit
  const at = (turn * 3 + k) % crew.length;
  const p = crew[at];
  const wall = Array.from({ length: Math.min(12, crew.length - 1) }, (_, j) => crew[(at + 1 + j) % crew.length]);
  return (
    <>
      <div className="mhw-label">The crew<span className="mhw-key">{crew.length} faces on the wanted list</span></div>
      <div className="mhw-crew">
        <div className="mhw-spot" key={p.id}>
          <div className="mhw-spotimg"><MhArt src={p.photo} pos="center 0%" name={p.name} eager /></div>
          <div className="mhw-spotcap">
            {p.rank && p.points ? <span className="mhw-spotrank">#{p.rank} · most wanted</span> : <span className="mhw-spotrank">wanted</span>}
            <div className="mn-display mhw-spotname mhw-fit">{p.name}</div>
            {p.points ? <div className="mhw-spotstats"><b>{p.points}</b> pts · {p.nights} night{p.nights === 1 ? "" : "s"}</div> : null}
          </div>
        </div>
        <div className="mhw-mosaic">
          {wall.map((q, j) => <div className="mhw-tile" key={q.id + ":" + j} style={{ "--j": j }}><MhArt src={q.photo} pos="center 0%" name={q.name} eager /></div>)}
        </div>
      </div>
    </>
  );
}

// the call-up: NEXT ON COURT, both pairs big, so the players at the bar know
function MhwCall({ r, sv, onSkip }) {
  React.useLayoutEffect(mhwFit, []);
  const final = r.ko === "final";
  return (
    <div className="mhw-flash mhw-call" data-final={final ? "" : undefined} role="status" aria-live="assertive" onClick={onSkip || undefined}>
      <div className="mhw-flashbg" aria-hidden="true" />
      <div className="mhw-fkick">{r.m.court ? `Court ${r.m.court}` : "Next on court"} · {r.label}</div>
      <div className="mn-display mhw-callh">{final ? "The final is on" : "Your match is up"}</div>
      <div className="mhw-callvs">
        <div className="mhw-callside"><MhwPairFaces t={r.m.ta} size={13} ring="gold" /><div className="mn-display mhw-fname mhw-fit">{mhwPair(r.m.ta)}</div></div>
        <div className="mn-display mhw-callword">vs</div>
        <div className="mhw-callside"><MhwPairFaces t={r.m.tb} size={13} ring="gold" /><div className="mn-display mhw-fname mhw-fit">{mhwPair(r.m.tb)}</div></div>
      </div>
      <div className="mhw-fwhat">{r.m.court ? `Head to Court ${r.m.court}` : "Head to the court"}</div>
      {sv && sv.doublePoints && <div className="mhw-f2x">2X night · points count double</div>}
      <MhwSkip onSkip={onSkip} />
    </div>
  );
}

// the takeover the room sees the moment a score is locked
// the next takeover off the queue. RESULTS THAT ARRIVE TOGETHER ARE ONE CARD
// (two courts finishing at once): consecutive group/knockout results, finals
// excepted, are merged into a "multi" takeover instead of queuing one each.
function mhwNext(q) {
  const head = q.shift();
  if (!head || head.kind === "call" || head.kind === "final") return head || null;
  const more = [];
  while (q.length && q[0].kind !== "call" && q[0].kind !== "final") more.push(q.shift());
  return more.length ? { kind: "multi", key: "multi:" + head.key + ":" + more.length, items: [head, ...more] } : head;
}
function MhwSkip({ onSkip }) {
  return onSkip ? <div className="mhw-skipcue" aria-hidden="true">Tap anywhere to skip</div> : null;
}
// several results at once: one card, a line each
function MhwMulti({ r, sv, onSkip }) {
  return (
    <div className="mhw-flash mhw-multi" role="status" aria-live="assertive" onClick={onSkip || undefined}>
      <div className="mhw-flashbg" aria-hidden="true" />
      <div className="mhw-fkick">Results · {r.items.length} in</div>
      <div className="mhw-mlist">
        {r.items.map(x => {
          const aw = x.m.winner === "a", w = aw ? x.m.ta : x.m.tb, l = aw ? x.m.tb : x.m.ta;
          return (
            <div className="mhw-mrow" key={x.key}>
              <MhwPairFaces t={w} size={6} ring="gold" />
              <div className="mhw-mtxt"><b className="mhw-fit">{mhwPair(w)}</b><span>{x.label} · beat {mhwPair(l)}</span></div>
              <div className="mn-display mhw-mscore">{aw ? x.m.ga : x.m.gb}<i>–</i>{aw ? x.m.gb : x.m.ga}</div>
            </div>
          );
        })}
      </div>
      {sv && sv.doublePoints && <div className="mhw-f2x">2X night · points count double</div>}
      <MhwSkip onSkip={onSkip} />
    </div>
  );
}
function MhwFlash({ r, N, sv, onSkip }) {
  React.useLayoutEffect(mhwFit, []);
  const aw = r.m.winner === "a";
  const w = aw ? r.m.ta : r.m.tb, l = aw ? r.m.tb : r.m.ta;
  const sw = aw ? r.m.ga : r.m.gb, sl = aw ? r.m.gb : r.m.ga;
  const final = r.kind === "final";
  return (
    <div className="mhw-flash" data-final={final ? "" : undefined} role="status" aria-live="assertive" onClick={onSkip || undefined}>
      <div className="mhw-flashbg" aria-hidden="true" />
      {(w ? w.players : []).some(mhwIsPortrait) && <div className="mhw-fslabs" aria-hidden="true">
        {w.players.map((p, i) => <div className="mhw-fslab" key={i} data-side={i ? "r" : "l"}>{mhwIsPortrait(p) && <MhArt src={p.photo} pos="center 0%" eager />}</div>)}
      </div>}
      <div className="mhw-shards" aria-hidden="true">{Array.from({ length: 18 }, (_, i) => <i key={i} style={{ "--a": (i * 20) + "deg", "--d": (i % 3) * .08 + "s" }} />)}</div>
      <div className="mhw-fkick">{final ? (sv.finale ? "The big score" : "Champions") : "Result · " + r.label}</div>
      <div className="mhw-fwin"><MhwPairFaces t={w} size={final ? 19 : 15} ring="gold" /></div>
      <div className="mn-display mhw-fname mhw-fit">{mhwPair(w)}</div>
      <div className="mhw-fscore mn-display">{sw}<span>–</span>{sl}</div>
      {r.what && <div className="mhw-fwhat">{r.what}</div>}
      <div className="mhw-flose"><MhwPairFaces t={l} size={5} dim /><span>{final ? "runners-up · " : "beat "}{mhwPair(l)}</span></div>
      {sv.doublePoints && <div className="mhw-f2x">2X night · points count double</div>}
      <MhwSkip onSkip={onSkip} />
    </div>
  );
}
