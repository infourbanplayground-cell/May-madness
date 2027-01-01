#!/usr/bin/env python3
"""HEADLINERS (Vol.11): the app, generated from Muscat Heist (Vol.10).

    python3 build-headliners-app.py && bash ops/deploy-headliners.sh

Scoring, saving, the kiosk's flow, the draw and every organiser sheet are Heist's
code, so a fix made there arrives here at the next build. What changes:

  * THE THEME. heist.css is not copied: every colour in it is turned into a
    CHANNEL (`rgb(var(--c-fg) / .62)`) at build time, and a surface is a set of
    fifteen channels. The phone is light paper, the big screen and the share
    cards are black, and a night's look is those fifteen values again
    (/looks/n<N>/look.css). brand/headliners/headliners.css is the shapes.
  * THE WORDS: COPY below, then an assertion that no Heist word survives.
  * THE SCREENS that would still have been Heist's layout: brand/headliners/
    headliners-screens.jsx replaces them function for function.
  * THE GENRES ARE NOT HERE. The page knows ten numbered nights. /tour.js, written
    by ops/headliners-reveal.js, names only what has been revealed; the build
    refuses if a genre or an album title is anywhere in the page.
"""
import json, os, re, shutil, sys, tempfile, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
HE, HL = os.path.join(HERE, "brand", "heist"), os.path.join(HERE, "brand", "headliners")
rd = lambda *p: open(os.path.join(*p), encoding="utf-8").read()
T = json.loads(rd(HERE, "headliners-season.json"))
HS = json.loads(rd(HERE, "heist-season.json"))
N = len(T["nights"])

# ── the season, in the shape the inherited modules read. NO GENRES. ──
S = {k: HS[k] for k in ("cardStats", "bossKillBonus", "time")}
S.update(name=T["name"], nameLine1="HEADLINERS", nameLine2="", volume=11, volumeLabel="VOL.11", month="January", monthShort="JAN", year=2027,
         host=T["host"], venue=T["venue"], schedule=T["schedule"], sessions=N, nights=T["nights"], doubleNights=T["doubleNights"],
         finalsDate=T["finalsDate"], entry=T["entry"], voucher=T["voucher"], seasonPrizes=T["seasonPrizes"], previousVolume=T["previousVolume"],
         episodes=[{"code": f"Night {i+1}", "title": "Secret genre", "art": f"art-n{i+1:02d}.jpg", "artPos": "center 50%"} for i in range(N)],
         loadingArt=[{"art": f"art-t{i}.jpg", "artPos": "center 30%"} for i in (1, 2, 4)],
         extraArt=[{"art": f"art-t{i}.jpg", "artPos": "center 30%"} for i in range(1, 7)],
         rep={"levels": [dict(l, label={"rookie": "New act", "rising": "Rising", "known": "Headliner", "legend": "Legend"}[l["id"]]) for l in HS["rep"]["levels"]]},
         tiers=[dict(t, label=l) for t, l in zip(HS["tiers"], ("No.1", "Top 3", "Top 8", "Charting"))],
         milestones=[dict(m, name=n) for m, n in zip(HS["milestones"], ("First gig", "On the radio", "Silver disc", "Gold disc", "Platinum disc"))],
         tips=["A tiebreak loss still earns 2 points. Never give up a set.",
               "{rival} is {gap} points ahead of you in the charts.", "You're {n} points from {nextRep}.",
               "The last night, {finaleDay}, is double points.", "Win the night and you both take a {voucher} OMR voucher.",
               "Soundcheck on the kiosk by 6 PM for 2 extra points.", "Every night's genre stays secret until the day before."],
         stories={"poster": {"hero": {"episode": 1, "pos": "center 50%"}, "shards": [], "below": None},
                  "contenders": {"art": "art-t1.jpg", "pos": "center 30%"}, "starring": [], "url": T["host"]})

