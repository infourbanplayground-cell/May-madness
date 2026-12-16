// ── Quality of life (26 Nov 2026, owner: "do all one by one") ─────────────
// Small things players and the organiser feel every night. Nothing here
// scores, saves a result or changes a rule; every figure is read from D, which
// the adapter builds from the inherited engine.
//
//   MhWho         "who are you?" — remembered on this phone (the inherited
//                 saveMe), so ME, the rival and the cards work without a PIN
//   MhYouStrip    Most Wanted's sticky "you · #12" strip that jumps to your row
//   MhLiveMine    Home during a live night: your group place, your next match
//   MhFresh       pull-to-refresh indicator + "updated 12s ago"
//   MhInstall     one-time "add to home screen" hint from the second visit
//   MhHowTo       three cards: points, knockout cards, rep
//   mhHaptic      a 10ms tick where the phone supports it
//   mhTextSize    the bigger-text setting, applied as a class on <html>

const mhStore = {
  get: (k, d) => { try { const v = localStorage.getItem(k); return v == null ? d : v; } catch (e) { return d; } },
  set: (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} },
};
const mhHaptic = (ms = 10) => { try { navigator.vibrate && navigator.vibrate(ms); } catch (e) {} };
const mhNorm = s => (s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^a-z0-9؀-ۿ ]/g, " ").replace(/\s+/g, " ").trim();

// bigger text: one class on <html>, read once at boot so the first paint is right
const mhTextSize = {
  on: () => mhStore.get("mh-bigtext", "") === "1",
  apply: on => { try { document.documentElement.classList.toggle("mh-bigtext", !!on); } catch (e) {} },
  set: on => { mhStore.set("mh-bigtext", on ? "1" : ""); mhTextSize.apply(on); },
};
mhTextSize.apply(mhTextSize.on());

