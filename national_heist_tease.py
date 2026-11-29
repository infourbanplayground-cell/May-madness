"""The Muscat Heist tease, on National's final night (owner, 29 Nov 2026:
"can we do a tease in tomorrow's session for heist" — the big screen and a
banner in the app).

Two pieces, spliced into the BUILT National page as the last step:

  1. THE WALL (`?tv=`) gains a third slide, NEXT UP · MUSCAT HEIST, in its
     groups -> teams rotation. Once the night on the wall is completed (the
     final has been played) the wall leads with Heist instead: the tables are
     settled and the next thing anybody can do is sign up. `?tv=heist` holds it.
  2. HOME gets a NEXT UP card above the highlights link, which opens
     heist.urbanpadel.om in a new tab (a scorer mid-night must not lose the page).

Every figure is read from heist-season.json — the dates, the time, the venue,
the double nights and the pool (derived: voucher x 2 x nights + season prizes,
the same expression build-heist-app.py asserts) — so the tease cannot advertise
what the Heist app contradicts. The pictures are the Heist site's own files,
fetched from heist.urbanpadel.om; the QR is a committed SVG
(brand/heist/qr-heist.svg) so a container without a QR library still builds.
"""
import base64
import json
import os
from datetime import date

ROOT = os.path.dirname(os.path.abspath(__file__))
H = json.load(open(os.path.join(ROOT, "heist-season.json")))
HOST = "https://" + H["host"]
POOL = H["voucher"] * 2 * H["sessions"] + sum(H["seasonPrizes"])
D0, D1 = date.fromisoformat(H["nights"][0]), date.fromisoformat(H["nights"][-1])
DAY = lambda d: d.strftime("%a %-d %b").upper()
DATES = f"{DAY(D0)} → {DAY(D1)}"
NIGHTS = len(H["nights"])
WORDS = {9: "NINE", 8: "EIGHT", 10: "TEN"}
NIGHTS_W = WORDS.get(NIGHTS, str(NIGHTS))
WHEN = f"MON & WED · {H['time']} · {H['venue'].upper()}"
DOUBLE = ("THE LAST TWO NIGHTS PAY DOUBLE"
          if H["doubleNights"] == H["nights"][-2:] else
          f"{len(H['doubleNights'])} DOUBLE NIGHTS")
QR = "data:image/svg+xml;base64," + base64.b64encode(
    open(os.path.join(ROOT, "brand/heist/qr-heist.svg"), "rb").read()).decode()
ART = f"{HOST}/assets/art/art-ep08-crew-1200.webp"
LOGO = f"{HOST}/assets/heist-logo.webp"

assert POOL == 412, f"Heist pool derives to {POOL}; heist-season.json moved — check the tease"

