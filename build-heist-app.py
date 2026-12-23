#!/usr/bin/env python3
"""Muscat Heist (Vol.10) — the app, generated from 56 National Series (Vol.9).

    python3 build-heist-app.py && bash ops/deploy-heist.sh

The same inheritance every volume since July has used, with one difference:
the screens players see are NOT patched Vol.9 screens. They are the Heist
modules (brand/heist/heist-*.jsx), built phase by phase against the design
handoff, fed by heist-adapter.jsx from the INHERITED ENGINE. So:

  * scoring, saving, sign-in, the recovery banner, the draw, the bracket and
    every organiser sheet are Vol.9's, untouched — the code that has run nine
    volumes of nights;
  * App() renders HeistShell instead of the Vol.9 tabs; the organiser reaches
    the inherited tools through the ORGANISER chip (?classic), and a night's
    full editor opens over the Heist screens;
  * the season comes from heist-season.json and nothing else.

Every substitution is asserted: a string that stops matching fails the build
rather than shipping a half-Heist app.
"""
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "national-index.html")
DST = os.path.join(HERE, "heist-index.html")
H = os.path.join(HERE, "brand", "heist")
season = json.load(open(os.path.join(HERE, "heist-season.json"), encoding="utf-8"))
read = lambda n: open(os.path.join(H, n), encoding="utf-8").read()
MODULES = ["heist-components.jsx", "heist-screens.jsx", "heist-night.jsx", "heist-moments.jsx",
           "heist-stories.jsx", "heist-loot.jsx", "heist-night-share.jsx", "heist-qol.jsx", "heist-wall.jsx", "heist-kiosk.jsx", "heist-adapter.jsx"]


# FIVE GROUPS OF FOUR (owner, 7 Dec 2026). Ten qualify: the five winners and
# the best runner-up go straight to the quarter-finals; the other four
# runners-up play two PLAY-OFFS (2nd v 5th best, 3rd v 4th), stored as the
# inherited r16 round, whose winners the inherited effect moves into the
# quarter-final slot that names them (r16Slot). The play-offs score no season
# points: calcPlayerStats counts qf / sf / final only.
#   QF1 W1 v play-off winner   QF2 W4 v W5      (SF1 = QF1 v QF2)
#   QF3 W3 v best runner-up    QF4 W2 v play-off winner   (SF2 = QF3 v QF4)
# so the top two winners are in opposite halves, and QF2/QF3 can be played
# while the play-offs are on (four courts).
FIVE_GROUP_SEED = """    if (N === 5) {
      const tier = rank => standings.map((s, gi) => s[rank]?.team?.id ? { id: s[rank].team.id, group: groups[gi], seed: groups[gi] + (rank + 1),
        wins: s[rank].wins, gd: s[rank].gd || 0, gf: s[rank].gf || 0 } : null);
      const W = tier(0), R = tier(1);
      if (W.some(x => !x) || R.some(x => !x)) { if (!silent) alert("Need the top 2 in every group first"); return; }
      const d = mhFiveGroupDraw(W, R);
      const r16 = d.po.map((pr, i) => ({ id: uid("r16"), slot: i + 1, team1Id: pr[0].id, s1: pr[0].seed, team2Id: pr[1].id, s2: pr[1].seed, winner: null }));
      const qf = d.qf.map(([a, b], i) => ({ id: uid("qf"), slot: i + 1, team1Id: a.id, s1: a.seed,
        ...(b.po ? { team2Id: `R16_TBD_${b.po}`, s2: `PO${b.po}`, r16Slot: b.po } : { team2Id: b.id, s2: b.seed }), winner: null }));
      applyBracket({ r16, qf, sf: [], final: null });
      return;
    }
"""
# THE FIVE-GROUP DRAW, top level so a harness can throw every table at it.
# No play-off and no quarter-final may be a rematch of a group match (owner,
# 7 Dec 2026). A play-off is two runners-up, always from different groups. A
# quarter-final against a play-off winner must hold neither team in that
# play-off from the winner's own group, since either can come through. Every
# arrangement is tried; the cheapest wins: the seeded play-offs (2v5, 3v4)
# first, the top two winners in opposite halves, then each winner as close to
# the seeded slot (QF1 W1 v PO, QF2 W4 v W5, QF3 W3 v best runner-up, QF4 W2
# v PO) as the rule allows. One always exists: give QF1 a mate of the OTHER
# play-off, QF4 likewise, and QF3 anyone but the best runner-up's own winner.
FIVE_GROUP_DRAW = """
function mhFiveGroupDraw(W0, R0) {
  const W = W0.slice().sort(compareThirds), R = R0.slice().sort(compareThirds);
  const direct = R[0], rest = R.slice(1);
  const pairings = [[[0, 3], [1, 2]], [[0, 2], [1, 3]], [[0, 1], [2, 3]]];
  const perms = a => a.length < 2 ? [a] : a.flatMap((x, i) => perms([...a.slice(0, i), ...a.slice(i + 1)]).map(p => [x, ...p]));
  const want = [0, 3, 4, 2, 1];                     // QF1 a, QF2 b c, QF3 d, QF4 e  (indexes into W)
  let best = null;
  pairings.forEach((pg, pi) => {
    const po = pg.map(([x, y]) => [rest[x], rest[y]]);
    [[0, 1], [1, 0]].forEach(([pa, pe]) => perms([0, 1, 2, 3, 4]).forEach(o => {
      const [a, b, c, d, e] = o.map(k => W[k]);
      const meets = (w, pr) => pr.some(x => x.group === w.group);
      if (meets(a, po[pa]) || meets(e, po[pe]) || d.group === direct.group) return;
      const halves = [[o[0], o[1], o[2]], [o[3], o[4]]];
      const split = halves.some(h => h.includes(0) && h.includes(1)) ? 1 : 0;
      const cost = pi * 1000 + split * 100 + o.reduce((t, k, i) => t + Math.abs(k - want[i]), 0) + (pa ? 0.5 : 0);
      if (!best || cost < best.cost) best = { cost, po, qf: [[a, { po: pa + 1 }], [b, c], [d, direct], [e, { po: pe + 1 }]] };
    }));
  });
  return best;
}
"""


EARLY_BONUS = r"""
// EARLY ARRIVAL (owner, 16 Dec 2026): +2 season points for each player who is
// checked in on the kiosk by 18:00 Muscat on the night, from EP.05 on. FLAT:
// never doubled on a 2X night (the owner's call), like the comeback bonus.
// Read from session.checkIn {playerId: epoch ms}, the kiosk's own store; a
// player must also have played a match that night, as for the comeback.
const MH_EARLY_FROM = "2026-12-16", MH_EARLY_BY = [18, 0], MH_EARLY_PTS = 2;
function mhEarlyBonus(s, pid) {
  if (!s || !s.date || s.date < MH_EARLY_FROM) return 0;
  const t = s.checkIn && s.checkIn[pid]; if (!t) return 0;
  const [y, mo, d] = s.date.split("-").map(Number);
  const cut = Date.UTC(y, mo - 1, d, MH_EARLY_BY[0] - 4, MH_EARLY_BY[1]);   // Muscat is UTC+4, no DST
  return +t <= cut ? MH_EARLY_PTS : 0;
}
"""