// ── who are you? ─────────────────────────────────────────────────────────
// Players who have played come first (that is who opens the app on a night),
// then everyone else on the roster. Search looks at everybody, always: the
// person searching is very often the one who has not played yet.
function MhWho({ D, go }) {
  // REBUILT 2 Dec 2026 (owner: "pick yourself should be easier and more
  // intuitive"). It opened on an EMPTY list before night one (it showed only
  // players with season points), with small rows and no way back from a
  // mis-tap. Now: one big search box, tonight's players and the best-known
  // names already listed, any word of the name matches from its start, big
  // faces, and a tap asks "Is this you?" with the photo before it saves.
  const [q, setQ] = React.useState("");
  const [sel, setSel] = React.useState(null);
  const n = mhNorm(q);
  const seen = new Set();
  const all = [...(D.players || []), ...(D.roster || [])].filter(p => p && !seen.has(p.id) && seen.add(p.id));
  const byId = Object.fromEntries(all.map(p => [p.id, p]));
  const night = D.sessions.find(s => s.state === "live") || D.sessions.find(s => s.state !== "done");
  const N = night && D.nights && D.nights[night.no];
  const tonightIds = new Set(((N && N.teams) || []).flatMap(t => (t.players || []).filter(Boolean).map(p => p.id)));
  const score = p => (p.points || 0) * 10 + (p.allTime || 0);
  const match = p => { const w = mhNorm(p.name); return w.startsWith(n) || w.split(" ").some(x => x.startsWith(n)) || (n.length > 2 && w.includes(n)); };
  const ordered = all.slice().sort((a, b) => score(b) - score(a) || a.name.localeCompare(b.name));
  const tonight = n ? [] : ordered.filter(p => tonightIds.has(p.id));
  const rest = n ? ordered.filter(match).slice(0, 60) : ordered.filter(p => !tonightIds.has(p.id) && score(p) > 0).slice(0, 30);
  const pick = id => { mhHaptic(); D.setMe && D.setMe(id); mhStore.set("mh-who-asked", "1"); go("home"); };
  const row = p => (
    <button type="button" key={p.id} className="mh-tap mh-whorow2" onClick={() => { mhHaptic(); setSel(p.id); }} data-me={p.id === D.meId ? "" : undefined}>
      <MhAvatar player={{ name: p.name, photo: p.photo, photoPos: p.pos }} size={48} />
      <span className="mh-whoname">{p.name}{p.id === D.meId && <span className="mn-serif"> you</span>}</span>
      <span className="mh-whoarrow" aria-hidden="true">›</span>
    </button>
  );
  const S = sel && byId[sel];
  if (S) return (
    <MhPage D={D} tab="me" onTab={go}>
      <div className="mh-col mh-whoconfirm">
        <MhTitle title="IS THIS YOU?" />
        <div className="mh-whopic"><MhArt src={S.photo} pos={S.pos || "center 0%"} name={S.name} /></div>
        <MhDisplay size={30} style={{ textAlign: "center", lineHeight: 1 }}>{S.name}</MhDisplay>
        {(S.allTime || 0) > 0 && <MhSerif size={14} style={{ textAlign: "center" }}>{S.allTime} all-time points</MhSerif>}
        <MhButton live onClick={() => pick(S.id)}>Yes, that's me</MhButton>
        <MhButton kind="ghost" onClick={() => setSel(null)}>No, go back</MhButton>
      </div>
    </MhPage>
  );
  return (
    <MhPage D={D} tab="me" onTab={go}>
      <div className="mh-col">
        <MhTitle title="WHO ARE YOU?" />
        <MhSerif size={15}>Find your name and tap it. This phone remembers you: your rank, your rival, your cards.</MhSerif>
        <input className="mh-search mh-whosearch" type="search" placeholder="Type your name…" value={q} autoFocus
          autoComplete="off" autoCorrect="off" autoCapitalize="words" spellCheck={false}
          onChange={e => setQ(e.target.value)} aria-label="Type your name" />
        {tonight.length > 0 && <MhLabel tone="peach">Playing {night.state === "live" ? "tonight" : night.code}</MhLabel>}
        {tonight.length > 0 && <div className="mh-wholist">{tonight.map(row)}</div>}
        {rest.length > 0 && <MhLabel tone="peach">{n ? `${rest.length === 60 ? "60+" : rest.length} match${rest.length === 1 ? "" : "es"}` : "Or pick from the crew"}</MhLabel>}
        {rest.length > 0 && <div className="mh-wholist">{rest.map(row)}</div>}
        {n && !rest.length && <MhSerif size={14}>Nobody called "{q}". Try your first name only, or ask the organiser to add you.</MhSerif>}
        {!n && <MhSerif size={13}>Not listed? Type your name above — everyone who has ever signed up is in there.</MhSerif>}
        <div className="mh-split" style={{ marginTop: 8 }}>
          {D.meId && D.clearMe && <MhButton kind="ghost" onClick={() => { D.clearMe(); go("home"); }}>Forget me on this phone</MhButton>}
          <MhButton kind="ghost" onClick={() => { mhStore.set("mh-who-asked", "1"); go("home"); }}>Just looking</MhButton>
        </div>
      </div>
    </MhPage>
  );
}

// ── Most Wanted: your own row, one tap away ───────────────────────────────
function MhYouStrip({ D, me, go }) {
  if (!me) return D.setMe ? (
    <button type="button" className="mh-youstrip mh-tap" onClick={() => go("who")}>
      <span className="mh-youlab">Find yourself</span><span className="mh-youarrow">Pick your name ›</span>
    </button>) : null;
  const jump = () => {
    mhHaptic();
    const el = document.getElementById("w-" + me.id);
    if (!el) return;
    el.scrollIntoView({ behavior: "smooth", block: "center" });
    el.classList.remove("mh-flash"); void el.offsetWidth; el.classList.add("mh-flash");
  };
  return (
    <button type="button" className="mh-youstrip mh-tap" onClick={jump} aria-label={`Jump to your row, rank ${me.rank}`}>
      <span className="mh-youlab">You</span>
      <span className="mn-display mh-yourank">#{me.rank}</span>
      <span className="mh-youname">{mhFirst ? mhFirst(me.name) : me.name}</span>
      <span className="mh-youpts">{me.points} pts</span>
      <span className="mh-youarrow">Show ›</span>
    </button>
  );
}