WALL_HEIST = '''// ── NEXT UP · MUSCAT HEIST ── the tease on the final night (owner, 29 Nov).
// Every figure is spliced from heist-season.json by national_heist_tease.py.
function WallHeist() {
  const [artOk, setArtOk] = useState(true);
  const t = (sz, extra) => ({ fontFamily: "'Archivo',sans-serif", fontStyle: "italic",
    fontVariationSettings: "'wdth' 112,'wght' 900", fontSize: wu(sz), lineHeight: 1, ...(extra || {}) });
  const k = (sz, extra) => ({ fontFamily: "'Archivo',sans-serif", fontWeight: 800, fontSize: wu(sz),
    letterSpacing: ".22em", ...(extra || {}) });
  return <div data-heist="1" style={{ flex: 1, minHeight: 0, position: "relative", overflow: "hidden",
      background: "#0F1B2B", border: "1px solid rgba(255,45,120,.45)", display: "flex",
      flexDirection: "column", justifyContent: "flex-end", padding: wu(2.4), gap: wu(1.4) }}>
    {artOk && <img src="__ART__" alt="" onError={() => setArtOk(false)}
      style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover",
               objectPosition: "center 40%" }} />}
    <div aria-hidden="true" style={{ position: "absolute", inset: 0,
      background: "linear-gradient(180deg,rgba(15,27,43,.25) 0%,rgba(15,27,43,.55) 38%,rgba(15,27,43,.94) 62%,#0F1B2B 100%)" }} />
    <div style={{ position: "relative", display: "flex", flexDirection: "column", gap: wu(1.2) }}>
      <div style={k(1.3, { color: "#FF9F43" })}>NEXT UP &middot; VOL.10</div>
      <img src="__LOGO__" alt="Muscat Heist" onError={e => { e.currentTarget.style.display = "none"; }}
        style={{ width: wu(34), maxWidth: "70%", height: "auto", display: "block",
                 filter: "drop-shadow(0 6px 14px rgba(0,0,0,.6))" }} />
      <div style={t(6.4, { color: "#F6EAD3" })}>__NIGHTS_W__ NIGHTS</div>
      <div style={{ fontFamily: "'JetBrains Mono',monospace", fontWeight: 700, fontSize: wu(1.9),
          color: "#FFFFFF" }}>__DATES__</div>
      <div style={k(1.25, { color: "#F6EAD3" })}>__WHEN__</div>
      <div style={{ display: "flex", flexWrap: "wrap", gap: wu(1) }}>
        <span style={t(1.9, { background: "#FF2D78", color: "#FFFFFF", padding: `${wu(0.5)} ${wu(1)}` })}>__DOUBLE__</span>
        <span style={t(1.9, { background: "#F6EAD3", color: "#0F1B2B", padding: `${wu(0.5)} ${wu(1)}` })}>__POOL__ OMR IN PRIZES</span>
      </div>
    </div>
    <div style={{ position: "relative", display: "flex", alignItems: "center", gap: wu(1.6),
        paddingTop: wu(1.4), borderTop: "1px solid rgba(246,234,211,.25)" }}>
      <img src="__QR__" alt="QR code for __HOSTNAME__"
        style={{ width: wu(13), height: wu(13), flex: "0 0 auto", background: "#FFFFFF", display: "block" }} />
      <div style={{ minWidth: 0, display: "flex", flexDirection: "column", gap: wu(0.7) }}>
        <div style={t(3.2, { color: "#FFFFFF" })}>SCAN TO SIGN UP</div>
        <div style={k(1.1, { color: "#F6EAD3" })}>BRING A PARTNER &middot; NIGHT ONE __D0__</div>
        <div style={{ fontFamily: "'JetBrains Mono',monospace", fontWeight: 700, fontSize: wu(1.6),
            color: "#FF9F43" }}>__HOSTNAME__</div>
      </div>
    </div>
  </div>;
}

function WallPage('''

HOME_CARD = '''{/* ── NEXT UP · MUSCAT HEIST ── the tease (owner, 29 Nov 2026). Leaves
          the app, so a new tab, like the highlights link below it. Figures
          spliced from heist-season.json by national_heist_tease.py. */}
      <a href="__HOST__" target="_blank" rel="noopener noreferrer" data-heist-tease="1"
         style={{ display: "block", position: "relative", overflow: "hidden", textDecoration: "none",
                  background: "#0F1B2B", border: "1px solid rgba(255,45,120,.5)", minHeight: 44 }}>
        <img src="__ART__" alt="" onError={e => { e.currentTarget.style.display = "none"; }}
          style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover",
                   objectPosition: "center 35%", opacity: .45 }} />
        <div style={{ position: "relative", display: "flex", alignItems: "center", gap: 12, padding: "14px 16px",
                      background: "linear-gradient(90deg,rgba(15,27,43,.96) 0%,rgba(15,27,43,.9) 55%,rgba(15,27,43,.55) 100%)" }}>
          <div style={{ flex: "1 1 auto", minWidth: 0 }}>
            <div style={{ fontFamily: "'Archivo',sans-serif", fontWeight: 800, fontSize: 11,
                          letterSpacing: ".2em", color: "#FFB27A" }}>NEXT UP &middot; VOL.10</div>
            <img src="__LOGO__" alt="Muscat Heist" onError={e => { e.currentTarget.style.display = "none"; }}
              style={{ display: "block", width: 150, height: "auto", margin: "6px 0 4px" }} />
            <div style={{ fontFamily: "'Archivo',sans-serif", fontWeight: 800, fontSize: 13,
                          color: "#F6EAD3", lineHeight: 1.3 }}>__NIGHTS_C__ nights from __D0S__ &middot; the last two double</div>
            <div style={{ fontFamily: "'Archivo',sans-serif", fontWeight: 700, fontSize: 12,
                          color: "#F6EAD3", lineHeight: 1.3 }}>__POOL__ OMR in prizes &middot; bring a partner</div>
          </div>
          <span style={{ flex: "0 0 auto", padding: "10px 14px", minHeight: 44, display: "inline-flex",
                         alignItems: "center", background: "#C8105A", color: "#FFFFFF", borderRadius: 999,
                         fontFamily: "'Archivo',sans-serif", fontWeight: 900, fontSize: 13,
                         letterSpacing: ".06em" }}>SIGN UP &#8599;</span>
        </div>
      </a>
      {/* ── YOUR POINTS, ON VIDEO ──'''