# ── words ──
COPY = [
    ("MOST WANTED", "The charts"), ("Search Most Wanted", "Search the charts"), ("on Most Wanted", "in the charts"), ("Most Wanted", "The charts"),
    ("Most wanted · Rep", "Number one ·"), ("Most wanted", "The charts"), ("· most wanted<", "in the charts<"), (">wanted</span>", ">on the bill</span>"), ("Wanted for {MH.name}", "On the line-up for {MH.name}"), ('["wanted", "Wanted"]', '["wanted", "Charts"]'), ('["jobs", "Jobs"]', '["jobs", "Shows"]'),
    ('["crew", "Crew"]', '["crew", "Artists"]'), ('title="JOBS"', 'title="Shows"'), ('label: "Jobs"', 'label: "Shows"'), ("Tonight's job", "Tonight"), ("The next job", "The next show"), ("next job", "next show"),
    ("faces on the wanted list", "faces on the bill"), ("Nobody's wanted yet", "The charts open on night 1"), ("} episodes`", "} nights`"),
    ("The big score", "Champions of the last night"), ("Episode by episode", "Night by night"), ("Episode complete", "That was the night"), ("Your episode", "Your night"), ("each episode's champions", "each night's champions"),
    ("New crew card", "New artist card"), ("Crew card", "Artist card"), ("crew card", "artist card"), ("Open the crew", "All the artists"), ("Search the crew", "Search the artists"),
    ("The crew tonight", "On the bill tonight"), ("The crew", "The artists"), ("THE CREW", "The artists"), ("the crew list", "the artist list"), ("the Crew page", "the Artists page"), ("from the crew", "from the list"), ("crews ·", "pairs ·"),
    ("THE TAKE", "The prizes"), ("The Take", "The prizes"), ("BOUNTY", "PRIZE"), ('"Your loot"', '"Your records"'), ("'s loot`", "'s records`"),
    ("SCORE<br />", "UP THE<br />"), (">SETTLED<", ">CHARTS<"), ("THE BIG<br />", "THE LAST<br />"), ('"var(--mn-gold)" }}>SCORE<', '"var(--mn-gold)" }}>NIGHT<'),
    ('"The Job"', '"Support act"'), ('"Inside Man"', '"Main stage"'), ('"Getaway"', '"Headliner"'), ('"The Score"', '"The Album"'),
    ("THE JOB for a quarter-final, INSIDE MAN for a semi, GETAWAY for the final, THE SCORE for the champions", "Support act for a quarter-final, Main stage for a semi, Headliner for the final, The Album for the champions"),
    ("hold The Score", "earn The Album"), ("take The Score", "take The Album"), ("take <b>The Score</b>", "take <b>The Album</b>"),
    ('name: "Crew", rule', 'name: "Regular", rule'), ('"Made Man"', '"Main stage act"'), ('"Mastermind"', '"Album artist"'), ('"Full Heist"', '"World tour"'),
    ("all nine nights", "all ten nights"), ("Nine nights, nine slots", "Ten nights, ten slots"), ("nine nights at", "ten nights at"), ("|| 9} nights", "|| 10} nights"),
    ('"Rank card"', '"Disc"'), ("New rank card", "New disc"), ("Rank card ·", "Disc ·"), ('"rank" : "knockout"} card', '"disc" : "knockout card"}'),
    ("Rep up", "Status up"), ("REP · ", "Status · "), ('k: "Rep"', 'k: "Your status"'), ("Your rep grows", "Your status grows"), ("Rep never drops", "It never drops"), ("Top rep reached", "Nothing above it"),
    ('"Mission "', '"Night "'), ("Mission passed ·", "The album is out ·"), ("before EP.01", "before night 1"), ('"EP.01"', '"Night 1"'),
    ('"EP." + String(n).padStart(2, "0")', '"Night " + n'), ("Add Muscat Heist to", "Add HEADLINERS to"), ("muscat-heist-", "headliners-"), ('"Muscat Heist"', '"HEADLINERS"'),
    ("heist.urbanpadel.om", T["host"]), ("Check in on the kiosk", "Soundcheck on the kiosk"), ("Rankings", "Charts"),
    ("His lead", "The lead"), ("Score settled", "Final score"), ("NOT VOTED", "Not voted"), ("group {g.toLowerCase()}", "Group {g}"), (">Check in</button>", ">Soundcheck</button>"), ('checkin: "Check in', 'checkin: "Soundcheck'), ("Early arrival · check in by 6 PM", "Soundcheck by 6 PM"), ("Early arrival · check in on the kiosk by 6 PM", "Soundcheck on the kiosk by 6 PM"), ("Early bonus closed", "Soundcheck bonus closed"), ("<span>Early arrival</span>", "<span>Soundcheck</span>"), ("Most wanted · all-time", "All-time charts"), ("Most wanted", "The charts"),  ("WHO ARE YOU?", "Who are you?"), ("OPEN ›", "Open ›"), (">FINALE<", ">Last night<"), ("Rep · {", "{"), ("REP {me", "{me"), ('"1ST"', '"1st"'), ('"2ND"', '"2nd"'), ('"3RD"', '"3rd"'), (" PTS", " pts"), ("PRIZE {", "Prize {"), ("THE NIGHT", "The night"), ("Social Padel League", "padel tour"),
]
# ── channels: every colour value heist.css and the modules use, by the job it does ──
CH = {"bg": "0F1B2B 0A101C 0A101A 0A0E1A 0D1726 13233A 07070B 0C1422", "bg2": "13202F 1A2638 23324A 2A2036", "ink": "07040D",
      "fg": "FFF4E8 F6EAD3 F2E6D8 E8D6B4 FFF6E6", "a1": "FF2D78 E5484D D2357E FF4F8B B0306E FF7AA8 F26B5B", "a2": "FF7A3D F5895E", "peach": "FFB36B FFC9A3 FFC36B",
      "gold": "FFC24A FFE7A3 E89A1F", "mist": "D8DEE8 B9C6D3", "dim": "9AA6B6 5A6B80 E9849A", "ok": "7BE3A7 2EA060"}