// ── Home during a live night: where am I ─────────────────────────────────
function MhLiveMine({ D, live, go }) {
  const N = live && D.nights && D.nights[live.no];
  if (!N || !D.meId || !N.groups) return null;
  let mine = null, grp = null;
  for (const [g, G] of Object.entries(N.groups)) {
    const row = G.standings.find(r => (r.players || []).some(p => p.id === D.meId));
    if (row) { mine = row; grp = [g, G]; break; }
  }
  if (!mine) return null;
  const [g, G] = grp;
  const myMatch = m => [m.ta, m.tb].some(t => t && t.id === mine.id);
  const ms = G.matches.filter(myMatch);
  const onCourt = ms.find(m => m.state === "live");
  const nextM = ms.find(m => m.state === "next");
  const left = ms.filter(m => m.state !== "final").length;
  const vs = m => (m.ta && m.ta.id === mine.id ? m.b : m.a);
  // the knockout, once it is drawn: is this pair in it, and against whom
  const K = N.knockout, koM = K && [...(K.qf || []), ...(K.sf || []), K.final].filter(Boolean)
    .find(m => !m.winner && [m.ta, m.tb].some(t => t && t.id === mine.id));
  return (
    <button type="button" className="mn-glass mh-tap mh-livemine" data-accent="coral" onClick={() => go("session", live.no)}>
      <MhLabel tone="coral">Your night · Group {g}</MhLabel>
      <div className="mh-split" style={{ marginTop: 4 }}>
        <div style={{ minWidth: 0 }}>
          <MhDisplay size={24}>{mine.pos}{["", "st", "nd", "rd"][mine.pos] || "th"} in the group</MhDisplay>
          <MhSerif size={14}>{mine.w} won · {mine.pts} pts · GD {mine.gd > 0 ? "+" : ""}{mine.gd}{mine.q ? " · in a qualifying place" : ""}</MhSerif>
        </div>
      </div>
      <div className="mh-livenext">
        {koM ? <><b>{koM.round === "final" ? "FINAL" : koM.round.toUpperCase()}</b> v {koM.ta && koM.ta.id === mine.id ? koM.b : koM.a}</>
          : onCourt ? <><b>ON COURT</b> v {vs(onCourt)}{onCourt.score ? ` · ${onCourt.score}` : ""}</>
          : nextM ? <><b>NEXT</b> v {vs(nextM)}{nextM.court ? ` · Court ${nextM.court}` : ""}</>
          : left === 0 ? <><b>GROUP DONE</b> {mine.q ? "· waiting on the draw" : ""}</> : null}
      </div>
    </button>
  );
}

// ── is this live? pull to refresh, and how fresh the numbers are ─────────
function MhFresh({ pullY, lastSync, sync, onRefresh }) {
  const [, tick] = React.useState(0);
  React.useEffect(() => { const t = setInterval(() => tick(x => x + 1), 10000); return () => clearInterval(t); }, []);
  const ago = lastSync ? Math.max(0, Math.round((Date.now() - lastSync) / 1000)) : null;
  const txt = sync === "syncing" ? "Updating…" : ago == null ? "" : ago < 15 ? "Updated just now" : ago < 90 ? `Updated ${ago}s ago` : `Updated ${Math.round(ago / 60)} min ago`;
  return (
    <>
      {pullY > 0 && <div className="mh-pull" style={{ height: pullY }} aria-hidden="true">
        <span style={{ opacity: Math.min(1, pullY / 64) }}>{pullY >= 64 ? "Release to refresh" : "Pull to refresh"}</span></div>}
      {txt && <button type="button" className="mh-fresh" onClick={() => { mhHaptic(); onRefresh && onRefresh(); }} aria-label="Refresh now">{txt} · ↻</button>}
    </>
  );
}