def once(s, a, b, what):
    n = s.count(a)
    assert n == 1, f"{what}: anchor found {n} times, wanted 1"
    return s.replace(a, b)


def const(s, name, value):
    """Rewrite a one-line `const NAME = ...;` at the top level of the page."""
    pat = re.compile(r"(\nconst " + re.escape(name) + r" = )[^\n]*?;\n")
    m = pat.findall(s)
    assert len(m) == 1, f"const {name}: found {len(m)}"
    return pat.sub(lambda mm: mm.group(1) + value + ";\n", s)


# ── the organiser's screens: Vol.9's markup, re-dressed as Heist ────────
# National's whole palette is ten values; each maps to the Heist token that
# does the same JOB (the ground, the surface on it, the accent, bright type,
# the readable muted tier, the label tint, the winner's edge). Applied to the
# INHERITED page only, before the Heist modules go in.
VOL9_HEX = {
    "#6B0F17": "#0F1B2B",  # the ground            -> --mn-navy
    "#520B12": "#13202F",  # surfaces on it        -> --mn-navy-2
    "#1A0A0C": "#0F1B2B",  # ink on light plates   -> --mn-navy
    "#D7202E": "#F26B5B",  # the accent            -> --mn-coral
    "#F7F1E6": "#FFF4E8",  # bright type / plates  -> --mn-sand
    "#F2D0D3": "#B9C6D3",  # readable muted text   -> --mn-mist
    "#F2B8BC": "#FFC9A3",  # label tint            -> --mn-peach
    "#CBBDB6": "#8E9DAE",  # inactive
    "#6B5A52": "#46566A",  # muted ink on a light plate
    "#087A3F": "#2FB7B0",  # the winner's edge     -> --mn-teal
    "#066434": "#23908A", "#0CA856": "#2FB7B0", "#3FA33C": "#2FB7B0", "#BFE3CD": "#BFEAE7",
    "#1A0006": "#0A131E", "#FF6B7A": "#F59A62",
}
VOL9_RGB = {
    "247,241,230": "255,244,232", "242,208,211": "185,198,211", "82,11,18": "19,32,47",
    "242,184,188": "255,201,163", "107,15,23": "15,27,43", "26,10,12": "15,27,43",
    "203,189,182": "142,157,174", "215,32,46": "242,107,91", "8,122,63": "47,183,176",
}


def reskin(s):
    n = {}
    # Vol.9's INK was text on an ivory plate. The plates are Heist glass now,
    # so ink AS TEXT is sand and muted ink is mist; ink as a background (the
    # tab bar, a CTA) stays navy through the table below.
    for ink, to in (("#1A0A0C", "#FFF4E8"), ("#6B5A52", "#B9C6D3")):
        s, k = re.subn(r"(?<![-\w])(color\s*:\s*['\"]?)" + re.escape(ink), lambda m: m.group(1) + to, s, flags=re.I)
        n["ink as text " + ink] = k
    for a, b in VOL9_HEX.items():
        s, k = re.subn(re.escape(a), b, s, flags=re.I); n[a] = k
    for a, b in VOL9_RGB.items():
        pat = r"(rgba?\(\s*)" + r"\s*,\s*".join(a.split(",")) + r"(?=\s*[,)])"
        s, k = re.subn(pat, lambda m: m.group(1) + b.replace(",", ", "), s); n[a] = k
    # the display face: Heist's is upright and condensed (wdth 66), Vol.9's wide italic
    for w in ("125", "118", "112"):
        s, k = re.subn(r"'wdth' " + w + r"\b", "'wdth' 66", s); n["wdth " + w] = k
    s, k = re.subn(r'fontStyle:\s*"italic"', 'fontStyle:"normal"', s); n["italic jsx"] = k
    s, k = re.subn(r"font-style:\s*italic", "font-style: normal", s); n["italic css"] = k
    # Vol.9's ARTWORK (khanjar tile, masar weave, landmark medallions) lives in
    # its skin as data URLs; Heist has none of it, so it is removed, not recoloured
    i = s.index('<style id="vol9-skin">'); j = s.index("</style>", i)
    skin, k = re.subn(r'url\(\s*["\']?data:image/[^)]*\)', "none", s[i:j]); n["vol9 artwork"] = k
    s = s[:i] + skin + s[j:]
    s = s.replace("VOL.9", "VOL.10").replace("Vol.9", "Vol.10")
    # NO ARABIC (owner, 22 Nov): Vol.9 set an Arabic line under every title and
    # in its constants. Every Arabic run in the inherited page goes; a string
    # left empty draws nothing, and the elements around it collapse.
    s, k = re.subn(r"[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]+(?:[ \u00a0·.،:-]*[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]+)*", "", s)
    n["arabic runs"] = k
    assert not re.search(r"[\u0600-\u06FF]", s), "Arabic survived the re-skin"
    left = [a for a in VOL9_HEX if re.search(re.escape(a), s, re.I)]
    assert not left, f"Vol.9 colours survived the re-skin: {left}"
    return s, n


def top_names(js):
    return set(re.findall(r"^(?:function|const|let|var|class)\s+([A-Za-z_$][\w$]*)", js, re.M))