HEX2 = {h: k for k, v in CH.items() for h in v.split()}
EXTRA = {"0C1422": "bg"}
PAPER = dict(bg="240 242 245", bg2="255 255 255", ink="255 255 255", fg="11 11 12", a1="201 52 5", a2="201 52 5", peach="201 52 5", gold="138 92 0", mist="58 61 66", dim="92 97 105", ok="18 122 66", hot="255 74 20", hotink="11 11 12", hi="11 11 12", panel="255 255 255")
STAGE = dict(bg="11 11 12", bg2="28 29 32", ink="0 0 0", fg="240 242 245", a1="255 74 20", a2="255 74 20", peach="255 128 84", gold="255 201 74", mist="205 208 214", dim="154 159 168", ok="123 227 167", hot="255 74 20", hotink="11 11 12", hi="255 255 255", panel="28 29 32")
DARK = "html.hl-classic, #root > .fixed, .hl-stage, .mhw, .mh-story, .mh-moment, .mh-loading, .mh-slides, .mn-hero, .mh-leader, .mh-takehero, .mh-loot, .mh-split2, .mh-boot, .mh-clipview, .mh-gridview"


def channels(css):
    def hx(m):
        k = HEX2.get(m.group(1).upper()); return f"rgb(var(--c-{k}))" if k else m.group(0)
    def rg(m):
        r, g, b, a = m.group(1).split(","); k = HEX2.get("%02X%02X%02X" % (int(r), int(g), int(b)))
        return f"rgb(var(--c-{k}) / {a.strip()})" if k else m.group(0)
    css = re.sub(r"rgba\(\s*(\d+\s*,\s*\d+\s*,\s*\d+\s*,\s*[\d.]+)\s*\)", rg, css)
    return re.sub(r"#([0-9A-Fa-f]{6})\b", hx, css)


def theme():
    css = rd(HE, "heist.css")
    i = css.index(":root {"); j = css.index("\n}\n", i) + 3
    # ink written straight onto a coloured badge is ink on every surface
    css = css.replace("rgba(7,4,13,.9), rgba(7,4,13,0)", "rgb(var(--c-bg) / .96), rgb(var(--c-bg) / 0)")   # the strip behind the "updated" pill is the ground, not a surface
    css = css.replace("color: #07040D", "color: rgb(var(--c-hotink))").replace("color: #07070B", "color: rgb(var(--c-hotink))")
    j = css.index("\n}\n", i) + 3
    root, rest = channels(css[i + 7:j - 3]), channels(css[:i] + css[j:])
    root = root.replace("'Archivo', 'Arial Narrow'", "'Anton', 'Arial Narrow'").replace("'wdth' 72, 'wght' 900", "normal").replace("'Kaushan Script', cursive", "'Familjen Grotesk', sans-serif")
    for a in ("'Barlow Semi Condensed', 'Barlow'", "'Barlow'"): root = root.replace(a, "'Familjen Grotesk'")
    rest = re.sub(r"'(Manrope|Barlow|Barlow Semi Condensed|Kaushan Script|JetBrains Mono)'", "'Familjen Grotesk'", rest)
    for a, b in (("--mn-r-card: 14px", "--mn-r-card: 6px"), ("--mn-r-hero: 16px", "--mn-r-hero: 6px"), ("--mn-r-nav: 20px", "--mn-r-nav: 10px")):
        assert a in root, a; root = root.replace(a, b)
    # capitals belong to the wordmark only: everything else is set as it is written
    rest = rest.replace("text-transform: uppercase", "text-transform: none")
    comp = "\n".join(l for l in root.split("\n"))
    theme.comp = re.sub(r"/\*.*?\*/", "", comp, flags=re.S)
    v = lambda d: " ".join(f"--c-{k}: {x};" for k, x in d.items())
    return f":root {{ {v(PAPER)}\n{comp}\n}}\n{DARK} {{ {v(STAGE)}\n{comp}\n color: rgb(var(--c-fg)); }}\n" + rest + "\n" + rd(HL, "headliners.css") + "\n" + rd(HL, "headliners-posts.css")