// ── add to home screen, once, from the second visit ──────────────────────
let mhInstallEvt = null;
try { addEventListener("beforeinstallprompt", e => { e.preventDefault(); mhInstallEvt = e; }); } catch (e) {}
(() => { const v = +mhStore.get("mh-visits", "0") || 0; mhStore.set("mh-visits", String(v + 1)); })();
function MhInstall() {
  const standalone = (() => { try { return matchMedia("(display-mode: standalone)").matches || navigator.standalone; } catch (e) { return false; } })();
  const [gone, setGone] = React.useState(() => standalone || mhStore.get("mh-install-done", "") === "1" || (+mhStore.get("mh-visits", "0") || 0) < 2);
  if (gone) return null;
  const ios = /iphone|ipad|ipod/i.test(navigator.userAgent || "");
  const close = () => { mhStore.set("mh-install-done", "1"); setGone(true); };
  const add = async () => { if (mhInstallEvt) { mhInstallEvt.prompt(); try { await mhInstallEvt.userChoice; } catch (e) {} } close(); };
  return (
    <div className="mn-glass mh-install">
      <div style={{ minWidth: 0 }}>
        <MhLabel tone="peach">Keep it one tap away</MhLabel>
        <MhSerif size={14}>{ios ? "Tap Share, then “Add to Home Screen”." : mhInstallEvt ? "Add Muscat Heist to your home screen." : "Open your browser menu and choose “Add to Home screen”."}</MhSerif>
      </div>
      <div className="mh-installbtns">
        {!ios && mhInstallEvt && <MhButton onClick={add}>Add</MhButton>}
        <button type="button" className="mh-x" onClick={close} aria-label="Dismiss">✕</button>
      </div>
    </div>
  );
}

// ── how it works ─────────────────────────────────────────────────────────
function MhHowTo({ D, go }) {
  const [i, setI] = React.useState(0);
  const per = (MH_REPS || []).slice().reverse();
  const cards = [
    { k: "The nights", t: `${(D.sessions || []).length || 9} nights. Points every one.`, b: [
      "Bring a partner. Groups first, then the top teams play a knockout.",
      "Every match you win scores; losing close still scores something.",
      "Check in on the kiosk by 6 PM: +2 season points, every night.",
      `${(MH.doubleNights || []).length ? "The last two nights pay double." : ""}`] },
    { k: "Knockout cards", t: "Reach the knockout, get dealt a card.", b: [
      "THE JOB for a quarter-final, INSIDE MAN for a semi, GETAWAY for the final, THE SCORE for the champions.",
      "You keep your best card each night. Nine nights, nine slots in your album." ] },
    { k: "Rep", t: "Your rep grows with every night you play.", b: [
      per.map(r => `${r.label}: ${r.perNight} a night`).join(" · "),
      "Rep never drops. Your rival is whoever sits just above you on Most Wanted." ] },
  ];
  const c = cards[i], last = i === cards.length - 1;
  const done = () => { mhStore.set("mh-howto-seen", "1"); go("home"); };
  return (
    <MhPage D={D} tab="home" onTab={go}>
      <div className="mh-col mh-howto">
        <MhLabel tone="peach">How it works · {i + 1} of {cards.length}</MhLabel>
        <MhDisplay size={30} style={{ lineHeight: 1.02 }}>{c.k}</MhDisplay>
        <MhGlass>
          <MhDisplay size={20} style={{ lineHeight: 1.08 }}>{c.t}</MhDisplay>
          {c.b.filter(Boolean).map((x, k) => <MhSerif key={k} size={15} style={{ marginTop: 8 }}>{x}</MhSerif>)}
        </MhGlass>
        <div className="mh-dots" aria-hidden="true">{cards.map((_, k) => <i key={k} data-on={k === i ? "" : undefined} />)}</div>
        <div className="mh-split">
          <MhButton kind="ghost" onClick={done}>Skip</MhButton>
          <MhButton onClick={() => last ? done() : setI(i + 1)}>{last ? "Got it" : "Next ›"}</MhButton>
        </div>
      </div>
    </MhPage>
  );
}