def rebrand_copy(s, S):
    """Every word the organiser POSTS — WhatsApp copy, share captions, the
    link-preview tags. These are the surfaces that leave the app, so a Vol.9
    leftover here is not a stale colour, it is a link to the wrong season
    pasted into the group. Written from heist-season.json, then asserted."""
    host, name = S["host"], S["name"]
    month = S["month"]
    nights, dbl = S["nights"], S["doubleNights"]
    nos = [str(nights.index(d) + 1) for d in dbl]
    dbl_nos = " & ".join(nos) if len(nos) <= 2 else ", ".join(nos[:-1]) + " & " + nos[-1]
    import datetime as _dt
    lab = lambda d: _dt.date.fromisoformat(d).strftime("%a %-d %b")
    dbl_dates = " & ".join(lab(d) for d in dbl)
    pool = S["voucher"] * 2 * len(nights) + sum(S["seasonPrizes"])
    tag = "Now Loading Muscat."
    sched = f"Mon & Wed · {S['schedule'].split(', ')[-1]} · all {month}"
    n = {}
    def sub(a, b, what, count=None):
        nonlocal s
        k = s.count(a)
        assert k, f"rebrand: '{what}' anchor not found"
        if count is not None: assert k == count, f"rebrand: '{what}' matched {k}, expected {count}"
        s = s.replace(a, b); n[what] = k

    # the season announcement and the format post, replaced wholesale
    a0 = s.index("const SEASON_ANNOUNCEMENT = `"); a1 = s.index("`;", a0) + 2
    ann = f"""const SEASON_ANNOUNCEMENT = `🔥🔥🔥 *IT'S BACK* 🔥🔥🔥

*{name.upper()} · Urban Social Series Vol.{S['volume']}*
_{tag}_ ⚡

{S['previousVolume']} is done and dusted — new season, new partners, new rivalries 🏆

━━━━━━━━━━━━━━━━━━━━
📅 *{sched.upper()}*
📍 {S['venue']}
💸 {S['entry']} OMR per player
━━━━━━━━━━━━━━━━━━━━

🗓️ {len(nights)} sessions total · Sessions {dbl_nos} pay *DOUBLE POINTS* 🔥
💰 *{pool} OMR prize pool* up for grabs

━━━━━━━━━━━━━━━━━━━━
Series points reset to *zero* — your *all-time* total carries over 👑

📊 *{name} live tracker:*
https://{host}
━━━━━━━━━━━━━━━━━━━━

Drop your name + partner below to lock your spot 👇

⚠️ *16 teams max · first come, first served*
💥 *{tag}* 👑`;"""
    s = s[:a0] + ann + s[a1:]; n["announcement"] = 1
    sub('|| "Vol. 9";', f'|| "Vol. {S["volume"]}";', "format vol")
    sub("t += `📍 Urban Playground, Oman\\n`;", f"t += `📍 {S['venue']}\\n`;", "format venue", 1)
    sub("t += `🗓️ Mon & Wed · 5:30 PM · all November\\n`;", f"t += `🗓️ {sched}\\n`;", "format schedule", 1)
    i0 = s.index("t += `⚡ *Sessions 6, 8 & 9 pay DOUBLE points*"); i1 = s.index("\n", i0)
    s = s[:i0] + f"t += `⚡ *Sessions {dbl_nos} pay DOUBLE points* — the last two nights, {dbl_dates}. The table can still flip on the last night, so it's never too late to join.\\n\\n`;" + s[i1:]
    n["format doubles"] = 1

    # every caption and link
    sub("national.urbanpadel.om", host, "host")
    sub("NATIONAL.URBANPADEL.OM", host.upper(), "host on cards")
    sub('letterSpacing: "-.01em" }}>NATIONAL</div>', 'letterSpacing: "-.01em" }}>MUSCAT HEIST</div>', "wall title", 1)
    sub("the 56 National Series", f"{name}", "series in captions")
    sub('"56 National Series"', f'"{name}"', "share titles")
    sub("One flag. One court.", tag, "tagline")
    # the default state the page boots with still named Vol.9; the live he_ state
    # carried the same and was fixed by ops/fix-heist-subtitle.js (29 Nov)
    sub('seasonSubtitle: "URBAN SOCIAL SERIES · VOL. 9"', f'seasonSubtitle: "URBAN SOCIAL SERIES · VOL. {S["volume"]}"', "default subtitle", 1)
    sub("ALL NOVEMBER", f"ALL {month.upper()}", "hero schedule")
    sub("ONE FLAG. <span", "NOW LOADING <span", "hero tagline")
    sub('<span style={{color:"#FFF4E8"}}>ONE COURT.</span>', '<span style={{color:"#FFF4E8"}}>MUSCAT.</span>', "hero tagline 2")
    # the volume's lockup is not on this host: the club mark the app already ships
    sub('<source type="image/webp" srcSet="assets/national-lockup.webp" />', "", "hero webp")
    sub('src="assets/national-lockup.png"', 'src="assets/up-logo-tight.png"', "lockups")
    sub("const NATIONAL_DAY_LABEL = 'Wed 18 Nov';", f"const NATIONAL_DAY_LABEL = '{lab(dbl[0])}';", "2X label", 1)

    # the head: title, description and the link preview
    h0 = s.index("<head>"); h1 = s.index("</head>")
    head = s[h0:h1]
    # Heist is "bring a partner": the inherited "New partners every session" was
    # Americano copy, and it sat under the link right beside a sign-up list
    # asking for name + partner
    import datetime as _dt
    first = _dt.date.fromisoformat(S["nights"][0]).strftime("%a %-d %b")
    _w = ["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten"]
    desc = (f"Social padel in Oman. {_w[len(S['nights'])]} nights, every Mon &amp; Wed at {S['schedule'].split(', ')[-1]} "
            f"from {first}, {S['venue']}. Bring a partner. {pool} OMR prize pool.")
    assert len(desc.replace("&amp;", "&")) <= 150, f"link description is {len(desc)} chars; WhatsApp cuts near 150"
    head = re.sub(r'<meta name="apple-mobile-web-app-title" content="[^"]*" />', f'<meta name="apple-mobile-web-app-title" content="{name}" />', head)
    head = re.sub(r'<meta name="description" content="[^"]*" />', f'<meta name="description" content="{name} — Vol.{S["volume"]} of the Urban Social Series. {desc}" />', head)
    head = re.sub(r'<meta (property|name)="(og|twitter):description" content="[^"]*" />', lambda m: f'<meta {m.group(1)}="{m.group(2)}:description" content="{desc}" />', head)
    # the preview is its own 1200x630 card (build-heist-post.py), served from the
    # SITE ROOT so it exists before and after launch, and stamped with its own
    # hash: Cloudflare caches it for hours and a same-URL re-upload unfurls old
    og = os.path.join(HERE, "brand", "heist", "posts", "og-card.jpg")
    assert os.path.exists(og) and os.path.getsize(og) < 300_000, "og-card.jpg missing or over 300KB (WhatsApp drops it)"
    ogv = hashlib.sha256(open(og, "rb").read()).hexdigest()[:10]
    head = re.sub(r'<meta (property|name)="(og:image|twitter:image)" content="[^"]*" />', lambda m: f'<meta {m.group(1)}="{m.group(2)}" content="https://{host}/og-card.jpg?v={ogv}" />', head)
    # the tab icon was National's red khanjar; a phone's home screen had no icon at all
    head, k = re.subn(r'<link rel="icon"[^>]*/>', '<link rel="icon" type="image/png" sizes="64x64" href="/favicon-64.png" />\n'
                      '<link rel="apple-touch-icon" href="/apple-touch-icon.png" />\n<link rel="manifest" href="/manifest.webmanifest" />', head, count=1)
    assert k == 1, "favicon link not found"
    head = re.sub(r"<title>.*?</title>", f"<title>{name} · Urban Playground</title>", head, count=1, flags=re.S)
    head = re.sub(r'<meta property="og:image:alt" content="[^"]*" />', f'<meta property="og:image:alt" content="{name} — {tag}" />', head)
    s = s[:h0] + head + s[h1:]

    # nothing a visitor reads or a post carries may still name Vol.9. CSS
    # comments are notes about the inherited skin, not copy, so they are skipped.
    visible = re.sub(r"/\*.*?\*/", "", s, flags=re.S)
    visible = re.sub(r"^\s*//.*$", "", visible, flags=re.M)
    for bad in ("national.urbanpadel.om", "NATIONAL.URBANPADEL.OM", ">NATIONAL<", "56 National Series", "ALL NOVEMBER", "all November", "One flag", "NATIONAL DAY NIGHT*", "national-lockup"):
        assert bad not in visible, f"rebrand: '{bad}' still in the page"
    return s, n