def fn_span(js, name):
    m = re.search(r"^function " + re.escape(name) + r"\(", js, re.M); assert m, f"function {name} not in the Heist modules"
    k = js.index("\n}\n", m.start()) + 3
    return m.start(), k


def modules(dst):
    """Heist's modules with this volume's words, minus every function headliners-screens.jsx redefines."""
    ours = rd(HL, "headliners-screens.jsx").replace("/*MARK*/", rd(HL, "mark.json").strip())
    posts = rd(HL, "headliners-posts.jsx")
    take = re.findall(r"^function (\w+)\(", ours + "\n" + posts, re.M); used = {}
    names = [f for f in sorted(os.listdir(HE)) if f.endswith(".jsx")] + ["heist-signup-text.js"]
    left = set(take)
    for f in names:
        js = rd(HL, "headliners-signup-text.js") if f == "heist-signup-text.js" else rd(HE, f)
        for n in list(left):
            if re.search(r"^function " + n + r"\(", js, re.M): a, b = fn_span(js, n); js = js[:a] + js[b:]; left.discard(n)
        for a, b in COPY:
            k = js.count(a)
            if k: used[a] = used.get(a, 0) + k; js = js.replace(a, b)
        js = "\n".join(l if ("mhInitials = " in l or "koM.round" in l) else l.replace(".toUpperCase()", "") for l in js.split("\n"))   # names and dates as people write them
        js = js.replace("(o.artBase || \"\") + ep(no).art", "hlArt(o.artBase, ep(no).art)").replace("(o.artBase || \"\") + e.art", "hlArt(o.artBase, e.art)")
        js = js.replace('<img className="mhw-logo" src={mhLogoSrc() + ".webp"} alt="Urban Playground HEADLINERS" />', '<HlMark className="mhw-logo" />').replace('<img className="mhw-logo" src={mhLogoSrc() + ".webp"} alt="Urban Playground Muscat Heist" />', '<HlMark className="mhw-logo" />')
        def one(a, b):
            nonlocal js
            assert js.count(a) >= 1, f"{f}: {a}"; js = js.replace(a, b)
        if f == "heist-wall.jsx":
            one('<div className="mhw" data-stage={stage}', '<div className="mhw" data-night={sv.no} data-stage={stage}')
            one('size="var(--cf)"', 'size="var(--cf)" head={hlEp(HL_WALL.no).heads}')
            one("const MhwPairFaces = ({ t, size, ring, dim }) => (", "const HL_WALL = { no: 0 };\nconst MhwPairFaces = ({ t, size, ring, dim, head }) => (")
            one("=> <MhwFace key={i} p={p} size={size} ring={ring} dim={dim} />)", "=> head ? <HlHead key={i} p={p} size={size} /> : <MhwFace key={i} p={p} size={size} ring={ring} dim={dim} />)")
            # a look with "hl-big" in it shows the players' own prints on a result, a call-up and the champions
            one('ring="gold" /></div>\n      <div className="mn-display mhw-fname mhw-fit">{mhwPair(w)}</div>', 'ring="gold" /></div>\n      <HlBig t={w} h={20} />\n      <div className="mn-display mhw-fname mhw-fit">{mhwPair(w)}</div>')
            for k in "ab": one('<div className="mhw-side"><MhwPairFaces t={m.t%s}' % k, '<div className="mhw-side"><HlBig t={m.t%s} h={6} /><MhwPairFaces t={m.t%s}' % (k, k))
            for k in "ab": one('<div className="mhw-callside"><MhwPairFaces t={r.m.t%s} size={13} ring="gold" />' % k, '<div className="mhw-callside"><HlBig t={r.m.t%s} h={15} /><MhwPairFaces t={r.m.t%s} size={13} ring="gold" />' % (k, k))
            one('      <div className="mn-display mhw-champname mhw-fit">', '      <HlBig t={c.team} h={12} />\n      <div className="mn-display mhw-champname mhw-fit">')
            one("      <MhwBg sv={sv} D={D} />", "      {(HL_WALL.no = sv.no) && null}\n      <MhwBg sv={sv} D={D} />")
        if f == "heist-adapter.jsx":
            one("<Screen key={route.join(\"/\")}", "<div data-night={HL_NIGHT_PAGES.includes(name) ? arg : undefined} style={{ display: \"contents\" }}><Screen key={route.join(\"/\")}")
            one("match={live} onLock={onLock} />", "match={live} onLock={onLock} /></div>")
        if f == "heist-loot.jsx":   # every finalist gets a portrait (owner, 23 Dec), not only the champions
            one('b.tier === "getaway" ? ((D.lootArt || {})[`${sv.no}/final`] || null)', 'b.tier === "getaway" ? ((D.lootArt || {})[`${sv.no}/${pid}`] || (D.lootArt || {})[`${sv.no}/final`] || null)')
        if f == "heist-night-share.jsx":
            one('["points", "Tonight"]]', '["points", "Tonight"], ["single", "Singles"]]')
            one("tables: !!N.started,", "tables: !!N.started, single: !!N.started && (N.teams || []).some(t => hlTracks(N, t.id).length),")
            one("  const ns = score ===", "  const mine = (N.teams || []).filter(t => hlTracks(N, t.id).length);\n  const [ti, setTi] = React.useState(() => Math.max(0, mine.findIndex(t => (t.players || []).some(p => p && p.id === D.meId))));\n  const ns = score ===")
            one('const body = !k ? null :', 'const body = !k ? null : k === "single" ? <HlNightSingle D={D} s={s} N={N} t={mine[ti]} ns={ns} /> :')
            one('{(k === "champions" ||', """{k === "single" && <div className="mh-lupick">
            <button type="button" className="mh-act" aria-label="Previous pair" disabled={ti <= 0} onClick={() => setTi(i => i - 1)}>‹</button>
            <select className="mh-luselect" value={ti} onChange={e => setTi(+e.target.value)} aria-label="Pair">{mine.map((t, i) => <option key={t.id} value={i}>{mhPairName(t)}</option>)}</select>
            <button type="button" className="mh-act" aria-label="Next pair" disabled={ti >= mine.length - 1} onClick={() => setTi(i => i + 1)}>›</button></div>}
          {(k === "single" || k === "champions" ||""")
        js = channels(js)
        if f == "heist-components.jsx": js += "\n" + ours
        if f == "heist-night-share.jsx": js += "\n" + posts
        open(os.path.join(dst, f), "w", encoding="utf-8").write(js)
    dead = [a for a, b in COPY if a not in used and a != b]
    if dead: print("  note: copy never matched:", dead)
    newfn = [n for n in left if not n.startswith("Hl") and not n.startswith("hl")]
    ix = json.loads(rd(HL, "prints", "index.json"))
    open(os.path.join(dst, "heist-adapter.jsx"), "a", encoding="utf-8").write("\nconst HL_PRINTS = " + json.dumps(ix) + ";\nconst HL_HEADS = " + rd(HL, "heads.json") + ";\nconst HL_REACH = " + rd(HL, "reach.json") + ";\n")
    assert not newfn, f"these replace nothing in Heist: {newfn}"


