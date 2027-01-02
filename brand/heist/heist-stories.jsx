// MUSCAT HEIST · Vol.10 — the share exports (handoff phase 5):
// 18 Story · Campaign Poster, 19 Story · Contenders, and MY CARD.
//
// Each story is a 416x740 frame, the handoff's own artboard, exported at
// 1080x1920 (x2.596). The frame on screen IS the export — the sheet's
// preview and the saved PNG are the same DOM — so what somebody sees is what
// they post. Every word on them is data: the starring names are the table's
// top five, "27 MORE" is the roster minus them, the pool is derived, the days
// and the first night come from the nights list, and the contenders' "Eleven
// points" is #1 minus #2 in words.
const MH_STORY = { w: 416, h: 740, outW: 1080, outH: 1920 };
const MH_WORDS = ["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven",
  "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen", "Seventeen", "Eighteen", "Nineteen"];
const MH_TENS = ["", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety"];
function mhWords(n) {
  if (n < 20) return MH_WORDS[n];
  if (n < 100) return MH_TENS[Math.floor(n / 10)] + (n % 10 ? "-" + MH_WORDS[n % 10].toLowerCase() : "");
  return String(n);
}
const mhPool = D => (MH.seasonPrizes || []).reduce((a, b) => a + b, 0) + MH.voucher * 2 * D.sessions.length;
// "Mon & Wed", from the weekdays the nights actually fall on — in week order,
// Monday first: the season opens on a Wednesday, and in date order this read
// "Wed & Mon".
function mhDays() {
  const seen = [];
  (MH.nights || []).forEach(n => { const k = (mhDate(n).getDay() + 6) % 7; if (seen.indexOf(k) < 0) seen.push(k); });
  return seen.sort((a, b) => a - b).map(k => MH_DOW[(k + 1) % 7]).join(" & ");
}
const mhArt = (D, file) => (D.artBase || "") + file;

function MhStoryFrame({ children, label }) {
  return <div className="mh-story" role="img" aria-label={label}>{children}<MhGrain /></div>;
}
// the film-credits block both stories close on
function MhStoryBilling({ D, X }) {
  const S = MH.stories || {};
  const played = X.players.some(p => p.points > 0);
  // Before night one the table is the carried roster in ALL-TIME order, so its top
  // five are the honest "starring"; `starring` in the JSON can override them.
  // "with N more" counts people who have PLAYED this season — it used to count
  // the whole carried roster (354), which is everybody who ever signed up.
  const five = (!played && (S.starring || []).length ? S.starring : X.players.map(p => p.name)).slice(0, 5);
  const more = played ? Math.max(0, X.players.filter(p => p.points > 0).length - five.length) : 0;
  return (
    <MhBilling parts={[
      "Urban Playground", { link: "presents a" }, "Social Padel League",
      // a name never breaks across lines ("FAISAL AL / HARTHI"): the wrap falls between names
      ...(five.length ? [{ link: "starring" }, <br key="b1" />, five.map(n => n.replace(/ /g, "\u00a0")).join(" · "), <br key="b2" />] : [<br key="b3" />]),
      ...(more ? [{ link: "with" }, `${more} more of Muscat’s finest ·`] : []),
      { link: "prize pool" }, `${mhPool(D)} OMR ·`, { link: "courts" }, MH.venue,
    ]} />
  );
}

// ── 18 CAMPAIGN POSTER ────────────────────────────────────────────────────
// Shattered panels: the hero scene left, two action shards right, the crew
// scene faded below, sand keylines along every cut.
function MhStoryPoster({ D }) {
  const X = mhDerive(D);
  const P = (MH.stories || {}).poster || {};
  const ep = MH.episodes[(P.hero && P.hero.episode || 1) - 1];
  const shards = P.shards || [];
  const first = (MH.nights || [])[0];
  return (
    <MhStoryFrame label={`${MH.name} campaign poster`}>
      <div className="mh-shard" style={{ clipPath: "polygon(0 0,62% 0,50% 70%,0 76%)" }}>
        <MhArt src={mhArt(D, ep.art)} pos={P.hero && P.hero.pos} /></div>
      {shards[0] && <div className="mh-shard" style={{ clipPath: "polygon(62% 0,100% 0,100% 30%,57% 34%)" }}>
        <div style={{ position: "absolute", left: "52%", top: 0, width: "48%", height: "36%" }}><MhArt src={mhArt(D, shards[0].art)} pos={shards[0].pos} /></div></div>}
      {shards[1] && <div className="mh-shard" style={{ clipPath: "polygon(57% 34%,100% 30%,100% 58%,52% 66%)" }}>
        <div style={{ position: "absolute", left: "48%", top: "28%", width: "52%", height: "40%" }}><MhArt src={mhArt(D, shards[1].art)} pos={shards[1].pos} /></div></div>}
      {P.below && <div className="mh-shard" data-dim="" style={{ clipPath: "polygon(0 76%,50% 70%,52% 66%,100% 58%,100% 100%,0 100%)" }}>
        <MhArt src={mhArt(D, P.below.art)} pos={P.below.pos} /></div>}
      <svg className="mh-shardlines" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
        {[[62, 0, 50, 70], [62, 0, 100, 0], [57, 34, 100, 30], [52, 66, 100, 58], [0, 76, 50, 70]].map((l, i) =>
          <line key={i} x1={l[0]} y1={l[1]} x2={l[2]} y2={l[3]} vectorEffect="non-scaling-stroke" />)}
      </svg>
      <div className="mh-storyfoot" aria-hidden="true" />
      {shards[0] && <div style={{ position: "absolute", left: 300, top: 190 }}><MhSceneTag>{shards[0].tag}</MhSceneTag></div>}
      {shards[1] && <div style={{ position: "absolute", left: 300, top: 330 }}><MhSceneTag>{shards[1].tag}</MhSceneTag></div>}
      <div style={{ position: "absolute", left: 18, top: 60 }}><MhSceneTag>{ep.code} · {ep.title}</MhSceneTag></div>
      {/* the owner's logo already says Urban Playground, so no "presents" line over it; it stands
          ~100px taller than the typeset lockup it replaced, hence higher and a touch smaller */}
      <div className="mh-storylock" style={{ top: 380 }}><MhTitleLockup size={86} center /></div>
      <div className="mh-storybill" style={{ bottom: 18 }}>
        <MhStoryBilling D={D} X={X} />
        <div className="mh-storywhen">
          <MhLabel tone="peach">Every {mhDays()} · {MH.time}</MhLabel>
          {first && <MhLabel tone="sand">From {mhDay(first)}</MhLabel>}
        </div>
      </div>
      <img className="mh-storylogo" src={D.logo || "up-logo-tight.png"} alt="Urban Playground" style={{ right: 18, top: 16, height: 26 }} />
    </MhStoryFrame>
  );
}

// ── 19 CONTENDERS ─────────────────────────────────────────────────────────
function MhStoryContenders({ D }) {
  const X = mhDerive(D);
  const C = (MH.stories || {}).contenders || {};
  const [a, b, c] = X.players;                           // #1, #2, #3
  const gap = a.points - b.points;
  const Panel = ({ p, big }) => (
    <div className="mh-contender" style={{ flex: big ? 1.35 : 1, marginTop: big ? 0 : 26 }}>
      <MhArt src={p.photo} pos={p.pos} />
      <div className="mh-contfade" aria-hidden="true" />
      <div className="mn-display mh-contname" style={{ fontSize: big ? 17 : 14 }}>{mhFirst(p.name).toUpperCase()}</div>
    </div>
  );
  return (
    <MhStoryFrame label={`${MH.name}: the top three`}>
      <div style={{ position: "absolute", inset: 0 }}><MhArt src={mhArt(D, C.art)} pos={C.pos} /></div>
      <div className="mh-contback" aria-hidden="true" />
      <div className="mh-conttag mn-serif">Three contenders. {mhWords(gap)} point{gap === 1 ? "" : "s"}.<br />One {MH.month}.</div>
      <div className="mh-controw"><Panel p={b} /><Panel p={a} big /><Panel p={c} /></div>
      <div className="mh-storylock" style={{ top: 484 }}><MhTitleLockup size={68} center meta={false} /></div>
      <div className="mh-storybill" style={{ bottom: 16 }}><MhStoryBilling D={D} X={X} /></div>
      <img className="mh-storylogo" src={D.logo || "up-logo-tight.png"} alt="Urban Playground" style={{ left: 18, top: 14, height: 24 }} />
    </MhStoryFrame>
  );
}

// ── MY CARD ───────────────────────────────────────────────────────────────
// The handoff names it ("Share → share sheet MY CARD") but draws no artboard,
// so this is composed from the New Crew Card moment it is shared from: the
// player's own art blurred under the gold glow, the card L, the lockup and
// the address. A proposal until the owner says otherwise.
function MhStoryCard({ D, id }) {
  const X = mhDerive(D);
  const p = X.byId[id] || X.me;
  return (
    <MhStoryFrame label={`${p.name}'s crew card`}>
      <MhMomentBack src={p.photo} pos={p.heroPos || p.pos} dim={.6} glow="gold" at="50% 40%" />
      <div className="mh-mycard">
        <MhLabel tone="peach">My crew card · {MH.volumeLabel}</MhLabel>
        <MhCrewCard player={{ name: p.name, photo: p.photo, photoPos: p.meCardPos || p.pos }} rank={p.rank} points={p.points}
          rep={p.rep} size="L" stats={p.stats || {}} tilt={false} />
        {/* the logo is taller than the typeset lockup was, and its meta line repeats the
            label above the card: without it the address cleared the frame again */}
        <div style={{ marginTop: 10 }}><MhTitleLockup size={58} center meta={false} /></div>
        <MhLabel tone="sand" style={{ marginTop: 4 }}>{(MH.stories || {}).url || MH.host}</MhLabel>
      </div>
      <img className="mh-storylogo" src={D.logo || "up-logo-tight.png"} alt="Urban Playground" style={{ left: 18, top: 14, height: 24 }} />
    </MhStoryFrame>
  );
}

// ── I'M IN — the pre-season card (owner, 29 Nov 2026: "we need a pre season
// photo, because everyone has 0 points"). Until night one is played the crew
// card is a Rookie on 0 with four dashes, which is nothing to post; this is the
// portrait full-bleed, I'M IN, the night-one call, and the player's ALL-TIME
// points — the one number that is not zero yet. Once a night is played the
// share sheet goes back to the crew card on its own.
// The player is looked up in the table AND the whole roster: before night one
// the table is only the all-time top 60, and the crew card's fallback (the
// signed-in player) would have shared somebody else's face.
function MhStoryWanted({ D, id }) {
  const all = [...(D.players || []), ...(D.roster || [])];
  const p = all.find(x => x.id === id) || all.find(x => x.id === D.meId);
  if (!p) return <MhStoryFrame label="I'm in"><div /></MhStoryFrame>;
  const ep = (MH.episodes || [])[0] || {}, first = (MH.nights || [])[0];
  const handle = (MH.instagram || "").trim();
  return (
    <MhStoryFrame label={`${p.name} is in for ${MH.name}`}>
      <div className="mh-wanted-photo"><MhArt src={p.photo} name={p.name} pos="center 0%" sizes="420px" eager /></div>
      <div className="mh-wanted-fade" aria-hidden="true" />
      <div style={{ position: "absolute", left: 18, top: 56 }}><MhSceneTag>{ep.code} · {ep.title}</MhSceneTag></div>
      <img className="mh-storylogo" src={D.logo || "up-logo-tight.png"} alt="Urban Playground" style={{ right: 18, top: 16, height: 26 }} />
      <div className="mh-wanted-body">
        <div className="mh-wanted-kick">Wanted for {MH.name}</div>
        <div className="mn-display mh-wanted-word">I'm in</div>
        <div className="mn-display mh-wanted-name"><span className="mh-fitline">{p.name}</span></div>
        <div className="mh-wanted-pts">{p.allTime ? <><b>{p.allTime}</b> all-time points · the season starts at zero</> : "First season on the books"}</div>
        <div className="mh-wanted-when">
          <MhLabel tone="peach">Night one · {first ? mhDay(first) : ""} · {MH.time}</MhLabel>
          <MhLabel tone="sand">{MH.venue}</MhLabel>
        </div>
        <div style={{ marginTop: 6 }}><MhTitleLockup size={46} center meta={false} /></div>
        <MhLabel tone="sand">{handle ? `${handle} · ` : ""}{(MH.stories || {}).url || MH.host}</MhLabel>
      </div>
    </MhStoryFrame>
  );
}

// ── the export ────────────────────────────────────────────────────────────
// html-to-image is loaded only when somebody exports: no screen pays for it.
// Pinned to an exact version, like every script this club loads.
const MH_H2I = "https://unpkg.com/html-to-image@1.11.11/dist/html-to-image.js";
function mhLoadH2I() {
  if (window.htmlToImage) return Promise.resolve(window.htmlToImage);
  return new Promise((ok, no) => {
    const s = document.createElement("script"); s.src = MH_H2I;
    s.onload = () => ok(window.htmlToImage); s.onerror = () => no(new Error("export library failed to load"));
    document.head.appendChild(s);
  });
}
// The node is the 416x740 frame — the handoff's artboard, which is not quite
// 9:16. At 1080/416 it would be 1080 x 1921.2; the canvas is set to exactly
// 1080x1920 and the frame is drawn into it, a 0.06% vertical squeeze that no
// eye can see and that keeps the file to Instagram's own size.
// THE SHARED PICTURE CAME OUT EMPTY ON PHONES (owner, 29 Nov 2026). html-to-image
// draws the card as an SVG whose pictures are inlined data URLs; Chromium decodes
// them before it paints, but WebKit — every browser on an iPhone — often paints
// the FIRST pass before they are decoded, so the type and the backgrounds arrive
// and the photographs do not. So: every picture in the card is decoded first,
// the result is checked (a photo region that is one flat colour is a picture
// that did not draw), and it is drawn again — up to four times on WebKit, where
// the second pass reuses the inlined pictures and is the one that lands.
const mhIsWebKit = () => /iPhone|iPad|iPod/.test(navigator.userAgent)
  || (/AppleWebKit/.test(navigator.userAgent) && !/Chrome|Chromium|CriOS|Android|Edg/.test(navigator.userAgent));
function mhLooksDrawn(canvas) {
  // the top 60% is the picture on every story: sample a 12x12 grid of it
  try {
    const c = canvas.getContext("2d"), w = canvas.width, h = Math.floor(canvas.height * .6);
    const d = c.getImageData(0, 0, w, h).data, L = [];
    for (let y = 1; y < 12; y++) for (let x = 1; x < 12; x++) {
      const i = (Math.floor(h * y / 12) * w + Math.floor(w * x / 12)) * 4;
      L.push(.2126 * d[i] + .7152 * d[i + 1] + .0722 * d[i + 2]);
    }
    const m = L.reduce((a, b) => a + b, 0) / L.length;
    return Math.sqrt(L.reduce((a, b) => a + (b - m) * (b - m), 0) / L.length) > 14;
  } catch (e) { return true; }        // a canvas we cannot read is not evidence of a blank one
}
async function mhExportStory(node) {
  const h = await mhLoadH2I();
  await document.fonts.ready;
  await Promise.all([...node.querySelectorAll("img")].map(i => {
    if (i.loading === "lazy") i.loading = "eager";
    return (i.complete ? Promise.resolve() : new Promise(r => { i.addEventListener("load", r, { once: true }); i.addEventListener("error", r, { once: true }); }))
      .then(() => i.decode ? i.decode().catch(() => {}) : null);
  }));
  // DRAWN AT FULL SIZE, NOT BLOWN UP (owner, 7 Dec 2026: "why are the post
  // pictures not clear"). With pixelRatio the card is a 416x740 SVG drawn onto a
  // 1080x1920 canvas, and Safari rasterises an SVG at its OWN size before
  // scaling it, so every iPhone export was a 416px picture stretched 2.6x. The
  // clone is now scaled up by a transform inside a 1080x1920 SVG, so the
  // browser lays the photographs and the type out at the size they are saved.
  // BACKGROUND PICTURES TOO (14 Dec 2026, "some portraits don't show up" on the
  // semi-final posts): the knockout cards carry their faces as CSS backgrounds,
  // which the <img> decode above never touched, so WebKit painted the card
  // before the face. Every url() in the card is fetched and decoded first.
  const bgs = new Set();
  for (const el of [node, ...node.querySelectorAll("*")]) {
    const bi = getComputedStyle(el).backgroundImage || "";
    for (const m of bi.matchAll(/url\(["']?([^"')]+)["']?\)/g)) bgs.add(m[1]);
  }
  await Promise.all([...bgs].map(u => new Promise(r => { const im = new Image(); im.onload = im.onerror = r; im.src = u; })
    .then(() => null)));
  const k = MH_STORY.outW / MH_STORY.w;
  const opts = { width: MH_STORY.outW, height: MH_STORY.outH, pixelRatio: 1,
    canvasWidth: MH_STORY.outW, canvasHeight: MH_STORY.outH, cacheBust: false,
    style: { transform: `scale(${k})`, transformOrigin: "0 0", width: MH_STORY.w + "px", height: MH_STORY.h + "px", margin: "0" },
    // one image that fails to load must not lose the whole card: html-to-image
    // rejects outright, and the line-up came back with NOTHING when the logo 404'd
    imagePlaceholder: "data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==" };
  // THE FULL-SIZE DRAW CAN COME BACK BLANK ON AN IPHONE (9 Dec 2026, "it shows
  // blank cards"): WebKit does not reliably paint a transformed root inside the
  // SVG's foreignObject. So a draw that is still flat after its tries falls back
  // to CSS zoom (no transform), and then to the old pixelRatio draw — softer,
  // but a soft picture beats a blank one.
  const legacy = { ...opts, width: MH_STORY.w, height: MH_STORY.h, canvasWidth: undefined, canvasHeight: undefined,
    pixelRatio: k, style: { margin: "0" } };
  const zoomed = { ...opts, style: { zoom: String(k), width: MH_STORY.w + "px", height: MH_STORY.h + "px", margin: "0" } };
  const plans = mhIsWebKit() ? [[opts, 3], [zoomed, 2], [legacy, 3]] : [[opts, 2], [legacy, 2]];
  let canvas = null, used = "";
  for (const [o, tries] of plans) {
    for (let t = 0; t < tries; t++) {
      try { canvas = await h.toCanvas(node, o); } catch (e) { canvas = canvas || null; continue; }
      // WebKit: never trust the first pass of a plan, whatever it looks like
      if ((t > (mhIsWebKit() && o === opts ? 1 : 0) || !mhIsWebKit()) && mhLooksDrawn(canvas)) { used = o === opts ? "full" : o === zoomed ? "zoom" : "legacy"; break; }
      await new Promise(r => setTimeout(r, 250));
    }
    if (used) break;
  }
  if (!canvas) throw new Error("export failed");
  window.__mhExportDrawn = mhLooksDrawn(canvas);
  window.__mhExportPlan = used || "none";
  try {        // tell the server how it went, so a blank card on a phone is seen without a screenshot
    navigator.sendBeacon && navigator.sendBeacon("/api/client-log", new Blob([JSON.stringify({ kind: "export",
      plan: window.__mhExportPlan, drawn: window.__mhExportDrawn, ua: navigator.userAgent,
      w: canvas.width, h: canvas.height, page: location.hash })], { type: "application/json" }));
  } catch (e) {}
  return new Promise(r => canvas.toBlob(r, "image/png"));
}

// TWO TAPS, NOT ONE. Building the picture takes seconds on a phone, and an
// iPhone only lets a page open the share menu straight after a tap — by the
// time the image was ready the tap had expired and the share was refused or
// sent without its file. The first tap builds the picture and SHOWS it (so a
// blank one is seen before it is posted); "Post it" opens the share menu at
// once, inside its own tap. "Save image" downloads it for posting from Photos.
function MhShareReady({ ready, onClose }) {
  const [msg, setMsg] = React.useState("");
  if (!ready) return null;
  const post = () => {
    setMsg("");
    mhShareOut(ready.blob, ready.filename, ready.text)
      .then(r => { if (r === "saved") setMsg("Saved — post it from your photos."); })
      .catch(e => { if (!e || e.name !== "AbortError") setMsg("Sharing was blocked — tap Save image and post it from your photos."); });
  };
  const save = () => { const a = document.createElement("a"); a.href = ready.url; a.download = ready.filename; a.click(); setMsg("Saved — post it from your photos."); };
  return (
    <div className="mh-shareready" role="dialog" aria-label="Your image is ready">
      <div className="mh-split"><MhLabel tone="peach">Ready to post</MhLabel>
        <button type="button" className="mh-close mn-serif" onClick={onClose}>back</button></div>
      <img className="mh-shareready-img" src={ready.url} alt="The image that will be posted" />
      {msg && <MhSerif size={14} style={{ textAlign: "center" }}>{msg}</MhSerif>}
      <div className="mh-momentfoot" style={{ padding: "4px 0 18px" }}>
        <MhButton live onClick={post}>Post it</MhButton>
        <button type="button" className="mn-btn mn-btn-ghost" onClick={save}>Save image</button>
      </div>
    </div>
  );
}

// ── the share sheet ───────────────────────────────────────────────────────
const MH_SCORE_PILLS = [["on", "Show score"], ["off", "No score"]];
// dots are the normal look; the plain photo is the sharer's choice (owner, 2 Jan 2027)
const MH_PHOTO_PILLS = [["dots", "With dots"], ["plain", "No dots"]];
const MH_SHARES = [["card", "My card"], ["poster", "Campaign poster"], ["contenders", "Contenders"]];
function MhShareSheet({ D, go, what = "card", id }) {
  const isRank = what === "loot" && /\.r-/.test(String(id || ""));
  // before night one, "My card" is the I'M IN card: the crew card is all zeros then
  const pre = !!D.preseason;
  const base = pre ? [["card", "I'm in"], ...MH_SHARES.slice(1)] : MH_SHARES;
  const shares = what === "loot" ? [["loot", isRank ? "Rank card" : "Knockout card"], ...base] : base;
  const [k, setK] = React.useState(shares.some(s => s[0] === what) ? what : "card");
  const [busy, setBusy] = React.useState(false), [err, setErr] = React.useState("");
  const ref = React.useRef(null);
  const name = { loot: isRank ? "rank-card" : "knockout-card", card: pre ? "im-in" : "my-card", poster: "campaign-poster", contenders: "contenders" }[k];
  const me = [...(D.players || []), ...(D.roster || [])].find(p => p.id === (id ? String(id).split(".")[0] : D.meId));
  const handle = (MH.instagram || "").trim(), first = (MH.nights || [])[0];
  const caption = { loot: `My ${MH.name || "Muscat Heist"} ${isRank ? "rank" : "knockout"} card.`, card: pre ? `I'm in for ${MH.name || "Muscat Heist"} — night one ${first ? mhDay(first) : ""}, ${MH.venue || "Al Hail North"}.${handle ? " " + handle : ""} ${(MH.stories || {}).url || MH.host || ""}`.trim()
      : me ? `${me.name} · #${me.rank} on Most Wanted · ${me.points} pts.${handle ? " " + handle : ""}` : `${MH.name || "Muscat Heist"}.`,
    poster: `${MH.name || "Muscat Heist"} — nine nights at ${MH.venue || "Al Hail North"}.`, contenders: `${MH.name || "Muscat Heist"} — the contenders.` }[k];
  const [ready, setReady] = React.useState(null);
  // the score is the sharer's choice (owner, 2 Dec: "what if I don't wanna show the score")
  const [score, setScore] = React.useState("on");
  const [look, setLook] = React.useState("dots"), [dotted, setDotted] = React.useState(false);
  // offered only when the card on show really carries a dotted picture
  React.useEffect(() => { setDotted(!!(ref.current && ref.current.querySelector('img[src*="/studio/"]'))); });
  const run = async () => {
    setBusy(true); setErr("");
    try {
      const blob = await mhExportStory(ref.current.firstChild);
      window.__mhLastExport = blob;                       // for the harness
      setReady({ blob, url: URL.createObjectURL(blob), filename: `muscat-heist-${name}.png`, text: caption });
    } catch (e) { setErr("Couldn't make the image. Try again."); }
    setBusy(false);
  };
  return (
    <div className="mh-page">
      <main className="mh-body" data-bare="" style={{ padding: "56px 20px 0", display: "flex", flexDirection: "column", minHeight: "100dvh" }}>
        <div className="mh-split">
          <MhLabel>Share</MhLabel>
          <button type="button" className="mh-close mn-serif" onClick={() => go("back")}>close ✕</button>
        </div>
        <div style={{ marginTop: 10 }}><MhPills label="What to share" items={shares} value={k} onChange={setK} /></div>
        {k === "loot" && !isRank && <div style={{ marginTop: 8 }}><MhPills label="Score" items={MH_SCORE_PILLS} value={score} onChange={setScore} /></div>}
        {dotted && <div style={{ marginTop: 8 }}><MhPills label="Picture" items={MH_PHOTO_PILLS} value={look} onChange={setLook} /></div>}
        <div className="mh-sharepreview">
          <div ref={ref} className="mh-sharescale"><MhPlainPhoto.Provider value={look === "plain"}>
            {k === "loot" ? <MhStoryLoot D={D} id={id} noScore={score === "off"} /> : k === "card" ? (pre ? <MhStoryWanted D={D} id={id ? id.split(".")[0] : D.meId} /> : <MhStoryCard D={D} id={id && id.split(".")[0]} />) : k === "poster" ? <MhStoryPoster D={D} /> : <MhStoryContenders D={D} />}
          </MhPlainPhoto.Provider></div>
        </div>
        <MhLabel style={{ textAlign: "center" }}>1080 × 1920 · Instagram story</MhLabel>
        {err && <MhSerif size={14} tone="coral" style={{ textAlign: "center" }}>{err}</MhSerif>}
        <div className="mh-momentfoot" style={{ padding: "12px 0 26px" }}>
          <MhButton live onClick={run} disabled={busy}>{busy ? "Making the image…" : "Share image"}</MhButton>
          {typeof MhWhatsApp === "function" && <MhWhatsApp text={caption} label="Send the link on WhatsApp" />}
        </div>
        <MhShareReady ready={ready} onClose={() => setReady(null)} />
      </main>
    </div>
  );
}