// ── settings on ME: bigger text, change who you are, how it works ────────
function MhSettings({ D, go }) {
  const [big, setBig] = React.useState(mhTextSize.on());
  return (
    <MhGlass>
      <MhLabel tone="peach">This phone</MhLabel>
      <div className="mh-setrows">
        <button type="button" className="mh-setrow mh-tap" aria-pressed={big} onClick={() => { mhHaptic(); setBig(!big); mhTextSize.set(!big); }}>
          <span>Bigger text</span><span className="mh-toggle" data-on={big ? "" : undefined} />
        </button>
        {D.setMe && <button type="button" className="mh-setrow mh-tap" onClick={() => go("who")}><span>{D.meId ? "Not you? Change player" : "Pick your name"}</span><span>›</span></button>}
        <button type="button" className="mh-setrow mh-tap" onClick={() => go("howto")}><span>How it works</span><span>›</span></button>
      </div>
    </MhGlass>
  );
}

// ── THE BIG SCREEN, HIDDEN at the foot of Home (owner, 2 Dec 2026) ───────
// The faint sign-off line under everything; five taps reveal the kiosk and
// the wall. &lite=0 asks for the full animated wall — iPhone/iPad otherwise
// get the still "lite" version.
function MhSecretScreens() {
  const [taps, setTaps] = React.useState(0);
  const open = q => { mhHaptic(); window.location.href = "/?" + q; };
  return (
    <div className="mh-secret">
      <button type="button" className="mh-secret-line" onClick={() => setTaps(n => n + 1)}
        style={{ all: "unset", display: "block", textAlign: "center", padding: "14px 0 4px", fontSize: 11, letterSpacing: ".14em",
                 textTransform: "uppercase", color: "rgba(246,234,211,.32)", cursor: "default", WebkitTapHighlightColor: "transparent" }}>
        Urban Playground · Vol.10
      </button>
      {taps >= 5 && (
        <div className="mh-setrows" data-bigscreen="">
          <button type="button" className="mh-setrow mh-tap" onClick={() => open("kiosk&lite=0")}><span>Big screen · kiosk (touch, animated)</span><span>›</span></button>
          <button type="button" className="mh-setrow mh-tap" onClick={() => open("tv=1&lite=0")}><span>Big screen · wall (display only)</span><span>›</span></button>
        </div>
      )}
    </div>
  );
}

// ── sharing: the image AND a line of text, then WhatsApp as one tap ──────
// navigator.share with a file opens the phone's own sheet, where WhatsApp is
// one tap; the caption rides along where the platform keeps it. With no file
// share (desktop) the image downloads. The WhatsApp button sends the LINK, whose
// preview is the season's own og-card — the fastest thing to post in a group.
const mhLink = () => "https://" + (MH.host || "heist.urbanpadel.om");
async function mhShareOut(blob, filename, text) {
  const file = new File([blob], filename, { type: "image/png" });
  const msg = text ? `${text}\n${mhLink()}` : mhLink();
  if (navigator.canShare && navigator.canShare({ files: [file], text: msg })) { await navigator.share({ files: [file], text: msg }); return "shared"; }
  if (navigator.canShare && navigator.canShare({ files: [file] })) { await navigator.share({ files: [file] }); return "shared"; }
  const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = filename; a.click();
  return "saved";
}
function MhWhatsApp({ text, label = "Send on WhatsApp" }) {
  const href = "https://wa.me/?text=" + encodeURIComponent((text ? text + "\n" : "") + mhLink());
  return <a className="mn-btn mn-btn-ghost mh-wa" href={href} target="_blank" rel="noopener" onClick={() => mhHaptic()}>{label}</a>;
}