def reskin_cards(s):
    """The share cards are drawn on a canvas, so no stylesheet reaches them:
    their palette is NC's constants and a few literals in the painters. The
    National weave and khanjar tile are not drawn; the trim is the Heist
    nights gradient, the ghost numeral is this volume's."""
    a = s.index("/*NA-CANVAS{*/"); b = s.index("/*}NA-CANVAS*/")
    c = s[a:b]
    n = {}
    def sub(x, y, what):
        nonlocal c
        k = c.count(x); assert k, f"cards: '{what}' not found"; c = c.replace(x, y); n[what] = k
    sub('BG: "#B8141F", DEEP: "#9E1520"', 'BG: "#24456E", DEEP: "#13202F"', "ground")
    sub('MUTED: "#8C7B74"', 'MUTED: "#5B6B7E"', "muted (only ever on the sand plate)")
    sub("rgba(158,21,32,", "rgba(19,32,47,", "floor")
    sub('const t = "56";', 'const t = "10";', "ghost numeral")
    sub("if (LU_TILE_IMG) {", "if (false) {", "khanjar tile")
    sub("  const b = LU_BAND_IMG;\n", "  const b = null;\n", "masar band")
    sub("  g.fillStyle = NC.DEEP; g.fillRect(x0, y, w, h);\n",
        "  { const gr = g.createLinearGradient(x0, 0, x0 + w, 0); gr.addColorStop(0, \"#F26B5B\"); gr.addColorStop(1, \"#F5895E\");\n"
        "    g.fillStyle = gr; g.fillRect(x0, y, w, h); }\n", "trim")
    # the plates' own trims: coral, not the weave
    sub("const b = LU_BAND_IMG, h = 16;\n    g.fillStyle = A.DEEP;", "const b = null, h = 16;\n    g.fillStyle = A.FLAG;", "plate trim")
    sub("const b = LU_BAND_IMG, th2 = 14;\n    g.fillStyle = A.DEEP;", "const b = null, th2 = 14;\n    g.fillStyle = A.FLAG;", "champions trim")
    # the landmark medallion: there is no landmark, and an empty ringed disc
    # reads as a missing image, so the block is not drawn at all
    sub("  {\n    const lm = ncLandmark(d);\n", "  if (false) {\n    const lm = ncLandmark(d);\n", "arch medallion")
    sub("  {\n    const lm = ngLandmark(d);\n", "  if (false) {\n    const lm = ngLandmark(d);\n", "list medallion")
    return s[:a] + c + s[b:], n

def launch_day(S):
    # the app opens the day before night one (owner, 23 Nov: "goes live Tue 1 Dec")
    import datetime as _d
    return (_d.date.fromisoformat(S["nights"][0]) - _d.timedelta(days=1)).strftime("%a %-d %b")