def fill(t):
    return (t.replace("__ART__", ART).replace("__LOGO__", LOGO).replace("__QR__", QR)
             .replace("__NIGHTS_W__", NIGHTS_W).replace("__NIGHTS_C__", NIGHTS_W.capitalize()).replace("__DATES__", DATES).replace("__WHEN__", WHEN)
             .replace("__DOUBLE__", DOUBLE).replace("__POOL__", str(POOL))
             .replace("__HOSTNAME__", H["host"]).replace("__HOST__", HOST)
             .replace("__D0S__", D0.strftime("%a %-d %b")).replace("__D0__", DAY(D0)))


EDITS = [
    # a third slide, and `?tv=heist` to hold it
    ('''  return (v === "groups" || v === "teams") ? v : "cycle";''',
     '''  return (v === "groups" || v === "teams" || v === "heist") ? v : "cycle";'''),
    ('''function WallPage(''', None),   # replaced with WallHeist + WallPage below
    ('''  const [slide, setSlide] = useState(mode === "teams" ? "teams" : "groups");''',
     '''  const [tick, setTick] = useState(0);'''),
    ('''    const t = setInterval(() => setSlide(s => (s === "groups" ? "teams" : "groups")), WALL_CYCLE * 1000);''',
     '''    const t = setInterval(() => setTick(n => n + 1), WALL_CYCLE * 1000);'''),
    # the slide is derived once the night is known: a completed night leads with Heist
    ('''  const session = wallSession(state);
  const groups = session ? getSessionGroups(session) : [];''',
     '''  const session = wallSession(state);
  const seq = !session || session.completed ? ["heist", "groups"] : ["groups", "teams", "heist"];
  const slide = mode === "cycle" ? seq[tick % seq.length] : mode;
  const groups = session ? getSessionGroups(session) : [];'''),
    ('''          VOL.9 &middot; {slide === "groups" ? "GROUP TABLES" : "THE TEAMS"}''',
     '''          VOL.9 &middot; {slide === "groups" ? "GROUP TABLES" : slide === "heist" ? "NEXT UP" : "THE TEAMS"}'''),
    ('''    {!session
      ? <div style={{ flex: 1, display: "grid", placeItems: "center", fontFamily: "'Archivo',sans-serif",
            fontWeight: 800, fontSize: wu(2), letterSpacing: ".16em", color: "#F2D0D3" }}>NO SESSION YET</div>''',
     '''    {slide === "heist" ? <WallHeist />
      : !session
      ? <div style={{ flex: 1, display: "grid", placeItems: "center", fontFamily: "'Archivo',sans-serif",
            fontWeight: 800, fontSize: wu(2), letterSpacing: ".16em", color: "#F2D0D3" }}>NO SESSION YET</div>'''),
    ('''letterSpacing: ".26em", color: "#F7F1E6" }}>{slide === "groups" ? qLabel : "56 NATIONAL SERIES"}</div>''',
     '''letterSpacing: ".26em", color: "#F7F1E6" }}>{slide === "groups" ? qLabel : slide === "heist" ? "MUSCAT HEIST \\u00b7 VOL.10" : "56 NATIONAL SERIES"}</div>'''),
    ('''          {["groups", "teams"].map(s => <span key={s} style={{ width: wu(1.2), height: wu(0.3),
              background: s === slide ? "#F7F1E6" : "rgba(255,255,255,.18)" }} />)}''',
     '''          {seq.map((s, i) => <span key={i} style={{ width: wu(1.2), height: wu(0.3),
              background: i === tick % seq.length ? "#F7F1E6" : "rgba(255,255,255,.18)" }} />)}'''),
    ('''      {/* ── YOUR POINTS, ON VIDEO ──''', None),
]


def heist_tease(s, report):
    for a, b in EDITS:
        assert s.count(a) == 1, f"heist tease: anchor matches {s.count(a)}x: {a[:60]!r}"
        if b is None:
            b = fill(WALL_HEIST) if a.startswith("function WallPage") else fill(HOME_CARD)
        s = s.replace(a, b)
    report(f"heist tease: wall slide + home card ({NIGHTS} nights {DATES}, {POOL} OMR)")
    return s