def main():
    td = tempfile.mkdtemp(prefix="hl-"); H = os.path.join(td, "brand", "heist"); os.makedirs(H)
    os.symlink(os.path.join(HERE, "ops"), os.path.join(td, "ops")); os.symlink(os.path.join(HERE, "brand", "national"), os.path.join(td, "brand", "national"))
    modules(H); open(os.path.join(H, "heist.css"), "w").write(theme())
    cl = channels(rd(HE, "heist-classic.css"))
    v = " ".join(f"--c-{k}: {x};" for k, x in STAGE.items())
    # the organiser's screens stay dark: the inherited page is a dark page
    open(os.path.join(H, "heist-classic.css"), "w").write(cl)
    os.makedirs(os.path.join(H, "posts"))
    for a, b in ((os.path.join(HL, "og-card.jpg"), "posts/og-card.jpg"), (os.path.join(HL, "logo.webp"), "heist-logo.webp"), (os.path.join(HL, "noface.jpg"), "heist-noface.jpg")): shutil.copy(a, os.path.join(H, b))

    # ── Heist's own builder, with the few strings it types itself ──
    src = rd(HERE, "build-heist-app.py")
    def sub(a, b, n=1):
        nonlocal src
        assert src.count(a) == n, (src.count(a), a); src = src.replace(a, b)
    sub('"Now Loading Muscat."', '"Every night, a different sound."'); sub('MUSCAT HEIST</div>', 'HEADLINERS</div>')
    sub('"NOW LOADING <span"', '"TEN NIGHTS. <span"'); sub('>MUSCAT.</span>', '>TEN SOUNDS.</span>')
    sub('"heist-state-v1"', '"headliners-state-v1"'); sub("← Muscat Heist<span>", "← HEADLINERS<span>"); sub('label: \\"Early arrival\\"', 'label: \\"Soundcheck\\"')
    sub('· all {month}"', '· from 4 January"'); sub('"ALL NOVEMBER", f"ALL {month.upper()}"', '"ALL NOVEMBER", "FROM 4 JANUARY"')
    sub('const t = "10";', 'const t = "11";'); sub("VOL.10", "VOL.11"); sub('"Vol.10")', '"Vol.11")'); sub("Now loading Muscat", "Doors opening"); sub("NOW LOADING MUSCAT", "DOORS OPENING")
    for a, b in (("#0F1B2B", "#0B0B0C"), ("#13202F", "#1C1D20"), ("#F26B5B", "#FF4A14"), ("#FFF4E8", "#F0F2F5"), ("#B9C6D3", "#CDD0D6"), ("#FFC9A3", "#FF8054"), ("#8E9DAE", "#9A9FA8"), ("#46566A", "#5C6169"),
                 ("#2FB7B0", "#FF8054"), ("#23908A", "#C93405"), ("#0A131E", "#000000"), ("#F59A62", "#FF8054"), ("#F5895E", "#FF4A14"), ("#24456E", "#C93405"), ("#5B6B7E", "#5C6169"), ("#F6EAD3", "#F0F2F5"), ("#F2E6D8", "#F0F2F5"),
                 ("255,244,232", "240,242,245"), ("185,198,211", "205,208,214"), ("19,32,47", "28,29,32"), ("255,201,163", "255,128,84"), ("15,27,43", "11,11,12"), ("142,157,174", "154,159,168"), ("242,107,91", "255,74,20"), ("47,183,176", "255,128,84"), ("10,16,26", "11,11,12")):
        assert a in src, a; src = src.replace(a, b)
    i = src.index("    lock = (f'<div class=\"mn-lockup\">"); j = src.index("    noface_v = ")
    mk = json.loads(rd(HL, "mark.json"))
    svg = f'<svg class="hl-mark" viewBox="0 0 {mk["w"]} {mk["club"]["h"]}" fill="currentColor" aria-label="HEADLINERS, Urban Playground">' + "".join(f'<path d="{l["d"]}" style="--i:{k}"/>' for k, l in enumerate(mk["letters"])) + f'<g class="hl-ball" style="--i:5"><circle cx="{mk["ball"]["x"]}" cy="{mk["ball"]["y"]}" r="{mk["ball"]["r"]}" fill="#CDF32A"/><path d="{mk["ball"]["seam"]}" fill="none" stroke="#0B0B0C" stroke-width="{mk["ball"]["r"] * .15:.1f}" stroke-linecap="round"/></g><path class="hl-clubline" d="{mk["club"]["d"]}"/>' + "</svg>"
    src = src[:i] + "    lock = " + repr(f'<div class="hl-bootlock">{svg}<span>Ten nights. Ten sounds.</span></div>') + "\n" + src[j:]
    sub('window.MH_SEASON = {json.dumps(S, ensure_ascii=False)};\\n', 'window.MH_SEASON = hlSeason({json.dumps(S, ensure_ascii=False)});\\n')
    # hlSeason is a function declaration, so it is hoisted above this line
    g = {"__name__": "heist_build", "__file__": os.path.join(HERE, "build-heist-app.py")}
    exec(compile(src, "build-heist-app.py", "exec"), g)
    g.update(HERE=td, H=H, DST=os.path.join(HERE, "headliners-index.html"), season=S)
    g["read"] = lambda n: rd(H, n)
    # the holding page and the precompiled step write beside HERE; keep them out of the repo root's Heist files
    g["main"]()

    # ── after: the reveal file, then restamp ──
    p = g["DST"]; s = rd(p)
    s = s.replace("<head>", '<head>\n<script>(function(){var k=/[?&]peek=([a-f0-9]+)/.exec(location.search);document.write(\'<script src="\'+(k?"/peek/"+k[1]:"")+\'/tour.js"><\\/script>\')})();if(/[?&]classic/.test(location.search))document.documentElement.classList.add("hl-classic")</script>', 1).replace("assets/fonts/heist/fonts.css", "assets/fonts/headliners/fonts.css").replace("/preview/assets/heist-logo.webp", "/preview/assets/logo.webp")
    s = s.replace('window.MH_LOGO="assets/heist-logo"', 'window.MH_LOGO="assets/logo"').replace("assets/heist-noface.jpg", "assets/noface.jpg")
    # National's archived home and wall advertise Heist as the next season; here there is nothing to advertise
    s = s.replace("https://heist.urbanpadel.om/assets/art/art-ep08-crew-1200.webp", "assets/art/art-t1-1200.webp").replace("https://heist.urbanpadel.om/assets/heist-logo.webp", "assets/logo.webp").replace("heist.urbanpadel.om", T["host"])
    s = s.replace('"previousVolume": "Muscat Heist"', '"previousVolume": "Heist"').replace("Muscat Heist is done and dusted", "Heist is done and dusted").replace('alt: "Muscat Heist"', 'alt: "HEADLINERS"')
    # HEADLINERS' own history: June Fury to Muscat Heist (National's and Heist's pages add those two live, this one cannot)
    hv = hashlib.sha256(open(os.path.join(HERE, "brand", "headliners", "history.json"), "rb").read()).hexdigest()[:10]
    s, n = re.subn(r'const NA_HISTORY_V = "[0-9a-f]+";', f'const NA_HISTORY_V = "{hv}";', s); assert n == 1, n
    vis = re.sub(r"/\*.*?\*/", "", s, flags=re.S); vis = re.sub(r"^\s*//.*$", "", vis, flags=re.M)
    for w in ("Muscat Heist", "MUSCAT HEIST", "heist.urbanpadel", "Most Wanted", "MOST WANTED", "most wanted", "Most wanted", "Wanted for", "Crew card", "EP.0", "Mastermind", "Now Loading", "Inside Man", "Getaway", "MISSION"):
        assert w not in vis, f"a Heist word is still in the page: {w!r} … {vis[max(0, vis.index(w) - 90):vis.index(w) + 60]!r}"
    for q in T["genres"]:
        for w in {q["genre"], q["album"]} - {"Rock", "Pop", "Stadium", "Encore", "Electronic"}:
            assert not re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", s, re.I), f"SECRET: {w!r} is in the page"
        assert f'"{q["genre"]}"' not in s, f'SECRET: "{q["genre"]}" is in the page'
    bid = hashlib.sha256(re.sub(r'var V = "[0-9a-f]+"', "", s).encode()).hexdigest()[:12]
    s, n = re.subn(r'(var V = )"[0-9a-f]{6,}"', r'\1"%s"' % bid, s, count=1); assert n == 1
    open(p, "w", encoding="utf-8").write(s); open(p + ".version", "w").write(bid + "\n")
    h = os.path.join(td, "heist-holding.html")
    if os.path.exists(h): shutil.copy(h, os.path.join(HERE, "headliners-holding.html"))
    shutil.rmtree(td); print(f"headliners-index.html  {len(s)//1024}KB  build {bid}")


if __name__ == "__main__":
    main()