def main():
    s = open(SRC, encoding="utf-8").read()
    S = season
    pool = sum(S["seasonPrizes"]) + S["voucher"] * 2 * S["sessions"]

    # ── the season ──
    s = const(s, "SESSIONS_TOTAL", str(S["sessions"]))
    # FIVE GROUPS (owner, 7 Dec 2026: 20 teams as 5 groups of 4). A night uses
    # GROUPS.slice(0, groupCount), so 16-team nights (groupCount 4) never see E.
    s = const(s, "GROUPS", '["A", "B", "C", "D", "E"]')
    # No automatic bracket for five groups: 5 winners + 5 runners-up go to a
    # play-off round the inherited seeding does not know. Until that is built
    # the organiser draws the quarter-finals by hand.
    # early-arrival bonus: one helper, read by BOTH the table and the receipt,
    # so calcPlayerNights' own check against calcPlayerStats still holds
    s = once(s, "function calcPlayerStats(pid, sessions) {", EARLY_BONUS.lstrip() + "function calcPlayerStats(pid, sessions) {", "early bonus: helper")
    s = once(s, "      attended.push(idx);\n    }\n    const qfM = s.bracket?.qf?.find(",
             "      attended.push(idx);\n      const eb = mhEarlyBonus(s, pid); total += eb; breakdown.earlyPts = (breakdown.earlyPts || 0) + eb;\n    }\n    const qfM = s.bracket?.qf?.find(", "early bonus: table")
    s = once(s, "      attended.push(idx);\n    }\n\n    const qfM = (s.bracket?.qf || [])",
             "      attended.push(idx);\n      const eb = mhEarlyBonus(s, pid);\n      if (eb) { flat += eb; seg.early = (seg.early || 0) + eb;\n        ev.push({ kind: \"BONUS\", pts: eb, label: \"Early arrival\", detail: \"checked in by 6 PM\" }); }\n    }\n\n    const qfM = (s.bracket?.qf || [])", "early bonus: receipt")
    # A DELIBERATE RE-OPEN IS STAMPED (17 Dec 2026): the season API refuses to
    # re-open a completed night unless the save carries a reopenedAt newer than
    # the stored one, so a stale device can no longer undo a night that closed
    # itself (EP.04 was re-opened twice that way). The organiser's toggle stamps it.
    s = once(s, "updateSession(s => ({ ...s, completed: !s.completed }))",
             "updateSession(s => ({ ...s, completed: !s.completed, ...(s.completed ? { reopenedAt: Date.now() } : {}) }))", "reopen stamp")
    s = once(s, "function compareThirds(a, b) {", FIVE_GROUP_DRAW.lstrip() + "function compareThirds(a, b) {", "five-group draw")
    s = once(s, "    if (qCount === 2 && (N === 2 || N === 4)) {", FIVE_GROUP_SEED + "    if (qCount === 2 && (N === 2 || N === 4)) {", "five groups: seeding")
    # the round before the quarter-finals is this volume's PLAY-OFFS
    s = s.replace('"ROUND OF 16"', '"PLAY-OFFS"')
    s = const(s, "SEASON_PRIZES", json.dumps(S["seasonPrizes"]))
    s = const(s, "DOUBLE_NIGHTS", json.dumps(S["doubleNights"]))
    s = const(s, "SEASON_NIGHTS", json.dumps(S["nights"]))
    s = const(s, "SEASON_VOUCHER", str(S["voucher"]))
    s = const(s, "FINALS_DATE", json.dumps(S["finalsDate"]))
    s = const(s, "SERIES_NAME", repr(S["name"].upper()))
    s = const(s, "VOLUME_LABEL", repr(S["volumeLabel"]))
    s = const(s, "SEASON_MONTH_SHORT", repr(S["monthShort"]))
    s = const(s, "LOCAL_KEY", '"heist-state-v1"')
    # Vol.9's National Day is a fact about November. Heist has no such night,
    # so the inherited double-night dressing names the night by its date.
    s = const(s, "NATIONAL_DAY_DATE", "''")
    s = const(s, "NATIONAL_DAY_TITLE", '"DOUBLE POINTS"')
    s = const(s, "NA_VOLUME_NAME", json.dumps(S["name"]))
    s = s.replace("56 NATIONAL SERIES", S["name"].upper())

    s, swept = reskin(s)
    classic_css = open(os.path.join(H, "heist-classic.css"), encoding="utf-8").read()

    # ── fonts: the Heist faces beside the inherited ones, served locally ──
    s = once(s, "</head>",
             '<link rel="stylesheet" href="assets/fonts/brand/fonts.css" />\n'
             '<link rel="stylesheet" href="assets/fonts/heist/fonts.css" />\n'
             f'<style id="heist-css">\n{read("heist.css")}\n</style>\n'
             f'<style id="heist-classic">\n{classic_css}\n</style>\n</head>', "head")

    # ── the inherited universal corner rule stops at the Heist screens ──
    # A Vol.9-era layer rounds EVERY element 28px with !important. The handoff's
    # tags, chips, pills and the knockout cards' badges have their own radii, and
    # in the app (never in the preview, which has no such rule) they all came out
    # as 28px lozenges. Organiser screens keep it: they are not inside .mh-page.
    s = once(s, '*:not(.rounded-full):not([style*="border-radius: 50"]):not([style*="border-radius:50"]) {',
             '*:not(.rounded-full):not([style*="border-radius: 50"]):not([style*="border-radius:50"]):not(.mh-page):not(.mh-page *) {',
             "corner rule scoped")

    # ── the modules, ahead of App(), with a name-clash guard ──
    mods = "\n".join(read(m) for m in MODULES)
    i = s.index("function App()")
    script_start = s.rindex('<script type="text/babel"', 0, i)
    page_js = s[script_start:]
    clash = top_names(mods) & top_names(page_js)
    # a duplicate top-level declaration is a SyntaxError that blanks the WHOLE
    # page (the americano build learned this) — refuse instead
    assert not clash, f"Heist modules redeclare page names: {sorted(clash)}"
    s = s[:i] + f"window.MH_SEASON = {json.dumps(S, ensure_ascii=False)};\n{mods}\n\n" + s[i:]

    # ── the sign-up post is Heist's own (owner, 1 Dec 2026: "could be much
    # better"). The inherited one was National's with the name swapped: no
    # episode, "Urban Playground" for the venue, nothing about the cards.
    # brand/heist/heist-signup-text.js is ONE function, also run by
    # ops/heist-signup.py, so the app's draft and the terminal post agree.
    sig = open(os.path.join(HERE, "brand/heist/heist-signup-text.js"), encoding="utf-8").read()
    assert "mhSignupText" not in s, "mhSignupText already in the page"
    a0 = s.index("function generateReminderText(session, state, leaderboard) {")
    b0 = s.index("  return text;\n}\n", a0) + len("  return text;\n}\n")
    s = s[:a0] + sig + """
function generateReminderText(session, state, leaderboard) {
  const table = [...(leaderboard || [])]
    .filter(e => e.stats.groupPlayed > 0 || e.stats.qfReached > 0).slice(0, 5)
    .map(e => ({ name: e.player.name, pts: e.totalPts }));
  return mhSignupText(window.MH_SEASON, {
    date: session.date, double: !!session.doublePoints,
    slots: session.signupSlots || Array(16).fill(""),
    waitlist: session.signupWaitlist || Array(3).fill(""),
    table, played: (state.sessions || []).filter(x => x.completed).map(x => x.date),
  });
}
""" + s[b0:]

    # ── App(): the Heist shell instead of the Vol.9 tabs ──
    s = once(s, "  const [showLogin, setShowLogin] = useState(false);\n",
             "  const [showLogin, setShowLogin] = useState(false);\n"
             "  // ?classic opens the inherited Vol.9 screens: the organiser's tools for\n"
             "  // what the Heist design does not draw (a new night, the draw, the bracket).\n"
             "  const [classic] = useState(() => new URLSearchParams(location.search).has(\"classic\"));\n",
             "classic state")
    # A pull-to-refresh replaces the phone's state with the server's. With
    # scores not yet saved (no signal at the court) that would throw them away,
    # so the Heist shell marks the phone dirty and the refresh waits for the save.
    s = once(s, "  const refreshNow = React.useCallback(async () => {\n    setRefreshing(true);",
             "  const refreshNow = React.useCallback(async () => {\n    if (window.__mhDirty) return;\n    setRefreshing(true);",
             "refresh guard")
    # A REFRESH THAT LANDS AFTER A SCORE MUST NOT TAKE IT BACK (night one, 2 Dec
    # 2026, 19:14: the database went 4 results -> 3 four seconds later). The
    # guard above is read when a refresh STARTS; with the server answering in
    # 1-4s, the wall's 10s self-pull often started just before a score was
    # locked and replaced the kiosk's state with the older copy when it landed
    # -- and the next save then sent that copy with an up-to-date base version,
    # so nothing merged. Now the refresh remembers the state and server version
    # it started from: if the state moved (or the phone went dirty) while it was
    # in flight, its answer is discarded and the version put back, so the next
    # save is based on what this phone actually holds.
    s = once(s, '''      const res = await apiGet("getState");
      if (res?.ok && res.state) {
        setState(res.state);
        try { localStorage.setItem(LOCAL_KEY, JSON.stringify(stateForLocalCache(res.state))); } catch (e) {}
        setSync("idle");''',
             '''      const s0 = stateRef.current, v0 = _serverVersion;
      const res = await apiGet("getState");
      if (stateRef.current !== s0 || window.__mhDirty) {
        _serverVersion = v0; setSync("idle"); setTimeout(() => setRefreshing(false), 650); return;
      }
      if (res?.ok && res.state) {
        setState(res.state);
        try { localStorage.setItem(LOCAL_KEY, JSON.stringify(stateForLocalCache(res.state))); } catch (e) {}
        setSync("idle");''',
             "stale refresh discarded")
    # "updated 12s ago" must mean the last time this phone heard from the server:
    # the 30s poll and every successful save count, not only a manual refresh
    s = once(s, "          setState(s => (JSON.stringify(s) !== JSON.stringify(res.state) ? res.state : s));\n          setSync(\"idle\");",
             "          setState(s => (JSON.stringify(s) !== JSON.stringify(res.state) ? res.state : s));\n          setSync(\"idle\"); setLastSync(new Date());",
             "poll stamps lastSync")
    s = once(s, "          setSync(\"saved\"); setSyncErr(\"\");\n          // brief",
             "          setSync(\"saved\"); setSyncErr(\"\"); setLastSync(new Date());\n          // brief",
             "save stamps lastSync")
    # A TAP MUST NEVER BE CALLED SAVED BEFORE IT IS (EP.07, 23 Dec 2026: Amjad's
    # check-in vanished). A save landing marked the WHOLE screen saved, a tap
    # made while it was in flight included; the next 10s pull then replaced that
    # tap with the older server copy. And every pull was itself saved back, so a
    # save was in flight most of the time. `_mhSynced` is the exact state object
    # the server is known to hold: a pull is taken only onto that object, a pull
    # is never saved back, and a save only counts for the state it sent.
    s = once(s, "let _serverVersion = 0;", "let _serverVersion = 0;\nlet _mhSynced = null;", "synced marker")
    s = once(s, "    if (window.__mhDirty) return;\n    setRefreshing(true);",
             "    if (window.__mhDirty || (canScoreRef.current && _mhSynced && stateRef.current !== _mhSynced)) return;\n    setRefreshing(true);", "pull waits for the save")
    s = once(s, "        _serverVersion = v0; setSync(\"idle\"); setTimeout", "        _serverVersion = Math.min(v0, _serverVersion); setSync(\"idle\"); setTimeout", "version put back")
    s = once(s, """        _serverVersion = Math.min(v0, _serverVersion); setSync("idle"); setTimeout(() => setRefreshing(false), 650); return;
      }
      if (res?.ok && res.state) {
        setState(res.state);""", """        _serverVersion = Math.min(v0, _serverVersion); setSync("idle"); setTimeout(() => setRefreshing(false), 650); return;
      }
      if (res?.ok && res.state) {
        _mhSynced = res.state;
        setState(cur => cur === s0 ? res.state : cur);""", "pull only onto the synced state")
    s = once(s, "  const stateRef = useRef(null);", "  const stateRef = useRef(null);\n  const canScoreRef = useRef(canScore); canScoreRef.current = canScore;", "canScore ref")
    s = once(s, """        if (res?.ok && res.state) {
          setState(res.state);""", """        if (res?.ok && res.state) {
          _mhSynced = res.state;
          setState(res.state);""", "first load is synced")
    s = once(s, """    if (!canScore) return;
    clearTimeout(saveTimer.current);
    clearTimeout(retryTimer.current);""", """    if (!canScore) return;
    clearTimeout(saveTimer.current);
    clearTimeout(retryTimer.current);
    if (state === _mhSynced) return;""", "a pull is not saved back")
    s = once(s, """          const res = await apiPost({ action: "saveState", state: stateRef.current });
          setSync("saved");""", """          const sent = stateRef.current, base = _serverVersion;
          const res = await apiPost({ action: "saveState", state: sent });
          if (stateRef.current !== sent) {
            // something was tapped while this was on its way: its own save is
            // queued. If the server merged, keep the old base so that merges too.
            if (res && res.merged) _serverVersion = base;
            return;
          }
          if (!(res && res.merged)) _mhSynced = sent;
          setSync("saved");""", "a save counts for what it sent")
    s = once(s, "            setState(prev => reattachPhotos(res.mergedState, prev));",
             "            const mg = reattachPhotos(res.mergedState, sent); _mhSynced = mg;\n            setState(prev => prev === sent ? mg : prev);", "merge only onto what was sent")
    s = once(s, 'await apiPost({ action: "saveState", state }); setSync("idle");', 'await apiPost({ action: "saveState", state }); _mhSynced = state; setSync("saved");', "sign-in save is synced")
    # THE WALL (?tv=) is the Heist's own (heist-wall.jsx); Blackout's WallPage
    # stays in the page unreferenced, and so do its route, session pick and poll
    s = once(s, "  if (tvMode()) return <WallPage state={state} refreshNow={refreshNow} lastSync={lastSync} />;",
             "  if (mhKioskMode()) return (\n    <>\n      <MhKiosk state={state} leaderboard={leaderboard} refreshNow={refreshNow} updateSession={updateSession}\n"
             "        canScore={canScore} openLogin={() => setShowLogin(true)} sync={sync} />\n"
             "      {showLogin && <LoginModal onClose={() => setShowLogin(false)} onLogin={handleLogin} />}\n    </>\n  );\n"
             "  if (tvMode()) return <MhWall state={state} leaderboard={leaderboard} refreshNow={refreshNow} />;", "Heist wall + kiosk")
    # a locked result is felt as well as seen, on phones that can
    s = once(s, "function celebrate(word) {", "function celebrate(word) {\n  try { navigator.vibrate && navigator.vibrate([18, 60, 18, 60, 40]); } catch (e) {}", "celebrate haptic")
    app = s.index("function App()")
    nav = s.index("  const navTabs = [", app)
    tail = s[nav:s.index("\n}\n", nav)]
    grab = lambda key: re.search(r"\n(\s*\{" + re.escape(key) + r".*?/>\})", tail, re.S).group(1).strip()
    sheets = "\n      ".join(grab(k) for k in ("currentSession && <SessionDetail", "showLogin && <LoginModal", "showMe && <MePicker"))
    shell = f"""  if (!classic) return (
    <>
      <HeistShell state={{state}} leaderboard={{leaderboard}} meId={{meId}} canScore={{canScore}} sync={{sync}} syncErr={{syncErr}}
        updateSession={{updateSession}} signedIn={{role !== "guest"}}
        openLogin={{() => setShowLogin(true)}} openMe={{() => setShowMe(true)}}
        openOrganiser={{() => {{ location.href = location.pathname + "?classic"; }}}}
        openSession={{id => setOpenSessionId(id)}}
        setMe={{pickMe}} clearMe={{clearMe}} lastSync={{lastSync}} refreshNow={{refreshNow}} pullY={{pullY}} />
      {sheets}
    </>
  );

"""
    s = s[:nav] + shell + s[nav:]

    # the way back from the inherited screens
    # A bar in FLOW above the app, not a floating pill: floating, it sat over
    # the score of whatever row was under it, on every screen and every sheet.
    s = once(s, '  <div id="root"></div>', """  <a id="mh-back" href="./" hidden>← Muscat Heist<span>ORGANISER TOOLS</span></a>
  <script>if (new URLSearchParams(location.search).has("classic")) document.getElementById("mh-back").hidden = false;</script>
  <div id="root"></div>""", "classic way back")

    # THE BOOT SPLASH. The inherited page shows a static splash — the club mark
    # and "LOADING..." — for the seconds Babel takes to compile the app, and it
    # is the first thing anybody sees. The owner (24 Nov): "the loading still
    # shows urban playground logo then loading", wanting the GTA-style posters.
    # So the static splash IS the Now Loading screen now, drawn without React:
    # the same poster (same day rotation), the same lockup classes, the same
    # spinner — the React screen takes over on the identical picture. The pan
    # crops a WIDE poster to a tall phone, so it always wants the 1200 cut.
    import re as _re
    posters = [x["art"].rsplit(".", 1)[0] for x in S.get("loadingArt", [])]
    assert posters, "loadingArt is empty: the boot splash has no poster"
    # the owner's logo (25 Nov), the same file MhTitleLockup draws at size M
    # the logo URL carries its own content hash: Cloudflare caches assets for
    # hours, and the pink logo (1 Dec) would otherwise have reached phones as
    # the orange one under the same name
    import hashlib as _hl
    logo_v = _hl.sha256(open(os.path.join(HERE, "brand/heist/heist-logo.webp"), "rb").read()).hexdigest()[:10]
    lock = (f'<div class="mn-lockup"><span class="mn-logo">'
            f'<img src="assets/heist-logo.webp?v={logo_v}" alt="Urban Playground {S["nameLine1"]} {S["nameLine2"]}" width="260" height="155" style="width:260px;height:auto"></span>'
            f'<div class="mn-meta">{S["volumeLabel"]} · Muscat · {S["monthShort"]} {S["year"]}</div></div>')
    noface_v = _hl.sha256(open(os.path.join(HERE, "brand/heist/heist-noface.jpg"), "rb").read()).hexdigest()[:10]
    boot_logo = (f'<script>window.MH_LOGO="assets/heist-logo";window.MH_LOGO_V="{logo_v}";'
                 f'window.MH_NOFACE="assets/heist-noface.jpg?v={noface_v}";</script>')
    boot = f"""  <div id="splash" class="mh-boot" role="status" aria-label="Now loading Muscat">
    <div class="mhb-art"><img id="mhb-img" alt="" fetchpriority="high"></div>
    <div class="mhb-shade"></div>
    <div class="mhb-lock">{lock}</div>
    <div class="mhb-spin"><span class="mhb-ring"></span><span>NOW LOADING MUSCAT</span></div>
  </div>
  {boot_logo}
  <script>(function(){{var P={json.dumps(posters)};var n=P[Math.floor(Date.now()/864e5)%P.length];
    var i=document.getElementById("mhb-img");i.onerror=function(){{i.onerror=null;i.src="assets/art/"+n+".jpg";}};
    i.src="assets/art/"+n+"-"+(Math.max(innerWidth,innerHeight)*(devicePixelRatio||1)>2400?1600:1200)+".webp";}})();</script>
  <style>
  .mh-boot{{position:fixed;inset:0;z-index:999;background:#0F1B2B;overflow:hidden}}
  .mh-boot .mhb-art{{position:absolute;inset:0}}
  .mh-boot .mhb-art img{{width:100%;height:100%;object-fit:cover;object-position:0% 35%;transform:scale(1.06);animation:mhbPan 4.6s linear forwards}}
  @keyframes mhbPan{{to{{object-position:100% 35%;transform:scale(1.12)}}}}
  .mh-boot .mhb-shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,16,26,.78),rgba(10,16,26,.35) 26%,rgba(10,16,26,0) 40%,rgba(10,16,26,0) 62%,rgba(10,16,26,.85) 88%)}}
  .mh-boot .mhb-lock{{position:absolute;left:20px;top:calc(58px + env(safe-area-inset-top))}}
  .mh-boot .mn-logo img{{display:block;filter:drop-shadow(0 6px 14px rgba(0,0,0,.55))}}
  .mh-boot .mn-meta{{text-shadow:0 1px 6px rgba(0,0,0,.9)}}
  .mh-boot .mhb-spin{{position:absolute;right:18px;bottom:calc(22px + env(safe-area-inset-bottom));display:flex;align-items:center;gap:10px;font:700 11px/1 'Barlow Semi Condensed',sans-serif;letter-spacing:.14em;color:#F2E6D8}}
  .mh-boot .mhb-ring{{width:22px;height:22px;border-radius:50%;border:3px solid rgba(255,255,255,.25);border-top-color:#FFC9A3;animation:mhbSpin .8s linear infinite}}
  @keyframes mhbSpin{{to{{transform:rotate(360deg)}}}}
  @media (prefers-reduced-motion:reduce){{.mh-boot .mhb-art img{{animation:none}}.mh-boot .mhb-ring{{animation-duration:2.4s}}}}
  </style>
"""
    s, n = _re.subn(r'  <div id="splash" class="splash">.*?</div></div>\n', lambda m: boot, s, count=1)
    assert n == 1, "inherited splash markup not found"
    assert "up-logo-tight.png\" alt=\"Muscat Heist\"></div><div class=\"splash-chip\"" not in s

    # THE NIGHT COMPLETES FIVE MINUTES AFTER THE FINAL, ON THE SERVER (owner,
    # 3 Dec: "once the champions are crowned wait 5 mins then complete it
    # automatically"). The inherited effect closed the night the instant the
    # final was locked, and only on a phone that had the editor open; night one
    # was closed that way and a later save re-opened it. ops/heist-autocomplete.js
    # (cron, every minute) does it now, so the phone's version is switched off.
    s = once(s, "    if (!canScore || !finalWinner || session.autoClosed) return;",
             "    return; // completed by the server 5 min after the final (ops/heist-autocomplete.js)",
             "client auto-close")

    # A NIGHT CAN BE PLAYED FIRST TO 5 IN THE GROUPS (owner, 7 Dec 2026: 20
    # teams as 4 groups of 5). The session carries gameTarget: 5; knockouts stay
    # first to 6. The tie-break loss is the loser one game short: 6-5 on a
    # first-to-6 night (and 7-5, as before), 5-4 on a first-to-5 night. 5-4
    # cannot be a finished score at 6 (every pad refuses a set under 6 there),
    # so adding it changes nothing on a 16-team night.
    s = once(s, '(loseScore === 5) ? "tiebreak"',
             '(loseScore === 5 || (winScore === 5 && loseScore === 4)) ? "tiebreak"', "first-to-5 tie-break")
    # A SEMI-FINAL IS DRAWN AS SOON AS ITS TWO QUARTER-FINALS ARE PLAYED (owner,
    # night one, 2 Dec: "we don't need to wait for every semi"). The inherited
    # rule made both semis only once all four QFs had a winner, so SF2 could not
    # be put on court or scored while QF1 was still being played. Slots 1-2 feed
    # SF1 and 3-4 feed SF2, as before (the halves KO_SEEDS chooses are already
    # in the QF slot order). The final still waits for both semis: it needs both.
    s = once(s, """    if (qfWinners.length === 4 && (b.sf?.length || 0) < 2) {
      updateSession(s => ({ ...s, bracket: { ...s.bracket, sf: [
        { id: uid("sf"), slot: 1, team1Id: qfWinners[0], team2Id: qfWinners[1], winner: null },
        { id: uid("sf"), slot: 2, team1Id: qfWinners[2], team2Id: qfWinners[3], winner: null },
      ] } }));
    }""", """    const qfBySlot = (b.qf || []).slice().sort((x, y) => (x.slot || 0) - (y.slot || 0));
    const qfWin = m => m && m.winner && m.team1Id !== "PLAYOFF_TBD" && m.team2Id !== "PLAYOFF_TBD" ? (m.winner === "team1" ? m.team1Id : m.team2Id) : null;
    if (qfBySlot.length === 4) {
      const due = [1, 2].filter(sl => !(b.sf || []).some(m => m.slot === sl) && qfWin(qfBySlot[sl * 2 - 2]) && qfWin(qfBySlot[sl * 2 - 1]));
      if (due.length) updateSession(s => {
        const have = (s.bracket && s.bracket.sf) || [];
        const add = due.filter(sl => !have.some(m => m.slot === sl))
          .map(sl => ({ id: uid("sf"), slot: sl, team1Id: qfWin(qfBySlot[sl * 2 - 2]), team2Id: qfWin(qfBySlot[sl * 2 - 1]), winner: null }));
        return add.length ? { ...s, bracket: { ...s.bracket, sf: have.concat(add).sort((x, y) => (x.slot || 0) - (y.slot || 0)) } } : s;
      });
    } else if (qfWinners.length === 4 && (b.sf?.length || 0) < 2) {
      updateSession(s => ({ ...s, bracket: { ...s.bracket, sf: [
        { id: uid("sf"), slot: 1, team1Id: qfWinners[0], team2Id: qfWinners[1], winner: null },
        { id: uid("sf"), slot: 2, team1Id: qfWinners[2], team2Id: qfWinners[3], winner: null },
      ] } }));
    }""", "a semi as soon as its two QFs are played")
    s = once(s, "const sfWinners = (b.sf || []).filter(m => m.winner)",
                "const sfWinners = (b.sf || []).slice().sort((x, y) => (x.slot || 0) - (y.slot || 0)).filter(m => m.winner)", "final takes SF1 then SF2")

    # POSTS and LINE-UP in the inherited night editor opened Vol.9's canvas
    # cards, re-coloured. They open the Heist night share now (the session's
    # number is its date's place in the season's nights).
    for key, kind in (("groups", "draw"), ("lineup", "lineup")):
        old = {"groups": 'go:() => setShowGroupCards(true),', "lineup": 'go:() => setShowLineup(true),'}[key]
        # Over the Heist screens the editor is an overlay (openSessionId), so a
        # hash change alone opened the share UNDERNEATH it and the button looked
        # dead (night one, 2 Dec). Close the editor first.
        new = ('go:() => { const n = (MH.nights || []).indexOf(session.date) + 1; '
               'try { onClose && onClose(); } catch (e) {} '
               f'location.href = location.pathname + "#nightshare/" + (n || 1) + "/{kind}"; }},')
        s = once(s, old, new, "classic " + key + " -> night share")
    s = once(s, 'show:lineups.length > 0, warm:true },', 'show:(session.teams || []).length > 0, warm:true },', "line-up shown once there are teams")

    # The selected qualify chip was WHITE on ivory in the inherited markup
    # (1.08:1): the selected state of the one control that decides who goes through.
    s = once(s, 'style={q === currentQC ? { background: "#FFF4E8", color: "#FFFFFF",',
                'style={q === currentQC ? { background: "#FFF4E8", color: "#0F1B2B",', "qualify chip ink")

    s, rb = rebrand_copy(s, S)
    s, rc = reskin_cards(s)
    print("  cards: " + ", ".join(f"{k} {v}" for k, v in rc.items()))
    print("  rebrand: " + ", ".join(f"{k} {v}" for k, v in rb.items()))

    # The nights wore Vol.9's landmarks ("MON 7 DEC · MUSCAT GATE"). Heist has
    # episodes, so the same slot carries the episode title, one per night in
    # order; there is no artwork for them, so the medallion has nothing to draw.
    eps = [{"id": e["code"], "nameEn": e["title"], "nameAr": "", "asset": ""} for e in S["episodes"]]
    s, k = re.subn(r"^const LANDMARKS = \[.*?\];$", lambda m: "const LANDMARKS = " + json.dumps(eps, ensure_ascii=False) + ";", s, count=1, flags=re.M)
    assert k == 1, "LANDMARKS not found"

    # ── the all-time history file is versioned by ITS OWN hash, re-read at every
    # Heist build: the value inherited from National's page names the file as it
    # was when National was built, and /assets/*.json is cached for 30 days, so a
    # history rewritten since (the duplicate merges) would never reach a phone
    hv = hashlib.sha256(open(os.path.join(HERE, "brand", "national", "history.json"), "rb").read()).hexdigest()[:10]
    s, k = re.subn(r'const NA_HISTORY_V = "[0-9a-f]+";', f'const NA_HISTORY_V = "{hv}";', s)
    assert k == 1, f"NA_HISTORY_V found {k} times"

    # ── compile the JSX here, once, instead of on every phone on every open ──
    # (3.1MB of Babel downloaded and ~900KB compiled before the first frame);
    # ops/precompile-jsx.js runs the same compiler and preset and drops the CDN tag
    import subprocess
    s = subprocess.run(["node", os.path.join(HERE, "ops", "precompile-jsx.js")], input=s, capture_output=True,
                       text=True, check=True).stdout

    # ── Tailwind compiled here too, not by a ~400KB script on the phone ──
    # The inherited organiser screens (and the sheets over the Heist ones) are
    # laid out by the Tailwind Play CDN, which downloads its compiler and scans
    # the DOM on every open. The CLI at the SAME major (3.4) scans the built page
    # once and emits ~23KB. Checked element by element on every organiser screen
    # with check-heist-classic.mjs DUMP=: 7,068 of 7,070 identical (the two are a
    # pulsing dot caught at a different phase). Placed at the end of <head>,
    # where the CDN injects its own sheet, so the cascade order is unchanged.
    TW = '<script src="https://cdn.tailwindcss.com"></script>'
    assert s.count(TW) == 1, "Tailwind CDN tag not found once"
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        open(os.path.join(td, "page.html"), "w", encoding="utf-8").write(s.replace(TW, ""))
        open(os.path.join(td, "in.css"), "w").write("@tailwind base;\n@tailwind components;\n@tailwind utilities;\n")
        r = subprocess.run(["npx", "-y", "tailwindcss@3.4.17", "-i", os.path.join(td, "in.css"), "-o", os.path.join(td, "out.css"),
                            "--content", os.path.join(td, "page.html"), "--minify"], capture_output=True, text=True)
        css = open(os.path.join(td, "out.css")).read() if r.returncode == 0 and os.path.exists(os.path.join(td, "out.css")) else ""
    if len(css) > 8000:
        s = s.replace(TW, "").replace("</head>", '<style id="tw-pre">' + css + "</style></head>", 1)
        print(f"  tailwind: compiled ahead, {len(css) // 1024}KB")
    else:
        # npm unreachable: keep the runtime, but PINNED — an unpinned CDN is how
        # Babel 8 once blanked three sites at once
        s = s.replace(TW, '<script src="https://cdn.tailwindcss.com/3.4.17"></script>')
        print("  !! tailwind: CLI unavailable, shipping the PINNED runtime CDN instead", file=sys.stderr)

    # ── stamp ──
    bid = hashlib.sha256(s.encode()).hexdigest()[:12]
    s, n = re.subn(r'(\n\s*var V = )"[0-9a-f]{6,}";', r'\1"%s";' % bid, s, count=1)
    assert n == 1, "build stamp not found"
    open(DST, "w", encoding="utf-8").write(s)
    open(DST + ".version", "w").write(bid + "\n")

    # ── the holding page at the site root until launch day ──
    # A link pasted into the group before Tue 1 Dec lands here, so it carries the
    # app's own <head> tags (title, description, preview card, icons) and nothing else.
    import html as _h
    hd = s[s.index("<head>") + 6:s.index("</head>")]
    tags = "\n".join(m for m in re.findall(r'<meta (?:property|name)="(?:og:[^"]*|twitter:[^"]*|description|theme-color)"[^>]*/>|<link rel="(?:icon|apple-touch-icon|manifest)"[^>]*/>|<title>.*?</title>', hd, flags=re.S))
    hold = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
{tags}
<style>html,body{{margin:0;background:#0F1B2B;color:#F6EAD3;font:16px/1.5 system-ui,sans-serif}}main{{min-height:100dvh;display:grid;place-items:center;text-align:center;padding:24px}}
img{{width:min(300px,70vw);height:auto}}b{{display:block;font-size:22px;letter-spacing:.04em;margin-top:18px}}p{{color:#D8DEE8;margin:8px 0}}a{{color:#FFB36B}}</style>
</head><body data-heist-holding><main><div><img src="/preview/assets/heist-logo.webp" alt="Urban Playground Muscat Heist">
<b>Opens {_h.escape(launch_day(S))}</b><p>{_h.escape(S["schedule"].replace(", ", " · "))} · {_h.escape(S["venue"])}</p>
<p><a href="/photos/">Player photos</a></p></div></main></body></html>"""
    open(os.path.join(HERE, "heist-holding.html"), "w", encoding="utf-8").write(hold)

    left = {t: s.count(t) for t in ("56 NATIONAL SERIES", "national.urbanpadel.om") if s.count(t)}
    print("  re-skin:", ", ".join(f"{k} {v}" for k, v in swept.items() if v))
    print(f"wrote {os.path.basename(DST)}  {len(s) // 1024}KB  build {bid}  pool {pool}  modules {len(MODULES)}")
    if left:
        print("  note — Vol.9 strings still in the page:", left)


if __name__ == "__main__":
    main()