// ── the organiser: the next matches to start, one tap from scoring ───────
function MhUpNext({ s, N, go }) {
  const all = Object.entries(N.groups || {}).flatMap(([g, G]) => G.matches.map((m, i) => ({ ...m, g, i })));
  const on = all.filter(m => m.state === "live"), nx = all.filter(m => m.state === "next");
  const q = [...on, ...nx].slice(0, 3);
  if (!q.length) return null;
  return (
    <MhGlass style={{ padding: "10px 14px" }}>
      <MhLabel tone="peach">Scorer · up next</MhLabel>
      {q.map((m, k) => (
        <button type="button" key={m.id || k} className="mh-upnext mh-tap" onClick={() => { mhHaptic(); go("live", `${s.no}/${m.id || m.g + m.i}`); }}>
          <span className="mh-upnexttag">{m.state === "live" ? "On court" : k === on.length ? "Next" : "Then"}</span>
          <span className="mh-upnextname">{m.a} <i>v</i> {m.b}</span>
          <span className="mh-upnextg">{m.court ? `C${m.court}` : `Gr ${m.g}`} ›</span>
        </button>
      ))}
    </MhGlass>
  );
}

// ── check-in: who has arrived, before the draw goes up ───────────────────
// Stored on the night as checkIn {playerId: time}. Nothing reads it to score;
// it is the organiser's list on the night, and the count says how many pairs
// are complete.
function MhCheckIn({ D, s, N }) {
  const here = (D.checkedIn && D.checkedIn[s.no]) || {};
  const teams = N.teams || [];
  const both = teams.filter(t => (t.players || []).every(p => here[p.id])).length;
  return (
    <div className="mh-col" style={{ gap: 8 }}>
      <MhGlass style={{ padding: "10px 14px" }}>
        <div className="mh-split"><MhLabel tone="peach">Check-in</MhLabel><MhLabel>{both}/{teams.length} pairs here</MhLabel></div>
        <div className="mh-progress"><div style={{ width: (teams.length ? both / teams.length * 100 : 0) + "%" }} /></div>
        <MhSerif size={13} style={{ marginTop: 6 }}>Tap a name when they arrive. Swapping a partner or adding a walk-in is in Organiser.</MhSerif>
      </MhGlass>
      {teams.map(t => (
        <div key={t.id} className="mh-cirow" data-done={(t.players || []).every(p => here[p.id]) ? "" : undefined}>
          {(t.players || []).map(p => (
            <button type="button" key={p.id} className="mh-ciname" aria-pressed={!!here[p.id]}
              onClick={() => { mhHaptic(); D.checkIn(s.sid, p.id, !here[p.id]); }}>
              <MhAvatar player={p} size={30} /><span>{p.name}</span><b aria-hidden="true">{here[p.id] ? "✓" : ""}</b>
            </button>
          ))}
        </div>
      ))}
    </div>
  );
}

// HOME ON A NIGHT (16 Dec 2026): the +2 early bonus, said where everybody looks.
// Before six: the countdown (or "you're in early" once checked in); after six,
// for somebody playing tonight who missed it, a nudge for next time.
function MhEarlyHome({ D }) {
  const e = D && D.early; const [, tick] = React.useState(0);
  React.useEffect(() => { const t = setInterval(() => tick(x => x + 1), 30000); return () => clearInterval(t); }, []);
  if (!e) return null;
  const left = e.cut - Date.now(), early = e.at && +e.at <= e.cut;
  if (left <= 0 && !e.mine) return null;
  const mm = Math.max(0, Math.floor(left / 60e3));
  const txt = early ? ["You're in early", "+2 season points tonight ✓"]
    : left > 0 ? ["Early arrival · +2", `Check in on the kiosk by 6 PM · ${mm >= 60 ? Math.floor(mm / 60) + "h " + String(mm % 60).padStart(2, "0") + "m" : mm + " min"} left`]
    : ["Missed the +2 tonight", "Be checked in on the kiosk by 6 PM next time"];
  return (
    <div className="mh-early" data-ok={early ? "" : undefined} data-miss={!early && left <= 0 ? "" : undefined}>
      <b className="mn-display">+2</b>
      <div><strong>{txt[0]}</strong><span>{txt[1]}</span></div>
    </div>
  );
}
