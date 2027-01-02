# Urban Padel — Claude Operations Context

This repo is the working base for managing **urbanpadel.om** and its associated VPS.

## Server Access

The session-start hook (`.claude/hooks/session-start.sh`) automatically:
- Installs `openssh-client` if missing
- Extracts the SSH key from the uploaded kit zip
- Downloads the chisel binary
- Opens an SSH-over-HTTPS tunnel to the VPS via `sshws.urbanpadel.om`
- Writes the `urbanpadel` SSH alias to `~/.ssh/config`

After the hook runs, connect with: `ssh urbanpadel 'echo ok'`

**If the tunnel drops mid-session**, re-run:
```bash
/tmp/chisel client --keepalive 25s --auth mouther:ca4ac97f11f618067ca6564606a226d8 https://sshws.urbanpadel.om 2200:127.0.0.1:22 > /tmp/chisel.log 2>&1 &
sleep 4 && grep Connected /tmp/chisel.log
```

## Server Quick Reference

| Item | Value |
|---|---|
| IP | 76.13.221.95 (Hostinger KVM1, Ubuntu 24.04, KL) |
| SSH user | root |
| Web root | `/var/www/urbanpadel.om/public` |
| Main site | https://urbanpadel.om (the club's front door — see below) |

## The Front Door (urbanpadel.om)

- Source: **`landing/index.html`** — deploy with `bash ops/deploy-landing.sh`.
  It lived only on the server until Oct 2026, so the one page every visitor sees
  first had no history; edit the repo copy, never the file on the VPS.
- **Rebuilt 1 Dec 2026 in TERRACOTTA** (owner: "it looks very bad", then on
  the mockup "the colors are nice, the background is a bit bland, add
  animation, urban logos as motifs but minimalist"). The same tokens as the
  court QR poster (`build-clips-qr.py`), so the sign and the site are one club.
  Mockup kept in `brand/landing/mockup/`.
- Shape: HERO ("Padel nights in Muscat.", the running volume as a tilted
  poster card) → WHAT'S ON (the series card + the UPRISING card, each in its
  OWN colours inside its card only) → ON CAMERA (record / replay via
  SaveMyPlay + the live clips row) → HALL OF CHAMPIONS (every finished volume)
  → THE CLUB (book / shop, coming soon; WhatsApp) → footer.
- **The motif is the club mark's racket as one line drawing** (`#um` symbol:
  oval head, the twelve-dot V, the ball) — one big ghost in the hero, drifting,
  its dots filling in turn; smaller static ghosts in three sections; padel
  court lines drawing themselves in. Motion is once and quiet, all
  transform/opacity; `prefers-reduced-motion` stops all of it and the page is
  whole without JS (reveals arm only under `html.js`).
- **HEADLINERS is on it since Fri 1 Jan 2027** (art: two stills of The Dial, no genre on them; picture on top, words on black below).
- **Rolling a volume over** now means: the `.now` card in the hero and the
  `.ev.live` card (link, art, logo, dates, figures), the hero's "Play …"
  button, and a new card at the TOP of `.champs` with the finished volume's
  champion. The `--live` token is the running volume's accent.
- Keep the `<!--UP:*-->` markers in the UPRISING card — `build-uprising-
  announce.py` writes the date, cadence, courts and figures into them — and the
  `#clips` / `#clips-strip` / `#player` ids the clips loader fills.
- **`node ops/check-landing.mjs` before every deploy** (`SHOTS=1` for
  screenshots): 1440 / 390 / 360 and reduced motion; fails on sideways scroll,
  clipped text, contrast against the REAL ground, a section left hidden, an
  empty clips row (it serves a cached SaveMyPlay feed), and an image stretched
  off its shape — the hero logo once rendered 502px tall from its `height`
  attribute; proved by putting that back.
- The deploy script verifies the live art is **byte-identical** to the local
  file, not merely 200: Cloudflare will happily serve a cached copy of the old
  art, which looks exactly like a successful deploy.

## Owner's Apps

### June Fury (Americano tournament)
- URL: https://americano.urbanpadel.om
- Frontend: `/var/www/americano.urbanpadel.om/public/` — local copy: `june-fury-index.html`
- API: `/opt/june-fury-api/api.js` — systemd: `june-fury-api` — port 3001
- Deploy frontend: `scp june-fury-index.html urbanpadel:/var/www/americano.urbanpadel.om/public/index.html`
- Deploy API: `scp api.js urbanpadel:/opt/june-fury-api/ && ssh urbanpadel 'systemctl restart june-fury-api'`

### WC2026 Predictions
- URL: https://predictions.urbanpadel.om
- Frontend: `/var/www/predictions.urbanpadel.om/public/index.html` — no local copy (edit live or scp down first)
- API: `/opt/wc-predictions-api/predictions-api.js` — systemd: `wc-predictions` — port 3002
- Backup: `/opt/wc-predictions-api/predictions-api.js.bak`
- Deploy: `scp predictions-api.js urbanpadel:/opt/wc-predictions-api/ && ssh urbanpadel 'systemctl restart wc-predictions'`
- Deploy frontend: `scp index.html urbanpadel:/var/www/predictions.urbanpadel.om/public/index.html`

#### WC Predictions DB Schema (PostgreSQL)
Table `wc_matches`:
```
id, home_team, away_team, home_flag, away_flag,
home_odds NUMERIC(6,3), draw_odds NUMERIC(6,3), away_odds NUMERIC(6,3),
odds_1x NUMERIC(6,3),   -- double chance Home/Draw (optional, falls back to harmonic)
odds_x2 NUMERIC(6,3),   -- double chance Draw/Away (optional, falls back to harmonic)
kickoff TIMESTAMPTZ, venue TEXT, result TEXT, group_name TEXT, stage TEXT
```

Table `wc_predictions`:
```
id, player_id, match_id, prediction TEXT,  -- '1','X','2','1X','X2','12'
odds_locked NUMERIC(10,4),  -- odds at bet placement time (locked forever)
stake NUMERIC(10,2), payout NUMERIC(10,2), settled BOOLEAN
```

Key migrations (idempotent, run in initDB every restart):
```sql
ALTER TABLE wc_predictions ADD COLUMN IF NOT EXISTS odds_locked NUMERIC(10,4);
ALTER TABLE wc_matches ADD COLUMN IF NOT EXISTS odds_1x NUMERIC(6,3);
ALTER TABLE wc_matches ADD COLUMN IF NOT EXISTS odds_x2 NUMERIC(6,3);
-- Backfill odds_locked for any bets placed before the column existed
UPDATE wc_predictions p SET odds_locked = CASE p.prediction
  WHEN '1'  THEN m.home_odds  WHEN 'X' THEN m.draw_odds  WHEN '2' THEN m.away_odds
  WHEN '1X' THEN COALESCE(m.odds_1x, ROUND((m.home_odds*m.draw_odds)/NULLIF(m.home_odds+m.draw_odds,0),4))
  WHEN 'X2' THEN COALESCE(m.odds_x2, ROUND((m.draw_odds*m.away_odds)/NULLIF(m.draw_odds+m.away_odds,0),4))
  WHEN '12' THEN ROUND((m.home_odds*m.away_odds)/NULLIF(m.home_odds+m.away_odds,0),4)
  ELSE m.home_odds END
FROM wc_matches m WHERE p.match_id=m.id AND p.odds_locked IS NULL;
```

#### WC Predictions Features
- **Odds locking**: odds captured at bet placement (`/wc/predict`), stored in `odds_locked`, used for settlement and display forever
- **Double chance**: `1X` (Home/Draw) and `X2` (Draw/Away) bet options; stored explicitly in `odds_1x`/`odds_x2`, fallback is harmonic mean: `(h*d)/(h+d)` and `(d*a)/(d+a)`
- **Auto-recalculate on odds edit**: `PUT /wc/admin/match/:id` — if match is settled and has a result, diffs old vs new payout per prediction and adjusts player balance automatically; also updates `odds_locked` on each prediction to corrected odds
- **Admin DC odds editing**: admin panel has two rows in odds form — row 1: 1/X/2, row 2: 1X/X2 (optional)
- **My Picks auto-expand**: in Fixtures tab, switching to "My Picks" filter auto-shows finished matches

### Americano + UPRISING
- URL: https://americano.urbanpadel.om — local copy: `americano-index.html`
  (it had **no copy in the repo until Oct 2026** and lived only on the server,
  the same way the landing page did; the repo is the source now)
- API: `/opt/americano-api/api.js` — systemd: `americano-api` — port 3007
- Tables: `americano_state`, `americano_photos`. The API stores the whole state
  as one JSON blob and never validates its shape, which is why UPRISING needed
  **no new API, no new port and no new tables** — it is another entry in
  `state.tournaments`.
- The API serves players live out of August Attack's DB and deletes
  `state.players` on save, so the roster is shared and never forked.
- Two formats in one app, chosen at setup:
  - **AMERICANO** — the circle method, so everyone partners everyone exactly
    once. Courts can be capped; sit-outs rotate; if the schedule cannot give
    everyone the same number of matches the table switches to points per match.
  - **UPRISING** — a court ladder. 4 courts, 9 rounds, nobody sits out, winners
    up and losers down, points worth more higher up, last round double. The
    reasoning and the simulations behind every number are in `UPRISING.md`.
- **THE KIOSK (`?kiosk`) — players enter their own results** (owner, 3 Dec
  2026, the Muscat Heist way). The round being played as big court cards and
  the table beside them; tap your court → who won → what the other pair got →
  "11–7, X & Y beat … · up to Court 2" → Lock. Needs the scorer PIN once on
  the device (30-day token); signed out, a tap opens the sign-in. Corrections
  stay on the scorer's phone (they re-deal later rounds). The Board carries a
  `Kiosk` link for scorers.
  - **TWO DEVICES NOW SCORE, AND THE API HAS NO MERGE** — `/save` replaces the
    whole blob, last write wins. So `commitScore` is READ-MERGE-WRITE: it
    fetches `/state`, applies the score to the server's copy (`applyScore`,
    same engine path as before) and saves that — unless this device holds
    unsent work (`am-pending`), in which case its own copy is newer and used.
    The kiosk passes `onlyIfOpen`: a court somebody else scored while the pad
    was open is refused with a message, never overwritten.
  - **Every screen now follows the night**: the app polls `/state` every 12s
    (6s on the kiosk) while visible, skips while a change is waiting to send,
    and drops a pull that lands after this device changed something.
  - `node ops/check-uprising-kiosk.mjs` (`SHOTS=1`): a mock API that replaces
    the blob like the real one, a mid-night UPRISING; kiosk lock reaches /save,
    another device's score appears by itself, the kiosk's next save keeps it,
    a court scored elsewhere is refused, the round completes and is dealt,
    signed-out asks for the PIN and saves nothing; plus the phone screens.
- **UI pass, 3 Dec 2026** (owner: "do all 5 now"): setup opens on UPRISING
  and the check-in list shows REGULARS (anyone in the last six nights) with
  "Show all N" — 10,818px -> 2,799px; nav labels 11.5px and "Table" for
  Standings; the Table with nothing running shows the last night instead of
  "No session"; dates read "Fri 20 Nov" (`amDay`, `amNiceName` reformats old
  "Uprising 11/20/2026" names on display); Rules opens with IN THREE LINES and
  the "1.00x swing" jargon is gone; home and Rules say "Like an Americano".
- **The UPRISING rules live in `uprising-engine.js` and nowhere else.**
  `build-americano-app.py` inlines that file into the page between two markers
  and refuses to build if the engine declares a name the app already has — the
  engine's helper was once called `pairKey`, which the app also defines, and a
  duplicate declaration is a SyntaxError that blanks the **entire** page rather
  than breaking one screen.
- Deploy: `node --test uprising-engine.test.js && python3 build-americano-app.py && bash ops/deploy-americano.sh`
- **`ops/uprising-stress.js` is the one that finds real bugs.** `node ops/uprising-stress.js 25000`
  builds that many randomised nights against the shipped engine — random field
  8–32, courts, target, shuffle on/off, planner-chosen or hand-set round counts —
  and asserts every invariant: four to a court, nobody in two places, rests
  balanced within one, each player's receipt reconstructing their table total,
  points conserved against what the courts owe, the double final applying iff
  nobody rests, the table sorted by the mode it claims, and the climb path never
  visiting a court that does not exist. It also replays a scorer correcting a
  typo three rounds back, which the unit tests never covered. The unit tests
  check cases somebody thought of; this checks the ones nobody did — it is what
  caught upClimbPath clamping to four courts on a two-court night.
- **RULES is a screen in the app**, not a document — a fifth nav tab. Every
  number on it is read from the engine (`UP.WIN`, `upCourts`, `upScoringRounds`,
  `upPlanRounds`), never typed, and it describes the ACTIVE night when there is
  one and the current setup when there is not. A rules page that can disagree
  with the scoring is worse than none: players trust it, and the first time it
  is wrong they stop trusting the table too.
- **THE INFOGRAPHIC is `build-uprising-infographic.py` +
  `ops/render-uprising-infographic.mjs`** — `brand/uprising/infographic-feed.png`
  (1080x1350) and `-story.png` (1080x1920). One page that explains the whole
  format: the ladder with its points table, the night as a strip of rounds, and
  the three rules.
  - **EVERY FIGURE IS READ OUT OF THE ENGINE, none is typed.** It runs
    `ops/uprising-facts.mjs`, the same source the announcement and the sign-up
    list use, so the court count, the points table, the round count, the
    running time and whether the final doubles cannot disagree with the app.
  - It **derives rather than states** the three things that are only true for
    some set-ups: "a win on Court 3 banks what a loss on Court 1 does" prints
    only when `WIN[3] === LOSE[1]`; the double final only when nobody rests;
    and "N matches each" is the engine's matches-each, with the uneven case
    spelled out instead of rounded.
  - **It REFUSES to build if the tagline names a different number.** `promise`
    in the JSON read "Come alone. Leave with ten." — true at fifteen rounds on
    three courts, and wrong once the default moved to twelve on four, where
    everyone plays ELEVEN. The card would have printed "eleven matches, eleven
    different partners" nine lines above "Leave with ten". It is
    **"Leave with eleven."** now; the announcement cards, their captions and
    the video still carry the old line in their shipped outputs and will pick
    the new one up when they are next built.
  - **The margin is the test, not the bitmap edge.** A card has a declared
    padding and that padding IS the design. The footer's host line ran 59px
    past the 64px padding on both sizes — and stopped 5px short of the crop, so
    every assertion that only watched 1080 was green. The renderer measures
    against the `.pad` padding box.
  - **Overlap is checked per LINE box and only across BLOCKS.**
    `getBoundingClientRect()` on a run that wraps spans the whole paragraph and
    overlaps every sibling in it, and inline runs inside one paragraph share
    line boxes by definition — a `<b>` sitting on the text around it is how
    prose works. `getClientRects()` plus "different block ancestors" is the
    only version of this check that is not all false positives.
  - Sabotage: `SABOTAGE=nofont` drops the stylesheet, `SABOTAGE=wide` squeezes
    a fixed-width cell with the wrap off. Lengthening the TEXT proves nothing —
    it wraps, the row grows taller and nothing overflows, which is a legitimate
    pass.
  - The headline does **not** scale with the canvas. A story is taller, not
    wider, and scaling the type with the height put CLIMB TO COURT ONE onto
    three lines in a 1080px box.
- **SUPERSEDED: `brand/uprising/format-card.html`** and
  `ops/render-uprising-card.mjs`. Its numbers were hand-written and are now
  wrong — it advertises "up to 15 matches" and "leave with ten" against an
  engine that says 11 and 11. Use the infographic above; this is kept only
  until somebody confirms nothing else links the old PNG. The renderer **fails if
  any element runs off the canvas** and if the display face is not Archivo at
  `wdth` 125 — the Blackout lockup once shipped with letters sliced off by the
  edge of the bitmap while every assertion passed, because they were all about
  the font and none about where the ink landed. Its numbers are hand-written, so
  re-check them against the RULES screen when the defaults move.
- **The announcement lives in `uprising-social.json`** — date, time, entry,
  prizes, cap. The FORMAT numbers are deliberately NOT in it: `ops/uprising-facts.mjs`
  reads courts, rounds, target, running time and the points table out of the
  shipped engine, so a post cannot advertise a figure the app contradicts (the
  same discipline as `blackout-season.json`). Build with
  `python3 build-uprising-announce.py && node ops/render-uprising-announce.mjs` —
  **four 1080x1350 feed cards, five 1080x1920 stories** (`story-1-name`,
  `-2-ladder`, `-3-match`, `-4-prizes`, `-5-claim`) and `CAPTIONS.txt`, which
  carries four WhatsApp posts (announcement, short, day-of reminder, "what even
  is it?"), the Instagram carousel caption and a sticker plan per story. The
  renderer sizes anything named `story-*` at 1920 and everything else at 1350,
  and fails on any element that runs off its canvas; pass `PW_CHROMIUM` in a
  container where Playwright has no headless shell.
- **The sign-up list is `ops/uprising-signup.py`** — the WhatsApp numbered sheet
  people reply into, the sibling of `ops/signup-post.py` for Blackout. Two
  differences that matter: it counts 16 **people**, not teams (Blackout asks for
  "name + partner", and assuming you need to find one first is the single most
  likely reason somebody does not reply), and the cap is `min(cap, engine
  players)` rather than a typed 16, so it cannot take names for places that do
  not exist. `--full` prepends the format block for a group that has not seen
  the cards; the two write different files so a run of one does not take the
  other away. Palette is 🟩/🟪 and nothing else — WhatsApp has no colour, and a
  post wearing six unrelated emoji reads as spam rather than as a series.
- **The short list does not explain the format — the LINK does.** The default
  post is four lines, the link, and the numbered list. The explaining moved to
  the **link preview**: `americano-index.html` carries `og:` tags between
  generated markers and serves `og-card.jpg` beside it, so the unfurl under the
  post is the format. The link sits *above* the list, where the preview renders,
  not at the bottom as a footnote.
  - The tags are **generated by `build-uprising-announce.py`**, not typed: the
    description carries the date, which is right for a month and quietly wrong
    after that, on the one surface nobody re-reads. The builder refuses if the
    markers are missing and warns if the description passes 150 characters,
    which is roughly where WhatsApp cuts it.
  - `og:image` must be an **absolute** URL (a relative one is silently ignored)
    and small: WhatsApp fetches it inline while you type and drops anything
    much over ~300KB, showing a bare grey row instead. `ops/make-og-jpeg.py`
    takes the 2x render down to 1200x630 JPEG and steps quality until it fits
    — currently **68KB at q88**.
  - The image is a separate file on the VPS, so deploying the app alone does
    not ship it:
    ```bash
    python3 build-uprising-announce.py && \
      PW_CHROMIUM=... node ops/render-uprising-announce.mjs && \
      python3 ops/make-og-jpeg.py
    scp brand/uprising/posts/og-card.jpg urbanpadel:/tmp/og-card.jpg
    ssh urbanpadel 'cp /tmp/og-card.jpg /var/www/americano-app/public/og-card.jpg'
    python3 build-americano-app.py && bash ops/deploy-americano.sh
    ```
    Verify with the crawler's own eyes, not the browser's:
    `curl -s -A "WhatsApp/2.23" https://americano.urbanpadel.om/ | grep og:`
    and check the served image is **byte-identical** to the local one.
- Each story card repeats the name and the date, because a story is watched one
  frame at a time and most people see one of the five. The deep top/bottom
  padding is not whitespace for its own sake — Instagram draws its own chrome
  over roughly the top 170px and the reply bar over the bottom 200px.
- **The champion's prize is a voucher and every line says so.** `championPrizeKind`
  in the JSON prints under the figure on the cards and inside the sentence in the
  copy. "Champion takes 15 OMR" reads as cash, and somebody arriving expecting
  notes was misled by our own poster.
- **The brand faces are vendored in `brand/fonts/`** (`ops/vendor-fonts.py`,
  Archivo + JetBrains Mono, Latin subsets, ~446KB). Chromium in this container
  does **not** trust the agent proxy's CA, so a `<link>` to fonts.googleapis.com
  fails with `ERR_CERT_AUTHORITY_INVALID` — and a webfont that fails to load is
  not an error, it is a silent fallback. The whole five-card story series once
  rendered in **Times** with every assertion green.
- Both renderers now prove the face was really **drawn**, not merely asked for.
  `getComputedStyle().fontFamily` reports the family in the stylesheet whether or
  not it loaded, and `document.fonts.check()` answers *true* with zero faces
  loaded — so the only honest test is to measure a probe string in the face and
  in one it cannot be (`monospace`, `serif`) and fail if the widths match.
  Proved by deleting the stylesheet link: `FONT NOT LOADED: Archivo,
  JetBrains Mono`, exit 1.
- **Both renderers check the INK, not just the box.** An element can sit inside
  the canvas while the text in it runs out the side — `scrollWidth > clientWidth`
  is the test. UPRISING at 184px lost its G off the right edge of the hero and
  the old box-only check passed it, which is the same failure DESIGN.md records
  for the Blackout lockup. Display type that must fill a width carries
  `data-fit` and is shrunk after `document.fonts.ready` (the fallback face
  measures narrower than Archivo at `wdth` 125, so sizing before that sizes
  against the wrong letters).
- **The shuffle SETS the ladder, it does not nudge it.** `upShuffleLadder`
  ranks everyone by their shuffle **margin** and deals the courts from that:
  biggest win on Court 1, biggest loss on the bottom. Anyone who rested the
  shuffle has no margin and goes to the middle, the same way `upSeedLadder`
  treats a player with no form.
  - It used to be an ordinary round — you moved one court from wherever the
    draw put you — so the draw still decided most of your start. Measured over
    3,000 equal-skill nights at 16 players on 4 courts, check-in order was
    worth **1.20x** in final points (61.7 against 51.2). It is **1.00x** now,
    at every field size from 9 to 24, and competition is unchanged: the best
    player wins 24.1% of nights, top-3 56.2%, rank error 3.18 (was 3.26).
  - **Ties are broken by the rest rota, never by id.** `upSeedLadder` ties by
    id too, so on night one the draw IS id order — breaking the margin ties the
    same way quietly rebuilt the very order the shuffle exists to destroy. Each
    seat averaged identical points while grouping by seeded court still showed
    1.25x at 24 players. The rota is a random permutation drawn once and stored,
    so it is stable across reloads and owes the draw nothing.
  - **`upLadderOrder` had the same fault**, and it is the one that compounds:
    level on court and on points, it seated the earlier id higher every round
    for the whole night. That was the residual 1.16x at 20 players. Both now
    tie-break on the rota. If you add another tie-break anywhere in this engine,
    do not reach for the id.
  - The shuffle ladder is computed against the courts the **shuffle round** was
    played on, not the night's current count, so a mid-night court change does
    not re-deal it.
  - Both the RULES screen and the home page say the margin decides it, because
    it changes how people play that match — a 11-2 shuffle win from the bottom
    of the draw opens on Court 1.
- **A night is 12 ROUNDS ON THE BOARD by default**, shuffle included — the
  owner's call after the first one ran to 14 and felt long. `UP.ROUNDS` is 12
  and means the TOTAL, the same thing `numRounds` counts and `upRoundsTotal`
  falls back to; at first-to-11 a round is ten minutes, so twelve is two hours
  of play.
  - The organiser's own field is still **scoring** rounds — "asked for 15 and
    given 14 is the wrong kind of surprise" — so only its DEFAULT changed, to
    `defaultScoringRounds()` = `UP.ROUNDS` minus the shuffle count. Picking two
    shuffle rounds therefore still gives twelve on the board, not thirteen.
    That helper lives in the app and is deliberately **not** `up`-prefixed:
    that prefix is the engine's, and `build-americano-app.py` refuses any
    `up*()` call it cannot find in the engine (it caught this).
  - The setup default is now **"Set rounds myself"**, not the 2h30 clock —
    the chip reads `Set rounds myself · 12 rds` and the clock chips are still
    there. Checked in a browser at 1, 2 and 0 shuffle rounds: 12 on the board
    every time, and the uneven-rest warning still fires (16 on 3 courts with
    10 scoring rounds).
  - If you change `UP.ROUNDS`, the tests follow it — they used to hard-code
    the nine beside the constant and broke when it moved.
- **The shuffle can be 0, 1 or 2 rounds.** `night.shuffle` is a COUNT, read by
  `upShuffleRounds` — `true` still means 1, so nights created before this keep
  working. Chosen on the setup screen; margins SUM across the shuffle rounds,
  and round 2 is itself seated from round 1's margin ladder.
  - One shuffle round is one data point per player, and a single 11-1
    thrashing can put a good player on the bottom court for the night. Measured
    at 16 players on 4 courts over 3,000 nights, the opening ladder separates
    the strongest quarter from the weakest by **0.60 courts after one shuffle
    and 0.83 after two**; the best player then takes the night 24.4% of the
    time against 23.6%, with the same clock, because the second shuffle costs a
    scoring round.
  - The shuffle rounds come off the TAIL of the rest rota, walking backwards,
    so they never consume a scoring round's rest slot and nobody sits out both.
  - `upPlanRounds` subtracts the real count; planning for one would overrun the
    finish time by a round.
- **Nobody partners the same player two rounds running.** `upPairCourt` ranks
  the four by running total and pairs 1+4 v 2+3, skipping any split that
  repeats a partnership. There are only three ways to split four players, so a
  court whose four stay together exhausts them in three rounds — and the
  fallback used to return `splits[0]`, the closest match, which is very often
  the pairing those four had **last round**. Measured on a 12-player, 3-court,
  13-scoring-round night: the fallback fires on 27% of courts and produced
  **14 back-to-back repeats a night**, about one per round. It now takes the
  **least recently used** split (`upPairLastUsed` maps a pair to the round it
  last appeared in, and a split is only as fresh as its freshest half), which
  cannot pick last round's while any other exists.
  - **0 back-to-back at every field size from 8 to 24**, and fewer repeats
    overall (30.7 a night against 33.1 at 12 players) because spreading the
    splits delays exhaustion. Both tests fail against the old fallback —
    checked by sabotage, `p07 and p04 partnered again in round 10`.
  - Repeats of *older* partnerships are unavoidable and are not a fault: 8
    players on 2 courts has only 28 possible pairs and plays 30 slots.
- **IN THE DECIDING ROUND THE TOP TWO ARE NEVER PARTNERS.** 1+2 v 3+4 is the
  most lopsided of the three splits, and in the last round it does not merely
  make a bad match — it takes the title out of the leaders' hands, because
  they both win or both lose and the night is settled by who they drew.
  `upPairCourt` takes a `decider` flag (`roundNum === upRoundsTotal`, the same
  basis the doubling uses) and excludes that split outright, fresh or not;
  two candidates always remain, so the court can always be seated.
  - **This is what the least-recently-used rule above cost on night one.**
    Round 13 was the planned final; all three splits on Court 1 had been
    used, the closest (1st+4th v 2nd+3rd) had been played in round 12, and
    LRU reached past it for the lopsided one last seen in round 4 — putting
    Abdu (1st, 68) and Abo Sam (2nd, 66) together. The organiser had to add a
    fourteenth round to undo it. Measured over 4,500 nights at 8/12/16
    players: the old fresh-first rule paired the leaders in the last round on
    **2.7%** of nights, LRU without this guard on **29.7%**, and with it on
    **0%** — the 3.1% the harness still reports are all cases where 2nd and
    3rd are LEVEL on points, where the leader must partner one of two
    indistinguishable players. Back-to-back repeats stay at 0.
  - Freshness is worth nothing in the last round — nobody partners anybody
    again — so there is no trade here, only a rule that was missing.
  - Extending the night afterwards does NOT re-pair the round that was the
    decider when it was dealt, exactly as it does not un-double it.
- **The table is ON THE BOARD**, under the courts, as it stands after the round
  on screen — scroll back to round 3 and you get round 3's, the same convention
  the ladder above it already uses. Built with `calcStandings`, never
  re-derived: a board that can disagree with the Standings screen is worse than
  one that makes you switch tabs. Whoever is resting the round on screen is
  dimmed, so the rester is findable without reading all thirteen rows.
- **`isEvenSchedule` must ask the ENGINE, not assume.** It returned `true`
  unconditionally for UPRISING on the grounds that "nobody ever sits out" —
  which is only so when the field is a multiple of four. At 13 players on 3
  courts one rests every round, `upStandings` ranks on points per round, and
  the screen printed raw totals beside that order: **rank 2 showed 38 points
  sitting above a rank 3 showing 40**, with nothing on screen to explain it.
  It now returns `!upUneven(t)`, which is the engine's own answer.
  - The warning line quotes `r.played` for UPRISING, not `scheduledMatchCounts`
    — that counts every appearance on a court INCLUDING the shuffle, so it
    would have printed "10-11 matches" under a table built from 9-10.
  - Checked in a browser both ways: 16 on 4 courts shows raw totals and no
    warning, 13 on 3 shows the average with the total in brackets.
- **THE NIGHT OF 17 OCT 2026 WAS LOST, AND THE SAVE WAS SILENT.** 32 POST
  /save, 17:55 to 19:37, **every one a 401**, no login all day, and
  `americano_state.updated_at` still reading 10 Oct. The phone kept a stale
  `am-role` in local storage but no valid token, so the UI stayed fully
  editable while nothing reached the server; the app held the night only in
  React state and the first refresh replaced it with the week-old server copy.
  The cause was one line: `}).catch(() => {});` — no `res.ok`, no status, a
  rejected save indistinguishable from a successful one.
  - **`persist` mirrors to localStorage BEFORE the network**, under `am-state`,
    with `am-pending` as the claim that this device is ahead. Only a successful
    save clears it. On load, if pending is set and the local copy records MORE
    SCORED MATCHES than the server's, the app offers to restore it — offered,
    never applied, because another phone may have saved since and silently
    overwriting that turns one lost night into two. Counting rounds is not
    enough: six scores locked without a new round is the commonest way to lose
    work and leaves the round count identical.
  - **A failed save raises a banner that cannot be missed or dismissed**, and
    it is `position: sticky; top: 0` ABOVE the sticky header. In normal flow it
    scrolled away the moment the scorer moved down to a court, which is where
    they spend the whole night — the DOM assertion passed while the banner sat
    above the fold, and only a screenshot showed it.
  - **A 401 is not retried** — the token is the problem and only the PIN fixes
    it, so the banner opens the login sheet. Everything else retries every 15s,
    which is what the 13-minute reboot that night needed.
  - **Signing in flushes immediately.** Without it the banner stays red until
    the next score, and a night that ends just after signing in never saves.
  - Replayed headlessly end to end: stale token -> banner + mirror, refresh ->
    restore offered, restore -> night back, PIN -> banner clears and pending
    clears; and a local copy BEHIND the server is correctly not offered.
- **THE ROOT CAUSE WAS A ROLE THAT OUTLIVED ITS TOKEN.** `TOKEN_TTL` was
  **12 hours** while `am-role` in local storage had no expiry at all, so any
  scorer who signed in more than half a day before a night — Friday setup for
  a Saturday night — opened a fully editable board holding a dead token. It
  was not a fluke; it would have happened every week.
  - The token is `role.exp.sig` with exp in plain seconds, so the app reads it
    locally — no network call, no new endpoint. `liveToken()` clears **both**
    the token and the role once exp has passed, and the role is seeded from it,
    so the UI can no longer claim a permission the server will not honour.
  - `TOKEN_TTL` is now **30 days** (`ops/raise-americano-token-ttl.py`, backup
    at `/root/api.js.bak-*`), which spans a month of Saturdays. The PIN is a
    shared club code on a scoring phone, not a bank credential; a phone that
    stays signed in is the point.
  - Checked both ways in a browser: a token two days past exp signs out and
    cannot score, a 30-day token stays signed in.
- **The logout trap, for anyone on an old build.** The logo only opens the
  login when it thinks you are signed OUT, so a stale role made the PIN
  unreachable — the only way in was to tap the role pill in the header to log
  out first, then the logo. The banner opens the sheet directly now.
- **`americano_state` has NO history table**, unlike `aa_*`, `ss_*` and `bo_*`
  which all carry `*_state_history` and `*_recovery_dumps`. A successful save
  can still overwrite a good one with no undo, and two phones scoring at once
  is last-write-wins. Not addressed.
- **Do not deploy while a night is being played.** The 17 Oct build went out at
  18:51, mid-session. It did not cause the 401s and cannot reload an already
  open page, but shipping into a live night is how a bad build would.
- **A corrected score RE-DEALS the rounds after it** (`upRedealFrom`). The app
  deals the next round the instant the last score of a round is locked, so by
  the time a typo is spotted the wrong round is already on the board. It used
  to stay there: the first UPRISING entered round 3's Court 1 as 10-11,
  corrected it to 11-10, and round 4 kept the losers on Court 1 and sent the
  winners down — repaired by hand against the database. It bit again on 17 Oct.
  - Every round after the corrected one with **nothing scored in it** is
    re-dealt from the corrected history. A round with so much as one score is
    history and is left alone — the same rule the mid-night court change uses.
    A correction cannot reach back into matches people have already played,
    which is right: those happened.
  - A doubling already stamped onto a re-dealt round survives it. The stamp is
    a fact about the night's length, not about who is playing.
  - Three unit tests, proved to fail against the old behaviour by making
    `upRedealFrom` a no-op, plus the correction driven through the real score
    pad in a browser: round 4 re-dealt, rounds 1-3 untouched, the new round
    agreeing with `upCurrentCourts` player for player.
- **Margin is for the shuffle and nothing else.** Scoring stays flat 8/6/4/2 and
  ignores the score; pairing within a court still ranks on running court-points.
  Measured over 104,000 courts, ranking the pairing on point difference instead
  cuts the mean skill gap between the two pairs from 0.3328 to 0.3269 — 1.8%,
  against 0.1550 for perfect knowledge and 0.5982 for the worst split. The
  bottleneck is which court you are on, not how the four of you are divided, so
  it is not worth a rule players would have to be told about.
- **Walk-ins are added from the CHECK-IN screen**, not the Admin tab. Type a
  name into the roster search and the button under it creates the player and
  ticks them in, in one tap. 314 names sync from the series DB and somebody
  always turns up who is not one of them; the only route in used to be the
  Admin tab, which is admin-only and — since the nav now hides before a night
  starts — unreachable for a scorer.
  - Two duplicate guards, both tested: if the typed name already exists the
    button says **Check in <name>** and ticks that person instead of forking
    the roster, and it disappears entirely once they are checked in. Matching
    is case-insensitive.
  - Guests persist under `state.guests`. The API deletes `state.players` on
    save (the roster is a live read from August Attack's DB) but leaves
    `guests` alone, so a walk-in survives the night and is in the list next
    month.
  - **Joining an UPRISING night ALREADY IN PROGRESS is still not possible** —
    "Late arrival" remains Americano-only. `upValidate` checks each round's
    rest count against the CURRENT field size, so adding a seventeenth player
    at round 6 fails validation on rounds 1 to 5. The same per-round-history
    fix the court change needed would do it; it has not been done.
- **NOBODY MOVES MORE THAN ONE COURT FROM WHERE THEY LAST PLAYED.** The
  owner's rule, called live on 24 Oct 2026: Khalili lost on Court 1 in round 2
  (down to 2), rested round 3, and the round-4 overflow put him on Court 3.
  Two legal single steps — but one happened while he was off court, so from
  the side of the court he went 1 to 3 without playing a ball.
  - It is a **cap, not an exemption**, which is why it succeeded where the
    returner-first rule failed. It protects nobody from the overflow; it
    limits how far the overflow can carry you and then picks the person who
    can absorb it without breaking their own cap.
  - **A player who just won is NEVER the one moved to make room.** If the only
    candidate won, the swap does not happen and the jump stands. That order
    was settled the hard way the same night: a winner pushed back down happens
    in front of everybody and contradicts the one line on the board, while a
    jump is noticed by the player it happens to and explains in a sentence.
  - "Just won" means **the round just played**, not the last match they
    played. Amjad won in round 2, took the court it earned him and then
    rested, so he had nothing outstanding and was the right person to absorb
    round 4's overflow. The looser test pushed Reaf down instead, and Reaf had
    won round 3.
  - **It reduces, it does not eliminate.** Measured on identical nights, 2,000
    round transitions at 13/14/15/17 players: two-court jumps **189 -> 55**,
    winners pushed down **42 -> 43**. A big win on the first and a wash on the
    second, and the test asserts those bounds rather than zero — with more
    claims than seats, somebody who did not lose goes down every round.
  - **Winners being pushed down is NOT caused by any of this** and predates
    all of it: the plain ladder slice does it 42 times in 2,000 transitions.
    What the withdrawn returner-first rule did was make it hit Rawas in the
    one round everybody was watching.
  - With nobody resting nothing fires: every player's last appearance is the
    round just played and every move is exactly one court.
- **THE CAP MUST NOT RUN AFTER THE SHUFFLE — 4 DEC 2026, found live.** The
  one-court cap above assumed every move is one step, which is never true out
  of the shuffle: the margin ladder SETS the courts and jumps are its point.
  Capped, Ahmed & Musaab (won by 3 on Court 3) were held on Court 2 and the
  pair that LOST Court 2 (Said Habsi & Faisal) went UP to Court 1 to fill the
  gap — and flipping Court 2's score just moved the other pair up instead.
  `upBuildRound` now skips the cap when the round just played was a shuffle
  (`afterShuffle`). Round 2 of 4 Dec was re-dealt on the server from the fixed
  engine before it was played (backup `/root/americano_state-before-redeal-*`).
  Deployed the same night at the owner's request ("fix it quickly"); open
  pages keep the old build until reopened (the version check runs on load).
- **A REST NEVER MOVES YOU — TRIED, AND WITHDRAWN MID-NIGHT ON 24 OCT 2026.**
  Whenever anybody rests there are more claims on the seats than seats, so
  somebody who did not lose a match goes down every round and the overflow
  cascades. Slicing the ladder into fours made it the player who had just
  rested, every time — demoted on 10.6% of returns. Seating returners first on
  the court they held fixed that, passed 79 unit tests proved by sabotage,
  25,000 stress nights, 6,000 court-change nights and the fairness sweep, and
  was deployed the afternoon of the first night that would use it.
  - **It lasted four rounds.** Round 4: Court 2 had SIX claims. Khalili and
    Amjad had rested round 3 and held it, so they were seated first and
    **Ahmed Rawas — who had just won 11-3 on Court 3 — was pushed down
    instead, while his partner Reaf went up.** It split a winning pair, in
    front of everybody, against the one promise the board and every poster
    makes: win and you go up.
  - That is a worse failure than the one it fixed. A returner quietly losing
    a court is invisible; a winner denied the climb he just earned is not.
    **Visible correctness beats measured fairness on a social night.**
  - Reverted and deployed mid-night, and round 4 re-dealt in the database with
    `fixr4.js` (backup `/root/americano_state-1901.sql`). The round had no
    scores in it, which is the same rule the app's own re-deal uses.
  - **Nothing here was caught by any harness**, because every one of them
    asserts structure — four to a court, nobody twice, points conserved — and
    this was a question of WHO, which only looks wrong to somebody who knows
    they just won. The three unit tests and the stress assertion are parked,
    not deleted: they are the spec for whatever replaces the rule.
  - **The likely right rule, unmeasured:** the overflow should fall on whoever
    did NOT just win — protect winners first, then returners, then losers.
    That needs measuring, not a third guess during a live night.
  - **THE REAL LESSON: do not ship a scheduling change the afternoon of the
    night that first exercises it.** The rule against deploying into a live
    night was followed to the letter and missed the point — the damage was
    done by a deploy hours earlier, into a field size that had never run.
- **STILL NOT FIXED, and it is NOT the same thing: resting the first scoring
  round costs you points, not position.** At 14 on 3 over 15 rounds, 20,000
  equal-skill nights, the pair that first rests in round 2 wins the night
  **5.4%** of the time against a 7.2% average — **z = -13.5**, against a
  permutation-control noise floor of **1.04x**. Seating returners properly did
  not move this at all, because it was never about the court: you miss a round
  while the field is still bunched, and the ladder compounds from there.
  Ranking the band on points per round does not fix it either (1.38x -> 1.25x,
  and it moves the penalty onto late resters), nor does a second shuffle round
  (it relocates it to round 3, z = -10.2). All measured, none shipped.
  - Resting the SHUFFLE is fine, slightly good even — it scores nothing, so
    there is nothing to come back behind on.
  - It is not a court-protection problem, which was the intuition worth
    checking: controlled against players who PLAYED the same court in the same
    round, resting on Court 1 is 0.88x and on the bottom court 1.45x.
- **The ladder strip dims whoever is resting.** It shows where everyone
  STANDS, resters included, because holding your court through a rest is the
  rule. With nobody resting it always agreed with the match cards below it; at
  14 players it stops, and the rung read "A · B · K · L" while A and L sat in
  RESTING a few lines down. Same convention the standings table already uses.
- **GUESTS ARE A DEAD END, and `ops/promote-guests.py` is the way out.**
  `state.guests` is local to this app: the roster is a live read from August
  Attack's table and `/save` deletes `state.players`, so a walk-in added on the
  check-in screen is pickable next week but holds no series or all-time points
  in any volume and is invisible to Blackout. On **24 Oct 2026 seven of the
  fourteen playing were guests**, and 20 had accumulated against a 286-name
  roster.
  - **Do not promote them blind.** Several are people who already have a
    record: matched against the roster, "Al muatasim" is Muatasim (1.00 once
    the article is folded), "Khalili" is Khalil (0.92), "Harith" is Alharith
    (0.86). A second record splits one person's history permanently and is far
    harder to undo than it was to cause — see the Ghassan/ghassan pair.
  - So every guest needs a decision and the script refuses to build without
    one: `new`, a roster id to merge into, or `skip`. `--write-template`
    writes `ops/guest-decisions.json` with candidates and scores and every
    decision `null`.
  - A promotion keeps the guest's OWN id, so every night they have played
    still points at them and nothing is rewritten. A **merge** rewrites the id
    everywhere in `americano_state` — playerIds, each round's teams and
    sit-outs, the rest rota and `ladder0` — including OBJECT KEYS, because the
    ladder and court maps are keyed by player id and a value-only walk leaves
    a merged player standing on their own old court.
  - **It refuses a merge that would put one person on two courts in the same
    night** (proved: "Rami and Abdu Aghbari are both in Uprising 10/10/2026").
  - Run it with no night being played: `DRY=1` first.
  - The roster has duplicates of its own — Mohammed, Khalid, Muhanad and Mohd
    each appear twice. Not addressed.
  - **The real fix is upstream and not built:** the check-in walk-in button
    should write to the shared roster rather than to `state.guests`, which
    needs a new write route on the Americano API, since `/save` deliberately
    refuses player writes.
- **`ops/uprising-fairness.js` is the fairness audit** (`node
  ops/uprising-fairness.js 1500`). Every player is given identical skill, so
  anything that shows up is the format and not the padel. It sweeps 8 to 24 and
  asks four questions: does everyone get the same number of MATCHES, the same
  number of RESTS, does the DRAW predict the finish, does WHEN you rest predict
  it. The last two should read 1.00x; it fails above 1.05x.
  - Current result: **the draw and the rest rota are 1.00x at every field size**
    (1.03x at 19 and 23, inside noise). Rests are within one everywhere.
  - Equal play holds everywhere EXCEPT **17, 19, 21 and 23 on four courts**,
    where the only even round count is 17/19/21/23 scoring rounds — three hours
    plus — so the planner fills the clock instead and some play one more match.
    `upUneven` then puts the table on points per round, which is the designed
    answer, not a hole.
- **The setup screen RECOMMENDS a round count**, as the first chip in the
  "Everyone off court by" row: `Recommended · 15 rds`. It sets the organiser's
  own scoring-rounds field, so tapping it is the same as typing the number.
  - `recommendedScoring()` (app-level, deliberately not `up`-prefixed) takes
    the even counts from `upFairRounds` and picks the one landing CLOSEST to
    the club's usual night — `UP.ROUNDS` rounds at whatever target is set —
    rather than the longest that fits three hours. At 15 players the longest
    is 16 rounds and 2h40 when 11 rounds is just as even and finishes at 1h50.
    With nobody resting every count is even and `upFairRounds` returns null,
    so the norm itself is the answer.
  - **The clock chips are even only by luck.** They fill the time: at 15
    players "2h30" lands on a count where some play one more match than
    others. That is what the recommendation exists to stop an organiser doing
    by default.
  - Checked in a browser at 13, 14, 15 and 16 — recommends 14, 15, 11 and 12
    rounds on the board, and the advisory confirms equal play at each.
- **The round count does NOT carry across field sizes**, which is the trap on
  a night where turnout differs from the plan. On 3 courts: 13 players is even
  only at 13 scoring rounds, 14 at 7 or 14, and 15 at 5, 10 or 15. Setting up
  15 players with the 14 that was right for 14 players quietly breaks equal
  play. 12 and 16 rest nobody, so any count is even and the double final
  returns.
- **The setup screen states all of this before the night starts**, and the
  Rounds sheet restates it whenever the organiser moves the finish line: how
  many rounds, how many MATCHES EACH, whether that is the same for everybody,
  and which round counts would be even if it is not. Both print matches-each in
  volt when it is even and warn-red when it is not.
  - It printed the ROUND COUNT as "matches each" until Oct 2026 — "13 matches
    each" and, one clause later in the same sentence, "plays 9". Rounds and
    matches-each are the same number only when nobody rests.
  - **"Matches each" is SCORING matches. Court time is a third number.** The
    shuffle is deliberately kept off the rest rota, so at 16 on 3 courts
    everyone plays 9 scoring matches but twelve of them play 10 matches in
    all. That is not a leak: whenever anybody rests, total court time cannot
    divide the field evenly at ANY size — the slots simply do not go — so the
    unevenness has to land somewhere, and it is put on the one round that pays
    nothing rather than on the rounds that decide the night. Both the setup
    advisory and `ops/uprising-fairness.js` now print court time beside
    matches-each instead of leaving the difference implicit.
- **The night can be lengthened or shortened MID-NIGHT** — "we have the court
  for one more". `Rounds` on the board, beside `Change courts`; `upSetRounds`
  does it. It cannot go below the rounds already played, nor below one scoring
  round.
  - **A round's doubling is FROZEN onto it once played** (`upRoundDoubled`
    reads `round.doubled` if set, else derives). Without this, adding a round
    stops the old final being the final and silently un-doubles a round people
    watched: measured, the leader went from 32 points to 24 without a ball
    being hit. `upSetRounds` stamps every completed round before the finish
    line moves.
  - A consequence worth saying out loud, and the sheet does: extend AFTER the
    final has been played and the night ends with TWO double rounds — the old
    one keeps its points because they are already on the board, and the new
    last round doubles as well. You cannot take points back.
  - `ops/uprising-courtchange.js` now moves the finish line on about 40% of its
    nights as well as changing the courts, asserting that no played round's
    matches change and no points on the board move. Instrumented to confirm the
    path actually runs — 1,266 of 3,000 nights, not a vacuous pass.
- **The lockup is `brand/uprising/lockup.html`**, rendered by
  `node ops/render-uprising-lockup.mjs` to two TRANSPARENT PNGs:
  `uprising-lockup.png` (volt, for dark) and `uprising-lockup-dark.png` (near
  black, for light). A transparent file goes wherever somebody drops it, and
  one ink only works on half of those places.
  - `omitBackground: true` on the element, whose 90px padding IS the margin —
    the glow reaches 60px, and a halo sliced square at the file edge looks
    like a bad export on every background.
  - The renderer reads the PNG back and checks the **alpha is real**: corners
    transparent, not wholly transparent, and under 90% opaque, because an
    opaque dark rectangle looks perfect on a dark slide and ruins a white one
    with nothing on screen to tell you which you have. It also sweeps the
    outer rows and columns for ink touching the crop.
  - The tagline is tracked out to the wordmark's measured width at render
    time, after `document.fonts.ready` — a lockup reads as one object only
    when its two lines share an edge, and the fallback face measures nothing
    like Archivo at `wdth` 125.
- **The champion's sticker is `brand/uprising/winner-sticker.html`**, rendered
  with the feed card that uses it by
  `node ops/render-uprising-winner.mjs --name "..." --points 104`:
  `winner-sticker.png` (transparent seal, to drop on a photo of the winner) and
  `winner-post.png` (1080x1350, the seal on a lit backdrop). The name, points,
  date and night label are **arguments**, so next month needs no code change;
  the night and the date are on the seal itself, because a sticker outlives the
  caption it was posted with.
  - The post page `<img>`s the PNG the sticker step just wrote, so the card can
    only ever show the file that actually gets handed out.
  - **The seal is a solid dark disc and carries NO outer glow.** The first
    version had a 70px volt halo, which is invisible on black and a cyan smear
    on anything else — and a transparent sticker is for dropping wherever
    somebody likes. The glow belongs to `winner-post.html`, which has a
    background to light. Checked composited on white, cream and a mid-tone.
  - The rim text is SVG `textPath` (CSS cannot set type on a circle). **Both
    arcs run left to right**; the bottom one sweeps the other way, because
    carrying on clockwise from the right sets the words mirrored — which is
    exactly how the first render came out.
  - Same checks as the lockup renderer: real alpha, no ink at the crop edge,
    and the face measured against one it cannot be. The font probe asks for
    **Archivo italic**, the style the page actually uses: a face nothing on the
    page draws is never fetched and measures as the fallback, which reported a
    failure when nothing was wrong.
  - With no `--points` the line is **omitted**, not defaulted — it defaulted to
    "CHAMPION", which the kicker above the name already says, and the first
    card went out saying it twice.
- **urbanpadel.om carries an UPRISING panel**, between NOW PLAYING and THE
  CLUB, under a heading spliced from `cadenceLine` (EVERY FRIDAY). It is NOT a
  volume and must not
  read as a second NOW PLAYING: its own accent (`--volt` #00F5C8) against the
  running series' lime, and the wordmark is set as TYPE because there is no
  UPRISING lockup asset.
  - The date and figures sit between `<!--UP:WHEN-->` / `<!--UP:FACTS-->`
    markers and are written by `build-uprising-announce.py` from
    uprising-social.json. Deploy with `bash ops/deploy-landing.sh`.
  - The wordmark is `clamp(34px,11.6vw,76px)`, not 13.5vw: at 414px it needed
    365px in a 346px box and lost its G off the edge — Archivo at `wdth` 125
    italic is far wider than any fallback measures. Checked at 320, 360, 375,
    414, 768 and 1100.
  - The page's Archivo request had to gain its `ital` and `wdth` axes for this.
- **Courts can change MID-NIGHT**, which they could not before — a court frees
  up or is taken away at 7pm and the alternative used to be abandoning the
  session. `Change courts` is live on an UPRISING board and does NOT call
  `rebuildTail` (that is the classic Americano circle method and would overwrite
  the ladder); it sets `courtCount` and the next round is dealt on it.
  - **Every round carries its own court count** — `upRoundCourts(r)` is
    `r.courts.length`, a fact about history. `upCurrentCourts`, `upValidate`
    and `upClimbPath` all resolve each round against the count IT was played
    on, so gaining a court at round 7 cannot reach back and drop somebody into
    a Court 4 that did not exist in round 2. The final court map is then
    clamped to the current count, which is what brings down anyone left
    standing on a court that has gone — including whoever was resting when it
    went, since no round moves them.
  - The app deals the next round the instant the last score is locked, so by
    the time the organiser opens the sheet the round on the board is already
    drawn on the OLD count. If it has **no scores in it** it is re-dealt; a
    round with so much as one score is history and is left alone. Without this
    the change lands a round later than it was made — the round the court
    actually became free.
  - `upDoubleFinal` reads the LAST ROUND'S OWN sitOuts once it has been played,
    not the night's current setting, so taking a court away afterwards cannot
    retroactively un-double the decider and move every total on the table.
  - Rests cannot come out even across a change — the rota stops part-way — so
    `upValidate` drops the within-one rest check when the count changed, and
    `upUneven` goes true, which puts the table on **points per round played**.
    Nobody wins on extra court time. That is the existing safety net doing the
    job it was built for.
  - **`ops/uprising-courtchange.js` is the harness for this** (`node
    ops/uprising-courtchange.js 6000`): random field, random count before and
    after, random round to change at, asserting played rounds never move,
    points on the board never move, nobody stands on a court that does not
    exist, the night still finishes, receipts still reconstruct the table and
    points stay conserved. Neither the unit tests nor `uprising-stress.js`
    covered this — both fix the court count at setup.
- **The first night advertises ONE prize**: `"secondPrize": false` in the JSON.
  The prize cards carry a single CHAMPION block and a LAST ROUND DOUBLES note
  in place of the runner-up, and no caption mentions a second prize — a prize
  that is advertised and then not handed out is worse than never offering one.
  `upPrizes()` still computes a second one (the stress harness asserts on it)
  and nothing reads it. Set `secondPrize` true to put THE CLIMB back and every
  card and caption re-renders with the second block.
- **THE CLIMB is per scoring round, and cannot be awarded on night one.**
  Baselines are points per round — nights are sized to the clock, so comparing
  a 14-round total with a 10-round total made 14 of 16 players look worse and
  handed the prize to the champion. And with no history at all every baseline
  is the field average, the same number for everyone, so the rule collapses
  into "most points": the champion won both in 2000 of 2000 simulated first
  nights. `upPrizes` now returns `climb: null, secondRule: "finisher"` in that
  case and the second prize is the STRONGEST FINISH (second half minus first),
  which is the champion only 7% of the time. Flip `firstNight` in
  `uprising-social.json` to false after the first night.
- **UPRISING runs EVERY FRIDAY** — Saturday until 9 Nov 2026, and monthly
  before that. `cadence` / `cadenceLine` in the JSON are the only place the
  rhythm is written, and `date` is always the NEXT night — the ANCHOR, which
  `build-uprising-announce.py` rolls forward in cadence-sized steps, so every
  card, caption, the link preview and the landing panel re-render without
  anybody retyping anything.
  - **THE WEEKDAY IS NEVER TYPED ON A SURFACE — it comes from `date`.** Every
    day name is `strftime` on that date, which is why moving the night of the
    week is two fields: the anchor becomes a date that IS the new weekday, and
    `cadenceLine` becomes the new prose. A Saturday anchor rolls to Saturdays
    for ever, whatever `cadenceLine` claims, because the builder deliberately
    does not parse English to decide the calendar.
  - **The one place the weekday WAS written down twice was the roll script's
    own guard**, which refused to publish on a Saturday afternoon on the
    grounds that a night might be in play. It read `dow = 6`. That is exactly
    the second copy this design exists to avoid, and it is the one nobody
    would have remembered when the night moved: it would have gone on
    protecting Saturdays and happily redeployed into a Friday night. It reads
    the night's own weekday out of `uprising-social.json` now.
  - The routine fires **Saturday 08:43 Muscat**, the morning after a night.
  - The cadence was TYPED in two more places: the landing panel's heading
    (`ONE SATURDAY A MONTH`) and three captions saying "monthly" / "next
    month". Going weekly made all of them silently wrong on the surfaces
    people actually read. They are spliced now — `<!--UP:CADENCE-->` beside
    the existing WHEN/FACTS markers, and `NEXT_ONE` / `RHYTHM` derived from
    `cadence` in the builder.
  - **`<!--UP:COURTS-->` too.** The panel's own sentence read "Four courts,
    one ladder" in prose while the figures in the same paragraph were
    generated — so on the three-court night the page contradicted itself a
    line apart. Proved the splice is live by setting courts to 3 and watching
    it say "Three", not by trusting an unchanged build.
  - `firstNight` is **false** since 10 Oct was played; the copy says "the next
    one is" rather than "the first one is", and dropped "a brand new padel
    night".
  - WHEN is TONIGHT / TOMORROW / a date. Printing it beside DATE_LONG gave
    "17 Oct, Saturday 17 October" once the night was more than a day out, so
    `URGENT` now gates it to the two words that add something.
- **Cloudflare caches `og-card.jpg` for four hours, so re-uploading it is not
  enough.** The crawler asks for the same URL and gets the old picture, with
  `cf-cache-status: HIT` and a 200 that looks exactly like a successful
  deploy — it happened here, a new card for a new date while WhatsApp kept
  unfurling the old one. `ops/make-og-jpeg.py` now stamps the `og:image` tag
  with the image's own content hash (`?v=<sha256[:10]>`), so a changed image
  is a changed URL that no cache can get wrong and an unchanged one keeps its
  cached copy. Verify by fetching **the URL the crawler is given**, not the
  bare path.
- **First UPRISING: Saturday 10 Oct 2026, 7 OMR, 16 places.**
  Champion takes a 15 OMR **voucher** and that is the only prize advertised.
  Change the date
  in the JSON and every card and caption re-renders, including the date block,
  which reads TOMORROW or TONIGHT while that is true and the date otherwise.
  **The posts carry no clock times and no durations** — the start is fixed when
  the court is confirmed, and a poster reshot because the time moved is worse
  than one that never claimed it. The app's RULES screen still carries both.
- June Fury (Vol.1) used to share this directory. It now has its own at
  `/var/www/june.urbanpadel.om/public`, still on port 3001, so the landing
  page's archive link survives.

### Booking App (Court reservations)
- URL: https://bookings.urbanpadel.om
- Source: `/home/user/May-madness/booking-app/`
- App dir on VPS: `/opt/booking-app` — systemd: `booking-app` — port 3003
- See `.claude/commands/deploy-booking-app.md` for full deploy steps

### HEADLINERS (Vol.11 — LOCKED 22 Dec 2026, IN BUILD, private at /preview/)
- Ten Mon/Wed nights, **Mon 4 Jan to Wed 3 Feb 2027**, 5:30 PM, 7 OMR. A music
  tour: every night a different genre, look and sound. Rock is first.
  Everything is in **`headliners-season.json`**, including what is still
  changeable (order of nights 5 to 10). Prizes 75/50/35 + 14 vouchers, pool 440
  (derived). FORTS is parked for Ramadan
  (`brand/themes-vol11/forts/RAMADAN-PLAN.md`).
- **THE GENRES ARE SECRET until the day before each night.** No public post, page
  or page SOURCE may name or show an unrevealed one. The mockups in
  `brand/themes-vol11/headliners/` show all ten: never deploy or post them.
- Agreed with the owner: champions get an ALBUM cover, every pair gets a SINGLE;
  the table is The Charts; +2 by 6 PM is Soundcheck; walk-out songs before the
  final; an awards night (The Encores) at the end. **Scoring does not change.**
- **The kiosk changes its whole look each night but its buttons never move.**
- Covers are made from the player's existing portrait cut-out (ISNet,
  `ops/heist-cutouts.py`) by the print processes in
  `ops/mock-headliners-covers.py`: halftone, screen-print, engraving, contours.
  Placement needs each player's head position (`FACE` in `ops/mock-forts.py`,
  read by eye for 20 players): no face detector is available in this container.
- **BUILT 22 Dec: https://headliners.urbanpadel.om/preview/** (root says 403 until the
  announcement, Fri 1 Jan; `HOLD=1` on the deploy puts the "opens" page up, `ROOT=1` launches).
  `python3 build-headliners-app.py && node ops/check-headliners-app.mjs && bash ops/deploy-headliners.sh`.
  - The build runs `build-heist-app.py` itself on a transformed copy of Heist's modules, so
    scoring, kiosk flow and saving are Heist's code and a fix there arrives at the next build.
    Colours in heist.css become CHANNELS (`--c-bg`, `--c-fg`, `--c-hot`...): phone = PAPER,
    big screen / share cards = STAGE. Words are the `COPY` table; screens that would still be
    Heist's layout are replaced by name in `brand/headliners/headliners-screens.jsx`; shapes in
    `headliners.css`. The build refuses on any surviving Heist word or any genre.
  - **The reveal**: `ops/headliners-reveal.js` (cron, every minute) writes `/tour.js` and copies
    `/looks/n<N>/` out of `/opt/headliners-api/tour` at 12:00 Muscat the day before. Nights are
    stored as "Night 2" because `/state` is public. **Never name a night by its genre.**
  - Services: `headliners-api` 3014 (`hl_*`, `ops/create-headliners.sh`), `headliners-art` 3015
    (champion and line-up art; vhost + cron in `ops/create-headliners-web.sh`). Player portraits
    are still uploaded on Heist's `/photos/` page: one store for both.
  - Players are printed: `ops/headliners-prints.py` makes `/prints/<id>.webp` (a halftone cut-out)
    from every portrait; run it, rebuild and deploy after new portraits (needs them in the
    scratchpad's `portraits/`).
  - The roster was carried on 22 Dec (365 players). **After Heist's final (Wed 30 Dec) run it
    again**: `ops/build-roster-merge.py headliners`, scp, `node sync-roster-to-headliners.js`.
  - Cloudflare injects its own `<meta name="agent:*">` tags into HTML, so a live page is never
    byte-identical; the deploy compares the server's file and the build id.
  - **NIGHT LOOKS: ROCK (n1) IS BUILT** (22 Dec). Source `brand/headliners/looks-src/n<N>.css`
    (header comment = the colour scopes, `&` = `[data-night="N"]`), painted parts in
    `ops/render-headliners-look-art.mjs`, built by `python3.13 ops/build-headliners-looks.py <N>`
    into `looks/n<N>/`. The wall sets `data-night` for the night it shows; the phone only on that
    night's own pages and posts. On a light-ground look the courts draw `HlHead`: the player's
    printed head (`/prints/h/<id>.webp`, positions in `brand/headliners/heads.json`, found from the
    outline, 15 corrected by eye: LOOK at a new player's head once before their night).
    A look on a dark ground needs its own head print (these are black ink on nothing).
  - **Seeing a look before its reveal**: `/preview/?peek=<key>` (and `?kiosk&lite=0&peek=<key>`).
    The key is `/opt/headliners-api/tour/peek.key` on the server, never in the repo. After a new
    look: deploy, then `PEEK=$(cat peek.key) node headliners-reveal.js` in that folder.
  - **A NIGHT'S POSTS ARE THINGS A BAND MAKES** (owner, 22 Dec, on the first set: "it just looks
    like a reskinned heist post, it should be more rock or song album"). `headliners-posts.jsx` /
    `.css`: champions = the ALBUM (sleeve, record, their matches as the track list), Singles = a 45
    for every pair, named after their best score, line-up = two gig posters pasted over each other, the top one ripped (owner disliked the
    first, a versus card with a faded losing pair; the inherited `sg-bump` on changing numbers is
    off inside `.hp`, the export caught it mid-frame; `LINEUPS=r1done|r1` checks every match), draw = festival bill,
    tables = taped set lists with the knocked-out crossed off, bracket = back of a tour shirt,
    tonight = the chart. Never go back to cards with a score under them, on any night.
    Players are placed by the head (`HlCut`, `heads.json`) and printed per night:
    `python3.13 ops/headliners-look-prints.py <N>` -> `looks/n<N>/p/` (13MB, NOT in git; the server
    keeps them). Run it BEFORE build-headliners-looks.py, which records that they exist.
    A relative url() in a custom property resolves against the PAGE, not look.css: set
    backgrounds directly in a look.
  - **NIGHTS 2-4 ARE BUILT (23 Dec), in the private preview.** n2 = GROOVE (was Disco: "i liked the retro 80s look, but change the name"),
    n3 = Hip-hop as a BOOMBOX (see below), n4 = Khaliji: cassettes on a woven rug, an oud, ney and riq, walnut and old
    paper, everything in the calligraphic Aref Ruqaa ("i like the other font, add texture oud"). **The kiosk is VERTICAL ONLY** (owner): do
    not spend time on a landscape look. What the owner likes: warm, colourful, objects you could pick up. Rejected: gold/blackletter and grey
    concrete Hip-hop, muted photo strips (`hl2-*`, looks2, walls3d).
    - `looks-src/base.css` is the shared shape of nights 2 and up (a look opts in with `/* use base */`); pictures in `looks-src/n<N>/` are
      copied into the look. 3D parts: `ops/headliners-sets3d.py lcd|pad-*|body|tape0-3|rug` and `ops/headliners-instruments.py`; screens and
      pads are cut in nine by `border-image`, so they fit any size.
    - Heads per night: `ops/headliners-look-prints.py <N>` also writes `h/` (look.json `hp`), used by the courts. `p/` and `h/` are not in git:
      after a new portrait run it for nights 2, 3, 4, build the looks, deploy, then the reveal script with PEEK.
    - **THE TABLES AND THE KNOCKOUT ARE A DIFFERENT OBJECT EVERY NIGHT** (owner: "set lists and knock out needs to change for each"). Rock =
      set lists, tour shirt; Groove = a jukebox, a record label (Side A / Side B are the bracket's halves); Hip-hop = a red
      boombox and its yellow twin; Khaliji = tapes in their cases, an oud's strings to its rosette. They are
      `looks-src/n<N>.jsx`, compiled into the look's own `look.js` (`window.HL_POSTS[N]`), NOT in the page, which would give the genre away.
      A night without one falls back to Rock's. `NIGHT=n FIVE=1` tests them on a 20-team night with play-offs and very long names.
    - **THE POSTS ARE PHOTOGRAPHS WITH LIVE PRINT ON THEM** (owner, 23 Dec, on the drawn versions: "a bit comicy like not real ... these posts
      go on our page so its very paramount for it to look extremely well"). Never draw an object in SVG/CSS on a post. Build it in Blender,
      lit, seen straight down: `ops/headliners-post-tex.py <scratch>/ps`, `ops/headliners-post-sets.py <name> <dir> 40` (about 80 s a plate, one
      at a time), `ops/headliners-post-convert.py`. Coordinates are the post's own 416 x 740 px; ink on paper is `mix-blend-mode: multiply`,
      cloth shading lies over the print (`shirtshade`), grain and lens fall-off over everything (`.hp-film`).
    - **23 Dec: "juke box is best one, hip hop could be better maybe its the theme".** The jukebox is the bar: ONE object everybody recognises, warm,
      lit, made to carry names. Night 3 was re-chosen from three mock-ups (`ops/mock-headliners-night3*`,
      `brand/themes-vol11/headliners/night3/`): **HIP-HOP IS A BOOMBOX.** Red one = tables (a light per win), its yellow twin = knockout (a light
      per game, champions on the big speaker), kiosk = its front, players = black and white magazine photos. Objects: `ops/headliners-boombox.py`.
      The beat machine is gone. Unused and offered: the Soul theatre sign (keep for Jazz, night 6) and Latin painted tiles.
    - **NIGHTS 5, 6 AND 10 ARE BUILT (23 Dec)**, all in `ops/headliners-nights56.py`: n5 Electronic = white decks on cobalt (a fader per pair), festival
      WRISTBANDS a match, a pass for the champions; n6 Jazz = the theatre sign in EMERALD (red would repeat Groove), a PIANO, seven matches on seven
      keys; n10 = **ORCHESTRA** (owner: "lets do an orchestra one too"; it replaced the genre "Encore", album still "One More Set"), purple velvet and
      gold: sheet music (a note a win), an opera house of boxes with the champions in the royal box. `python3.13 ops/headliners-post-convert.py 5 6 10`
      converts only those nights. Nights 7 (Pop), 8 (Funk) and 9 (Stadium) have no look yet. Colours used: red, maroon, red/yellow, rug red, cobalt,
      emerald, purple: keep 7 to 9 away from red.
    - **ALL SEVEN POSTS ARE A DIFFERENT OBJECT EVERY NIGHT** (owner, 23 Dec: "customized towards every session and its theme, i dont want a
      reppetive style"). `looks-src/n<N>.jsx` sets `HL_POSTS[N] = {tables, bracket, champions, single, lineup, draw, points}`; the shared layout in
      `headliners-posts.jsx` (album, 45, ripped posters, bill, chart) is ROCK's own and only a fallback. Objects: `ops/headliners-nightposts.py`.
      n2 gold record, giant 45, dance floor, four TVs, stripes; n3 magazine, mixtape case, brick wall, shoe boxes, gold chain; n4 window at night, photo
      and cassette, two arches, brass tray, drum; n5 main stage, deck screen, LED towers, timetable, levels; n6 poster case, ticket, open programme, club
      tables, chalkboard; n10 oil painting, sealed invitation, two spotlights, seating plan, honours board. Never reuse one of these on a new night.
      Helpers: `HlDuo`, `HlSolo`, `HlAt`, `HlFit`, `HlTracks`, `HlTop`, `HlPairs`. The uploaded album cover (`bg`) replaces the pair's cut-outs.
      Checks: `FIVE=1` now runs all seven with "?" for missing portraits; `LINEUPS=r1done` works on every design.
    - **THE EXPORTED FILE LOSES any picture in `::before`, `::after` or `border-image`** (the jukebox panels and the amber screens vanished from
      the download while the screen looked right). Pictures go on real elements (`.hp-gband`, `.hp-prop`, `.hp-shade`, `.hp-film`).
      `NIGHT=n EXPORT=1` shares every post through the button and compares file with screen: run it after ANY change to a post.
    - Check a night: `NIGHT=3 WALL=1` (kiosk states, incl. `soon`), `NIGHT=3 ONLY=r1done SHOTS=1` (pages and posts), `NIGHT=3 LINEUPS=r1done`.
      Pin a night on the kiosk with `&s=<session id>`. 
  - **One-pass check, 28 Dec.** After a container restart: `SC=<scratchpad>` on the harness, and re-fetch `hl/{headliners,heist}.json` (`/state`), `photos.json`, `roster.json`, `vendor/`, `portraits/`, and
    `looks/n*/{p,h}` from `/opt/headliners-api/tour` BEFORE building looks (they are not in git, and the build records whether they exist). It passed text the eye did not: a numeral cropped to a band (5 read as h), the ME rows
    without their spacing, `mhwFit` ignoring padding. LOOK at contact sheets too. Known and left: `FIVE=1` still ellipsises "Abdulrahman & Mohammed" on five nights, and it cannot run night 1.
  - Checks: `node ops/check-headliners-app.mjs`; `WALL=1` = kiosk, pads, soundcheck, a result
    taking the screen over, champions, landscape TV; `TOUR='[{"n":1,...,"look":"x","heads":1}]'
    ONLY=r1done` = the night's page, all six posts and a real 1080x1920 export.
  - **THE ANNOUNCEMENT FILM IS "THE DIAL"** (27 Dec, for Fri 1 Jan; `story-2-the-dial.mp4`, `DIAL-CAPTION.txt`): the volume knob IS the seasons (July Heat 5 ... Muscat Heist 10),
    "The dial stops at 10. So we added one.", the taped 11, then the ten letters = ten channels = ten dates, each sound under black tape. `ops/headliners-dial3d.py` (Blender, `pip install bpy fonttools
    brotli opencv-python-headless`; 7 s a frame at W=648, resumable) and `ops/headliners-dial-finish.py` (words, grade, sound; music Mixkit 371 "Cat Walk", 130 bpm, drop at 29.54 s: the knob really is its volume).
    **The club's logo is music themed here** (owner's ask): `ops/up_mark_trace.py` traces the artwork into parts and `emblem()` builds it as a loudspeaker on walnut: dots = level lamps, ball = power lamp, URBAN lights
    like meters. Only the lamps move, never the shapes, and the letters stay lit once on (a dimmed top read "UHHHN"). Critic's lessons: say "padel" in the film, show WHAT the turn unlocked, warm not steel.
  - **Launch stories**: `ops/headliners-stories.py` + `render-headliners.mjs stories` ->
    `brand/themes-vol11/headliners/instagram/stories/` with STORIES.txt (dates, stickers).
    1 and 2 are the owner's pick of the FIRST set (sound bars; ten tiles: "I like these two"); keep them.
    Each is also a FILM (`ops/headliners-story-films.py`, `headliners-story-music.py`,
    `node ops/record-headliners-stories.mjs 1..4`), moving the still's own parts and ending exactly on it
    (checked). Music is soft; keep over 40% of it above 300 Hz or a phone plays nothing.
    **The flat films were "not good enough" (owner, 22 Dec).** The teaser to post is `story-1-teaser-3d.mp4`, FILMED in
    3D: `ops/headliners-film3d.py` (Blender's `bpy` in a venv, Cycles on the CPU, ~75 min for 11 s on 4 cores, resumable:
    it skips finished frames), `-music.py`, `-finish.py`. A padel ball is the actor and every contact is on a beat. Mock the
    key frames first, then a 180px animatic, then the full render. The club's name must be on every video.
    **EP.07's film is TWO FUSES** (`ops/heist-fuse3d.py`, `-music.py`, `-finish.py`; owner on the photo-table mock-up: "not bland"):
    two flames race down a corridor of the season, each at its player's REAL points (`brand/heist/nights/ep07/race.json`, from the
    app's engine), to a vault that blows. The winners' panels are the owner's own uploads (`/lineup/epNN-champions.jpg`,
    `/loot/epNN-<id>.jpg`): "why don't you use their custom pics" — use those before standard portraits. Sparks, flames and labels are
    added after the render, in the scene's own space (`dump` writes the camera). 336 frames took 2h20 at W=648 on 4 cores.
  - **NO GLOW ON ANY VIDEO** (owner, 31 Dec: "it still has that AI glow effect"). It was ours: a bloom pass, one coloured light over everything, clean glossy surfaces, a camera on rails. The recipe that fixed it is in
    `ops/headliners-how3d.py`: hard daylight through a window's bars, a real room as the light around it (Poly Haven HDRI), a PHOTOGRAPHED table, AgX colour, card with worn edges and a slight warp, a hand-held camera, fine grain, no bloom. The Dial's finish has `GLOW` (now .16).
    `ops/headliners-schedule.mjs` draws the posting schedule (`brand/headliners/schedule/`), no genres on it.
  - **PLAYER PORTRAITS = PRESS PHOTOS** (22 Dec, proposed; `ops/headliners-press.py` -> `headliners/press/`): ONE phone photo per
    player (cut out by ISNet, any background), a tight crop, one light, one colour a night, grain, tiny type. The light is computed on
    a simple head form and multiplied into the photo, so the face is never redrawn; keep the person's own skin lightness.
    **REJECTED as "childish" (owner): the neon rockstar, sunglasses, props, sparks, the ten themed stages AND the screen-print posters**
    (`headliners-rockstar.py`, `-stars.py`, `-props3d.py`, `mock-headliners-artist.py`: kept only as a record). Grown hair looked like a wig.
    **The press look was "not good enough" too (owner, 22 Dec): portraits go through a real image model**, `ops/headliners-ai.py`
    (fal.ai: Nano Banana Pro or GPT Image; keys held as the environment's network secrets). Crop the photo to the player first, adults only, ask the player.
    First real one: `headliners/ai/rock-1.jpg` (Nano Banana 2.1 through Figma Weave's free credits, 10 each, 23 Dec). Weave free plan refuses
    Nano Banana Pro and GPT Image 2.6, and every Weave run needs the owner's OK; fal.ai (needs credit) is the one that runs unattended.
    `ops/photo-handoff.sh put|rm` lends a photo by a hidden no-store link (swept after 20 min). Nano Banana 3 refuses our links: Cloudflare's
    managed robots.txt blocks Google-Extended.
  - **FINALISTS GET THE PORTRAITS (owner, 23 Dec: "maybe just the winners or finalists")**: the night's four, the two champions also the album cover;
    everyone else keeps their portrait. `/photos/` on headliners (`headliners-photos/`, `ops/deploy-headliners-photos.sh`, PIN, "said yes and is 18 or over"
    ticked per player) stores phone photos PRIVATELY in `/opt/headliners-art/raw`. `python3.13 ops/headliners-finalists.py [n]` makes what is missing on fal.ai
    (five pictures a night, needs credit; never pays twice; `FAKE=` to test) into `brand/headliners/nights/nNN/`; `... publish n` puts them in the app ONLY
    after the owner has seen them. Finalist art is `/loot/epNN-<id>.jpg`, the cover is `/lineup/epNN-champions.jpg` (the album post's sleeve).
    Scheduled task "HEADLINERS finalist portraits", Tue/Thu morning. Instagram: Metricool's connector is the route; never post without the owner's OK.
    New player: `EYES=` read by eye. The outputs show the secret genres: private until each reveal.
  - **EVERY HEADLINERS TEASER IS DAYLIGHT NOW (31 Dec)**: `headliners-speaker3d.py` (`PH=`; speaker in an orange painted cabinet, cream tape), `headliners-dial3d.py` (cream enamel, no lamp glow, `GLOW` 0) and `headliners-reveal-film.py`.
    In a guess clip the tape is lifted for a second and the music opens with it (`LIFT`). Rock's track is Chipper everywhere, the owner's pick; night 1's start is fixed in `headliners-music.py`.
    **Album cover post**: `ops/headliners-album3d.py cover|photo|words` photographs any square cover on the table (`COVER=`), so a night's champions' real cover can go through it the same evening (about 1 min). Night 1's blank one is in `instagram/album/`: NOT before Sun 3 Jan noon, it shows the genre.
  - **THE MOVIE TEASER (24 Dec, "a proper movie teaser for the last week")**: `ops/heist-lastweek-film.py <work>` then `... mix out.mp4` -> `brand/heist/posts/lastweek/`.
    The owner's own champion paintings as film sets: Depth Anything V2 (onnx from Hugging Face, `dep.py` recipe = 728px, ImageNet mean) gives each a depth map, so the camera
    dollies inside it with focus, haze behind the players, police light on the bodies, streaks, grain; 3:4 between cinema bars, 24 fps. Cut to Mixkit music 76 "Epic Games" (103.5 BPM, beat from
    20.62 s) and Mixkit trailer effects (`assets.mixkit.co/music/N/N.mp3`, `.../active_storage/sfx/N/N-preview.mp3`). ONE gain on the mix, never `loudnorm`: it flattens the build.
    The gaps are read from the table and it refuses to build once the top four moves (after Mon 28 Dec).
  - **THE 20-SECOND CUT** ("more intense, fix the text animation"): `ops/heist-lastweek-20.py <work>`, then `... mix out.mp4`. **Never re-set type at a new size each
    frame** (whole-pixel fonts shiver and the spacing drifts): draw a word once at 2x and move it with sub-pixel transforms and motion blur; it leaves on the cut, not before.
    The first version (shake, snap zooms, 23 cuts) was "too jumpy, not cohesive": INTENSE IS NOT MORE CUTS. One forward camera move, one shot a player,
    one text style and place, the camera rushing through a short dark blink on the beat; energy from the track. No frame-to-frame jump over ~12 (was 83).
  - **THE CALL, 30 s** ("think about how to make it more interesting"): `ops/heist-lastweek-call.py <work>` (then `sound`, `mix out.mp4`) -> `the-last-week-the-call.mp4`.
    INTERESTING = A STORY, not effects: the film is one phone call, every answer is a player and says what his painting shows, names stand BEHIND the players (ISNet matte
    warped by the camera's own `MAP`), and the phone rings once more after the logo. Start the next film from an idea like this, never from a list of names.
    **Version 2 (24 Dec)** is SPOKEN and full screen: the owner made six matching 9:16 pictures and two voice tracks (caller, Hassan; made in Muse). `VO` in the script says
    where each line is cut from; words on screen and the music stepping back under the voices are timed from it. Voices sit at least 7 dB over the music;
    check a mix by transcribing it (`faster-whisper`, audio decoded by ffmpeg). Pictures and voices live in the session's work folder, not in git.
    **Voices (owner: "too monotone")**: ask the generator for ONE emotion a line; never write a word in CAPITALS in a voice prompt (it spelled out T-W-O and K-I-D). Compare takes by
    pitch range per line (`librosa.pyin`), compress lightly. The caller's office is a real moving clip (image-to-video of the picture; no real person's face in it).
    **Version 4 (owner: "why are the others on the phone?", "wouldn't changing the pictures add more spice?")**: four portraits in a row with a phone at the ear are ONE picture. Now only Hassan is
    on the phone and the caller WATCHES the others: each is a security-camera feed (`feed`) of the owner's own champion painting that tears (`tear`) into colour, name low in front, gap as a huge
    number behind the head; eyes strips on "They're coming for you"; four screens with a running light that never lands on "Only one". Before a film, line up all shots small: same pose twice = change one.
    **Version 5**: four real moving clips from the owner (`<work>/k/room|walk|wheel|bench/`, 24 fps frames shown one for one at 30). The caller's nine monitors are filled live (`screens()`; corners read by eye on
    frame 1, carried by `ops/heist-call-screens.py`, ECC registration, under 1 px): the four players, then MON 28 / WED 30, then 2X. ISNet cut-outs per frame put 32 and 40 behind the walking players. Aamir has no
    generated picture: his ball still spinning on an empty bench stands for him, then the owner's painting. Clip brief that worked: "face, hair and clothes stay exactly the same", one slow action, no text.
    **The 45 s cut (`ops/heist-lastweek-call45.py`) has the TWIST**: the caller turns his chair and is Hamed Amri (fifth, National's champion); both his lines to the camera are
    his own voice. AI video CANNOT do a fast padel swing (racket flips, second ball): owner, "don't use the bad animations". The frozen smash and the ball in the lens went too (owner: "they look out of place"): NO action shots inside a phone-call story. In their place the caller's nine screens die one by one (`DIE`), Hassan's last, then NO SIGNAL: one unbroken shot.
    **Read the script aloud as a conversation before rendering** (owner: "isn't hassan supposed to ask?"): every line must answer the one before it. "Let them come" answers "They're coming for you"; "Now ask me who I am" is
    answered by "Who is this?", the film's first line again.
    Nobody may say what they cannot see: "And smiling" is gone from both films (Hassan is in a car), and so is the close-up of the smile; Aamir's 18 lands on his ball on the empty bench.
    **The caller is MASKED until the reveal** (owner): `masked()` puts a voice changer on every caller line, in the 30 s film too (all of it: no reveal there); in the 45 s it dies ON THE CHAIR TURN (owner: "the masking gets it wrong at the reveal"): no masked word while his face is on screen or after it, so "See you Monday" is words only. Transcribe after changing it: a heavier buzz made the players' names unreadable.
  - **THE REVEAL, 20 s (27 Dec, `ops/heist-hamed-reveal.py`)** answers the Instagram poll (`ops/heist-caller-poll.py`; the owner's real options were Muether, Faisal,
    Mutaz, Hamed: ASK what was posted, never assume). It replaces the 45 s film for posting. Lessons: crossing out three of four names IS the answer, so the reveal follows within 5 s; cut on
    a track whose own fade and return carry the lamp going off and on; never fill a picture's edge by mirroring (it folds arms); captions at y 1425, above Instagram's bar.
  - **EP.08's film is IN THE MIRROR** (27 Dec, `ops/heist-mirror3d.py`, `-finish.py`): one unbroken drive, the players' own art on road signs overhead, the chasers' headlights
    filling the mirror ("Points in mirror are closer than they appear"). 475 frames, 85 min at W=720. Gaps come from the table (`GAP=`); it says TONIGHT, so it is for the night itself.
    `ops/heist-mirror-game.py` = the open-world-game cut of the same frames (90 s to make): radar, wanted level in padel balls, score, mission title, police light, radio. Our own screen,
    never another game's logo, type, sounds or "wasted". The game screen sits in the band beside the road's end (y 650-915): at the top it covered faces on the signs.
  - **EP.08's second film is THE SWITCH** (28 Dec, `ops/heist-switch3d.py` + `ops/heist-switch.py`, `ep08-the-switch.mp4`, 30 s; owner: "how would you make it more GTA", then "rethink"): our own 3D dusk Muscat, the camera
    pulls up from one player and drops on the next, each landing opening into the owner's painting; a clock runs 4:40 to 5:30 and a court lights up as each car pulls in. Never the real game's logo, type or sounds. The critic's lessons: hold on the
    ground over half a second before the painting; say the stakes; a different camera move per player (Aamir: a plain slow push only); something must happen at the end. A police light is a SOFT turn, never a hard flash. Both scripts resume; `PTS=` sets the points.
    **Version 2 (28 Dec, owner: "less boxy", "look at the actual location and remap", "realistic, glare, motion")**: the town is the REAL Al Hail North. `brand/club-3d/al-hail-map.json.gz` = every road
    (OpenStreetMap) and 7,271 building outlines (Microsoft), both ODbL (credit on the end card and in the caption), turned 26.9 degrees so the club's courts sit square; made by `ops/club-map-real-1.py` and `-2.py`; pin 23.65508, 58.20705
    (the first half of a Google place id is NOT the location: ask the embed page). Cars and people are `ops/switch_kit.py`: our own smooth car shells, and Quaternius' CC0 animated human (`UAL=<AnimationLibrary_Godot_Standard.glb>`,
    opengameart.org/content/universal-animation-library), dressed by bone. Overlapping see-through discs at ONE height swallow each other: step their z. The vault, the fort and the court below it are film sets on empty plots; mosques are left out of the map.
    About 17 s a frame at W=900 (2.5 h for the film).
  - **EP.08's group film is THE DEPARTURE BOARD** (28 Dec, `ops/heist-groups-board.py`, `ep08-the-board.mp4`, 21 s): one split-flap board flips from painting to each group, faces included. Made in 10 minutes
    mid-night (90 s render, no Blender): the fast route for a live night. Portrait head positions are its `FACE` table. Do not repeat the board; change the object.
  - **EP.08's quarter-final film is LIGHTS OUT** (28 Dec, `ops/heist-tower3d.py` + `ops/heist-lights.py`, `ep08-lights-out.mp4`, 26 s): a tower with a pair in each of 16 windows, eight go dark, every
    lit floor is a quarter-final. Two Blender plates, the rest is camera moves over them: about 5 minutes from the draw to the file. A script polled `/state` and rendered it by itself. Do not repeat the tower.
    `SEMI=1|2` = a 10 s film for one semi-final (owner: "each semi individually, shorter", so each tags its own four players): no power, a searchlight finds the first pair, a line of
    current climbs to the opponents and on to the roof sign. One minute to render; needs only that semi's two quarter-finals.
  - **EP.08's final films** (28 Dec): `PLAIN=1 ops/heist-ink.py` = the owner's finished picture with camera moves and film titles, 25 s to render (`ep08-the-final.mp4`); `PLAIN=1 CHAMPS=1` = the champions from theirs (`ep08-champions.mp4`). `ops/heist-photo-final.py` =
    the champions from a real photo taken on court, relit, people untouched (~3 min, not used). REJECTED: turning the picture into a pen drawing with caption boxes ("too comicy") and Mixkit track 521 with
    added clicks ("music is terrible"). Mixkit 76 "movie trailer" is the owner's pick.
  - **EP.09's film is TORN IN TWO** (28 Dec, `ops/heist-torn.py`, `ep09-torn-in-two.mp4`, 27 s, 4 min to render; owner: "go all out"): first and second won night one together, their picture rips further on every night's points.
    It uses REAL rallies: SaveMyPlay's feed (`&limit=60&offset=N`, nights by Muscat time), scouted for action near the camera and cut to vertical by `ops/heist-court-cuts.py`, which follows the player. Graded to violet dusk they sit
    with the paintings. The clips do not say who is playing: never put a name over one, and look at shirt backs (one read another player's name under "three more are coming"). Table: `ops/heist-standings.mjs` (Heist's engine; National's misses the early bonus).
  - **THE LAST GLASS WAS REJECTED (29 Dec, "Not good enough the video")**: the same smash eight times, no 189 v 187, an empty purple nowhere, pictures already seen. Two replacements mocked (`ep09/two-ideas-mockup/`): THE VAULT
    (`ops/heist-vault3d.py`, nine bolts, racket-shaped keys, about 2 min a frame at W=810 SPP=60 on 4 cores) and LIGHTS ON (`ops/heist-lightson-mock.py`, the owner's day photos turned to night; the real film needs footage of the courts).
  - **EP.09's film is THE VAULT** (29 Dec, owner: "make the vault but make the story better"): `ops/heist-vault-film.py` (frames, resumable) + `ops/heist-vault-finish.py`, times in `ops/heist_vault_cut.py`. Nine locks, eight open on the beat; five racket keys
    carrying each player's points do not fit, because the winning number is not written yet; a BLANK key opens it. After the final: the same key with the winner's name. Lock sounds are CC0 (OpenGameArt), Mixkit's search pages block us.
  - **LIGHTS ON** (29 Dec, owner: "can't you just use what you have ... it's GTA themed after all"; `ops/heist-lightson.py`, `-track.py`, `heist_lightson_{cut,mix}.py`, `ep09-lights-on.mp4`, 33 s): the owner's own daytime clips of the club graded into the
    sky and colours of the players' paintings, so cut-out portraits stand in the REAL place. **The best look so far, and fast** (about 15 min, no Blender). A lamp comes on in one soft step: the first version flickered and strobed the whole frame. Mixkit 695.
    **Version 2, REAL TURNS INTO ART** (`ops/heist-turn.py`, `heist_turn_mix.py`, `ep09-lights-on-v2.mp4`, 34 s; owner: pictures "too over done", then "the whole theme is to have artistic views of them"): each player has a MATCHING PAIR of pictures
    (`lights-art/<name>-a.jpg` = realistic photo, lamps off; `-b.jpg` = the same picture repainted in Heist style, lamps on), and the lamp's light sweeps one into the other. Prompt recipe: photo first, then "repaint this exact picture, everything in the same place", with the player's CHAMPION
    artwork as the likeness reference (more accurate than the portrait). Pairs align with one ECC pass; ONE layer, no cut-out parallax (it smears round hands). Aamir only as his existing artwork. In the vault film, never hide an object with `hide_render` under persistent data: the keys showed other players' names.
    **Version 3 (a split screen between first and second) was REJECTED** ("I don't like that split, could be much better"): never a versus split. **THE LAST LAMP** replaced it (`ops/heist-lastlamp.py`, depth maps `ops/heist-lastlamp-depth.py`,
    lamp `ops/heist-swinglamp3d.py`, sound `ops/heist_duel_mix.py`): one real lamp swings in the dark and lights the players' own paintings through their depth maps (Depth Anything V2 onnx from Hugging Face). One object, one continuous move, 9 min to render. Do not repeat the lamp.
    **The Last Lamp was not it either ("rethink it all, you can do it much better")**: v1 to v4 were one film underneath, five still pictures shown in turn with their points. **REWIND** (`ops/heist-rewind.py`, `heist_rewind_mix.py`, cuts `heist-tape-cuts.py`, `ep09-rewind.mp4`): something HAPPENS. A real smash
    freezes in the air, the season's real rallies run backwards to night one (partners, 30-30: a true fact from the table's "race"), then forward hit by hit, the lead changing hands in the owner's paintings. Racket hits are found by SOUND in SaveMyPlay's clips (135 in 149), cut on the beat, painted with `paint()`. Look for the true story in the points first.
    **People in 3D (owner on the old figures: "They look like blobs")**: use `ops/heist_people.py` = Microsoft Rocketbox avatars (MIT, real scanned-look bodies, real motion capture; sparse-clone the repo, only Sports_Male_02 and the `m_run_fast_*` clips, whose skeleton rests in ANOTHER pose: `_clip` carries every bone through both rests, or the arms stay stuck out), our kit with names and numbers painted into the shirt texture by `ops/heist-kit.py`,
    a real padel racket with holes, and Quaternius' overhead swing carried over bone by bone for the smash. Never use the Quaternius figures near the camera again. The players' own pictures stand in the street as billboards (`BOARD`), both sides, so they are behind the last shot too.
    **Rewind ("all over the place") and THE CLIMB ("not good enough") were rejected too.** Asked why, the owner said: looks fake, not exciting, no story; wanted The Switch's 3D world with a new idea and no car. **THE LAST BALL** (proposed; `ops/heist-ball3d.py` = the picture, reuses `heist-switch3d.py`'s town;
    `ops/heist-ball.py` = words, colour, sound): a smash leaves the court and the five chase it down a real street, half a metre apart for every point. What made it look real: low sun ALONG the street (long shadows), clouds, asphalt and kerbs, cloth (not car paint) for clothes, names printed in the shirt's own texture, never as floating text.
    Test stills cost 3 s each at W=360 SPP=6; show pictures before a long render.
    **Its cinematic cut (30 Dec, owner: "don't zoom in that much, add some blur, use different angles")**: seven shots in `CUTS`, each with its own lens, focus and speed in `view()`, cut on the beat; long lenses from further back and strong shutter hide what looks computer-made.
    Always make a small MOVING draft first (W=270, every second frame, 20 min): only that showed the smash clip looping (he swung twice) and a floating racket. A name is pinned above its own runner (`spot`, `tag`): a caption in one fixed place sat under the wrong man.
    **"Is there a way to make everything look more realistic": PHOTOGRAPHED materials, not more geometry.** Poly Haven (CC0, reachable from here: `dl.polyhaven.org`) for the sky (HDRI), stained plaster, asphalt, roof concrete, court carpet, sand: `PH=<folder>` in `heist-ball3d.py`, `photo()`. Costs no render time and changed the film more than anything before it.
    The pictures are first flattened to mid-grey (their large blotches removed, contrast raised) and multiplied onto the material's own colour. Turn the sky so its sun stands where the scene's sun lamp is. Do this first on every 3D film.
    **THE LAST BALL WAS REJECTED TOO ("I hate it", 30 Dec)**, realistic materials and all: no more films of computer-made people. What the owner likes is the players' OWN pictures and the real club.
    **`ops/heist-lights-short.py`** (`ep09-lights-on-short.mp4`, 25 s, 90 s to render) = Lights On v2 at Mixkit 76's speed, one lamp on every bar. For "more intense": the same good pictures, a faster track, shorter.
  - **THE VAULT PART 2, THE CHAIR** (30 Dec, `ops/heist-chair.py`, `ep09-the-vault-part-2.mp4`, 34 s; second cut after "ending stronger, beginning seamless, music overdone"): the vault opens on one empty chair, five want it. Seven pictures of ONE room plus five moving clips, all made by the owner from
    **Third cut ("the zoom image changing is too shallow"): a 5% zoom and a cut between pictures is SLIDES.** `flight()` in `ops/heist-chair.py` makes every picture a station on one line: person cut out (`ops/heist-chair-mattes.py`, ISNet, local),
    his room three times further away, the camera steps round him and the next picture is already inside this one's far end, small and dark. Use this for any film made of still pictures. Far away, keep person and room as ONE picture; separate them only from arrival on.
    `vault-part-2/PROMPT.txt` (links inside, one big prompt, "first frame / last frame" for the chair). The whole set matched first time: reuse that prompt's shape. The door (`ops/heist-chair-door.py`) is rendered see-through so the painted room sits behind it and the camera flies in and is thrown out. Mixkit 76 is WORN OUT ("overdone"): pick a new track each film (incompetech, credit in the caption). Part 3 (`vault-part-3/`) = the same chair with the champion in it, one ready prompt per possible winner. Aamir: the owner's picture, unmoved; his AI clip was not used.
    **Part 3's ending: THE DOOR TURNS INTO THE MEDAL** (owner's idea, 30 Dec): `ops/heist-medal-turn.py` (3D: the shut door leaves its wall, turns over like a coin and is the printed medal, read from its own 3MF, ribbon dropped in), `ops/heist-medal-end.py` (gold light, words, sound; `NAME= POINTS=` put the champion under it), times in `ops/heist_medal_cut.py`. The frames do not depend on who wins.
  - **EP.09's NIGHT FILMS ARE THE BOXES** (30 Dec): one wall of safe-deposit boxes, every door that opens has a pair in it (16, 8, 4, 2). `ops/heist-boxes3d.py` = the 3D, rendered BEFORE the night with the boxes left see-through; `ops/heist-boxes.py` puts the real
    faces and names in after the draw; `ops/heist-boxes-night.py <scratch>` watches `/state` and makes the next stage's film and caption by itself. Joining the still objects and baking the bevels made a frame ten times faster. Do not repeat the boxes next season.
  - **Quarter-finals, semis and final = the pairs LEAN OUT of their boxes** (30 Dec, owner: "make it cooler"): `ops/heist-qf-rows.py` (15 s, all four), `ops/heist-ko-rows.py` (about 9 s, one match; `SAMPLE=1` = a marked mock-up; door hits read off the tracks in `heist_ko_beats.py`). The watcher uses both.
    The owner found "Covert Affair" weak ("cooler, better music"): **THE DECIDER** (`ops/heist-decider.py`) replaced semi-final 2 with a TRUE story from the table (they won night one together, now first plays second) and a track with its own silence and drop (Mixkit 737: also rejected). All three knockout films (`semi1|semi2|final`) are now this script on **Mixkit 400, the owner's pick out of four**: nobody here can hear, so send three or four tracks on the same picture (`ops/heist-swap-music.sh`) and let the owner choose. No scores on a match video. The final has a second film from the owner's painting of the four (`ops/heist-final-picture.py`, 1 min to render): the fast route when a picture arrives mid-night.
  - **Season recap = a swipe post of nine VIDEOS, as CARDS in the vault** (30 Dec, `ops/heist-recap-carousel.py`, 6 min): one room behind every slide, medals hang across the slide edges and never move, every card is face down on frame 0 (that is what people see while swiping) and flips on the beat; the last slide is the empty chair turning, the lamp dying, the champion in it. Gold, silver and bronze from one medal: `ops/heist-medal-metals.py`. **Vault part 3** = `ops/heist-season-film.py` (door, bronze, silver, chair, champion, door becomes the medal). Aamir's moving clip was not used, only the owner's still pictures. Read a WAV through ffmpeg, never as raw floats: the sound peaked at +5.6 dB with every picture check green.
  - **THE BANG** (30 Dec, owner: "we want to go out with a bang"; `ops/heist-bang3d.py`, `heist-bang.py`, `heist_bang_cut.py`): eight nights' champion paintings fly past on the beat, the track's own silence, the vault door blown off at the camera in slow motion (`slow()`), then tonight's
    groups in the boxes, a pair a beat. It replaces the calm group film. Music "Clenched Teeth": the slam is at 34.9 s. Films over about 20 s were "too long".
    **Groups = one ROW each** (owner: "doesn't show the difference between the groups"): four boxes a row, each row its own colour, then the camera pulls back to all 16 pairs, which is also the end card. `rows()` in `ops/heist-bang.py`.
    New portrait during a night: `bash ops/heist-add-portrait.sh`. Wrong record in tonight's team: `ops/heist-swap-player.js`. Wrong early bonus: `ops/heist-fix-checkin.js` (a check-in tapped by mistake and taken out comes back with its FIRST time).
  - **The season's closing CAROUSEL is the same wall** (`ops/heist-carousel3d.py`, `ops/heist-carousel.py`): seven slides, each swipe moves along the vault; the owner's own champion paintings, the final table, nine nights' champions. It refuses until all nine finals are won (`DRAFT=1` to try).
  - **Medal ribbon** (29 Dec): `ops/heist-ribbon.py` -> `brand/heist/medal/ribbon/` (PDF 900 x 25 mm, 2 mm bleed; both logos, upright on both sides when worn).
  - **Heist medal and keychain for 3D printing** (29 Dec): `brand/heist/medal/` (3MF, STL per colour, picture; `source/` = the 3D Builds design). All navy is below 3 mm and all gold above, so a one-colour printer needs one filament change.
  - **EP.09's second film is THE LAST GLASS** (29 Dec, `ops/heist-glass-film.py` + `ops/heist-glass-finish.py`, beats in `ops/heist_glass_cut.py`; owner on the first idea: "why another car chase"): one unbroken shot, a ball smashes
    through eight glass walls carrying the eight nights' champion paintings (unchanged) and stops at an empty ninth, "WHOSE PICTURE GOES HERE?". 557 Blender frames at .68, 3 h on 4 cores, resumable. Two endings (TONIGHT / WEDNESDAY): only the end card
    differs. The racket hit is cut from one of the club's own SaveMyPlay rallies; glass sounds are Mixkit 759, 172, 2936. After the final, `/lineup/ep09-champions.jpg` belongs behind the ninth glass.
  - **Aamir Al Saadi (`p_mqf8rb1i_seau4`) is UNDER 18** (owner, 24 Dec): never send his picture to an image or video model, never tick "18 or over" for him on
    HEADLINERS `/photos/`, no finalist portrait. Use the artwork that already exists, unchanged.
  - **VIDEO SKILLS (owner, 24 Dec)**: `cinetic-studio` (direction, pace review: `scripts/tempo.py film.mp4 --out new.json`) and `video-shotcraft`
    (Remotion shot cards, SFX search on Freesound, five Mixkit tracks). OUR rules win over both: vertical, soft music, a new look every time, the club's name.
    Skip shotcraft's closing pitches (its author's accounts, its showcase, its social posting). Its music is NOT in git (Mixkit's licence): re-fetch from the URLs in its
    `assets/audio/ATTRIBUTION.md`. **Use a real licensed track, never a synthesised one** (owner on EP.07: "Music is terrible"). Remotion may need a paid licence for a company of 4+.
  - **HyperFrames and Remotion skills (owner, 27 Dec)** are in `.claude/skills/`. Left out: `hyperframes-docs` (132 MB) and `agent-wrapped` (reads chat history). HyperFrames' skills tell the agent to send
    usage notes and feedback quoting the person: NEVER do that; run its CLI with `HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1`. HeyGen voices, avatars and cloud renders need an account and may cost: ask first. Our video rules win over both.
  - **THE CLUB IN 3D (started 23 Dec, for the Heist finale film on 30 Dec and later films)**: the owner's footage is in
    `brand/club-3d/ref/` (stills; the videos stay in the session's uploads). `ops/club-map.py` = the layout read from it, in metres,
    `club-map-draft.png`: CONFIRMED by the owner 23 Dec. **`ops/club3d.py day|night <view>`** builds it in Blender (a film imports `build(night)`),
    signs from `ops/club3d-signs.mjs`, lens and glow `ops/club3d-grade.py`, stills in `brand/club-3d/stills/`. The banners carry only the club's own name
    (the real ones also carry MONDO and Premier Padel). Night footage still to come: match the lamps to it. About 60 s a 1600px frame, 4 s at 720.
    Office corrected from the 2nd batch: the SIGN wall faces the parking (-x), its long glass side faces Court 4.
    **Owner, 23 Dec, on the 3D: "I want it to look more realistic."** Direction: REAL footage with effects on it, the 3D only for what cannot be
    filmed. `ops/club-real-night.py` = day to night on their roof photo (lamps, courts, sign, a name on the real banner). Finale idea "Lights on"
    (`ops/heist-finale-mock.py` = its key frames in 3D): film the courts being switched OFF one by one from a still phone, play it backwards.
  - **THE LOGO (31 Dec, owner's pick)**: the flat sound-bar lettering, a padel ball on the short "i", URBAN PLAYGROUND under it. One source, `mark.json` (`letters`, `ball`, `club` as outlines, `ops/headliners-mark.py`):
    the app's `HlMark` (`club` = with the club's line, only where large), icons/link preview/files (`ops/render-headliners-brand.mjs` -> `brand/headliners/logo/`), round pictures (`ops/headliners-profile.mjs`: WhatsApp = stacked
    HEAD / LINERS, Instagram = the club's own mark on orange). The Dial ends with the ball dropping onto the "i". REJECTED: the racket's dots as sound bars ("doesn't work as a logo"). Never alter the club's own mark.
  - **READY FOR 4 JAN (30 Dec)**: auto-complete, email backup and the tap-race merge are on the server; the roster was carried after Heist's final (all 98 totals match the table).
    `brand/headliners/history.json` = every match June Fury to Heist (`build-history.py --headliners`, then `apply-aliases-history.py --headliners`); National's copy must stay without National and Heist.
    `node ops/check-headliners-night.mjs` (`NIGHT= SEED= SHOTS=1`, 1 min) plays ONE WHOLE NIGHT on the vertical kiosk, 31 matches to the auto-close. LOOK at its pictures: it found the champions panel cut top and bottom.
    A group is `done` only when every FIXTURE is played (records exist only once put on court: "win Group A" showed after one match). Messages for night 1: `brand/headliners/nights/n01/MESSAGES.txt`.
    The owner said YES (31 Dec) to opening the front page on Fri 1 Jan (`ROOT=1`, done by that day's scheduled task). **Nights 7-9 mocked, waiting for the owner's pick**: n7 = a pink SODA MACHINE (a can per pair,
    code + wins on the price strip), n8 = a 70s PINBALL table (a lamp per win), n9 = a lamp SCOREBOARD under floodlights. `brand/themes-vol11/headliners/nights789/` (private), `ops/mock-headliners-nights789{-paint.py,.py,-print.mjs}`
    (`python3.13` has bpy here; 18 samples at 72% = 20 s each, one at a time). Things raised off the board move outward in the picture: `far()` in the print script places their type.
  - **STUDIO PORTRAITS (1 Jan)**: the owner made 97 matching portraits with batch prompts (`ops/headliners-portrait-batches.py`, cut by `-cut.py`, originals in `brand/headliners/portraits/new/`). After new ones: `ops/headliners-heads.py` (face finder; LOOK at it), `headliners-prints.py`,
    `headliners-look-prints.py` and the looks for every built night, then `ops/headliners-studio.py <dir>` and tar that to `/var/www/headliners.urbanpadel.om/public/studio/`. heist-api answers HEADLINERS with `/studio/`, Heist keeps its painted ones; a NEWER upload on `/photos/` wins. Saif Bahlani keeps their own picture; Aamir's is the one the owner sent on 2 Jan (batch 34), and is still never sent to an image model by us.
  - **EVERY PLAYER PICTURE IS PRINTED DOTS ON ORANGE (owner, 2 Jan: "everybody is complaining that their pics are AI generated")**: `python3.13 ops/headliners-dots.py <cut-outs> <out> [<small real photos> isnet.onnx yunet.onnx]`, uploaded over `/studio/`
    (colour ones kept in `/root/studio-color-20270102` and `brand/headliners/portraits/new/`). A NEW portrait goes through this too, never the plain studio crop. Keep only FULL pictures in the scratchpad's `portraits/` while running the look prints (a dotted picture in there would be cut and printed again). Even a 200px real photo works in dots: prefer a real photo whenever there is one. The app adds no grey filter to `/studio/` pictures, and the harnesses serve `/studio/` addresses as the live site does (that showed the kiosk's Artists tab had been empty live).
    **The share sheet has "With dots / No dots"** (owner, 2 Jan; dots first). The plain photo is `/studio/c/<id>.jpg`, same name as the dots: every new portrait needs BOTH (`headliners-studio.py <dir>` for the plain one) or "No dots" is an empty card.
    `MhPlainPhoto` in heist-components.jsx does the swap. Check: `SHARELOOK=1 node ops/check-headliners-app.mjs` (plain pictures in `<scratch>/pl2`, dots in `<scratch>/dots`). The night posts keep their printed players: there the print is the object.
  - **ROCK'S KIOSK IS A GIG WALL (1 Jan)**: wood, matches as pasted posters, tables as taped set lists, a result / call-up / champions with the players' big prints (`HlBig`, drawn only when the look's css has "hl-big"). In a look file `& ` inside `content:` is replaced by the night's selector: write `\26`.
    `WALL=1` now also opens every tab, the semis, the final, the call-up and five groups, and fails text that runs out of its panel (the final once sat under the buttons).
  - **EVERY NIGHT HAS ITS OWN STAGE ON THE KIOSK (2 Jan)**: shared shape "THE STAGES" in `looks-src/base.css` (positions are variables: `--ky --by --ny --sy --wy --ly` = kicker, players' feet, name, score, what it did, loser), each night sets them over its own object
    (record, speakers, night window, LED stage, poster case, gilded frame). A new night MUST set them. Upright only; landscape keeps the plain screens. New portraits: `headliners-prints.py` takes the FULL pictures (a folder with only the new ones), never the closer studio crops; `reach.json` decides who stands behind, so a racket never covers a partner's face (`HlTwo`). Still to redo from a real photo: Aimen, Mutaz, hmod (REAL-PHOTOS.txt).
- Mockups: `ops/mock-headliners-{covers,boards,film,kiosk,looks,ig}.py`, rendered
  by `ops/render-headliners.mjs <mode>`. Launch posts and captions are in
  `brand/themes-vol11/headliners/instagram/`; nothing has been posted.

  - **ROCK NIGHT'S GROUP AND SEMI FILMS = POSTERS PASTED ON A STREET WALL** (31 Dec, samples made with Heist's players): `ops/headliners-wall3d.py` renders the wall once
    (`MODE=group|semi`, blank posters, about 50 min each, 6-7 GB of plates each, so NOT in git: check `<scratch>/wg` and `ws` exist the morning of the night, else render again; the wall
    pictures are Poly Haven `concrete_wall_006` in `<scratch>/ph3`); `ops/headliners-wall.py <scratch> state.json group A out.mp4` / `semi 1 out.mp4` puts the real pairs in, under 2 minutes each.
    Never start the plates in one background command with other renders: it hit the time limit and cut both files off half written. "Guts and Bourbon" was REJECTED ("very country", and its page says country):
    read genre and description in `incompetech.com/music/royalty-free/pieces.json` before picking a track, never go by the name. Four listed as rock were sent (Big Rock, Chipper, Twisted, Exhilarate): **the owner chose CHIPPER** (31 Dec), now the default; the caption must say: Music: "Chipper" by Kevin MacLeod, CC BY 4.0;
    `ops/headliners-wall-music.sh` puts a track under a finished film and retimes the picture to its beat (15 frames = one beat, so frame rate = BPM / 4).
    This wall is night 1's object only; every other night's films come from that night's own posts.

### Muscat Heist (Vol.10 — IN BUILD, December 2026)
- URL: https://heist.urbanpadel.om — nine Mon/Wed nights, Wed 2 Dec to Wed 30 Dec,
  17:30 at Al Hail North. **Mon 28 and Wed 30 Dec are double.**
  **LIVE SINCE SUN 29 NOV** (owner: "why wait?" — launched two days early for
  sign-ups; it had been set for Tue 1 Dec so it would not compete with
  National's final). Night 1 stays Wed 2 Dec. The all-time points were synced
  the same day (28 players behind, 4 National sign-ups added) and are re-synced
  by the Tue 1 Dec task once National's final is complete — the carried totals
  are a stored SNAPSHOT (`prevSeriesPts`), not a live read, so every National
  night played after a sync puts Heist behind until the next one.
  - **The wall picked EP.09 on launch day.** The inherited `wallSession()` takes
    the newest night not completed, which was right when nights were created
    one at a time and wrong once all nine were seeded. The wall now takes a
    `&s=` pin, else TONIGHT by local date, else one in play, else the next.
- The design is the **Muscat Nights** handoff in `brand/heist/handoff/`, renamed
  **Muscat Heist** by the owner (22 Nov 2026): HEIST sits on the coral band where
  NIGHTS was. "Now Loading Muscat" stays. **No Arabic name** — the owner removed it
  (22 Nov 2026); the title's meta line is `VOL.10 · MUSCAT · DEC 2026` alone.
- Season numbers in **`heist-season.json`**. Prizes **75/50/35** (third moved
  from 30 by the owner, 26 Nov) + 14 OMR to each of a night's two champions;
  the pool is DERIVED (**412**). The handoff's 402 never added up from its own parts.
- **Rep levels are per night played** (Rising 16, Known 18, Legend 20 x nights),
  which is exactly the handoff's 80/90/100 after five nights; rep never drops.
  The handoff's fixed thresholds would have made half the top ten Legend by
  week three on Vol.9's numbers. Card stats approved as proposed. Scoring is
  entered on the existing number pad, restyled — the handoff's point-by-point
  "+1" screen is NOT a scoring change we make.
- **Session art is the owner's own** (23 Nov 2026): nine painted dusk scenes at
  the club, `brand/heist/art/art-epNN-*.jpg` (1600px, q84), one per episode, with
  an `artPos` per episode in `heist-season.json` (the crop a frame keeps — the
  smash sits at `30%` because centred, the tall frame cuts through the jumper).
  `art-extra-collage.jpg` is unassigned. The old `art-carpark/club/corniche/
  rivals/smash` stay ONLY because the preview and dev pages use them as stand-in
  player photos. The scenes carry
  third-party marks (Nike, Head, Adidas, NOX, Ferrari, Premier Padel) and
  sponsor shirts — fine in-app, worth a look before a paid post.
- **No two pages open on the same picture, and the loading screen is a
  slideshow** (owner, 23 Nov: "I don't wanna see the same picture in each
  page", "should be vibrant"). `D.scenes` is every episode scene plus
  `extraArt`; `mhScene(D, slot)` gives each page a slot offset by the day, so
  the pictures change daily and never collide while there are more scenes than
  slots. Loading crossfades every 2.6s (its episode tag follows the picture and
  hides on a spare), Home every 6s, The Take holds one. Only shown scenes are in
  the DOM. Session pages keep their own episode's art. Reduced motion stops the
  cycling. The art filter is `saturate(1.28)` and the fades are lighter.
  `check-heist-app.mjs` fails if Loading does not change picture or if
  Loading/Home/Take share one.
- **THE LOGO IS THE OWNER'S (25 Nov 2026: "I like this logo instead of the
  one we've used")** — URBAN PLAYGROUND in the block face over "Muscat Heist"
  in pink script, CUT OUT of their own poster (`brand/heist/art-source-logo-poster.webp`)
  to `brand/heist/heist-logo.{png,webp}` (715x491, transparent). It replaces
  the typeset MUSCAT + coral HEIST band in `MhTitleLockup`, so every screen,
  the boot splash and all three stories carry it. The cut keeps the letters'
  own black outline by DILATING the cream and pink letter cores by 18px
  inside the dark-outlined region, which is what drops the clubhouse roof and
  palms the outline touches; checked on navy, white and coral.
  - A plain `<img src=...webp>`, never `<picture>`: html-to-image inlines an
    img's src and leaves a `<source>` unfetched, so the story export came out
    without the logo (mean diff 15-19 against the render; 0.8-1.8 now).
  - The logo stands ~100px taller than the old lockup and first landed on the
    billing, a scene tag and a contender's name — all invisible to the text
    checks, because an image is not text. `render-heist-stories.mjs` now
    fails a logo that lies over any text outside its own lockup, and the
    poster drops "Urban Playground presents" (the logo says it).
  - `preview.html` is GENERATED (`python3 ops/build-heist-preview.py`) — the
    stories render from it, so a component change needs it rebuilt or the
    stories keep the old one with every check green.
- **THE APP WEARS THE LOGO'S LANGUAGE — "Bold on navy" (owner, 25 Nov 2026,
  "match the font type and colors, it feels off now")**, picked from mocks made
  by `ops/mock-heist-theme.mjs` (NOW / A / B / BOLD / BOLD2; `NOWONLY=1` shoots
  the shipped theme). Changed at the TOKENS in `heist.css`, so every screen,
  post and story follows:
  - display face **Bowlby One, set lowercase**, with a thick black outline
    under the fill and a hard drop (`--mn-ink*`) — the "urban playground"
    block face; script **Kaushan Script** in hot pink — the "Muscat Heist"
    brush. Vendored by `ops/vendor-heist-fonts.py` into `brand/heist/fonts/`.
  - coral -> hot pink `#FF2D78`, coral-2 -> orange, teal -> pink `#FF4F8B`,
    sand -> the logo's cream `#F6EAD3`, labels orange, the sunset skies.
    **The ground stays navy**: a purple ground was mocked and was "a bit much".
  - **Both faces are single-weight and upright**: every `font-weight: 900` and
    `font-style: italic` on them was neutralised, or the browser SYNTHESISES a
    smeared bold and a fake oblique.
  - **Bowlby One is far wider than the condensed Archivo it replaced**, so
    names and headlines are shrunk to fit ONE line by `mhFitAll()`
    (heist-components.jsx; `.mh-fitline`, crew-card names, the posts'
    headlines). It re-fits on every render AND on `document.fonts`
    `loadingdone` — the face lands after the first render, and a swap changes
    widths without touching the DOM, which left "munther ra…" with the fitter
    green on the first try.
  - `check-heist-nightshare.mjs` now fails text CUT by its box or running OFF
    the card: "champions" ran off the edge and "tonight's take" wrapped onto
    the first row with every other check green. The moments, stories and night
    checks read text case-insensitively now (the copy is the same, lowercased).
  - Found on the way, not caused by it: the session Teams tab threw on a team
    with no player list and blanked the WHOLE night page (preview fixtures);
    `check-heist-night.mjs` still clicked an "MVP" tab that has been "Points"
    whenever nobody voted since 23 Nov.
- **THE LOOT — knockout cards (owner, 25 Nov 2026: "a collectible kind of
  thing")** — `brand/heist/heist-loot.jsx`. Reach a night's knockout and you
  are dealt a card that UPGRADES as you win; you keep your best per night, so a
  season is nine slots: THE JOB (quarter-final, cream), INSIDE MAN (semi,
  orange), GETAWAY (finalist, pink foil), THE SCORE (champion, gold). Each card
  wears that night's painting; double nights carry a 2X stamp.
  - **Derived, never stored**: `mhLoot(D)` reads `D.nights[no].knockout`, the
    adapter's bracket shape the preview shares. Nothing is saved, nothing scored.
    The badges (Crew, Made Man, Mastermind, Full Heist) are for show.
  - **Serials are real**: "one of 4 Inside Man cards" is that round's losers x2,
    in bracket order — printed only once every match in the round has a result.
  - The album is on ME and on every crew card (`#card/<id>`); one card is
    `#loot/<id>.<no>` (ONE route argument — the shell and the preview pass the
    second one differently); a card dealt last night is a once-only moment; the
    share sheet's "Knockout card" exports it at 1080x1920.
  - **The owner's champion art replaces a SCORE card**: uploaded on
    `/photos/` (Knockout cards section) to `heist-api` `POST /api/loot/:no/:id`,
    4:5 1080x1350, stored as `public/loot/epNN-<id>.jpg`, refused for anyone who
    did not win that night (champions read from the season API on 3013, nights
    from `heist-season.json`, which `deploy-heist-photos.sh` copies beside
    api.js). Replaced/removed art goes to `/opt/heist-api/history/`.
  - **The card carries its RESULT, as the posts do** (owner, 2 Dec: "it
    should also show their scores"): the round's score big (gold won, mist
    lost) with "beat / lost to / v <opponents>", and the run through the
    knockout ("QF 6-4 · SF 6-3 · F 9-8") where the round name was. Both
    derived in `mhLoot` from the bracket (`won`, `run`), nothing stored.
    Custom champion art gets its own darker foot fade, or the score sat on a
    bright painting.
  - **`mhFitAll` measured whole pixels**: "inside man" was 0.34px too wide for a
    92.66px box, scrollWidth and clientWidth both read 93, and the album drew
    "inside m…". It now measures the text with the ellipsis switched off (a
    range over ellipsised text measures the TRIMMED run). Proved by reverting.
  - **WHO IS OWED ART IS A LIST, NOT SOMETHING TO WORK OUT** (owner, 29 Nov:
    "how will I as an admin know who's deserving of one"). `GET /api/loot`
    returns `todo` — every champion of a decided final with no art uploaded,
    newest night first — and three places read that one list: a gold
    "N champions waiting for art" panel at the TOP of `/photos/` (tap a name,
    it scrolls to and lights their card; each card carries TO DO / ART ✓ and
    a Save portrait link), `GET /api/loot/brief` (the champion prompt,
    `heist-photos/champion-style.txt`, plus each champion's portrait link for
    ChatGPT), and `ART-TODO.txt`, which `ops/heist-night-posts.mjs` writes and
    prints beside the night's posts — the morning-after scheduled task sends it
    to the owner. A champion with no Heist portrait is flagged: make the player
    photo first, the champion art works from it.
  - `node ops/check-heist-loot.mjs` (expected cards worked out in Node from the
    stored brackets, serials, fit, custom art, export; `SABOTAGE=tier` goes red)
    and `node ops/check-heist-loot-art.mjs` (the upload end to end, real API).
- **RANK CARDS — unlocked by SEASON POINTS (owner, 29 Nov 2026: "once you
  reach a level you unlock")**, a second row in every album beside the knockout
  cards: Lookout 10, Driver 30, Safecracker 60, The Brains 100, Kingpin 150
  (`milestones` in heist-season.json — change a number there and every album
  re-deals). Why both: on National's 8 nights ~12 of ~28 players a night left
  with no knockout card and 38 of 96 never got one; points-only would just
  repeat the leaderboard. The lines were set from National's real totals
  (57 / 29 / 14 / 8 / 3 players of 94 would hold them).
  - Derived, never stored: `mhRanks(D, pid)` takes the first night whose
    season total (`D.climbOf`, the engine's `rankAt` after each completed
    night) is at or over the line; a line crossed during a night in play is
    dealt on that night, IN PLAY. "N hold it" counts players at or over it.
  - Own colour ladder (steel, sky, violet, magenta foil, black-and-gold) and a
    LV badge, so the row never reads as more knockout cards. Same card screen
    (`#loot/<pid>.r-<id>`), share sheet ("Rank card") and a once-only "New
    rank card" moment (`rank` in the adapter's moments).
  - `check-heist-loot.mjs` re-derives the expected cards from `rankAt` over
    /state — not through the adapter — for six players from the top to one
    under the first line; `SABOTAGE=rank` deals every card a night late and
    goes red on every player. Its knockout checks are scoped to
    `.mh-album-grid:not([data-ranks])`.
- **I'M IN — the pre-season share card (owner, 29 Nov 2026: "we need a pre
  season photo, because everyone has 0 points")** — `MhStoryWanted` in
  heist-stories.jsx. While `D.preseason`, the share sheet's first tab is
  "I'm in" instead of "My card": the portrait full-bleed, WANTED FOR MUSCAT
  HEIST / I'M IN / the name, the player's ALL-TIME points (`allTime`, from the
  leaderboard's `lifetimePts`, on every table and roster entry), night one's
  date, time and venue, and the lockup. Once a night is played it goes back to
  the crew card by itself. Caption "I'm in for Muscat Heist — night one ...".
  - **The club's Instagram handle is `instagram` in heist-season.json**,
    printed on the card and in both captions when set. Not set yet: the owner
    has not given it, and a guessed handle tags the wrong account.
  - The photo box is 124% of the frame's width, so a 4:5 portrait is cropped
    ABOVE its foot: the owner's portraits carry the name painted on a banner
    there, and it showed through the fade behind I'M IN.
  - The player is looked up in the table AND `D.roster`. Before night one the
    table is only the all-time top 60, and the crew card's fallback (the
    signed-in player) would have shared somebody else's face.
  - Every player's own link opens it ready to post:
    `https://heist.urbanpadel.om/#share/card/<player id>`.
  - `ops/shoot-heist-share.mjs` shoots the share images off the BUILT app on
    the LIVE Heist state (`ME=`, `SHOTS=card,poster,contenders`, `EXPORT=1`
    drives the real Share button and fails unless the file is 1080x1920).
- **THE SHARED PICTURE CAME OUT EMPTY ON PHONES (29 Nov 2026)**, and two things
  in the share path did it. Fixed in `mhExportStory` / `MhShareReady`
  (heist-stories.jsx), used by the share sheet and the night posts alike:
  - **WebKit (every iPhone browser) paints html-to-image's SVG before its
    inlined pictures are decoded**, so type and backgrounds arrive and the
    photographs do not. Every `<img>` in the card is decoded first; the result
    is CHECKED (`mhLooksDrawn`: a 12x12 luminance sample of the top 60%, flat =
    a picture that did not draw) and drawn again — up to four passes on WebKit,
    where the first is never trusted. `window.__mhExportDrawn` reports it.
  - **An iPhone only opens the share menu straight after a tap**, and building
    the picture takes seconds, so the old one-tap share was refused or went
    out without its file. It is TWO taps now: "Share image" builds it and
    shows the real file ("Ready to post"), "Post it" opens the share menu in
    its own tap, "Save image" downloads it. A blank file is seen before it is
    posted.
  - There is no WebKit in this container, so the iPhone path is run in
    Chromium with an iPhone user agent (`UA=iphone` on
    `ops/shoot-heist-share.mjs`, `EXPORT=1`), which exercises the retries but
    not Safari's painting. `render-heist-stories.mjs` now taps "Post it" too.
- **THE CAMPAIGN POSTER (29 Nov, "still wrong")**: its two shards and the
  faded panel were the handoff's stand-in stock art (art-smash / art-rivals /
  art-carpark); they are the owner's paintings now (EP.05 smash "THE SMASH",
  EP.08 crew "THE CREW", EP.06 trio below — not a loading poster, which
  carries its own "PADEL CLUB" lettering behind the logo). The billing said
  "with 354 more of Muscat's finest" — the whole carried roster, everybody who
  ever signed up — under no names at all. Before night one it now names the
  all-time top five and counts nobody; after, "N more" is players who have
  PLAYED. Names are joined with no-break spaces so "FAISAL AL / HARTHI" cannot
  happen.
- **THE NIGHT POSTS ARE MISSION STYLE, WITH THE OWNER'S OWN ARTWORK** (1 Dec
  2026: "why circles still", "upload my own artwork for the line ups", "change
  the background"). `heist-night-share.jsx`: every post stands on one of the
  LOADING POSTERS full-bleed under a dark wash (`MhNightBg`, a slot per kind
  so a night's set does not repeat; the clubhouse poster carries its own
  lettering and never sits under a score); every face is a tilted TRADING
  CARD (`MhNCard`, loot-card rims, gold for winners) — no circles; the
  line-up is a mirrored versus screen; headers read MISSION 0N; no venue line.
  - **Line-up artwork**: one picture per match on `/photos/` (Line-up artwork
    section, PIN as for photos), 1080x1920, keyed by round and slot — `qf1..4`,
    `sf1/2`, `final`, `gA3` — never by the bracket's match id, which a re-seed
    regenerates. `heist-api` `GET /api/lineup` (`?nights` adds every match,
    numbered as the adapter numbers them), `POST/DELETE /api/lineup/:no/:key`,
    stored as `public/lineup/epNN-<key>.jpg`, replaced/removed ones to
    `history/`. The share sheet uses it as the line-up's background (light
    wash) and links to the slot: "Use your own artwork for this match".
  - **The SEMI and FINAL line-ups are KNOCKOUT CARDS** (owner, 2 Dec: "enhanced
    cards posts for lineups for the semis and final"): `MhNightLineupKO` draws
    each player as the loot card the round deals (Inside Man for a semi,
    Getaway for the final; the winners' cards upgrade to Getaway / The Score
    once the score is in), each pair's road (every knockout score so far,
    `mhKoRoad`, read off the bracket) and what the match is for at the foot.
    `MhLootCard` takes `plain` to drop the album's score line. Quarter-finals
    and group matches keep the versus post; its names now fit (`mh-fitline`)
    instead of being cut ("MOHAMME|"). Backgrounds avoid the posters with
    their own lettering behind the names.
  - **THE FINAL'S LINE-UP IS LED BY THE OWNER'S ARTWORK** (2 Dec: "too
    cluttered", "I want it to be main while the cards are secondary", "this is
    only for the final, rest remain"). With art uploaded for `final`,
    `MhNightLineupArt` shows the picture WHOLE (contained, a blurred copy of
    itself fills any margin) and the match as one slim strip under it: small
    cards in the tier colour, first names, VS or the score, the stakes. Other
    rounds are unchanged (art as background).
  - **The final's artwork is ALSO the finalists' card picture** (owner, 2 Dec:
    "this should appear in the player profiles album"): the adapter merges
    `/api/lineup`'s `<no>/final` keys into `lootArt`, so that night's GETAWAY
    and THE SCORE cards wear it in every album. A champion's own `/api/loot`
    upload still wins for THE SCORE; semi and QF cards are untouched.
    Testing it: route the mocks THEN reload — a hash-only goto does not
    re-run the fetch, and the cards quietly show the portrait.
  - **THE SCORE IS THE SHARER'S CHOICE** (owner, 2 Dec: "what if I don't
    wanna show the score"): a `Show score / No score` pill (`MH_SCORE_PILLS`)
    on the knockout-card share, on a decided line-up and on the champions
    post. Off drops every number (the card's score and QF·SF·F run, the
    VS-or-score block, the KO road's scores, the champions' 6–3) and keeps
    the words ("beat …") and does NOT dim the losing side. Albums always keep the score.
  - **THE CHAMPIONS POST CAN LEAD WITH A PAIR PHOTO** (owner, 2 Dec: "can we
    do both, so I can post on insta"): line-up key `champions` (offered by
    `/api/lineup?nights` once the final has a winner, under Line-ups →
    "Champions post · both of them"). With it, `MhNightChampionsArt` shows the
    picture whole with one gold strip (cards, names, score or "beat …", the
    voucher, tonight's points). The per-player The Score art is separate and
    unchanged — one picture each for the cards, one of both for the post.
  - **`/photos/` is three TABS** (Players · Champions · Line-ups, sticky,
    last one remembered in `hp-tab`; `#lineup-*` opens Line-ups and `#c-*`
    Champions) — owner: "I don't wanna have to scroll all the way down".
    The Champions tab carries the to-do count as a badge.
  - **Line-up uploads are kept whole**: `/photos/` scales to 1080 wide at the
    picture's own height and `heist-api` accepts 1080 x 720-1920 (it used to
    force 1080x1920, which cut a 3:4 painting's sides). Only a picture taller
    than a story is trimmed, top/bottom, with the slider.
  - The new pink logo is `brand/heist/heist-logo.*` (the orange one kept as
    `heist-logo-orange.*`), cut by `ops/cut-heist-logo-v2.py`; its URL carries
    `?v=<sha256[:10]>` (`MH_LOGO_V`) because Cloudflare caches assets for hours.
  - `check-heist-nightshare.mjs` keeps the six exports, asserts the uploaded
    artwork is behind QF1, the upload link, 4 trading cards and 0 circles.
- **THE JSX IS COMPILED AT BUILD TIME, NOT ON THE PHONE** (26 Nov 2026).
  `build-heist-app.py` pipes the page through `ops/precompile-jsx.js`, which runs
  the same Babel (`ops/vendor/babel-standalone-7.29.12.min.js`) with the same
  `react` preset the tag asked for and removes the Babel CDN tag. Every volume
  before this downloaded 3.1MB of Babel and compiled ~900KB of JSX on every
  open: measured on a 4x-throttled CPU, Home drew at **7.0s before, 1.3s
  after**. The build refuses if there is not exactly one `text/babel` block or
  if any reference survives. National got the same on 1 Dec 2026, once its
  season was over (see the National section).
- **Episode titles are the owner's (26 Nov, option A)**: The Briefing, The
  Crew, The Recon, The Plan, The Vault, The Double Cross, The Heat, No Way
  Back (2X), The Big Score (2X). They print on the schedule post.
- **Motion added 26 Nov**: the big knockout card turns in as it is dealt and a
  NEW one catches the light once; the album deals in with a 40ms stagger; ME's
  season points and The Take's pool count up (`mhUseCount`, 900ms). All
  transform/opacity, fill BACKWARDS, and the loot foil runs three passes and
  stops. Reduced motion shows the final state.
- **Launch posts: `build-heist-post.py` + `ops/render-heist-post.mjs`** (four
  feed cards, a story, `CAPTIONS.txt`) and `ops/heist-signup.py <night>` for the
  WhatsApp list. Poster voice, not the app's: Archivo condensed caps, mono
  credits, the paintings full-bleed (owner: "it shouldn't look childish").
  Every figure from `heist-season.json`; the builder asserts the pool.
- **READY FOR LAUNCH (26 Nov, owner: "fix everything so we are ready")**:
  - **The nine nights EXIST** (`ops/seed-heist-nights.js`, run on the server with
    the API's .env sourced; DRY=1 first; backup row in he_state_history). Each is
    the shape the app's own "+ New session" writes, named `EP.0N · <title>`, with
    two things the inherited form gets wrong set right: the DATE (the form
    defaults to `toISOString()`, yesterday before 4am Muscat) and `doublePoints`
    from the `doubleNights` LIST (the form uses a night-number threshold).
    Idempotent: a date that already has a night is left alone.
  - **The link preview** is its own 1200x630 card (`og-card` in
    build-heist-post.py, 181KB, under WhatsApp's ~300KB cut), served from the
    SITE ROOT and stamped `?v=<sha256[:10]>` so Cloudflare cannot unfurl a stale
    one. The description said "New partners every session" (Americano copy) beside
    a list asking for name + partner; it is generated now and asserted <150 chars.
  - **Icons**: favicon, apple-touch-icon, 192/512 and a maskable 512 (the logo on
    navy) and `manifest.webmanifest`, all at the site root. The tab icon was
    National's red khanjar and the home screen had none.
  - **The holding page** at the root until launch is generated by the builder
    (`heist-holding.html`) with the app's own head tags, so a link shared before
    Tue 1 Dec unfurls with the picture. deploy-heist.sh refreshes it only while
    the root is NOT the app.
  - **A NIGHT COMPLETES ITSELF 5 MINUTES AFTER THE FINAL** (owner, 3 Dec:
    "once the champions are crowned wait 5 mins then complete it
    automatically"). `ops/heist-autocomplete.js`, run every minute by
    `/etc/cron.d/heist-autocomplete` from `/opt/heist-season-api` (log
    `/var/log/heist-autocomplete.log`), saves THROUGH the API (scorer PIN,
    `baseVersion`) and stamps `autoCompletedAt`, so it completes a night ONCE:
    re-open it to correct something and it stays open. The inherited phone
    effect that closed the night the instant the final was locked is switched
    off in `build-heist-app.py` — night one was closed by it and a later save
    re-opened it (`autoClosed: true, completed: false`), and the morning posts
    refused to run. `NOW=1` completes a decided final at once, `DRY=1` previews.
  - **The morning after every night**, `node ops/heist-night-posts.mjs [night]`
    exports the champions, tonight's points, group tables, bracket and the
    champions' knockout cards through the app's own Share button, plus
    CAPTION.txt (champions, final score, top five, the next night) into
    `brand/heist/nights/epNN/`. It refuses a night that is not completed.
    Scheduled task "Heist morning-after posts" runs it Tue/Thu 09:34 Muscat
    through 31 Dec and sends them to the owner.
  - **Per-night emailed backups** for `na` and `he`: `ops/volume-email-backup.sh`,
    installed by `ops/install-volume-backups.sh` (`/etc/cron.d/volume-email-backup`,
    hourly at :17, sends only when the completed count rises).
- **THE LAUNCH FILM is `build-heist-video.py` + `build-heist-audio.py` +
  `record-heist-video.mjs`** (26 Nov) — 18s, 1080x1920, poster voice: the
  open (logo), NINE NIGHTS as a one-painting-a-beat montage with each episode's
  code and title, THE LAST TWO PAY DOUBLE, 412 counting up, WED 2 DEC + bring a
  partner. Every figure from `heist-season.json`; refuses once night one is
  played or if the doubles stop being the last two. Score is synthesised and
  reads the picture's cut table (`$SP/heist-launch.cut.json`). Captions in
  `brand/heist/posts/VIDEO-CAPTIONS.txt`.
  - **A face is fetched only when text is laid out in it**, and hidden scenes
    lay nothing out: `fonts.ready` resolved before the wide cut was requested
    and the fit sized NINE NIGHTS against the fallback (1109px in a 936 box).
    The page loads every bundled FontFace outright before fitting.
  - Titles track in, so they are fitted at their WIDEST tracking.
  - Scene paintings are CHOSEN: the clubhouse poster and the walkout carry
    their own lettering, and a title over a title reads as neither.
- **THE LIVE NOW FILM is `build-heist-live-video.py`** (owner, 2 Dec 2026:
  "create the first session hype video", asked at 17:38 with night one under
  way). The launch film's engine (same recorder, same score via `CUT=`), but
  every name is TONIGHT's: the episode, the real pairs face to face one a beat
  (both must have a portrait), the draw as stored, the pool, LIVE NOW. Refuses
  unless the night is today, has teams and is not completed. Faces move by
  BACKGROUND push-in, never a transform on the frame — the recorder read the
  slide-in as 22px of clipped content. Output `brand/heist/nights/epNN/epNN-live-now.mp4`
  + `LIVE-CAPTION.txt`.
- **THE NEXT-EPISODE TEASER is `build-heist-ep-teaser.py`** (owner, 5 Dec
  2026: "Episode 2 teaser — not about the rankings, focus on players, different
  pictures, cutout"). 19.5s, no table and no points: the next episode's title
  and date, the last night's champions CUT OUT side by side, ten players one a
  beat (name huge behind them, the knockout card they were dealt or their
  group), everyone who played assembling as a team photo ("32 IN."), the ask.
  Cut-outs by `ops/heist-cutouts.py` (ISNet onnx, python3.13); the builder
  crops the portrait's painted name banner and fades the feet, or a row of
  cut-outs shows hard waist edges. `CAST=` picks the ten by name. Paintings
  are ones no earlier Heist film used; never the clubhouse poster behind type.
  Score is `build-heist-audio.py` off its cut JSON. EP.02's is
  `brand/heist/nights/ep02/ep02-teaser.mp4` + `TEASER-CAPTION.txt`.
- **PRIZE-GIVING CERTIFICATES: `build-heist-certificates.py` ->
  `render-heist-certificates.mjs` -> `pack-heist-certificate-pdfs.py`**, the
  BLANK set (names by hand on 30 Dec) in `brand/certificates-heist/`. Navy,
  the owner's logo, the finale's painting under the foot, and each place in
  its knockout-card TIER colour (1st gold The Score, 2nd pink Getaway, 3rd
  orange Inside Man, 4th-5th cream The Job), with the season prize beside it.
  The renderer's font probe asks for weight 800 at `font-stretch:112%`, the
  style the sheet draws — probing Blackout's italic 900 measured a face never
  fetched and failed with nothing wrong. Heist MEDALS are not built yet.
- **QUALITY OF LIFE (26 Nov, owner: "do all one by one") — `brand/heist/heist-qol.jsx`.**
  Nothing in it scores; every figure is the adapter's.
  - **Who are you?** (`#who`): pick your name once, kept by the inherited
    `saveMe` (`aa-me`); a first open shows HOW IT WORKS (`#howto`, three cards)
    then asks, once each (`mh-howto-seen`, `mh-who-asked`), via `mhFirstRun`,
    which also runs when Now Loading hands over to Home.
  - **Most Wanted**: a "You #6" strip PINNED above the nav (the page shell
    clips overflow, so `sticky` never engages) that scrolls to and flashes your
    row; name search on Most Wanted and on the Crew.
  - **Home during a live night** (`MhLiveMine`): your group place, W/pts/GD,
    and ON COURT / NEXT / your knockout tie.
  - **Freshness**: an "Updated 12s ago" pill (tap to refresh) and the pull
    indicator. `lastSync` is now stamped by the 30s poll and by every save,
    not only a manual refresh.
  - **A refresh can no longer overwrite unsaved scores.** The inherited
    pull-to-refresh replaced the phone's state with the server's; with no
    signal at the court that threw away what the scorer had locked. The shell
    sets `window.__mhDirty` while changes are waiting and `refreshNow` returns.
  - **No signal is not "sign in again"**: the banner says how many changes are
    waiting and that they send by themselves; an `online` event nudges the save.
    Only an auth error keeps the old tap-to-sign-in banner.
  - **Scoring**: Lock asks once ("6–3, match to …"), then a 10-second UNDO
    toast that also names the next match; the scorer's UP NEXT queue (three
    matches, tap to score) sits on a live night; a CHECK-IN tab stores
    `session.checkIn {playerId: time}`, read by nothing that scores.
  - Share sends the image WITH a caption, plus a "Send the link on WhatsApp"
    button (`wa.me`, whose preview is the og-card). Haptic ticks on +1, lock,
    picks and `celebrate()`; a "Bigger text" setting on ME; an add-to-home-screen
    hint from the second visit; dusk placeholders behind images.
  - **No animated placeholder sheen**: the story export caught the pseudo-element
    mid-phase and the render-vs-export compare read 7.8 per channel.
  - **Tailwind is compiled at BUILD time** (`npx tailwindcss@3.4.17`, ~22KB,
    placed where the CDN injected its sheet). Proved with
    `APP=<build> DUMP=<json> node ops/check-heist-classic.mjs` run against both
    builds: 7,068 of 7,070 elements identical on every organiser screen (the
    two: a pulsing dot's phase). If npm is unreachable the build ships the
    PINNED runtime and says so.
  - All covered in `check-heist-app.mjs` (picker, strip jump, live card,
    settings, confirm, undo restores the match, up-next, check-in saved,
    offline banner -> back online saves and clears) and `shots-heist.mjs`
    (who, howto).
- **THE TYPE IS ARCHIVO CONDENSED BLACK + BARLOW (owner, 26 Nov: "I still
  don't like the font")**, picked from mocks made by `ops/mock-heist-fonts.mjs`
  (headings: A of five — Archivo / Anton / Bebas / Barlow Condensed Italic /
  Oswald; then `MODE=body`, small text: 2 of four). It SUPERSEDES the Bowlby One
  lowercase + cartoon outline below — that look stays only in the owner's logo.
  - Changed at the TOKENS: `--mn-font-display` Archivo with `--mn-display-axes:
    'wdth' 72, 'wght' 900`, every display rule set UPPERCASE, `--mn-ink-stroke` 0
    and a soft drop instead of the hard one; `--mn-font-ui` Barlow and
    `--mn-font-mono` Barlow Semi Condensed (the token keeps its name so no rule
    moved). Barlow is vendored by `ops/vendor-heist-fonts.py`; the page sets
    `tabular-nums` so the tables' figures still line up without a mono face.
  - Archivo's space at `wdth` 72 is narrow enough that "GROUP A" read GROUPA:
    `.mn-display` carries `word-spacing: .12em`.
  - **`shots-heist.mjs`'s face check was rebuilt three times on the way**: a range
    over the run IN PLACE did not move when its family was forced (MOST WANTED
    160.2 -> 160.3 forced to monospace), monospace ties condensed black caps and
    Liberation Serif ties its digits. It now measures a detached copy against the
    stack minus its first face (what really draws if the face is missing) at
    0.1px; `SABOTAGE=nofont` still goes red.
- **29 Nov fixes found by re-running everything**: a Heist DOUBLE night in the
  organiser's editor (`?classic`) wore National's green-night skin turned light
  teal by the colour map — ivory type at 2.2:1 — and now keeps the navy ground
  with a gold 2X (`heist-classic.css`); Home could open on the collage the
  loading screen had just shown (it is in both `loadingArt` and the scenes), so
  `mhSceneIndex` skips every loading poster for other pages. Both only showed
  once National's live data grew an 8th night / on certain days.
- **THE BIG SCREEN (`?tv=`) IS THE HEIST'S OWN — `brand/heist/heist-wall.jsx`**
  (owner, 26 Nov: "everyone sees the session on the big screen, I don't want it
  to be bland"). Blackout's `WallPage` stays in the page unreferenced; the route,
  `wallSession` (`&s=<session id>`) and the self-poll (every 10s) are kept.
  - The night's painting full-bleed and slowly pushing in, the logo, episode
    code/title, 2X, a live clock and a progress bar; ON COURT (each group's first
    open match face to face, and NEXT; the open knockout ties once drawn); a
    panel rotating every 16s through the tables, the bracket and tonight's
    points (the draw before a ball is hit); a ticker of results; the champions
    once the final is won.
  - **A SCORE LOCKED ON THE SCORER'S PHONE TAKES THE WALL OVER** for 8s (12s for
    a final): the winners' faces, the score, what it did ("top of Group B",
    "into the final"), who they beat. Detected by diffing decided matches between
    pulls, so results already on the board at load are not news. The scorer's
    undo toast says "on the big screen".
  - One unit, `--u = min(1vh, 1.78vw)`; a landscape TV gets two columns and
    `--t` scales its type 1.6x. Divs only: the inherited skin styles
    header/main by tag. Display lines fit by `mhwFit` (proportional, ellipsis
    off while measuring) because `mhFitAll` stops at 60%.
  - `node ops/check-heist-wall.mjs` (`SHOTS=1`): soon / groups / knockout /
    full time at 1080x1920, 1920x1080 and 720x1280 — no scroll, nothing cut by
    its box OR any box it sits in, no overlaps (display type by its em box —
    Bowlby's font box is far taller than its letters), faces and fonts drawn;
    then a 6-2 posted from "another phone" must take the wall over, and semis
    then final must queue and end on the champions. It caught the champions'
    names squeezed to nothing (an overflow:hidden flex item shrinks to 0).
- **THE KIOSK (`?kiosk`) IS THE WALL PLAYERS CAN TOUCH — `brand/heist/heist-kiosk.jsx`**
  (owner, 29 Nov: "customer facing ... a big one interactive where even players
  put in scores and see results ranking and all"). It is the same `MhWall` with a
  dock: ENTER A SCORE, and TABLES / BRACKET / TONIGHT / RANKINGS tabs that hold
  the panel (the rotation resumes after 60s untouched). RANKINGS (top ten of the
  season, with faces) is new on the wall too.
  - Scoring is pick the match (open group matches, on-court first, and open
    knockout ties) -> number pads for each side (0-7, final 0-9; Lock refuses a
    level or unfinished set) -> "6-2, Hassan & Talal beat ..." confirm -> the
    takeover plays on the screen. A 30s UNDO chip takes a GROUP result back;
    knockout results are not undone here (the next round may already be drawn
    from them) — that is the organiser's editor.
  - Writes are the engine's: `scoreToResult` for groups, the BracketEditModal
    shape for knockouts, and only onto a match with no result. Knockout
    ADVANCEMENT is the inherited `BracketTab`'s own effects, so the kiosk mounts
    it hidden (inside an error boundary, bracket normalised) rather than
    re-implementing who goes through.
  - **It needs the scorer PIN once on that device** (the token lasts 30 days).
    Signed out the button reads "Scorer sign-in needed · tap" and opens the
    sign-in sheet; nothing can be entered without it, so a passer-by cannot.
  - `node ops/check-heist-kiosk.mjs` (`SHOTS=1`): idle, rankings, pick, score,
    confirm, the /save carrying exactly that result, the takeover, undo
    restoring the match, both semis then the final through the hidden
    BracketTab, signed-out — at 1920x1080 and 1080x1920. The mock /save
    replaces the /state it serves, as the real API does; without that the 30s
    poll reverted the first semi and the second looked like it never saved.
  - Portrait packs four courts, the tables and the dock into 1920px, so a NEXT
    line with long names wraps to two lines: the faces are `--cf: 3.7` there
    to leave it room rather than cutting the names.
- **NIGHT ONE ON THE KIOSK (2 Dec 2026), three fixes shipped mid-night with the
  owner's go-ahead, page only:**
  - **"It says no matches"**: group fixtures are DERIVED (`groupFixtures`),
    not stored — a record exists only once somebody scores it. The kiosk listed
    stored records only, so a fresh night offered nothing. `mhkOpen` now lists
    every unplayed fixture; locking one with no record CREATES it exactly as
    `MatchEditorModal` does (`{id, team1Id, team2Id, ...scoreToResult, resultAt}`),
    and undo REMOVES a created record. The harnesses never saw it: their
    states were real nights that already had records.
  - **"I can't see the groups"**: the draw panel showed only while the night
    was `soon`; on the night itself with no result there were neither tables
    nor draw. It shows until the first result, and the TABLES tab is the draw
    until then.
  - **"How to put who's on court"**: the kiosk's score screen has **Put on
    court** for a fixture with no record — it creates `{id, team1Id, team2Id,
    onCourtAt}` with no winner (the organiser's NO SCORE meaning). The wall's
    ON COURT works from `groupFixtures` in round-robin order
    (`mhwPlayOrder`): matches put on court first, else the next fixture
    marked "up next"; NEXT never repeats a pair on court. It used to read
    stored records only, so it showed nothing before the first result and
    "group played" once every RECORD had a score. Before the first result
    only `onCourtAt` counts as on court (the harness's soon night carries
    unscored records).
  - **"Scores are not registering": a STALE REFRESH TOOK A RESULT BACK.** The
    database went 4 results -> 3 at 19:14:42. The wall pulls /state every
    10s; the server answered in 1-4s that night; the dirty guard was read
    only when a refresh STARTED, so a pull begun just before a lock landed
    after it, replaced the kiosk's state, and the next save sent that older
    copy with a current base version (no merge). The build now discards a
    refresh whose state moved while it was in flight and puts the server
    version back. `ops/check-heist-refresh-race.mjs` (3s /state, a lock
    during each pull): the old build kept 0 of 3 scores, the fix 3 of 3.
  - **TAP A COURT CARD TO SCORE IT; THE NEXT MATCH QUEUES ITSELF** (owner,
    "click on the main page to put a score and assign the next match in the
    same sequence"). `MhWall`'s `onCourtTap` (kiosk only) makes every ON
    COURT card open its score pad. After a group result `mhkQueueNext` puts
    the group's next unplayed fixture in `mhwPlayOrder` on court (a record
    with `onCourtAt`, no winner) unless something in the group already is,
    passing over the pairs that just played while another fixture remains.
    The 30s undo removes the queued record with the result.
  - **POSTS and LINE-UP looked dead from the Heist screens.** The night's
    Organiser button opens the inherited editor as an OVERLAY
    (`openSessionId`), and the chips only changed the hash, so the share
    opened UNDERNEATH it. They call the editor's `onClose` first now.
    `check-heist-nightshare.mjs` drives that path too (`overlay Posts/Line-up`,
    asserting the share is on top by `elementFromPoint`); the old build fails
    it, COVERED by the editor. The `?classic` path never had the fault, which
    is why the harness was green.
  - **A SEMI-FINAL IS DRAWN AS SOON AS ITS TWO QUARTER-FINALS ARE PLAYED**
    (owner: "we don't need to wait for every semi"). The inherited BracketTab
    effect made both semis only once all four QFs had a winner, so SF2 could
    not be scored while QF1 was on. Spliced in `build-heist-app.py` (slots 1-2
    feed SF1, 3-4 feed SF2, sf kept in slot order); the final still waits for
    both semis. The adapter numbers semis by `slot` and fills a round not drawn
    yet with a `tbd` match ("Winner QF1 v <known pair>", "Winner SF1 v ...") on
    the wall, the session's Knockout tab and the bracket post; `tbd` matches are
    excluded from the kiosk's pick list, the wall's ON COURT and the line-up
    share. The album's SMALL loot cards carry the deciding score ("SF 5-6").
  - **The tables carry P (matches played)** beside W / GD / PTS (owner, night
    one): mid-night a 4-point team on two played sits under a 3-point team on
    one, and without P that reads as a wrong table. Table PTS is 3 a win, 2 a
    tie-break loss (6-5), 1 a close loss, 0 for a 6-0/6-1 — but the order is
    wins, GD, head to head, games won; PTS only breaks a tie after those. The
    number columns were narrowed to make room (the names were cut at 720x1280).
- **THE CALL-UP AND FIX A SCORE (owner, 6 Dec 2026, before EP.02)**, deployed
  the night before (build 2c046656199d):
  - **Call-up**: a match newly put on court (by hand, by the queue after a
    result, or a knockout tie just drawn) takes the wall over for 6s —
    NEXT ON COURT · Group X, YOUR MATCH IS UP, both pairs' faces, HEAD TO THE
    COURT — queued after any result takeover (`mhwCalls`, `MhwCall`,
    `MHW_CALL`). A two-tone chime plays on a kiosk once the screen has been
    touched (browsers lock audio until then); a wall nobody touches is silent.
  - **Fix a score**: a dock button on a signed-in kiosk. It asks for the scorer
    PIN AGAIN, checked by the server's own `/login` (nothing compared or kept
    on the screen), then lists every played GROUP result newest first; the pad
    opens on the score already there, refuses the same score, and the confirm
    says what it replaces (and, once the knockout has started, that it changes
    the table, not the bracket). The record keeps its id and `resultAt` and
    gains `fixedAt`, so the wall does not announce it as a new result; 30s
    undo. Knockout scores stay the organiser's.
  - `check-heist-kiosk.mjs` covers both (its mock `/login` takes PIN 2468):
    a match put on court from "another device" is called up and gives the
    wall back; a wrong PIN is refused; the fix reaches /save as the new score
    with no result added or removed and no takeover; signed out, no FIX.
- **LAYOUT PASS, 7 Dec 2026 (the kiosk is PORTRAIT, 1080x1920)**: the dock
    is two rows there — ENTER A SCORE / FIX / undo, then the five tabs full
    width (one row ran the labels together once FIX was added); score keys are
    8.6u tall; `--cf` 4.2 so each court's NEXT line clears its card. The
    tables FLIP: `MHW_ROWPOS` remembers every row's place ACROSS MOUNTS (the
    panel rotates away and back, and the table coming back after a result is
    the moment worth showing), rows slide by transform from the old place and
    the mover gets one gold sweep (`data-moved`); none of it in lite mode or
    reduced motion. `check-heist-kiosk.mjs` drives `mhwFlipRows` and asserts
    the slide and the landing.
- **20 TEAMS: 4 GROUPS OF 5, GROUPS FIRST TO 5 (owner, 7 Dec 2026, shipped
    16:29 that day, OFF unless switched on).** `session.gameTarget: 5` makes
    GROUP matches first to 5; knockouts stay at 6 (final 9). The switch is on
    the kiosk's PIN-protected Fix a score screen ("Group matches tonight: First
    to 6 / First to 5"). `scoreToResult` counts 5-4 as a tie-break loss (spliced
    in build-heist-app.py; 5-4 can never be a finished score at 6, so 16-team
    nights are untouched); the kiosk pad and Live Scoring refuse a set under the
    night's target. Four matches each, and the season points still count the
    best THREE group results, so a night's ceiling is unchanged. The partner
    draw already deals teams round the groups, so 20 teams land five a group.
    `node ops/check-heist-20.mjs` (`SHOTS=1`): four groups of five drawn, 40
    matches offered, 4-3 refused and 5-4 locked as a tie-break at first to 5,
    5-4 refused on a first-to-6 night, the switch saved behind the PIN.
- **20 TEAMS: 5 GROUPS OF 4 + PLAY-OFFS (owner, 7 Dec 2026, used for EP.02;
    deployed 16:59 and 17:12 that day, the second past the 17:00 lock on the
    owner's go-ahead — `NIGHT_OK=1` on deploy-heist.sh).** `GROUPS` is A-E and a
    night takes `GROUPS.slice(0, groupCount)`, so 16-team nights never see E.
    `groupCount` 5 is set on the night with `ops/heist-set-target.js`
    (`NGROUPS=5`; NOT `GROUPS`, which bash reserves and silently ignores).
    - Ten qualify: the five winners and the best runner-up go straight to the
      QFs; the other four runners-up play two PLAY-OFFS (2nd v 5th, 3rd v 4th
      best runner-up, ranked wins / GD / games). They are the inherited `r16`
      round, so the inherited effect moves each winner into the QF that names
      it (`r16Slot`, `R16_TBD_<n>`), the organiser's bracket shows and edits
      them (relabelled PLAY-OFFS), and they score NO season points
      (`calcPlayerStats` counts qf/sf/final only).
    - **NO PLAY-OFF OR QUARTER-FINAL MAY BE A GROUP REMATCH** (owner, 7 Dec).
      `mhFiveGroupDraw` (top level) tries every arrangement and keeps the
      cheapest: seeded play-offs (2v5, 3v4) first, the top two winners in
      opposite halves, then each winner nearest its seeded slot (QF1 W1 v PO,
      QF2 W4 v W5, QF3 W3 v best runner-up, QF4 W2 v PO). A QF against a
      play-off winner must hold NEITHER play-off team from the winner's own
      group, since either can come through. One always exists.
      `node ops/check-heist-5g-draw.mjs 20000`: 0 rematches, the seeded draw
      used whenever it is clean, top two split every time; removing the rule
      goes red (2983 of 3000). The season's S1/S2 halves rule is NOT applied.
    - **A stale organiser phone put groupCount back to 4** minutes after it was
      set (its copy predated the change). Reload every device after changing a
      night on the server, and re-read the live state before relying on it.
    - The wall and kiosk carry a `po` round (`K.po`, "Play-off N"); five court
      cards sit three over two (`.mhw-courts[data-n="5"]`).
    - `node ops/check-heist-5g.mjs` (`SHOTS=1`): five groups drawn, 30 matches
      offered, a group E result saved, no bracket mid-groups; then every group
      played -> 2 play-offs + 4 QFs drawn by the kiosk's hidden BracketTab, no
      QF repeating a group match, the kiosk offering the 2 play-offs and the 2
      ready QFs, play-off 1 scored -> its winner in QF1, 0 points for it.
- **CHECK-IN, COURTS AND FIND A MATCH ON THE KIOSK (owner, 8 Dec 2026: "some
    people arrive late", "it's a while to find the right match")**, deployed
    the night before EP.03 (build a00126952635):
  - **Check in** on the dock: tonight's pairs, a face per player, tap to check
    in or out, "N of M here" and a "Not here yet" filter. Same store as the
    organiser's CHECK-IN tab (`session.checkIn`); nothing reads it to score.
    Until anybody checks in, everybody counts as here.
  - **Put on court asks which court (1-4, `session.courts` else 4)**, stored as
    `court` on the group record or the bracket tie; a result frees it, "Off
    court N" undoes it (an unscored group record goes, a tie loses its court).
  - **Find a match**: the courts first (the match on each, or FREE), then READY
    (all four checked in, neither pair on court), then WAITING ("Not here:
    …", "X & Y on Court 2"), with a group filter.
  - The wall's court cards and the call-up name the court; a knockout tie given
    a court is called up again with it.
  - **READY TO PLAY IS SORTED BY WHO SHOULD PLAY NEXT** (owner, 9 Dec 2026:
    "recommendations on who to play next ... a smoother experience"),
    `mhkOrder` in heist-kiosk.jsx: knockout ties first; then the pair that has
    RESTED longest (minutes since its last `resultAt`, capped at 40); the group
    furthest BEHIND (share of fixtures left); a group with nothing on court
    ahead of one already playing; fewer matches played. One suggestion per
    FREE court, never two from one pair, spread over the groups before any
    group gets a second — each marked "Next up" with its reason ("Hamza &
    Ghassan rested 3 min · Group C has nobody on court") and a one-tap
    "Put on Court N". It only orders; nothing goes on court until tapped.
    The first cut suggested two Group C matches and the check passed — it
    asserted "nobody on court" per card, not distinct groups; it does now.
  - `node ops/check-heist-courts.mjs` (`SHOTS=1`) drives all of it through
    /save at portrait and landscape. Harnesses that tapped `.mhk-fix` now use
    `.mhk-fix:not([data-in])` — CHECK IN shares the class.
- **THE KIOSK LOST TAPS TO ITS OWN REFRESH (EP.07, 23 Dec 2026: Amjad's check-in vanished).** A save landing marked everything
    saved, a tap made while it was in flight included, and the next 10s pull replaced it; every pull was also saved back, so a save was
    nearly always in flight and it undid changes made on the server. `_mhSynced` is the exact state the server holds: a pull lands only on it, a pull
    is never saved back, a save counts only for what it sent. `ops/heist-merge-states.js` is the API's merge.js with check-ins merged.
    `node ops/check-heist-tap-race.mjs` and `SCORES=1` (old build loses 2 of 11 and 1 of 5). A change made on the server while a kiosk on an
    OLD build is open: save right after one of its saves and re-read 25s later. DEPLOYED Thu 24 Dec 12:30 (build 125f12f0558f,
    merge.js with it; old copies in `/root/*kioskfix*`, `/root/merge.js.bak-*`). The kiosk must be reloaded once. HEADLINERS still needs both.
- **The wall keeps MUSCAT TIME** (`mhwMuscat`): the kiosk tablet runs on UTC
    and showed 13:56 at 17:56.
  - **Small faces were pixelated** on the kiosk (Chrome 138, Android 10,
    1080x1744 at dpr 1 — read off `/opt/heist-api/client.log`): a table face
    is ~45px. A fixed 320px resample was not enough (320 -> 45 speckled just
    as 1350 -> 45 had). `mhwSmall(src, px)` now resamples to the DRAWN size
    x1.25 x dpr (16px buckets) by canvas halving steps with
    `imageSmoothingQuality "high"`, so no browser step shrinks more than 2x.
- **BEFORE A NIGHT THE KIOSK WAS AN EMPTY SCREEN (owner, 29 Nov).** The
  Tables / Bracket / Tonight / Rankings tabs did nothing (those panels do not
  exist until a night starts), the panel was an empty "sign-ups open" box and
  the bar said TONIGHT three days early. Now: the bar and the left panel count
  down (`In 3 days` / `3 DAYS`, `Tomorrow`, then `Tonight` + 17:30); the draw
  panel only appears once a pair has signed up; Rankings shows the ALL-TIME
  top ten before night one (labelled so); and a tab with nothing yet says what
  will appear and when (`MhwNotYet`) instead of ignoring the tap.
- **A BLACK BIG SCREEN REPORTS ITSELF.** On 29 Nov the kiosk went black after
  the loading screen on the owner's iPhone (Safari AND Chrome — both WebKit,
  which this container cannot run; Chromium with an iPhone UA renders fine).
  `mhwWatch` (top of heist-wall.jsx, `?tv`/`?kiosk` only) posts every script
  error and two probes (4s, 12s: is `.mhw` on the page, its size, its text)
  to `POST /api/client-log` on heist-api, appended to
  `/opt/heist-api/client.log`; if the wall has left the page it draws the
  error over the black and reloads in 30s. Read it with
  `ssh urbanpadel 'tail -20 /opt/heist-api/client.log'` — a probe with
  `mhw:true` from a phone showing black means drawing (GPU), not the script.
  - **It WAS drawing.** The owner's iPhone (iOS 26.0.1, Chrome = WebKit,
    440x762 at 3x) reported the whole wall in the page, every word, while the
    screen recording showed flat navy. So iPhone/iPad get `html.mhw-lite`:
    no animation, no backdrop blur, no masks, no image filters, one still
    background scene, solid panels. `&lite=0` forces the full wall,
    `&lite=1` forces lite anywhere; the probe reports `lite`.
  - **Lite did not fix it, and was not the cause.** Every child of the wall
    is `position:fixed`, so `#root` (relative, `z-index:1`, a stacking
    context) collapsed to **0px tall**. Chromium paints fixed children
    outside it; iOS WebKit clips the layer to that 0px parent. `html.mhw-on
    #root` is now fixed and full-screen. The probe reports `root`
    [top,width,height] and `at` (elementFromPoint at 25/50/75%).
- **THE WALL CARRIES THE OWNER'S PICTURES (owner, 29 Nov: "more animation &
  imagery from the photos we uploaded")** — wall and kiosk alike:
  - the background is no longer one painting: the night's own, then the
    loading posters and the other episodes' scenes, crossfading every 24s,
    each pushing in a different direction (`MhwBg`, two layers in the DOM);
  - **THE CREW** panel (and a CREW tab on the kiosk): one uploaded portrait
    big with rank and points, the next twelve as a wall of tiles; three faces
    a panel, a new three each time round. Only `/players/` portraits count —
    a volume's action snapshot crops badly that large;
  - the takeover lays the winners' own portraits behind the score, overlapped
    and faded into each other (side by side they met in a hard seam);
  - rows land in sequence when a panel comes up, and a court in play breathes.
  - **The spotlight is revealed with a WIPE, not a scale**: its name is fitted
    on arrival and `mhwFit` compares a transformed Range against an
    untransformed `clientWidth`, so a scaled ancestor made it under-shrink —
    "Mohammed Siyabi" cut by 13px.
  - The wall and kiosk harnesses serve the real portraits from
    `<scratch>/portraits` (`PORTRAITS=`); without them the crew panel never
    renders and passes having shown nothing. A portrait tile counts as a face
    only once its image has really loaded.
- **BODY COPY IS MANROPE, NOT THE BRUSH (owner, 26 Nov: "the font isn't
  readable").** `.mn-serif` sentences were Kaushan Script in hot pink; they are
  Manrope 500 in mist now. The brush stays only on short tags (top-bar line,
  title asides, "you", the contenders' tagline).
- **THE LOGO'S SCRIPT IS ORANGE (owner, 26 Nov: "Orange")**, chosen from the
  pink / orange / amber sheet in `brand/heist/logo-options/`. `heist-logo.png`
  and `.webp` are the original cut hue-shifted to 20°, with the purple shadow
  trace under the "M" taken to a dark orange. The icons, posts, link preview
  (hash-stamped, so WhatsApp fetches the new one), stories, film and
  certificates were all rebuilt from it. The APP's pink accents are unchanged —
  only the logo was asked for.
- **NOW LOADING is GTA-style (owner, 24 Nov)**: one full-bleed poster at a
  time, panning across itself over 4.6s and crossfading every 4.2s; the
  owner's own posters first (`loadingArt` in heist-season.json:
  `art-load-club/-squad/-grid` + the collage), then the episode scenes. Title
  TOP left with a hard drop shadow — several posters carry their own lettering
  low down and a title over a title reads as neither — the tip in a dark box,
  a spinner bottom right that becomes TAP TO CONTINUE, and a 4px progress bar
  on the bottom edge. `check-heist-app.mjs` waits 4.8s for the change.
  - **The BOOT SPLASH is the same screen, without React.** The inherited
    static `#splash` (club mark + "LOADING...") showed for the seconds Babel
    compiles the app and was the first thing anyone saw. `build-heist-app.py`
    replaces it with the poster (same day rotation as MhLoading), the lockup's
    own classes and the spinner, so React takes over on the identical picture.
    It keeps `id="splash"` because the inherited loader removes it by id.
- **CLIPS, as National has them (24 Nov).** A night page carries a `▶ Clips · n`
  action (shown once the night is not upcoming, or as soon as it has a clip)
  that swaps the tabs for the night's SaveMyPlay clips; HOME shows the latest
  night's clips as a strip for a week, under the live/next card. The engine is
  National's, inherited with the page — `useNaClips` (polls every 60s while the
  night is live), `naClipsForNight`, `naClipNight` (Muscat time, before 04:00
  is the night before) — and the Heist screens are `MhClips`/`MhHomeClips`/
  `MhClipViewer` in heist-night.jsx, guarded with `typeof` so the preview pages
  without the engine still render. The player is PORTALLED to `<body>`: inside
  the page it inherited the entrance animation, whose transform made it
  see-through and fixed to the column. `check-heist-app.mjs` mocks the
  SaveMyPlay feed and drives the button, the grid, the player and the strip.
- **NO PICTURE = THE "?" CARD** (owner, 1 Dec 2026: "for players playing in
  the session without a picture, placeholder until we upload"):
  `brand/heist/heist-noface.jpg`, the owner's masked crew member with a "?"
  banner, shown by `mhNoFace()` in the adapter ONLY when there is nothing else
  — a Heist portrait, then a volume photo, still win. URL hash-stamped by the
  build (`window.MH_NOFACE`); `deploy-heist.sh` ships it. The wall's crew
  panel counts only `/players/` portraits, so it never fills with masks.
  - **`#card/<id>` reads the WHOLE roster** (fixed 1 Dec): it looked only in
    the table, which before night one is the all-time top 60, so anybody else
    opened the #1 card. A roster player is shown unranked (no "#") at the
    ENTRY tier — `mhTierFor` used to fall through to tiers[0] for a missing
    rank, i.e. LEGEND — and an id nobody has says "not on the crew list"
    instead of showing somebody else.
- **MOST WANTED HAS AN ALL-TIME TABLE** (owner, 2 Dec 2026: "all time rankings
  isn't showing"): `This season / All-time` pills; all-time is the default
  before night one. Figures are the leaderboard's `lifetimePts` (via
  `D.roster`/`D.players` `.allTime`), ties share a rank, top 100 with search
  over everybody.
- **WHO ARE YOU? WAS REBUILT** (owner, 2 Dec 2026: "pick yourself should be
  easier and more intuitive"). It opened EMPTY before night one (it listed only
  players with season points). Now: one big search box (any word of the name,
  from its start), tonight's players first, then the best-known names by
  all-time points, 64px rows with 48px faces, and a tap opens IS THIS YOU?
  with the photo — Yes saves, No goes back. `check-heist-app.mjs` drives the
  confirm and asserts the launch-day list is not empty. The rows need
  `display:grid !important`: the inherited skin overrides it on buttons.
- **THE KIOSK IS HIDDEN AT THE FOOT OF HOME** (`MhSecretScreens`,
  heist-qol.jsx): tap the faint "URBAN PLAYGROUND · VOL.10" line five times for
  `Big screen · kiosk` (`/?kiosk&lite=0`) and `Big screen · wall`
  (`/?tv=1&lite=0`). `lite=0` is the animated wall; iPhone/iPad default to lite.
- **Card photos show a Heist portrait's TOP edge** (`pos: center 0%`): at 20%
  the face rose into the corners and the tier tag and rank sat on foreheads.
  A short dark wash under the tags keeps them readable. `PORTRAITS=<dir>` on
  `check-heist-app.mjs` serves real portraits so this can be looked at.
- **Mobile + motion (23 Nov):** every scene ships as WebP at 480/1200/1600 beside
  the JPEG (`MhArt` writes the srcset for `assets/art/*.jpg`; the JPEG is the
  fallback) — a 390px phone at 2x fetches `-1200.webp`, ~45% lighter, and
  `check-heist-app.mjs` asserts it. **Re-make the WebPs when art is added**
  (the snippet is in the commit; the deploy copies `*.webp`). Screens are keyed
  by route, so each visit plays a short staggered rise (under 0.8s, fill mode
  BACKWARDS so nothing keeps a transform), the hero settles and the lockup
  slides in; buttons press to 0.97. Nothing loops except the scene slideshows.
- **Phase 3 (the night) is `brand/heist/heist-night.jsx`**: 07 Session (Teams /
  Groups / Knockout / MVP), 08 Live Scoring, 09 Episode Recap, 10 Recap Slides.
  - **Live Scoring's +1 is a GAME, not a point** — the fixture is first to 6 at
    5-3 — so +1 / Undo / Lock produce exactly the final score the number pad
    always recorded, and Lock hands `{t1, t2}` to the existing engine. No
    scoring change. The live pill is the way back (the design has no other exit).
  - **`ops/shots-heist.mjs` now checks the screen's OWN display text**, not
    only a probe span: the probe loads the face on demand, and the first Live
    shot went out in Arial with it green. It also waits for every face the page
    asked for, and a sabotage run writes to `screens-sabotage/` — it used to
    overwrite the real compares with fallback-face shots.
  - `.mh-body` reserves 100px for the nav with `!important`; nav-less screens
    carry `data-bare` or their footer floats 100px off the glass.
  - `node ops/check-heist-night.mjs` drives the controls (21 checks).
- **Phase 4 (the moments) is `brand/heist/heist-moments.jsx`**: 11 Now Loading
  Muscat, 12 New Crew Card, 13 Rep Up, 14 Your Rival, 15 Score Settled, 16 The
  Big Score. **Every figure is derived, never read from the fixture's prose**:
  the rival gap is the points difference, "10 to Known" is the next level's
  per-night figure x nights - points, and Score Settled recomputes the table
  with the locked points applied to find the new rank and the next rival.
  - The Big Score hides the **+3 Boss Kill row** while
    `bossKillBonus.enabled` is false, so it differs from the reference there
    on purpose; nothing scores it.
  - "Shown once" is `mhOnce(kind, key)` — per device, in localStorage, and if
    storage is unavailable the moment shows again rather than never.
  - `ops/shots-heist.mjs`'s on-screen face check also measures the lockup and
    scene tags: Now Loading has no `.mn-display` at all, and a check with
    nothing to measure failed for the wrong reason.
  - `node ops/check-heist-moments.mjs` (21 checks) makes each state no
    screenshot shows — tier up/hold/down, Legend reached, the rival at #1,
    the finale before/during/after, Boss Kill on — by editing the preview's
    data in the page and re-rendering.
- **Phase 5 (the share exports) is `brand/heist/heist-stories.jsx`**: 18
  Campaign Poster, 19 Contenders, MY CARD and the share sheet. Each story is
  the handoff's 416x740 artboard; the sheet shows that same DOM and exports
  it at **exactly 1080x1920** with `html-to-image@1.11.11`, loaded only when
  somebody exports. Rendered copies are in `brand/heist/stories/`.
  - **MY CARD has no artboard in the handoff** — it is composed from the New
    Crew Card moment and is a proposal until the owner approves it.
  - The billing is data: top five by points (the `stories.starring` list
    before a night is played), "N more" = roster minus five, the pool
    derived, the weekdays from the nights IN WEEK ORDER — in date order the
    season (opening on a Wednesday) printed "Every Wed & Mon".
  - **`MhBilling` swallowed `<br>`**: a React element was treated as a
    `{link}` part and rendered as an empty `<i>`, so the line breaks the
    design sets never happened.
  - `node ops/render-heist-stories.mjs` renders all three, checks size, face
    (the stack minus its first family — JetBrains Mono is installed here, so
    mono is checked as loaded instead), text leaving the frame, the data's
    words, and drives the IN-APP export through the share sheet, comparing
    its file to the render after a 3px blur (grain is noise; a dropped face
    is shape). Clean 0.7-1.6, faces dropped 3.8-9.5, limit 3.
    `SABOTAGE=nofont|spill|exportfont` all go red.
- **EVERY PILL ROW CLIPPED ITS PILLS FOR THREE PHASES.** `.mn-pills` scrolls
  sideways, which also clips vertically; the 44px target's -7px margins left
  a 30px row for a 33px drawn pill, so each outline lost its top and bottom
  edge. Invisible at review size, invisible to every text check. The row has
  4px of room now, and `shots-heist.mjs` fails anything drawn (border or
  fill) that pokes out of a scrolling row — `SABOTAGE=slice` puts it back and
  goes red; its first version was vacuous (it skipped rows whose content
  overflowed vertically, i.e. exactly the fault) and was caught by that.
- **THE PLAYER DATABASE is `brand/heist/roster/`, built by `ops/heist-roster.py`**
  (`build` fetches every volume over ssh; `import <dir>` takes new photos;
  `sheet` writes `roster.html`). One record per player id — ids are stable
  since June, names are not (Mohammed, Khalid, 👑 and others appear 2-3
  times), so `import` refuses a filename that matches two people and asks for
  the id. 386 people, 327 have played, **181 playing now** (a team since 1 Oct
  or an UPRISING night) and **36 of those have any photo at all** — most of
  them full-body action shots, not portraits.
  - The Heist photo format is **4:5, 1080x1350, face in the top third**:
    every Heist crop (card window, round avatars, rival split, stories)
    anchors high. `import` crops wide shots to the centre and tall ones to the
    TOP, and warns when the source is too small to stay sharp.
  - A rebuild keeps every imported Heist photo; tested by importing, rebuilding
    and reading the record back.
  - 27 walk-ins exist only in the Americano app's `state.guests`; the sheet
    marks them, and the same-name flag shows which ones are probably a roster
    player already (see `ops/promote-guests.py`).
- **THE PLAYER PHOTOS ARE MADE AT https://heist.urbanpadel.om/photos/** — the
  first live piece of Heist: `heist-photos/index.html` (plain JS, no build) and
  `heist-api/api.js` (systemd `heist-api`, **port 3012**, no database — photos
  are files). Deploy with `bash ops/deploy-heist-photos.sh` (idempotent; the
  .env is assembled on the server from National's PINs and never leaves it).
  - The roster is READ LIVE from Heist (3013), Blackout (3009) and the
    Americano app's guests (3007), so the page cannot drift from the apps.
    It read National (3011) until National was archived on 1 Dec 2026 —
    with no `.catch`, so stopping `national-api` would have broken `/photos/`
    outright. National's nights now come from the frozen
    `/var/www/national.urbanpadel.om/public/state.json` (3011 is still tried
    first, in case the archive is reversed).
    "Playing now" = a team since 1 Oct or an UPRISING night.
  - Flow: tap a player -> save their current photo -> ChatGPT with the STYLE
    PROMPT on the page -> upload; the page cuts 4:5 at 1080x1350 in the
    browser (with a slider for ChatGPT's 2:3) and the API refuses any other
    size. Batch upload matches files by player name or id and refuses a name
    two players share.
  - Admin or photographer PIN to upload; 10 wrong PINs in 10 minutes locks the
    IP out for the rest of them. Replaced/removed photos go to
    `/opt/heist-api/history/`, every write is in `/opt/heist-api/uploads.log`.
  - Stored at `/var/www/heist.urbanpadel.om/public/players/<id>.jpg`; the app
    adapter should read `player.photo` from there and fall back to the volume
    photo.
  - **`[hidden]` needs `display:none!important`** on that page: `.btn` sets
    `display`, which beats the attribute, and the upload button showed signed
    out. Found by `node ops/check-heist-photos.mjs` (19 checks, local mocks).
  - Deployed 23 Nov 16:04, before that night's National session; nothing
    National runs was touched (own service, own vhost, graceful reload).
- The on-screen face check also measures the crew card's own type: your own
  card has no `.mn-display` at all, and "nothing to measure" read as a fail.
- **THE APP: `build-heist-app.py` -> `heist-index.html`, inherited from
  `national-index.html`** the way every volume is: scoring, saving, sign-in,
  the recovery banner and every organiser sheet are Vol.9's code, untouched.
  App() renders `HeistShell` (`brand/heist/heist-adapter.jsx`) instead of the
  Vol.9 tabs; `heistData()` turns the season state into the screens' data
  shape using ONLY the inherited engine (calcPlayerStats, calcPlayerNights,
  rankAt, calcGroupStandings, scoreToResult). The organiser reaches the
  inherited tools through the ORGANISER chip (`?classic`); a night's full
  editor opens over the Heist screens.
  - The build refuses a top-level name the modules share with the page (a
    duplicate declaration blanks the whole page).
  - **`ops/check-heist-app.mjs`** runs the BUILT app on National's real state
    moved onto the Heist dates (mid-season) and on the bare roster (launch
    day): every screen drawn, Most Wanted's order = calcPlayerStats', the ME
    bar sums to the total, card stats 0-99 or a dash, no Vol.9 ground showing,
    and a score entered on Live Scoring reaching `/save` through scoreToResult.
  - **THE INHERITED SKIN OUTRANKS PLAIN RULES.** `html.aa-boot` and
    `html:not(.light) body` painted the page oxblood behind every Heist screen
    and `body::before` still carried the khanjar tile; some of those blocks sit
    LATER in the page, so equal specificity lost on order too. `:not(#mh)`
    carries an id's weight and wins in any order. Found by the harness's
    ground check, twice.
  - Before night one (`D.preseason`) Home and Most Wanted say when the table
    opens instead of drawing a table of zeros; a recap nobody voted on says
    NOT VOTED and the slides skip the MVP slide.
  - The ME bar has a fifth segment, **Bonuses & 2X** (comeback + streak + the
    2X extra), shown only when non-zero: without it the bar did not add up.
- **THE SEASON API is `heist-season-api`, port 3013, tables `he_*`**, stood up
  by `ops/create-heist.sh` (run on the server) — National's api.js with the
  prefix changed, the way every volume is made. The vhost (in
  `ops/deploy-heist-photos.sh`) routes `/state /save /login /photos ...` to it
  and `/api/*` to the photos service on 3012.
  - Roster: `python3 ops/build-roster-merge.py heist` (National is a source
    for this target only). **Run 23 Nov: 358 players, 40 photos, provisional
    National totals — RUN IT AGAIN after Mon 30 Nov**; it recomputes and never
    writes a session.
- **THE ORGANISER TOOLS (`?classic`) ARE RE-SKINNED, NOT REDESIGNED** — Vol.9's
  screens, sheets and night editor, in Heist colours: `reskin()` in the builder
  maps Vol.9's palette by value, and `brand/heist/heist-classic.css` turns
  Vol.9's ivory PLATES into navy glass. A plate inversion flips every rule that
  wrote dark-on-ivory, so inside the plates `--bg` / `--ink` are re-pointed to
  light values rather than chasing each rule.
  - **The copy that LEAVES the app was the real fault.** WhatsApp posts,
    share captions and the link preview still said "56 National Series",
    "all November", "One flag. One court." and linked national.urbanpadel.om —
    23 links. `rebrand_copy()` rewrites the announcement and format post
    wholesale from `heist-season.json` and the build REFUSES if any of those
    strings survive outside a comment.
  - The night eyebrows carried Vol.9's landmarks ("MUSCAT GATE"); `LANDMARKS`
    is the episode list now, so each night shows its episode title.
  - **The share cards are canvas** and no stylesheet reaches them:
    `reskin_cards()` swaps `NC`'s palette, draws the trims as the coral nights
    gradient, drops the khanjar tile, the masar weave and the empty landmark
    medallion, and the ghost numeral reads 10.
  - The way back is a bar ABOVE the app, in flow. As a floating pill it sat on
    the score of whatever row was under it.
  - `node ops/check-heist-classic.mjs` drives every tab, the recap, the night
    editor's TEAMS/GROUPS/KO/POINTS/LIST/MVP/POSTS and the sign-in sheet:
    no Vol.9 colour, no Vol.9 artwork, every text run AA against its
    composited ground. `WHY=1` prints the failing element's colours.
- **THE SESSION PAGE, THE POSTS AND THE LINE-UPS WERE REBUILT (23 Nov 2026)** —
  the owner's verdict on all three was "very bad".
  - **Session page** (`MhSession`, heist-night.jsx): the night says what it IS
    before any tab — champions with faces and the final score, or live progress
    and what is on court next, or the date and sign-ups. Faces on every row.
    Group tables carry W / GD / PTS and the teal bar is the engine's own
    `qualifyingTeamIds`, worded "in a qualifying place right now" until the
    group is complete. A match shows each side's own games with the winner lit.
    Teams sorted A-D (they came out D, A, B, C). MVP becomes TONIGHT'S POINTS
    when nobody voted (`calcPlayerNights`, streak bonus excluded and said so).
  - **Every pair drew as initials** because the screen read `player.photo` and
    the volumes store `photoUrl`. `photoOf()` in the adapter: Heist portrait,
    then photo, then photoUrl.
  - **Posts and line-ups are `brand/heist/heist-night-share.jsx`** — route
    `#nightshare/<no>/<kind>`: line-up (any match, face to face, VS or the
    score), the draw, group tables, the bracket, champions, tonight's points.
    DOM stories exported through `mhExportStory`, so the preview is the file.
    The inherited editor's POSTS and LINE-UP chips are rewired to it in the
    build; Vol.9's canvas painters are no longer reachable.
  - **The inherited skin caps EVERY corner at 28px with !important**, which
    turned a 118px avatar into a rounded square; `.mn-avatar` is 50% under
    `html:not(#mh)`.
  - `node ops/check-heist-nightshare.mjs`: POSTS and LINE-UP open the Heist
    share, and all six cards export at exactly 1080x1920 through the button.
- **DUPLICATE PLAYERS ARE MERGED WITH `ops/merge-players.js`** (run on the
  server with the API's .env sourced: `node merge-players.js <na|he> dup:keep`,
  `DRY=1` first). It rewrites every reference (values and object keys), drops
  the duplicate record, combines prevSeriesPts by MAX not sum (both MSM records
  carried the same July Heat 50), refuses a session that would put one person
  on two teams, backs the state up to `/root/merge-backup-*` and
  `<prefix>_state_history`, and bumps `version` so a stale phone conflicts
  instead of overwriting. **Done 24 Nov:** MSM `p_mrcbedrc_y5ioq` ->
  `p_mtu5d6t0_agbyk`, Aamir `p_mw9axk6h_qfbnq` -> Aamir Al Saadi
  `p_mqf8rb1i_seau4`, in National and Heist; `history.json` rewritten the same
  way and both apps redeployed. The ARCHIVED volumes (Blackout and older) still
  hold both ids — their own tables are history, and the all-time view reads
  history.json. Re-running `build-history.py` would bring the old ids back:
  apply the same two substitutions after it.
  - **26 Nov, six more, confirmed one by one by the owner**: Ismail Al Nassri,
    Ghassan, Yahya, Muayad, Mulhim, Sultana (in he and na). Khalid, Mohd and the
    common names (seven Ahmeds, four Alis, three each of Mohammed, Hamed, Salim)
    are DIFFERENT people and were left alone; M.S (June Fury) / MS (Surge) is
    waiting on the owner.
  - **`ops/player-aliases.json` is the one list of merges**, and it is what
    stops them coming undone. `build-roster-merge.py` reads every archived
    volume, where both ids still exist, so before this it re-added every merged
    duplicate (MSM and Aamir included) and left its old points on it; it now
    counts a duplicate's matches for the kept id and never re-adds it.
    `ops/apply-aliases-history.py` does the same to history.json (run it after
    `build-history.py`), and the Heist build stamps `NA_HISTORY_V` with that
    file's OWN hash — the inherited value named National's copy and the file is
    cached 30 days, so a rewritten history never reached a phone.
    **Add a pair to the aliases file BEFORE merging it.**
  - **DONE 3 Dec 2026: "Mohammed Amri"** `p_mpy21xwy_rinoq` ->
    `p_mqi2ahgl_cqxlc` in he (owner: same person). **This pair was a SPLIT
    history, not a copy** — the two ids played different nights with
    different partners (June Fury 3 + 6 matches, July Heat 3 + 4) — so the
    MAX rule in merge-players.js would have dropped 10 points. July Heat was
    recomputed by `build-roster-merge.py heist` + the sync (11 -> 16, both
    records' matches under the alias); June Fury exists only as stored totals
    and was set by hand to 9 + 5 = 14. The live rename had been reverted to
    "Mohammed" by a stale save and was put back. **Before merging the next
    pair, check whether the two ids ever played: copies take the max, a
    split history takes the sum.**
  - **DONE 7 Dec 2026, mid-night on the owner's word: "Suliman"
    `p_mrt8ss18_ls4qu` -> "Sulieman" `p_mqi2ahgl_7mzjt` in he** — a SPLIT
    history (no night in common in history.json), so summed: July Heat 32,
    August Attack 78, September Surge 48. Done with
    `ops/heist-merge-split.js` (sums, goes through the API, refuses if the
    duplicate is referenced anywhere but the roster, so a live night is never
    rewritten). history.json still carries both ids: run
    `ops/apply-aliases-history.py` and redeploy it.
- **`PAGE_ONLY=1 ROOT=1 bash ops/deploy-heist.sh` ships just the page**, gzipped
  (~370KB). The full deploy re-sends every painting and font each time; on 2 Dec
  2026 the VPS link fell to ~16-40KB/s (Cloudflare itself 2MB/s from here) and
  it died mid-scp nine times running while only the page had changed.
- **Deploy: `bash ops/deploy-heist.sh`** -> `/preview/` until launch;
  `ROOT=1` puts it at the front on **Tue 1 Dec**. It refuses to run 17:00-23:00
  on a Heist night, and writes `version.txt` at the SITE ROOT (the update check
  fetches it from there) and `history.json` there too.
- **The handoff's build rules (its own CLAUDE.md), kept here rather than
  copied over this file:**
  1. Re-read a screen's spec in `brand/heist/handoff/screens/` and look at its
     screenshot before touching it.
  2. Never change scoring. New fields are derived only (`handoff/data.md`).
  3. Tokens only: every colour, font, radius and shadow from `handoff/tokens/`.
  4. Reuse the shared components in `handoff/components.md`.
  5. Exact copy (Muscat Heist, The Take, Now Loading Muscat, Most Wanted,
     Score Settled, The Big Score).
  6. One phase at a time; QA (`handoff/QA.md`) and a phase report, then stop.
  7. Compare every screen at 375px against its reference PNG.
  8. Report honestly — never tick an item without checking it.
  9. Ask, don't guess.
  10. Images load from data (`player.photo`, `session.art`), never hard-coded.
  11. Boss Kill +3 stays off unless `bossKillBonus.enabled`.
  12. Real buttons, 44px targets, 11px minimum text, honour reduced motion.

### 56 National Series (Vol.9 — ARCHIVED 1 Dec 2026)
- **Champion: Hamed Amri, 270. Hassan Salhi 264, Qusai 218**, amjad 160,
  Munther Rahbi 145 (the app's own engine over the final state). Final night's
  champions: Aimen Farsi & Odba, 9-8 over Hassan Salhi & Khalid Hammadi.
- Frozen by **`ops/archive-national.sh`** (a copy of `archive-surge.sh`):
  `/state`, `/photos`, `/session-photos`, `/history` served as static JSON
  snapshots at the site root, every write route returns 403, `national-api`
  **stopped and disabled** — port 3011 is free. DB dump in
  `/opt/backups/national/`, old vhost kept as
  `/etc/nginx/sites-available/national.urbanpadel.om.bak-*`. Reverse it by
  restoring that vhost and `systemctl enable --now national-api`.
- **THE SHIPPED PAGE IS PRECOMPILED** (1 Dec 2026): `build-national-app.py`
  writes `national-index.html` (SOURCE — Heist inherits its text/babel block,
  and `national-standings.mjs` and the films lift the engine out of it) and
  `national-index.compiled.html` + `.version`, piped through
  `ops/precompile-jsx.js` exactly as Heist is, with its own build stamp.
  `deploy-national.sh` ships the compiled one. `check-national-skin.mjs` and
  `check-scroll.mjs` pass on it (`APP=national-index.compiled.html`). Do not
  compile `national-index.html` in place — it breaks the Heist build.
- Details below describe the volume as it ran.
- URL: https://national.urbanpadel.om — November 2026, nine Mon/Wed nights.
- Local copy: `national-index.html`, **generated** by `build-national-app.py`
  from `blackout-index.html`. Do not hand-edit it: fix Vol.8 and re-run, the
  same inheritance chain every volume since July Heat has used. Every rename is
  asserted, so a string that stops matching fails the build rather than
  shipping a half-rebranded app.
- Season numbers live in **`national-season.json`** — nine nights, 7 OMR entry,
  14 OMR vouchers, season 75/50/35, pool **412** (derived: 14 x 2 x 9 + 160).
- **DOUBLE NIGHTS ARE A LIST, NOT A THRESHOLD.** Vol.8's `doubleFromSession`
  cannot say "National Day is double but the night after is not".
  `doubleNights` holds the dates; the engine already honours a per-session
  flag. **18, 25 and 30 Nov — CONFIRMED by the owner, 4 Nov 2026.**
  **Moved 21 Nov 2026:** the Wed 25 Nov night was played on **Sat 21 Nov**
  (holiday, voted in the group) and is NOT double; the doubles are now
  **18, 23 and 30 Nov**.
- API: `/opt/national-api/api.js` — systemd: `national-api` — port **3011**,
  not 3010: the chisel tunnel binds 127.0.0.1:3010 on the VPS and can re-bind.
  Tables **`na_*`**. Stand it up with `ops/create-national.sh` (idempotent).
- Roster: `python3 ops/build-roster-merge.py national` then the sync script.
  Already run — **338 players, 270 holding all-time points, 40 photos.**
- Build + deploy: `python3 build-national-app.py && bash ops/deploy-national.sh`

- **THE SIGN-UP POST AND "+ NEW SESSION" TAKE THE DATE FROM THE SCHEDULE**
  (`national_signup.py`, 29 Nov 2026; owner: "why is the list so bland — no
  double points or final round"). The draft post defaulted to TOMORROW: drafted
  on Sat 28 for the Mon 30 double final it printed Sun 29, and since 2X is keyed
  to the date it lost the 2X too. "+ New session" defaulted to today in UTC with
  a session-number 2X threshold. Both now open on the next scheduled night
  (the draft: the first not yet PLAYED, which is right for Heist's pre-seeded
  nights too) and take 2X from `DOUBLE_NIGHTS`. The post says FINAL ROUND on the
  last night, NIGHT n OF 9, the season prizes and the gaps — never what 2X is
  worth. `node ops/check-national-signup.mjs` mounts the real modals, taps
  create and reads what is saved; the old build fails it (saves Sun 29).
  Heist inherits it; Heist's stored `seasonSubtitle` said VOL. 9 and was fixed
  by `ops/fix-heist-subtitle.js`.
- **THE HEIST SIGN-UP POST IS HEIST'S OWN** (owner, 1 Dec 2026: "could be
  much better"). The inherited draft was National's with the name swapped: no
  episode, "Urban Playground" for the venue, nothing about the cards.
  `brand/heist/heist-signup-text.js` (`mhSignupText`) is ONE function: the
  Heist build splices it in as `generateReminderText`'s body, and
  `ops/heist-signup.py <night>` runs it through node — so the app's draft and
  the terminal post cannot drift. **MISSION STYLE** (owner, 30 Nov: "just the
  date is enough, no need for the location, remove the masks, make the
  payment and vouchers clearer"): NEW MISSION: <TITLE>, EP.0N of 09, FINAL
  NIGHT / DOUBLE POINTS when true, the date and time only (no venue), "Entry:
  7 OMR per player", "Win the night: 14 OMR voucher for each winner", the
  knockout card line, MOST WANTED top three with gaps (app only), and a live
  count (N of 16 teams in / LAST n SPOTS / FULL). No hearts, no masks, no
  night strip. `node ops/check-heist-signup.mjs`
  runs it through the built app.
- **THE MUSCAT HEIST TEASE (owner, 29 Nov: "a tease in tomorrow's session")
  is `national_heist_tease.py`, the LAST build step** — spliced into the
  built page after `app_ground`, so no colour sweep touches it.
  - The wall (`?tv=`) gains a third slide, NEXT UP · MUSCAT HEIST (the crew
    painting, the logo, NINE NIGHTS, the dates, time and venue, THE LAST TWO
    NIGHTS PAY DOUBLE, the pool, and a QR to heist.urbanpadel.om). A night in
    play rotates groups -> teams -> heist; a COMPLETED night (or none) leads
    with Heist and alternates with the tables. `?tv=heist` holds it.
  - Home gets a NEXT UP card above the highlights link, new tab, 44px button
    in `#C8105A` (white on the Heist pink `#FF2D78` is 3.6:1 at 13px and the
    skin harness caught it).
  - Every figure from `heist-season.json`, the pool derived and asserted
    (412). Pictures are fetched from heist.urbanpadel.om; the QR is the
    committed `brand/heist/qr-heist.svg` (made with `segno`, not needed to build).
  - `node ops/check-national-tease.mjs` (`SHOTS=1`): the slide at 1080x1920,
    2160x3840 and 1920x1080 (no scroll, clipping, overlap or spill; the
    season's figures present; pictures drawn), the rotation under a fake clock,
    the completed-night lead, and the home card at 360 and 390.
  - **Left in after the archive (1 Dec 2026)**: the archived app still points
    at Heist from its wall and home screen, which is what an archived volume's
    visitors should see next. Remove it if the owner prefers a plain record.
- **PRIZE-GIVING: `build-national-certificates.py` (top 5) and
  `build-national-medals.py` (top 3)**, each with `render-national-*.mjs` and
  `pack-national-*-pdfs.py` (python3.13; `img2pdf` had to be pip-installed
  there). Output in `brand/certificates-national/` (A4 landscape, 300 DPI, plus
  `na-certificates-1-to-5.pdf`) and `brand/medals-national/` (50mm and 25mm,
  `-disc.png` cut-outs, `-bleed.png` with 3mm bleed, `PROOF.png` on four
  grounds). The BLANK set: names go on by hand after Mon 30 Nov.
  - The volume's language, not Blackout's: an ivory Omani ARCH holding the
    content (ink on ivory, so a pen reads on the name line), the double-line
    ring, the khanjar tile, the owner's masar weave inset top and foot, and
    the finale's landmark medallion on the apex — night 9 cycles to Al Alam
    Palace, the app's own `landmarkFor` mapping. The "56" and the medal
    numerals are LIVE TYPE set as the mark is: white, ink keyline, hard green
    offset. Bilingual: the Arabic words are in `national-season.json`'s
    `arabic` block (`certificate`, `places`, `champion`) and the Kufi subset
    was re-cut for them (3 letters were missing); both builders refuse Arabic
    the subset cannot draw. Only the champion carries green (label, keyline,
    medal ring).
  - The certificate renderer fails any run of type that CROSSES THE ARCH's
    curve (`SABOTAGE=wide`), and measures overlap per LINE box across blocks —
    the Heist renderer's whole-run box called a wrapped paragraph a collision.
  - **In SVG, `font-variation-settings` as an ATTRIBUTE is ignored.** The medal
    numerals drew Archivo's regular cut with every check green; it lives in a
    CSS rule now and the renderer asserts the computed `wdth 125 / wght 900`.
    A duplicate `class` attribute hid the rule from the suffix the same way.
    The renderer also asserts the numeral is centred (<1% of the radius) and
    that the landmark-numeral-Arabic stack stays inside the inner ring.

#### The re-skin
The handoff is in `brand/national/handoff/`. Red ground, ivory arches, ink type,
khanjar tile, masar band, no square blocks, no drop shadows.

- **A COLOUR SWEEP IS NOT A RE-SKIN, AND THE FIRST PASS PROVED IT.** The page
  came out red and still read as Vol.8, because the things that make a volume
  are shape, hierarchy and which colour carries which job — none of which a
  find-and-replace moves. What it took:
  - **The surfaces are `.sg-card` and `.sg-hero`** — September Surge class
    names, three volumes old. The first attempt styled `.card` and
    `[class*="Card"]`, matched nothing, and left every surface the same red as
    the page behind it.
  - **An ivory hero is an INVERSION, not a recolour.** Blackout is light type
    on dark cards; this is dark type on ivory. No sweep can do that, so the
    skin flips the hero's copy to ink and leaves rows light-on-deep-red.
  - **Specificity decides, not order.** An inherited layer carries
    `*:not(a):not(b):not(c){border-radius:2px}` at (0,3,0), which beats a plain
    `.sg-hero` written a thousand lines later: the arch lost silently. The
    build corrects that rule at source AND the arch carries a 3-attribute
    `:not()` chain. Same trap took the page ground: `html:not(.light) body`
    (0,1,2) beat `html, body` (0,0,2), so the page rendered on `--paper`, a
    token still pointing at a Surge value.
  - **Tokens defined as other tokens are invisible to the sweep.** `--paper`,
    `--plate`, `--sg-plate-2`, `--ember`, `--ice`, `--tick` carried no hex for
    it to rewrite. They are re-pointed in the skin's `:root`.
  - **Three-digit hex too.** `"#111"` is the roster photo slot's background:
    338 near-black tiles on a red page, through a sweep that only matched
    six-digit literals.
  - **A universal pill is wrong.** 999px on a tall block is an ELLIPSE. The
    countdown came out as four ovals under a lozenge. The sweep sets the 28px
    sheet; the skin pills buttons, fields, the tab bar and chips.
- **`ops/check-national-skin.mjs` IS THE HARNESS** (`node
  ops/check-national-skin.mjs`). It runs the real app against the real Vol.9
  state on **all five tabs** — the first version swept the home screen alone
  and called the page clean while four screens were unmeasured, which is
  exactly where a sweep misses things. It asserts: no element computes a Vol.8
  colour, every text run clears WCAG AA **composited down the ancestor chain**
  (reading `backgroundColor` alone reports rgba(0,0,0,0) as black and hands
  back a confident 1.00:1), no surface is square, nothing runs past the right
  edge, **no two text runs overlap**, the watermark is still a ghost, and
  Archivo was really drawn.
  - `APP=blackout-index.html` must go red — it does, on every check.
  - **THE CHROME MUST SURVIVE A SCROLL**, and nothing here looked at the page
    in any state but the top of it. A skin rule writing `position: relative`
    on the header to anchor its masar strip silently overrode Tailwind's
    `sticky`: the brand bar scrolled away and the FIXED band at the top was
    left floating over the content on its own. Reported as "a gradient in the
    top part that moves while you scroll" — not a gradient, the header
    leaving. `sticky` is already a positioning context; only `.sg-hero`
    needed the rule. `SABOTAGE=unstick` puts it back and goes red.
  - `SABOTAGE=noskin` / `nofont` / `longname`, `ONLY=<tab>`, `WHY=<text>`
    (which prints every rule that sets one run's colour, in cascade order).
  - **`SABOTAGE=noskin` once passed, and the sabotage was the bug.** Three
    style blocks in the page begin "56 NATIONAL SERIES · VOL.9 SKIN" — the
    wording sweep rewrites the volume name inside two INHERITED skin layers'
    banner comments — so it cut an August-era layer and everything stayed
    green. The block is `<style id="vol9-skin">` now and the sabotage asserts
    it removed something with a Vol.9 token in it.
  - **The overlap check measures a RANGE over the text, not the element box.**
    Nowrap text wider than its box does not widen the box: "56 NATIONAL
    SERIES" sat on top of SYNCED while its div measured a comfortable 180px
    and every width assertion passed. Per line box, and only across different
    block ancestors — anything else is all false positives. Chrome (the sticky
    header, the floating nav) is compared against chrome only, since it is
    *meant* to sit over the page.
- **The watermark is the hero's ghost, and `.sg-hero *` ate it.** The volume
  numeral is a 170px tint behind the copy. The flip-to-ink rule beats an
  inline colour, so it rendered at full opacity — a near-black 09 lying across
  the eyebrow and the headline. It carries `.vol-mark` and `aria-hidden` now;
  the alpha lives in the skin beside the rule that was overriding it, and the
  harness measures the EFFECTIVE alpha rather than trusting what the build
  wrote.
- **The arch clips its own content.** A 168px corner eats 54px off each side at
  45px down: the eyebrow rendered as "& WED · 5:30 PM · ALL NOVEMB", MON and ER
  cut off by the radius with nothing overflowing any box. The hero's top
  padding is derived from the curve (92px, where the radius takes 14px a side).
- **`height:auto` on a PORTRAIT mark is what broke the header.** A rule written
  for Blackout's 3100x840 wordmark threw away the club logo's inline
  `height:44`, let a 324x505 image take its natural width and capped it at the
  container — 152px of a 428px row, squeezing the volume name to 81px for a
  line that needs ~250. Capping the width instead made it 96x150, a logo three
  times the height of the header. Height pinned, width follows.
  - The volume name is **15px**, and the number came off the live bar: a clone
    measured outside the header said 203px when the real render was 252.
  - The header sub-line is shortened to "URBAN SOCIAL · VOL.9" in the build.
    "56 NATIONAL SERIES" is ten characters longer than "BLACKOUT" and something
    had to give; shrinking the type instead would go under the handoff's 11px
    floor on the one line that is on every screen.
- **THE "NOT SAVING" BANNER WAS WHITE ON ITS OWN BACKGROUND.** Vol.8 drew it
  `background:"#C6FF00", color:"#fff"` — white on lime, ~1.6:1, a Vol.8 bug we
  inherited. Swept by role it became white on IVORY: 1.07:1, a blank cream bar.
  This is the one piece of UI in the app whose entire job is to be impossible
  to miss. It is ink on ivory now.
- **Rose is an accent, not a text colour.** Measured on the base red: ivory
  5.83:1, `--rose-txt` #F2D0D3 4.72:1, inactive 4.40:1, rose 3.64:1. The app
  uses its muted tone for whole sentences, so copy is ivory or --rose-txt and
  rose keeps the dots, rules and fills. Flag red on IVORY is 4.38:1 — under AA
  for the hero's 22px figures (the large-text allowance starts at 24px, or
  18.66px at 700), so hero accents are the base red at 5.83:1.
- **The Surge-era steel greys** (#C3CAD6, #D5DAE3, #A8B0BE, #78818F, #6B7484)
  are set on the `.text-stone-*` utilities by two inherited layers and no
  Blackout rule mentions them, so the first sweep left them: "No sessions yet"
  and "Ranking locked" rendered as a cold blue-grey on a warm red.
#### The motifs — `ops/national_assets.py`
**A RED APP WITH VOL.8'S FURNITURE IS A RECOLOUR, NOT A VOLUME.** The first
re-skin passed every check in the harness while carrying none of the identity:
no khanjar tile, no masar weave, no landmarks, no "56" mark, no Arabic. The
handoff ships all of it and says in as many words that it IS the design.

- **The artwork is the handoff's own, never an impression of it.** The first
  skin drew the khanjar tile as four CSS gradients and the masar band as two
  repeating gradients — which look like the brief from across the room and are
  not the brief, while `brand/national/handoff/assets/` held the real files the
  whole time.
- `ops/national_assets.py` inlines them as data URLs, and the skin names them
  with a build-time `A:<name>` token rather than carrying base64.
  - **Every SVG is 8KB of C2PA manifest around ~400 bytes of drawing.** The
    masar band would have been 8KB of signature repeated as a background tile.
    The manifest is provenance for the file on disk; it is stripped.
  - Landmarks are **recoloured on the way through**, because the handoff ships
    a white cut of all four and a red cut of only some. A half-set is worse
    than a rule.
- **`!important` IS NOT ENOUGH, AND SPECIFICITY DECIDED FOUR TIMES.** A July
  Heat-era layer carries `body::before, body::after { background-image: none
  !important }`; another qualifies its override with `html`, which is (0,0,3)
  against a plain `body::before`'s (0,0,2) and wins with !important on both.
  The band came back and the tile did not. The medallion needed the same
  3-attribute `:not()` chain the arch does, or the universal radius rule turned
  the disc into a 28px rounded square.
- **The landmark mapping is the handoff's placeholder and the build says so.**
  The silhouettes are placeholder drawings, the per-session assignment is the
  product owner's to confirm, and **no mosques** — all three recorded in
  `national-season.json` and in the builder. None of that is a reason to ship
  no motif, which is what the first pass did. It cycles the four in order,
  deterministically, so a night always wears the same landmark.
- **The Arabic is set in Noto Kufi, SUBSETTED to the words the app uses.**
  `national-season.json`'s `arabic` block is the only list; `ops/vendor-fonts.py`
  asks Google for a `text=` cut, which takes the face from 120KB a weight to
  16. A `text=` response carries **no unicode-range at all** — the subset is
  the range — so the Latin loop's range filter matched nothing and silently
  vendored no Arabic.
  - The cost of subsetting is a word added elsewhere falling back in silence,
    which is the same failure the Latin faces are vendored to prevent. So the
    covered codepoints go to `brand/fonts/kufi-coverage.txt` and
    **`build-national-app.py` refuses to build** if it is about to ship a
    character that face cannot draw.
  - Noto Kufi also has to be in the page's **font link**. An Arabic string set
    in a stack naming a face nobody fetched is drawn in whatever the device
    has — here DejaVu, a text face.
  - **THE SUBSET MUST COVER EVERY ARABIC STRING IN THE CONFIG, not just the
    `arabic` block.** The landmark names and the National Day label are set in
    Kufi on the hero and the posts and live elsewhere in the file, so the
    first subset left them out: **ق ز ك ى were falling back**, which includes
    قلعة نزوى on the home screen. Both the vendor script and the build guard
    now WALK the config for Arabic script rather than listing keys — listing
    them is how the next one gets missed.
- **The harness asserts each motif BY NAME**, because they are all
  background-images and a missing one is a flat rectangle in the right colour:
  `khanjar y  masar y  header-weave y  "56" y  arabic y  medallions 9/9`.
  - `SABOTAGE=noart` blanks the artwork and leaves the colours and shapes
    alone — i.e. reproduces exactly what the first re-skin shipped — and all
    four go red.
  - **`url("")` starts with `url(` and draws nothing.** The first version of
    the check tested for the syntax of an image and reported the medallions as
    drawn with every data URL stripped. It tests for a real `data:image/` now.
  - **The seeded pass is not optional.** Vol.9 has no nights yet, so the
    landmark lookup, the artwork and the "DATE · LANDMARK" eyebrow render zero
    times against the live state and every assertion about them passes having
    seen nothing. The harness serves the season's own nine dates and checks
    the medallion on a screen with something to draw.
- **An ellipsis that fires is a layout that did not fit**, and no other check
  here sees it: clipping is what `text-overflow` does INSTEAD of overflowing,
  so there is nothing past any edge and nothing overlapping. "56 NATIONAL
  SERI…" sat in the one bar on every screen. The harness fails any run whose
  `scrollWidth` exceeds its `clientWidth`.
#### The share cards — `ops/check-lineup.mjs`
**THE SHARE CARDS ARE DRAWN ON A CANVAS, so the skin harness cannot see them
at all.** Every assertion in `check-national-skin.mjs` reads the DOM — the
computed colour of an element, the box of a text run — and a canvas is one
opaque element with a bitmap inside it. The line-up, the champions, the bracket
and the tables cards could all have stayed lime on black and that audit would
have stayed green, because the only thing it can see is a 1080x1920 rectangle.
They had, in fact, stayed Vol.8's shape: correctly red after the sweep and
carrying **none of the motifs** — the same "recolour, not a volume" fault the
app itself had to be taught twice.
- `ops/check-lineup.mjs` calls the app's own `buildLineups` and `drawLineup`
  (both top-level) with a synthetic night — 8 players, 4 teams, two semis and a
  decided final — and then samples the **pixels**. `APP=blackout-index.html`
  goes red on all four cards, which is how each assertion was proved.
- **The trim is `luWeave`/`luTrim`, a TOP-LEVEL helper, and that is not
  tidiness.** It began as a `const luBand` closure inside `luPaint`, and the
  anchor that appended the foot call matched **twice** — so `gcPaint` got
  `luBand(...)` with luBand not in its scope: a ReferenceError that would have
  thrown on every bracket and champions card the moment somebody shared one.
  `check-lineup.mjs` drives `luPaint` and never saw it. `plain()` uses
  `str.replace`, which replaces ALL occurrences and only checks presence, so a
  second match is silent — anchor on something unique.
  - All three painters (`luPaint`, `luPaintCut`, `gcPaint`) call `luTrim`, and
    the band image lives in one module-level slot rather than being threaded
    through three different parameter lists.
- **The band is INSET AND PILLED, not a full-bleed stripe.** 56px tall, 36px
  side inset, 18px off the top and bottom edge — the handoff's own "24 tall,
  14 side inset, pill radius" at this scale, with the same 2:1 of side inset to
  edge offset. Run full-bleed it stopped being a trim and became a bar, which
  is the mistake already recorded for the page band, and at the foot it crowded
  the night label.
  - **The footer block moves as ONE.** Making room meant lifting the mark and
    the night label together by 20px. Moving the label alone put NIGHT 06
    across the club mark's PLAYGROUND arc; lifting the pair by 54 instead
    clipped the top of the mark behind the lower name plate.
- The band carries the flag's green, which appears nowhere else on a card, so
  "is there green where the trim is drawn" is the whole test — measured in the
  trim's **own box**, not the first and last 56 rows of the bitmap. While the
  band was full-bleed the two were the same thing; once inset, the row windows
  still clipped 20 rows of it and passed on a sliver.
- **A sabotage run writes to `vol9-cards-sabotage/`.** Pointed at the Vol.8
  build it used to overwrite the Vol.9 cards and the contact sheet, so the next
  thing to open them showed black-and-lime cards from a run that was meant to
  fail.
- **The cards' neutral greys were mud on red and the colour sweep never reached
  them** — its table was built from colours the DOM harness can see, and these
  are canvas `fillStyle`s. `#8A8A8A` on the base red is about 1.9:1: the night
  label under the club mark on every card, and the dim state on every losing
  name. Done as targeted replacements, NOT a sweep entry: `#8A8A8A` is also the
  "comeback" swatch in the points-receipt legend, and mapping it to the muted
  rose would make it identical to "streak" two rows below.
  - **Still outstanding:** that legend carries `#8A8A8A` and `#4A4A4A` on red
    and needs a palette decision, not a find-and-replace. Seven segments and
    only five legible tones on this ground; the obvious candidate is green for
    the 2X bonus, which the handoff reserves for National Day — and 2X *is*
    National Day, so it is the owner's call rather than ours.
- **THERE ARE THREE CARDS, AND ONLY ONE WAS EVER RENDERED.** `PHOTO=<dir>`
  draws them over real session photographs and `CUT=<dir>` draws the
  NO-BACKGROUND card — `luPaintCut`, a different painter that stands
  background-removed players on the ground under a ghost word. Each writes to
  its own folder. The no-photo washes exercise none of the photo window's
  grade, lamps or floor, so a card checked only without one is two-thirds
  unchecked.
  - Cut-outs come from Cloudinary's `e_background_removal` (`luCutoutUrl`
    rewrites the URL and asks for png — jpeg has no alpha). The harness
    serves both locally: a cross-origin draw taints the canvas, `toDataURL`
    throws, and the app falls back to the photo-less card.
  - **The cut-out card had NO masar trim**, found the first time it was ever
    rendered. `luTrim` reads one module-level slot that only `drawLineup` and
    `drawLineupAt` filled — and `drawCutCardAt` loads neither the band nor
    anything else — so whether the trim appeared depended on which kind of
    card somebody happened to open first. The band is loaded eagerly at
    module scope now AND by every draw entry point.
  - **The ground check excludes the photo window.** luPaint draws the
    photograph into rows 420..1560, 59% of the card, legitimately not red —
    counting it dropped a perfectly good photo card to 50% and failed it.
    Outside that window both kinds are the same thing, and both read 89-90%.
- **THE PLAYERS ARE NOT GRADED** — the owner's call, "no filter on the
  players, it needs to be more HD". The inherited treatment darkened the photo
  34%, pushed contrast and took 62% of the saturation out so the picture
  became a ground for the type. On black that is a look; on this red it is
  murk. What stays is the floor and the two end fades, which are not a grade
  on anybody: without them the plates have nothing to sit on and the photo has
  a hard edge across the card.
- **GREEN GOES IN AS LIGHT AND AS THE WINNER'S EDGE**, also the owner's call.
  The handoff reserves green for National Day and that still holds for the
  chrome, but the line-up cards carry it as two lamps behind the players
  (both painters, so the photo card and the cut-out card look like one set)
  and as a 5px edge on the champion's plate — the one place on the card where
  green means *this pair won* rather than being spent as decoration.
  - **A HAIRLINE ACROSS THE PHOTO WINDOW DOES NOTHING**, which is worth
    recording because it read as correct in the source. The window closes with
    a vertical fade to the ground at both ends, drawn after everything else,
    so a green rule at `top` and `top+hh` is painted over by opaque red.
    Measured: 0% green on both rows. Green has to be light, or structure
    outside the window.
  - The score stays ivory: `#087A3F` on the ink plate is about 2.6:1 — fine
    for a 5px rule, not for 52px type.
- **The ground check is the share of RED pixels, never the modal colour.** The
  ground is a gradient, so its red is spread over thousands of distinct triples
  while one flat ink name plate is exactly one — the mode is the plate every
  time, and a near-black card with a few red chips on it passed. Vol.9's cards
  are 83-85% red; Vol.8's are 0%.
#### The card painter — `national_cards.py`
**THE CARDS WERE VOL.8's LAYOUT WEARING THIS VOLUME'S COLOURS.** Everything up
to this point was done by patching the inherited painter one anchor at a time
— a lamp here, a plate border there — and that can move a colour but it cannot
move a shape. The result was a black-card composition (a photo window with two
dark plates stacked under it) rendered in red, which is the same "recolour,
not a volume" fault the app itself had to be taught twice.
`ncPaint` is the owner's own design, built as its own module the way
`blackout_screens.py` carries Vol.8's screens:
- the masar trim top and foot, inset and pilled
- the header row: the series and the night in mono, the Arabic opposite
- the headline left, two lines of Archivo italic black
- **THE ARCH** — an Omani door drawn as a double ivory outline over a deeper
  ground, holding the players, with the volume's 56 as a ghost behind them
- **the LANDMARK MEDALLION straddling the apex**, named in Arabic at the foot
- the result on an **ivory plate** with its own masar trim, the score as the
  hero and the winner's name in ink
- the club mark and the volume line at the foot
- `luPaint` and `luPaintCut` stay in the page UNREFERENCED rather than being
  cut: this file is what the next volume inherits and it should still read as
  the previous volume wrote it.
- **GREEN GOES ON EDGES, NEVER IN A LAMP.** Two green lamps on `screen` over a
  photograph do not read as light in the room — the owner's word for it was a
  blob, and they were right. It is the medallion's outer ring and the arch's
  inner hairline now, where it has a shape. One neutral lamp stays high in the
  arch, which is what stops a cut-out looking pasted on.
- **`LANDMARK_ART` IS KEYED BY THE PLAIN ASSET NAME.** The `@white` suffix is
  `national_assets.py`'s own key and does not survive into the page, so asking
  for it got `undefined` — and a canvas draw of nothing is a silent no-op. The
  medallion rendered as a ring with an empty disc in it, which looks exactly
  like a design choice.
- **The art has to be DECODED before the first paint**, for the same reason:
  `drawImage` of an unloaded image draws nothing and reports nothing. Every
  draw entry point awaits `ncPreload`.
- **The foot has to clear the bottom band.** At 104px from `PLATE_B + 48` the
  club mark ran to 1828 and the band starts at 1804, so it was drawn straight
  through the weave — and a decorative strip is invisible to every text check
  there is.
- `ops/check-lineup.mjs` reads the band inset and the arch bounds **out of
  `NC`**, the painter's own geometry object. The first time the painter moved
  them the hard-coded windows kept looking at the old rows and reported no
  band at all on a card that plainly had one.

#### The other three cards — `national_group_cards.py` + `ops/check-cards.mjs`
**THE DRAW, THE TABLES AND THE BRACKET HAD NEVER BEEN RENDERED BY ANYTHING.**
`ops/check-lineup.mjs` drives `buildLineups`/`drawLineup`; the skin harness
reads the DOM and a canvas is one opaque element with a bitmap inside it. So
these three went out as Vol.8's composition swept red — violet corner wash,
scanlines, square letter tiles, square rows, a centred club mark, no band, no
medallion, no Arabic, no tile — AND overlapping themselves, with every harness
in the repo green. The owner found both by looking at a card.
- **The overlap was a FLOOR.** The caller divides the body evenly between the
  groups; `gcGroup` then sized its rows `Math.max(52, Math.min(96, fit))`, so a
  four-group night drew `62 + 4*(52+8) = 302px` into a 232px slot — 70px over,
  every group, compounding, until GROUP B's header sat on GROUP A's last row.
  **A floor that cannot be honoured does not make the row taller, it makes the
  block taller than the space it was given.** `ngGroup` has none and sizes its
  type from the row it got. `ngBracket`'s cap lost its floor for the same
  reason.
- Sixteen teams and four headers in one portrait card is 20 lines in ~1150px.
  The rows ARE short; that is the arithmetic of the card, not something to
  engineer around. The alternative is dropping the bottom team of the bottom
  group, which is the team most likely to be looking.
- `ngPaint` gives them the volume's chrome, sharing `national_cards.py`'s
  vocabulary (`NC`, `ncBand`, `ncArt`) so the two sets cannot drift: the inset
  pilled masar bands, the khanjar ground, the header row with the Arabic
  opposite, the landmark medallion beside the headline (there is no arch on a
  list card, so it holds the right edge of the headline block instead), pilled
  rows, and the champions on the same ivory plate with its own weave that the
  line-up card's result sits on.
- **GREEN IS THE WINNER'S EDGE AND NOTHING ELSE** — a 7px bar down a qualifying
  row and its hairline, matching what green means on the champion's plate.
  Never a fill, never a lamp. The position NUMERAL is ivory: `#087A3F` on the
  deep red is about 1.2:1, so the first render put the rank of every qualifying
  team in a colour that is not there.
- `#1A1A1A` is now in the COLOURS sweep (→ the volume's ink). It was in five
  unswept places, including the disc a player's INITIAL is drawn on, which is
  on every bracket card.
- **`ops/check-cards.mjs` is the harness**, and it checks two different kinds
  of thing because the two faults are not alike:
  - **The overlap is geometry and is INVISIBLE in the bitmap.** A group header
    landing on the row above it is ivory type on a deep-red pill, which no
    colour sample tells apart from the same type 40px higher. So `ngGroup`
    reports the slot it was handed and the rows it actually drew in
    `NG_BLOCKS`, and the harness reads that back: a block must fit its slot,
    no block may reach into the next one's, the last must clear the body, and
    no row may fall under 34px.
  - **The theme is ink**, so it is sampled: the share of RED pixels (never the
    modal triple — the ground is flat and an ink plate is one colour, so the
    mode can be the plate while the card is black), the masar band in its own
    box at the head and the foot, and white ink inside the medallion's disc.
  - Three shapes, and the four-group night first because that is the one that
    overlapped. Every group match is given a result, or the through/alive/out
    states render zero times and pass having seen nothing.
  - `SABOTAGE=floor` puts the shipped bug back and goes red; `SABOTAGE=noart`
    empties the medallion and goes red; `APP=blackout-index.html` goes red.
  - **Vol.8's near-black is matched TIGHTLY (10) and its accents loosely (40).**
    This volume's ink is `#1A0A0C`, 33 away from `#050505` on the loose metric,
    so a 40-point window flagged the champions' own name as an inherited
    colour.

#### The flag, the pattern, and the club mark
- **The tagline is "One flag. One court."** and ALL FOUR forms are derived from
  `tagline` in the season file. Two of them used to be typed into the build, so
  the JSON was right on the surfaces that read it and silently stale on the two
  the app shows biggest — the hero headline and the WhatsApp sign-off. The hero
  sets the two beats in different inks, so the build asserts the line is two
  sentences rather than rendering a headline with an empty second colour.
  - The second beat is the BASE RED on ivory. It was Vol.8's lead, which the
    sweep turned to ivory-on-ivory, and `.sg-hero *` then painted it ink — so
    the line rendered flat and the markup that exists to split it did nothing.
- **The "56" stands on a flag plaque** — red hoist bar, then white, red and
  green bands. It is the one place in the chrome carrying white and green, and
  that is deliberate: the handoff reserves green for National Day, so spending
  it as a general accent would take the meaning off the 18th. On the flag it is
  not an accent, it is the flag.
  - The plaque's radius is **6px and that is not a breach of "no square
    blocks"** — that rule is about surfaces, and a flag drawn as a pill stops
    being a flag. It needs the same `:not()` chain the arch and the medallion
    do, or the inherited (0,3,0) universal rule makes it a 28px lozenge.
  - The mark's GREEN offset shadow came off: against the green band it read as
    mis-registered printing rather than as depth.
  - The plaque cost 14px of the header, so the **hairline divider is removed**
    (1px plus two gaps, about 21px) — its job was to separate the club's mark
    from the volume's, and a plaque with its own ink ring does that better. A
    `[style*="width: 1px"]` rule looked right and matched nothing: React
    serialises that declaration without the space. The markup rule is exact.
- **THE MASAR BAND IS THE OWNER'S OWN ARTWORK** — `brand/national/masar-band.png`,
  cut to its **100x56 repeat unit** from the 941px strip they supplied. Tiling
  the strip would repeat a rounding error every nine motifs and show as a
  seam; the unit's left edge matches the next repeat's right edge on all 56
  rows, which is checked at the point it is cut.
  - It is the real weave — diamonds outlined in the flag's green over deep
    red, between green rules and a flag-red stripe, finished with an ivory
    line — and already in this volume's exact palette, which is why it
    REPLACES the handoff's SVG rather than sitting beside it. It is also where
    most of the green and ivory on a red screen comes from.
  - **The proportions are the handoff's: thin and INSET.** 20px at inset 14 on
    the page, an 11px trim inside cards. Blown up to a 44px full-bleed stripe
    it stopped being a trim and became a header of its own, which is not what
    the design does with it.
  - The width always keeps the art's 100:56 ratio. A woven band stretched off
    its aspect is the one place a pattern looks obviously wrong.
- **The khanjar tile is 340px at .18**, against the handoff's 132 and .14.
  That figure was set against a 375px frame; at 132 on a real phone the emblem
  reads as noise — you can tell something is there and not what. At 340 each
  of the source's two emblems lands around 170px.
  - **Above 340 the upscale shows.** The art is a 288px bitmap and there is no
    more detail in it to enlarge; the only way past that is higher-res source
    art, not a bigger background-size. The alpha carries the rest.
  - **DO NOT REDRAW THE KHANJAR.** A vector version was drawn and withdrawn on
    the owner's instruction. The emblem is the handoff's and stays its own art.
  - The post builder carries the same 340/.18, because the app and the posts
    drifting apart is the fault worth engineering against.
- **The club mark is re-inked per volume — `ops/national-logo.py`.** The
  shipped one is white with an ORANGE ball (#F56530), a Blackout-era accent
  belonging to no colour here, and it is the first thing on every screen.
  - **The SHIPPED cut is `g-white-mono`: pure white, no ball accent** — the
    owner's call, and `brand/national/up-logo-national.png` is a byte copy of
    it (verified: the only opaque ink in the file is white). The note here
    said "white with a GREEN ball" for a week, which is `b-white-green`, a
    variation that exists and is not the one on every screen.
  - Green on the ball was the first proposal, and it was a legibility argument
    rather than a decorative one: on the red ground a RED ball is red-on-red
    inside a thin ivory ring and the dots turn to mud. One white ink answers
    that too, and spends no green — which the handoff reserves for National
    Day. `b-white-green` is still rendered if the call is ever revisited.
  - It classifies each pixel and re-inks it keeping its own luminance and
    alpha, because a flood fill on antialiased art leaves an orange fringe
    around every recoloured shape — the thing "it looks fine at 100%" hides.
  - Six variations and a **contact sheet composited on all five grounds** the
    mark will actually meet (red, deep red, ivory, white, black), which is the
    lesson the UPRISING and Blackout cut-outs both record. It asserts no
    Blackout-orange pixel survived: a classifier that quietly matched nothing
    would look exactly like a successful run.
  - Pillow is on **python3.13** here, not the default python3.

#### The ground is oxblood, and the app is still by default
- **The APP sits on oxblood (`appBg` #6B0F17 / `appDeep` #520B12); the share
  cards, posts and films stay on the volume's red.** The owner's call on 18 Nov
  2026 ("a bit too red"), picked from three mock-ups. `app_ground()` is the LAST
  build step and moves the red by value everywhere outside the
  `/*NA-CANVAS{*/ … /*}NA-CANVAS*/` markers around the card painters. Bright
  red (`flag`) is the accent now. `check-national-skin.mjs` asserts the page
  ground against `appBg`, and `check-cards` still asserts the cards' red.
- **Browsing moves nothing** (skin section 26). Five volumes of inherited
  keyframes ran on every visit — including `sgStreaks` drifting the khanjar
  tile on a 22s loop, the fault the owner rejected in the double-night film.
  Motion is kept for news, once per device (`vol9-motion` in the builder): the
  champions plate opening, and the table's movers sliding by their own delta.
  `MOTION=1` on `shots-national.mjs` lists what animates on each tab, and
  `ops/record-motion.mjs` records a before/after video of the real app.

#### All-time, head to head, and the race
- **`brand/national/history.json` is every decided match from June Fury to
  Blackout** (1,287), written by `ops/build-history.py` and shipped by
  `deploy-national.sh` into `/assets/`. The app adds this volume's matches from
  its live state, so the file only needs rebuilding when a volume FINISHES.
  The page carries the file's hash (`NA_HISTORY_V`) so a rebuilt one is a new
  URL. Players are one id across volumes, which is what makes this possible.
- The **player card's ALL-TIME plate** (record since June, best partner,
  toughest rival — four matches minimum — and you-v-them) replaced Vol.8's two
  season-only boxes. **HEAD TO HEAD** compares any two players, every meeting
  newest first; it opens from the card and from the PLAYERS screen. Checked
  against the owner's hand-worked Muatasim v Muntaser: 3–7, games 37–51, 11–1
  as partners.
- **THE RACE** on RANK: who holds each paid place, the gap to the next, and
  the nights left with the doubles marked. Gaps only — never what a 2X night is
  worth.
- **`LATE_MOTIFS` is a second pass.** `plain()` checks every anchor against the
  page BEFORE the pass, so an edit to text another entry writes must go there —
  an early edit that changed RosterView's first line made the later entry that
  adds its `who` state silently do nothing, and PLAYERS went blank.
- `node ops/shots-player.mjs [app] "Name A" "Name B"` shoots the card and the
  head to head.

#### The player card — `national_player.py`
- **`NaPlayerDetail` replaces Vol.8's `PlayerDetail`** (left in the page
  unreferenced). The inherited card was **4,966px** at 390 wide — an empty
  200px photo box, the name twice, PREVIOUS SERIES listing volumes worth 0,
  four tiles repeating "where the points came from", and the all-time plate
  and Compare at the very bottom. It is **2,358px** now, in the order people
  ask: arch photo + rank/points/won/nights + form dots, then **HEAD TO HEAD**
  as the primary action (opens with this player picked, and you on the other
  side if you are signed in as a player), the all-time plate, this season, and
  rivals / badges / earlier volumes FOLDED rather than deleted.
- On PLAYERS, HEAD TO HEAD is a pill under the title — a screen action, like
  FORMAT on SESSIONS — instead of a full-width card between the chips and the
  roster that read as one more tile.
- **EVERY SHEET WAS NAVY.** A Blackout-era layer sets
  `.fixed.inset-0.z-50 > div { background:#141826 !important }`; skin section
  30 puts sheets on `--deep`. Found by probing the computed colour, not by any
  harness — they check contrast and inherited Vol.8 colours, and #141826 is
  neither.
- `node ops/shots-player.mjs` now shoots `card-full.png` (the whole card, by
  growing the viewport to the sheet's scroll height) and `vs-open.png`.

#### The clips — SaveMyPlay, played in the app
- The courts are on **SaveMyPlay**: a player presses the button after a point
  and a 25-second clip, watermarked with the club's mark, lands on the club's
  page. `highlightsUrl` in `national-season.json` is that page; the app derives
  the JSON API from it (`api.savemyplay.com/v1/facilities/slug/<slug>/highlights?view=all`,
  public, `Access-Control-Allow-Origin: *`) and the browser reads it directly.
  **No video is copied to our server** — the files play from SaveMyPlay's CDN
  and every clip links back to its own page there.
- A clip is placed on a NIGHT by when it was cut, in Muscat time; anything
  before 04:00 belongs to the night before. Inside a night it is the CLIPS
  chip (with the count) beside PHOTOS, polling every 60s while the night is
  open; on HOME the latest night's clips sit under the link for a week.
- Chromium here cannot reach their API (the proxy CA), so `shots-session.mjs`
  and `shots-national.mjs` serve `<scratch>/smp/clips.json` and the
  thumbnails in `<scratch>/smp/cdn/` — and move 16 Nov's clips onto the date
  of the night being shot, or the tab renders empty and passes having shown
  nothing.
- **The double nights wear green inside the night** (skin section 24): the
  pane carries `data-double` and the ground tokens are re-pointed, with an
  ivory DOUBLE POINTS banner. `DOUBLE=1` on `shots-session.mjs` dresses the
  shot night as one; `REDS=1` lists anything still red inside it.

#### The night — `national_screens.py`
**THE NIGHT TOLD YOU THE DRAW AND NEVER THE STATE.** It is the screen somebody
holds for three hours beside a court, and it was the one part of the app
nothing here had ever looked at. A module, not more MOTIFS anchors, for the
reason `national_cards.py` is one: these are new compositions, and a layout
patched an anchor at a time is how the cards became a black-card design in red.
Every figure is the app's own engine — `calcGroupStandings`,
`qualifyingTeamIds`, `calcPlayerNights` — never re-derived here. A screen that
can disagree with the scoring is worse than no screen.
- **TEAMS NOW CARRIES THE TABLE.** It was a list of pairs: no position, no
  wins, no points, no mark on who is through. The one screen named after the
  teams was the one that could not say how they were doing, while the table
  lived behind a different chip and showed one group at a time. It reads from
  the same functions the bracket seeds from, so it cannot promise a place the
  knockout will not honour, and nothing is marked as qualifying before a ball
  is hit — the same rule the wall already works under.
- **THE PAIR IS STACKED, AND THAT IS ARITHMETIC, NOT TASTE.** A doubles name
  beside W, GD and PTS gets **112px at 360 and 142 at 390**; measured on the
  real roster, "Muntaser & Mohammed" wants **190**, and four of the sixteen
  pairs overflow even at 390. No column width closes a 78px gap — shaving the
  numbers only changes whose name gets cut. One name per line fits every pair
  at every size, and two overlapping faces already say it is a pair.
- **THE QUALIFYING MARK IS A BAR, NOT A BORDER.** A `border-left` on a row
  carrying the sheet radius is bent by it, so the mark drew as a green
  crescent down the side of the pill — the hairline-bracket fault one layer
  in. The skin's rule for that cannot reach it either: the row has a
  background, and a surface with one drawn edge is a card. It had to stop
  being an edge.
- **TONIGHT'S POINTS is the fifth destination.** The app has known what every
  player earned on a given night since Vol.8 (`calcPlayerNights`, with its own
  guard against disagreeing with the series table) and no screen showed it.
  Ties share a position and the next one skips. **It says what it is not
  counting:** the streak bonus is a fact about a run of nights, so it is not
  in `nightTotal` and is not implied — the same discipline as never
  multiplying out what a 2X night is worth.
- **A fifth column is 63px at 360**, where the icon and its gap cost 19 of
  them and GROUPS overflowed by a pixel. The room came out of the gap and the
  tracking, not the 12px label, which is already at the handoff's floor.
  Measured at 360/375/390/430 rather than reasoned about.
- **THE PULSE says what is happening now** — stage, matches played, a bar, and
  ON COURT / NEXT read off the fixtures exactly as the wall reads them. It
  sits above the tab content, because what is on court is true of the night
  and not of whichever screen you are on. The fixture gets its own full-width
  line: on one row with the badge and the score it had ~200px and cut the
  opponent, which is the half somebody by the court is reading it for.
- **`MID=1` on `ops/shots-session.mjs` rewinds the night**, because the live
  state is a FINISHED session — ON COURT, NEXT, a part-full bar and the "not
  drawn yet" line all render **zero times** against it, and every look passes
  having seen none of them. Same hole the medallion check records.
- **The night header said `11/2/2026`**, which is two faults: ambiguous
  outside the US, and built by `new Date(<plain date>).toLocaleDateString()`,
  the exact construction this repo has a standing rule against on a UTC+4
  server. `naNightWhen` reads the parts out of the string.
- **THE SIGNUP LIST'S FIELDS WERE 22px TALL** — half the tap floor, on the one
  screen whose entire job is typing. Unseen because nothing had ever opened
  it: `check-scroll`'s sub-screen sweep matched a fixed list of labels and
  LIST was not among them. Found the moment it was added, which is the
  argument for a sweep being a sweep.
- Review with `node ops/shots-session.mjs` (`MID=1`, `ROLE=admin`, `VP=`,
  `FULL=1`); `ops/shots-national.mjs` is the same tool for the five tabs.

#### The chrome, the home screen and the roster
**THE CHROME WAS A QUARTER OF THE PHONE.** Measured: a 128px header (44 of
room for the masar band + a 58px brand row + 20 + border) and a 68px floating
nav with a 14px gap — **209px, 25% of an 844px phone and 31% of a 667px one**,
before a word of the page. And a 128px header that still truncated its own
title to "56 NATIONAL S…".
- **The header folds once the page moves.** The band is the top of the SCREEN,
  not a permanent fixture — the handoff puts it above the header as item one —
  so it goes on scroll with half the padding, a smaller club mark, the Arabic
  sub-line and the flag plaque. **128px → 61px; chrome 209 → 143 (25% → 17%).**
  The title stops truncating when folded, because the plaque is a "56" sitting
  two inches from a title that starts with the word 56.
- The header stays `sticky` throughout. A brand bar that leaves is the exact
  fault `SABOTAGE=unstick` exists for, and this must not reintroduce it.
- It is driven by a plain listener appended beside the skin, not a React
  effect: it is chrome, it is the same on every screen, and threading
  presentation state through the app to drive a stylesheet is how the two get
  out of step. **Capture phase**, because the deepest screen scrolls inside a
  `fixed inset-0` pane and never moves the window; **8px of hysteresis**, or
  folding the header makes the page shorter, which scrolls you back to 0,
  which unfolds it.

**EVERY CONTROL IS AT LEAST 44px.** The club mark was 26x40 and SYNCED 83x29 —
and the mark is the only route into staff sign-in, so the smallest target in
the app was the one a scorer must hit before they can score. Inside a night
the chip row drew at 36 and the back arrow at 30x30.
- **The box grows; the layout does not.** A bare `min-height` grew the brand
  row from 58 to 68 and made the header TALLER; a bare `min-width` took 18px
  off the title and ellipsised it on every screen. The header buttons and the
  mark pull themselves back with a matching negative margin — 44 for the
  thumb, 26 for the row.
- Chased one class at a time it missed four of seven. The floor is applied at
  the LAYER (`.fixed.inset-0` and the sheets that declare `position:fixed;
  inset:0` **inline**, which the class selector cannot see).
- `minHeight:36` was **inline** on the share chips, so no stylesheet could
  raise it; changed where it is written rather than shouted down.

**A STRAY `*/` SILENTLY ATE A RULE.** Editing a comment in the skin left five
lines of prose outside any comment followed by a second `*/`. CSS comments do
not nest, so the parser threw away the block that followed and the tap-target
floor never applied — with the stylesheet plainly saying it should. The only
thing that caught it was the measurement disagreeing with the source.
`build-national-app.py` walks the skin and refuses to build on a stray or
nested marker; proved by appending one.

**THE OPEN SESSION STARTS BELOW THE SAVE BANNER.** The banner is `sticky
z-50`, the session `fixed inset-0 z-40`, so the banner painted over the
session's own header — and the BACK ARROW out of a night lives there. With a
failed save showing, the organiser could not leave the screen they were stuck
on, which is the worst possible moment for it. The banner is right to be on
top; the overlay begins underneath. Its height cannot be written down (it
wraps to two or three lines depending on width and on whether it is retrying),
so the boot script measures it and publishes `--na-banner`.

**HOME IS A POSTER UNTIL A NIGHT IS PLAYED AND A DASHBOARD AFTER IT.** The
season announcement was the first 900px of a 2,019px screen and identical on
the morning of night one and the night of the finals — with the live table,
your own standing and the next night all underneath it.
- It is a **reorder, not a rewrite**: those blocks already existed and were
  good, they were just below. The column becomes a flex column and the poster
  takes an `order` once `sessions` is non-empty, ending the page as a sign-off
  instead of opening it as an advertisement for something you are in the
  middle of. **Before the first night it stays where it is, because then it IS
  the news** — checked both ways.
- `space-y-4` puts its gap on `> * + *` by DOM order, which in a reordered
  flex column lands in the wrong place, so the margins go and a real `gap`
  replaces them.

**THE ROSTER IS 340 NAMES AND 55 SCREENS; 32 HAVE PLAYED.** 46,284px of
two-up photo cards. The carried roster is the right thing to HOLD — it is
everyone who ever signed up and the all-time ladder depends on it — and the
wrong thing to OPEN ON, because the question on the night is who is playing.
- Two chips, `PLAYING 32` / `ALL 340`, with the counts on them: "PLAYING"
  with no number is a filter you have to try before you understand it.
  **4,914px instead of 46,284 — 5.8 screens instead of 55.**
- **Search always looks at everyone.** A filter that hides the name you are
  typing is worse than no filter, and the walk-in you are checking for is
  exactly the person who has not played yet.
- The chips do not render before the first night: 0 on one side and 340 on
  the other is just a way to show an empty screen.

#### Reaching the controls — `ops/check-scroll.mjs`
**A `z-index` ON `main` TRAPPED EVERY SHEET UNDER THE FLOATING NAV.** Reported
as "a lot of issues with scrolling, buttons are not reachable in some pages".
The cause was one rule added here for the khanjar tile:
`#root, main, nav { position: relative; z-index: 1 }`.
- A z-index on a positioned element creates a **stacking context**, so the
  recap sheet's `z-index: 80` stopped meaning "above the nav" and started
  meaning "80th within `main`" — and `main` is 1 against the nav's 30. **No
  value the sheet could give itself would have escaped**: the comparison that
  decides happens three ancestors up. On a 667px phone the nav sat squarely
  over the bottom of every sheet opened from a tab screen — FULL RESULTS on the
  night recap, "Copy for WhatsApp" on the format sheet.
- It is `#root { z-index: 1 }` alone now, with `main, nav { position: relative }`
  and no z-index. `#root` is the common ancestor of the nav AND the sheets, so
  one context there lifts everything clear of the tile while leaving z-index
  inside the app meaning what it says.
- **It is invisible at 430x932**, where the sheets are short enough to end
  above the nav — which is the only size the first version of this harness ran.

**The harness this slipped past, and why.** `ops/check-scroll.mjs` reported a
clean page the morning this was live:
- **ONE VIEWPORT, 430x932** — the largest phone sold. The chrome is a FIXED
  cost: a 128px header and a 68px nav, 196px whatever the screen. That is 21%
  of a 932px phone and 29% of a 667px one, and layouts that fit on the big one
  stop fitting. It sweeps **360x640, 375x667 and 390x844** now.
- **IT ASKED "is this covered right now"**, at one scroll position. The honest
  question is whether a control can be BROUGHT INTO VIEW and tapped, so each is
  scrolled into the free band and probed at **nine points across its box** —
  reachable if any of them routes back to it, which is also the real standard,
  since a half-covered button is tappable on the half that shows.
- **NO Z-ORDER ARITHMETIC.** A first fix decided whether a sheet "owned the
  screen" by comparing z-indexes and suppressing the chrome — and was wrong for
  exactly the reason above. Only `elementFromPoint` settles it.
- **THE NAV CHECK READS THE PAINT STACK.** `elementsFromPoint` gives the whole
  stack: the fault is the nav on top with page content under it *at maximum
  scroll*. A box comparison reported the announcement sheet, whose Copy button
  is plainly clear, because a sheet legitimately runs to the foot of the glass
  ABOVE the nav.
- **THE NAV IS NOT FLUSH WITH THE BOTTOM.** It floats, 14px clear, so a test
  for `bottom >= vh - 4` does not see it — the first run reported a free band
  reaching the foot of the screen while the nav sat in the middle of it.
- **IT NEVER OPENED A SHEET, and never signed in.** Every modal here is
  `maxHeight:<n>vh` over `overflowY:auto`, the exact shape that puts an action
  button under the fold; and a visitor sees five read-only tabs while the
  organiser sees + NEW, ANNOUNCE, SIGNUP and the admin sheets. Both roles now,
  with the sign-in sheet dismissed before each screen — it re-opens itself
  whenever a save fails, so dismissing it once at start-up is not enough.
- `SABOTAGE=nopad|navcover|shortsheet`, `ROLE=`, `VP=`, `ONLY=`, `APP=`.
  - **ALL THREE SABOTAGES WERE VACUOUS AT FIRST, AND THAT IS THE LESSON.** They
    were written as CSS appended to the skin, and all three were silently lost:
    Tailwind's runtime utilities won, and the harness reported a clean page
    against a build that was meant to be broken. The nav sabotage lost twice —
    the skin sets `padding: 5px !important` on it, so a padding utility is
    thrown away. **Every sabotage is a markup or inline-style edit now**, and
    `sab()` throws if the anchor is missing or the text does not change.

#### Ivory and green on the home screen
The page was red on red on red — an ivory arch at the top and then four hundred
pixels of deep-red cards, which reads as ONE colour however many surfaces are
in it. Two blocks fix it, and both are the handoff's own:
- **`.na-ivory`, the countdown panel.** Same inversion as the hero, same
  double-line ring, with a masar trim at its foot. A PANEL and not an arch:
  two arches on one screen reads as a mistake rather than as a system.
- **`.na-natday`, the National Day pill** — green, with the date, the name in
  italic caps, the Arabic and a white 2X disc. The handoff puts it on Sessions;
  the home screen had no green at all, and this is the one night of the nine
  that is an occasion. **Green is spent here and nowhere else**, which is the
  handoff's rule and the reason it still means something.
- **THE PAGE BAND IS THE HEADER'S `::before`, AND `body::after` WAS BOTH WRONG
  PLACES AT ONCE.** The handoff lists it as item 1 of the Sessions screen —
  ABOVE the header, in flow, 24px tall at a 14px side inset with a pill radius.
  It was written as `position: fixed; top: 7px; z-index: 60`, which is not
  above the header but ON it: a strip floating over the chrome, owned by no
  component, that would sit over a sheet as readily as over the brand bar.
  - **And it was INVISIBLE while every check said it was drawn.** `body::after`
    is the previous volume's scanline overlay and three inherited layers still
    own it, including `html:not(.light) body::after { opacity:.14;
    mix-blend-mode:multiply }` — (0,1,2) against a plain `body::after`'s
    (0,0,2), winning with `!important` on both. The weave rendered at 14%
    multiplied over the red: a flat dark pill with not one green pixel in it,
    while `getComputedStyle` reported the url() exactly as written and the
    motif assertion printed `masar y`. **The fourth time specificity rather
    than order decided in this skin, and the first time it produced a passing
    check over artwork that was not on the screen.**
  - So the harness measures the band in **INK** as well: it reads the band's
    own box out of the screenshot it already takes and counts the flag's green,
    which is in nothing else up there. `SABOTAGE=ghost` puts the opacity and
    the blend mode back and goes red at 0.0% green while `masar y` still
    prints, which is the point.
  - The header's top padding is 44px, which is what makes room for it — 7 + 24
    leaves 13px to the club mark. At the old 34 the two were 3px apart and read
    as a collision rather than as a trim.
- **Two sabotages had gone quietly vacuous**, found while proving the above.
  `strip` anchored on a `padding-bottom` value that had moved, so it threw
  rather than ran; it now GROWS the strip to 46px, which reaches the text
  whatever the padding is. `longname` only guarded the first of its two
  replacements — the second carried a font-size that had moved, so the ellipsis
  stayed on and the long name was quietly clipped instead of colliding; and
  once the header had its room back, the longer sub-line simply FIT. It
  squeezes the name cell now, the same lesson the posts' `long` sabotage
  already records.
- **A DECORATIVE STRIP IS INVISIBLE TO EVERY TEXT CHECK.** The masar trim is an
  `::after` — neither a text run nor a box in flow — so the clipped check and
  the overlap check were both blind to it, and it sat straight across the
  header's Arabic line. The harness measures each host's pseudo-element box
  against the text inside it now; `SABOTAGE=strip` takes the room back out and
  goes red.

#### The copy surfaces
**THE WHATSAPP ANNOUNCEMENT IS GENERATED, and the inherited one was wrong in
Vol.8 already**: "8 sessions total · Sessions 7 & 8 pay DOUBLE POINTS" against
a nine-night season that doubled from the 8th. Swept into Vol.9 it also still
read "September Surge is done and dusted" — the archive rule rewrote the
standings LINK and left the sentence above it naming the volume before last.
- It is replaced **wholesale**, not patched line by line, because patching the
  lines somebody noticed is how it got into that state. The session count, the
  double nights, the previous volume, the pool, the entry and the tagline all
  come from `national-season.json`, and the build asserts each claim survives.
- The **FORMAT sheet** (the SESSIONS screen's own explainer) carried the same
  literal "Sessions 7 & 8", and the **admin 2X hint** still described Vol.8's
  rule — "from Session 8, the last two nights" — which is not how this volume
  works at all, since the nights are a list. Both derive from the schedule now,
  via `NATIONAL_DAY_LABEL` in the page.
#### The posts — `build-national-post.py` + `render-national-post.mjs`
Four 1080x1350 feed cards (hero, the nine nights, the format, the money) and a
1080x1920 story, plus `CAPTIONS.txt` (the WhatsApp post, the Instagram caption
and a sticker plan). Output in `brand/national/posts/`.
- **NOT a fork of `build-announce-post.py`.** Vol.8's builder reads its fonts
  from a scratchpad a fresh container does not have, and imports Vol.7's payout
  out of `build-announce-video.py`. This reads `ops/font_bundle.py` and takes
  every figure from `national-season.json`.
- **The arch is a DOME here**, not the app's `168px`. That figure is an arch on
  a short wide hero and a plain rounded rectangle on a card three times as
  tall — the shape is an Omani door and has to be recognisable at the size it
  is drawn. Percentages, so it holds whatever proportions the card has.
- **A DATA URL MUST BE SAFE UNQUOTED.** The medallions rendered as nine plain
  red discs — which looked entirely deliberate — because an unquoted `url()`
  may not contain a space, a quote or a bracket. The first fix folded the
  SVG's double quotes to single ones: safe in an HTML attribute, still illegal
  unquoted, and identical to no fix at all. `ops/national_assets.py` now
  percent-encodes every one of them, so one string is safe in a stylesheet, an
  inline style and a JS template literal.
- Sabotage: `SABOTAGE=nofont` / `noart` / `long`, `ONLY=<card>`.
  - **`long` has to SQUEEZE THE CELL, not lengthen the text.** A 41-character
    landmark name still needed 517px of the 780 a row has, so the run went
    green for the honest reason that the design has room. Narrowing the cell
    with the wrap off is the real risk, and is what the clipped check exists
    for.
- **THE POSTS AND THE SHARE CARDS ARE ONE SET OR THEY ARE NOTHING.** They
  shared a palette and nothing else: the cards had a header row with the
  Arabic opposite and a foot carrying the club mark, the volume and the
  night's landmark, and the posts had a bare `host · URBAN PLAYGROUND · OMAN`
  line. `chrome()` is one definition both use, and the bands here are inset
  and pilled like the cards' rather than the full-bleed stripe this file
  shipped with.
  - `.archframe` is the open arch — the same shape the card painter draws, as
    a real element, with the 56 ghost and the medallion on its apex.
  - The per-card `footer()` is gone. For a while both were drawn and the old
    row sat under the new one; the overlap check caught "Win the final" lying
    across the host line.
- **AN `overflow:hidden` CONTAINER SWALLOWS ITS OWN CONTENT SILENTLY**, and
  nothing here could see it. The clipped check is horizontal (`scrollWidth`)
  and the padding check is about boxes running past the FRAME — so an arch too
  short for what is inside it fails neither. The hero shipped with the bottom
  of its own plate sliced off, and two more cards that were reporting *ok* had
  been cutting copy all along.
  - **Measured as TEXT, not as `scrollHeight`.** `scrollHeight` counts
    absolutely positioned decoration: the 360px volume ghost inside the arch
    put it 5px over on a card whose copy stopped 44px clear of the bottom,
    every time, whatever was removed. What matters is whether a WORD is being
    cut, so the test is whether a leaf text run's own box falls outside the
    clipping box — and it names the words it is cutting.
  - `SABOTAGE=squeeze` shortens the arches and goes red: `<arch> cuts "ALL
    NOVEMBER" (354..423 in 360)`.
- **Still Blackout's and not yet rebuilt:** `ops/signup-post.py` (the WhatsApp
  numbered sheet) and `build-standings-post.py` (mid-season). The announcement
  set above is Vol.9's.

#### The opening film — `build-national-video.py`
**IT IS NOT VOL.8'S HYPE CUT AND COULD NOT BE.** `build-hype-video.py` is a
MID-SEASON film: every figure in it comes from `ops/blackout-standings.mjs`
run over a live table, and its whole argument is who is winning and what is
left. Vol.9 had played nothing when this was made. There is no table to argue
from, and a film that invented one would be the worst thing in this repo. So
this one argues what is true before a ball is hit: the name, the shape of the
season, the one night that is an occasion, the money, and the date.
```bash
python3 build-national-video.py
python3.13 build-national-audio.py       # numpy is on 3.13, not the default
node record-national-video.mjs           # CONTACT=1 for a strip, no encode
```
1080x1920, 18s, five scenes at 0.00 / 3.60 / 7.60 / 11.40 / 14.80; output
`national-opening.mp4` and `brand/national/posts/VIDEO-CAPTIONS.txt`.
- **Every figure comes from `national-season.json`, and the POOL IS DERIVED**
  — `voucher x 2 x sessions + seasonPrizes`, the same expression the app
  build uses, so the two cannot disagree by having the total written down
  twice. It never says what a doubled night is worth in points: 2X skips the
  streak bonus, so multiplying it out is close, and close is how a film ends
  up contradicting the app.
- **IT REFUSES TO BUILD IF ITS OWN HEADLINE IS NOT TRUE.** The cut ends on
  TOMORROW in 150px type, so it will not build unless night 1 really is
  tomorrow, nor once the season has started, nor if National Day is not in
  `doubleNights`, nor if the tagline is not two sentences. All four proved by
  shifting the config and watching it exit 1. Every other check in this repo
  is about where the ink landed; no amount of looking at the frame tells you
  the sentence has gone stale.
- **THREE HEADLINES WERE MISSING AND NOTHING FAILED.** `fitAll()` runs on
  `document.fonts.ready`, by which time `__seek(0)` has already set
  `display:none` on scenes 2-5 — and a hidden box measures 0, so `room` went
  negative and the shrink loop ran every headline in them to the 10px floor.
  No text had overflowed, nothing was clipped, nothing collided. It shows all
  scenes while it measures now, throws rather than hitting the floor, and the
  recorder fails any `.fitspan` whose box ends up under 40px.
- **The clipped check runs on SETTLED frames only.** `scrollWidth` counts a
  child's transform, and the money rows slide in from `translateX(44px)` — so
  mid-entrance the column honestly reports 932px of content in an 888px box,
  every scene, for ever. The frame-overflow and collision checks take every
  mark: they measure Range boxes and gate on opacity, so they read motion
  correctly.
- **The story safe area is a check, not a habit.** Instagram draws its chrome
  over roughly the top 170px and the reply bar over the bottom 200px, so the
  recorder fails anything outside 170..1720 — and prints each scene's centre
  beside the safe centre of 945. That is what caught the first cut being
  top-heavy, with the copy around y=800 and 600px of dead ground beneath it,
  which no check about overflow or collision can see.
- **Nothing may sit under the masar trim**, which is a decorative box and so
  invisible to all three text checks — the same blindness that let the weave
  lie across the app header's Arabic line.
- `line-height:.88` on a 210px numeral makes its line box SHORTER than the
  glyphs in it, so the unit under the pool sat 20px inside the numeral's box
  and the overlap check read it, correctly, as a collision. The arch's gap is
  30px for that reason.
- **The Arabic probe must be an ARABIC string.** Noto Kufi carries no Latin,
  so a Latin probe measures the fallback either way and reports a failure when
  nothing is wrong — the mirror of the UPRISING winner renderer's bug. Archivo
  is still measured against ITSELF FALLING BACK, not against serif.
- The film also carries the Kufi coverage guard, so it cannot set a character
  the subsetted face was not cut to draw.
- **The bed builds to the money and then OPENS OUT** (`build-national-audio.py`).
  The Vol.8 beds all assert "only grows", which is right for a countdown and
  wrong for an invitation: a bed still accelerating under "come and play"
  reads as a countdown to something you have missed. It asserts the peak is
  scene 4, that the first four grow, that scene 5 drops — and that it drops
  less than 3dB, so the release is a release and not a collapse. Same voices
  as the Vol.8 beds, seeded at 56 so runs are identical.
- **The trim here is inset and pilled** (56 tall, 36 side, 18 off each edge),
  matching the share cards. `build-national-post.py` still runs it full-bleed
  at 56px and has not been brought in line.

#### The FINAL ROUND film — `build-national-lastround-video.py` + `build-national-omani-audio.py`
**Rebuilt 24 Nov 2026** on the owner's "animation and design could be a lot
better" and "better music or Omani music". 18.2s (`SHORT=1` 9.6s), six
scenes: FINAL ROUND inside an Omani door that draws itself, THE CONTENDERS
(the top three's National photos in arches, the leader large), HOW THE
TABLE SHAPED UP (the race chart with faces riding the line ends), THE MONEY
(who holds each paid place now + the spread in an arch), 2X with shock rings,
and the ask. Cuts are a DOOR WIPE (ivory-rimmed arch rising out of the floor),
sparks drift, the camera kicks on every hero hit — all pure functions of t.
```bash
python3.13 build-national-lastround-video.py $SP/na-standings.json   # SHORT=1, AS_OF=, PORTRAITS=<dir>
CUT=$SP/national-lastround.cut.json python3.13 build-national-omani-audio.py
PAGE=national-lastround.html NAME=national-lastround WAV=national-lastround.wav node record-national-video.mjs
```
- Refuses unless exactly one night remains, it is `finalsDate` and it is
  double. Never says what a 2X night is worth, nor that anybody is out of it.
  **Rebuild after any score correction**; it reads the table at build time.
- **The faces are NATIONAL's own photos, never the Heist portraits** (owner,
  24 Nov: "don't use heist faces"). `portrait()` reads the app's `/photos`
  store (`NA_PHOTOS`, default `$SP/na-photos.json`) and then a player's
  `photoUrl` from `/state` (`NA_STATE`, default `$SP/na-live.json`) — the
  same two sources the app merges. A contender with neither gets initials.
- **The Ken Burns push and the sheen are BACKGROUND motion**
  (`background-size`, `background-position`), never a transform on a child:
  a transformed child overflows its arch and the recorder's clipped check
  reads it, correctly, as content cut off.
- **`data-pts` is the recorder's COUNT-UP attribute.** The chart heads first
  carried their polyline in `data-pts` and the recorder demanded they count
  up to an array. They use `data-path`.
- A slam stays under 0.6 opacity while it is oversized, so nothing legible
  ever stands past the frame.
- **The score is `build-national-omani-audio.py`, all synthesised** (nothing
  to license): Khaleeji 2/4 frame drums (doum/tek, off-beats late), ragged
  group handclaps, a Karplus-Strong oud with risha tremolo in MAQAM HIJAZ on
  D, a ney, a D/A drone and a tabl on every hero hit. Reads the film's own
  cut JSON.
  - **It is a COUNTDOWN, not an invitation** (owner, 24 Nov: "more hyped,
    gets intense, to show we are reaching the end"). The first pass peaked on
    2X and released into the ask; it never lets go now. The tempo
    ACCELERATES 104 -> 138 bpm over the film, a clock ticks on every beat
    until 2X, a tek roll tightens into every cut, a riser and a 0.16s STOP
    sit before the 2X stamp, and the last two scenes are full (doubled claps,
    doum on the eighths, oud in octaves, Hijaz stabs) to one final hit with
    no fade.
  - Asserted: every scene at least as loud as the one before, 2X and the ask
    the loudest, ≥6dB from door to end (9 now), the stop really silent
    (>15dB under 2X), and ≥35% of the energy in 300-3400Hz.
  - **The first pass put the centroid at 6.7kHz** — white-noise claps and
    teks are mostly hiss; they are double low-passed and the mix rolled off
    near 5kHz (centroid ~2.3k).
- `ops/national-standings.mjs`'s `leaders` is computed over EVERYBODY, so
  "the lead changed hands 5 times" cannot be an artefact of which five lines
  are drawn. Captions: `brand/national/posts/FINAL-ROUND-CAPTIONS.txt`.

#### The landmark silhouettes — `ops/national-landmarks.py`
**THE OWNER SUPPLIED THEM AND NOTHING HERE IS DRAWN.** Five images — a
crenellated fort gate with a clock face, a three-arch gatehouse, the incense
burner, Al Alam's arcade with its flagstaff, and the sail-form museum. Five
originals were drawn in this repo while that artwork was unavailable; all five
were retired the moment it arrived, and the handoff's own four with them.
- They arrive as dark ink on white at five sizes with five amounts of padding.
  A medallion needs the opposite of all of that, so the converter makes them
  one ink on transparent, trims to the drawing and pads to a known fraction —
  **0.88, the handoff's own 60-in-68 proportion** — so nine discs read as one
  set rather than five pictures that happen to be round.
- **THE ALPHA COMES FROM THE DARKNESS, NOT FROM A THRESHOLD.** A hard cut turns
  every antialiased edge into a staircase, which at 48px on a phone is the
  difference between a building and a smudge. Luminance maps to alpha on a ramp
  (clear at 238, solid at 96).
  - The ramp is also what drops **watermarks**: a faint grey mark sits well
    above its floor and lands at an alpha low enough to disappear. That is why
    the cut is set from the PAPER end rather than the ink end.
- It asserts the ink covers between 5% and 80% of its square. A ramp set wrong
  gives a blank square, which on a red disc looks exactly like a design choice.
- They are **PNGs, so they cannot be re-inked** the way an SVG's fill is
  rewritten — the ink is baked at conversion. They are supplied as white, the
  only ink a medallion uses, and answer to the same `@white` key the SVG ones
  do so nothing downstream knows the difference.
  - The harness's medallion check tested for `data:image/svg` and reported
    every supplied landmark as carrying no artwork — a check failing for the
    FORMAT rather than for the fault. It accepts any `data:image/` now.
- **NONE OF THE SUPPLIED FIVE IS NIZWA FORT, and one of them carried the name
  for a week.** Reported by the owner — "the icon right now is not nizwa
  fort" — and they are right twice over: the icon labelled Nizwa is a
  crenellated gate with a star rosette, and Nizwa Fort's defining shape is a
  massive round drum tower, of which there is no cylindrical form anywhere in
  the set. The slot is **parked**, `mon-fort-white.png` is unused, and more
  landmark artwork is coming from the owner. Four landmarks cycle the nine
  nights until it does.
- **The two three-arch arcades were also the wrong way round.** The owner's
  call: the FLARED-cornice one (`mon-gatehouse`) is Al Alam Palace, so the
  straight-cornice one (`mon-palace`) is Muscat Gate.
- **The mapping is a GUESS at the subject until the owner confirms it**, and
  this is the second time guessing has put a building's name on another
  building. `ops/national-landmarks.py`'s comments say which file it thinks is
  what; they are not evidence. Render the labelled proof sheet and ask.
- The per-session MAPPING is still the owner's: the app cycles the list in
  `national-season.json` in order, so re-ordering it changes which night gets
  which.
- **`ops/check-silhouettes.mjs` is the proof sheet** — every silhouette on the
  medallion it is actually drawn in, at 48, 74 and 150px, labelled SUPPLIED or
  HANDOFF. A silhouette has one job, to be recognisable as its building at
  48px on a phone, and the only way to know is to look at it there. It fails
  any disc with no ink: a path that failed to parse, or a conversion that
  produced nothing, renders as an empty red circle that looks deliberate.
- **STOCK PREVIEWS AND THIRD-PARTY LOGOS ARE STILL NOT ARTWORK.** Earlier
  reference arrived as watermarked VectorStock/Shutterstock comps; those were
  reference for WHICH landmarks and never traced. The five in use are files
  the owner supplied directly. The handoff's **no mosques** rule stands.

- **Still placeholder / unconfirmed:** the landmark artwork itself (placeholder
  vectors, to be replaced with commissioned work in the same slots) and the
  landmark-per-session mapping. The three double nights are **confirmed**
  (18, 25 and 30 Nov, owner, 4 Nov 2026).

### Blackout Series (Vol.8 — LIVE APP)
- URL: https://blackout.urbanpadel.om — October 2026, nine nights
- Local copy: `blackout-index.html`, **generated** by `build-blackout-app.py`
  from `september-surge-index.html`. Do not hand-edit it: fix Vol.7 and re-run
  the script, which is how a volume inherits the previous one's markup
  (July Heat → August Attack → September Surge → Blackout). Every rename is
  asserted, so a string that stops matching fails the build rather than shipping
  a half-rebranded app.
- Season numbers live in **`blackout-season.json`** — the app, the brand art and
  the signup posts all read it, so none of them can advertise a figure the others
  contradict. Nine nights, 2X from session 8, season 75/50/30, 14 OMR vouchers,
  7 OMR entry, **no finals cut** (session 9 is open like any other night).
- **Prize pool is derived, not typed: 14 × 2 × 9 + 155 = 407 OMR.** The handover
  said 402, which does not add up from its own parts. If 402 is the real budget,
  change a part in the JSON (8 paying nights, or a 70/50/30 split), not the total.
- API: `/opt/blackout-api/api.js` — systemd: `blackout-api` — port **3009**
- Tables: **`bo_*`**, created by mirroring Vol.7's schema
  (`CREATE TABLE ... LIKE ss_* INCLUDING ALL`) and **owned by `urbanpadel_app`**
  so the API's own migrations can ALTER them without a superuser.
- Brand art: `brand/blackout/` — lime `#C6FF00` leads, magenta `#FF2E88` accents,
  true black `#050505`, **radius 0 everywhere** except deliberate circles. The
  lockup is served WebP-first (45KB vs 481KB as PNG). Rebuild all of it with
  `python3 build-blackout-brand.py && node render-blackout-brand.mjs && python3 ops/make-brand-webp.py`
  — the WebP step is not optional, a stale WebP beside a fixed PNG ships the old
  art to every browser made in the last decade.
- Display type in the brand art is **shrink-to-fit** (`data-fit="<px>"`, applied
  by the renderer *after* `document.fonts.ready`, since the fallback face
  measures narrower than Archivo at `wdth` 125). The renderer also fails any page
  whose content runs off its own canvas — the stacked lockup first shipped with
  the B and the T of BLACKOUT sliced off by the edge of the bitmap, and every
  assertion passed, because they were all about the font and none about where the
  ink landed.
- Build + deploy:
  ```bash
  python3 build-blackout-app.py && bash ops/deploy-blackout.sh
  ```
- Stand it all up from scratch (idempotent): `ops/create-blackout.sh`
- Carry-over (all-time only, series starts at zero):
  ```bash
  python3 ops/build-carryover.py surge blackout
  scp ops/sync-surge-to-blackout.js urbanpadel:/opt/blackout-api/
  ssh urbanpadel 'cd /opt/blackout-api && DRY=1 node sync-surge-to-blackout.js'
  ssh urbanpadel 'cd /opt/blackout-api && node sync-surge-to-blackout.js'
  ```
  Already run: 60 players and 22 photos carried, Vol.8 series table empty.
- **Full roster merge** — `build-carryover.py` carries ONE volume and only the
  people who played in it, which opened Blackout with 60 names. 199 people have
  played a night since July and 314 have ever signed up, so the rest would have
  needed re-adding by hand before they could be picked for a session:
  ```bash
  python3 ops/build-roster-merge.py blackout
  scp ops/sync-roster-to-blackout.js urbanpadel:/opt/blackout-api/
  ssh urbanpadel 'cd /opt/blackout-api && DRY=1 node sync-roster-to-blackout.js'
  ssh urbanpadel 'cd /opt/blackout-api && node sync-roster-to-blackout.js'
  ```
  A player's base record comes from the latest volume they appear in (so they
  keep their photo and the pre-July volumes that exist only as stored
  prevSeriesPts), then every volume they actually played is **recomputed with
  that volume's own engine** — the volumes do not share one, so each is scored
  by its own rules. `ONLY_PLAYED=1` restricts it to the 199.
  Already run: **314 players, 17 more photos, 245 holding all-time points.**
- The PLAYERS roster ranks on **all-time** until the first Vol.8 match is played,
  because ordering 314 people by a series total that is zero for everyone is no
  order at all.
- **Vol.8's own screens** live in `blackout_screens.py` and are spliced in by the
  builder: the per-event engine (`calcPlayerNights`, `rankByNight`, `calcBadges`),
  ME + points receipt, badges, the four share-to-story cards, the public roster,
  the finals countdown, the prize tracker and night-recap sheets, pull-to-refresh
  and skeleton loading, and the 5-tab nav.
- **`calcPlayerNights` never re-scores anything.** It walks the same path
  `calcPlayerStats` walks, records each award as it is made, then checks its own
  total against `calcPlayerStats` and shows a warning on screen if they disagree.
  If you change scoring, change it in one place and this follows.
- Share cards are drawn once at 1080x1920 on a canvas and that same bitmap is the
  preview, so what people see is the file they post. Canvas cannot set
  `font-variation-settings`, so the display type on those cards is at Archivo's
  default width, not `wdth` 125.
- The schedule is in `blackout-season.json` (`nights`, `finalsDate`): 8 Mon/Wed
  nights plus Friday 30 Oct. The countdown reads `FINALS_DATE` until the
  organiser has created the nine sessions, so it works during signup.
- MVP voting is open to players whenever voting is open (Vol.7 showed it to
  scorers only, so the "player vote" was whoever held the scoring phone).
- **Court-side score sheet** is Vol.8's: one `ScorePanel` (4-wide pad of 64px
  buttons) shared by the group editor and the knockout editor, a `LossReadout`,
  a points preview and a `LockButton` that says why it is disabled. The loss type
  stays DERIVED from the score — the handover draws it as three buttons the
  scorer picks, but buttons that can contradict the score would be a scoring
  change, so the three are a read-out with the derived one lit. The group pad
  also goes to 7 now; a 7-5 could not be recorded at all before.
- Locking a result fires `celebrate()` (two rings + the winning team's name).
- Header carries the Blackout mark, wordmark and VOL.8, and a SYNCED pill that
  anyone can tap to refresh (it used to be scorer-only).
- A finished night's row in SESSIONS opens its **recap**, not the scorer's view
  of a night nobody is scoring; the session screen is one tap further in.
- Player card gains where-the-points-came-from, the last five nights as tiles
  that open each receipt, and head-to-head against you.
- Roster cards carry a photo slot, a streak chip and form bars.
- Worth watching runs four axes, de-duplicated against the podium.
- **THE BRACKET share card reads as a bracket**, not as a list. It cannot be
  three columns — at 1080 wide that leaves ~300px a slot and
  "ALMUNTASER & MUATASIM" does not fit at any size worth reading, which is why
  the rounds stack. Stacked, though, it was three labelled blocks of identical
  rows with the champion drawn exactly like a quarter-final loser. Three things
  fix it without taking the width back: each round is **inset** from the one
  before so the card visibly narrows, a **chevron** between rounds pushes the
  eye down the tree, and the **CHAMPIONS block** at the foot gives the card the
  payoff it had none of.
  - The block is **measured and centred**, not pinned to the foot of the band.
    Row height is capped, so a two-round night does not fill it — pinning the
    champions down there put all the slack in ONE 280px hole in the middle of
    the card. Centring keeps a short bracket together and leaves a full one
    exactly where it was.
  - The champions block is drawn **only when the final has been won**. An
    undecided final renders both names grey with no scores, which is the
    line-up state and reads correctly as "this is about to happen".
  - **The final and the champions carry FACES.** Photos come off the `/photos`
    store as **base64 data URLs**, merged onto the player record before any
    screen reads it — so drawing one into the canvas is not a cross-origin draw
    and cannot taint it, unlike the Cloudinary session photos the line-up card
    has to guard against. About three quarters of a knockout field has one;
    the rest get an initial on a dark disc, which is a real state and not an
    error path (Session 2's champion pair is one of each).
  - Faces only where they are big enough to read. A quarter-final row is ~44px
    tall, and a face in it lands at about 16px once a story is scaled to a
    phone — a smudge that also steals the width the name needs. The final is
    drawn **1.55x** the other rounds for this; at 1.18 it was marked as the
    final but its faces were still 35px.
  - The champions' two faces are drawn **left to right**, matching the order of
    the two names beside them. Drawn right-to-left they put the second player
    first, which reads as the wrong person having won.
  - Checked by rendering the real painter headlessly: the **actual Session 1
    and 2 brackets out of the live DB**, through the app's own
    `buildGroupCards`, plus four synthetic states — full bracket, final drawn
    but unplayed, semis only, and the longest names the roster can produce.
    `buildGroupCards` and `drawGroupCard` are top-level functions, so a
    Playwright page can call them directly with a state fetched from the API.
- **The FINAL WEEK film is `build-finalweek-video.py`** — 1080x1920, ~35s, built
  the same way as the announcement (deterministic `window.__seek(t)`, no CSS
  animations, synthesized score):
  ```bash
  ssh urbanpadel 'curl -s localhost:3009/state' > $SP/bo.json
  node ops/blackout-standings.mjs $SP/bo.json $SP/bo-standings.json
  python3 build-finalweek-video.py && python3 build-finalweek-audio.py
  node record-finalweek-video.mjs
  ```
  - **`ops/blackout-standings.mjs` is where every figure comes from.** It lifts
    `calcPlayerStats` and friends OUT of `blackout-index.html` at run time — the
    same trick as `make-winner-data.mjs` — and runs the app's own engine over
    the live state, so the film cannot advertise a total the leaderboard
    contradicts. The night-by-night race is the engine re-run over the first n
    sessions, never a running sum of deltas: the streak bonus is not additive
    and a sum would quietly disagree with the app. It also derives what is
    still to come from `DOUBLE_FROM_SESSION` and the night list, so "the last
    two are worth double" is read, not typed.
  - **It never states what a doubled night is worth in points.** 2X applies to
    everything except the streak bonus, so "the best night was +33, doubled
    that is +66" is close and close is how a film ends up contradicting the
    app. It prints the biggest night actually recorded and lets the reader do
    the arithmetic.
  - A race line **starts at the night that player joined**. Drawing a late
    arrival as a flat line along the axis says they played those nights and
    scored nothing, which is a different story from the one the table tells —
    Hassan Salhi was fourth off four nights.
  - **A `.fit` headline must also be `white-space:nowrap`.** The shrink pass
    only fires when the text overflows, and a line with a space in it WRAPS
    instead — so FINAL WEEK sat underneath 3 NIGHTS LEFT and HASSAN SALHI under
    +64 with every assertion green. The recorder now also fails on **two blocks
    in a scene overlapping each other**, which is the check that catches it:
    the existing ones are both about width, and a wrapped line never overflows
    anything. Tolerance is 14px because a Range box is a line box, not the ink
    — proved by sabotage, the real bugs overlap by 54 and 94px.
  - The score has a SHAPE rather than only climbing: it thins out across the
    chart, where the picture is doing the work, and peaks on the 2X stamp and
    the dates. The assertions check that shape, not a monotone rise.
  - Captions are written by the same builder from the same figures.
- **The 18-SECOND HYPE CUT is `build-hype-video.py`**, led by photographs —
  a different film from the 35-second one, not a trim of it. That one argues
  (race chart, form read); this is a hook: four beats, the club's own faces
  under them, the dates. Figures still come from `ops/blackout-standings.mjs`.
  ```bash
  ops/crop-session-photos.sh
  python3 build-hype-audio.py && python3 build-hype-video.py
  node record-hype-video.mjs
  ```
  - **The session photos arrive already branded** — border, footer bar and a
    URL, one of them still `attack.urbanpadel.om` from Vol.6. Used as-is that
    is a frame inside a frame with two different URLs on screen, so
    `ops/crop-session-photos.sh` strips 3% a side and 16% off the foot and
    fills 1080x1920 before the builder sees them.
  - **The picture changes on a hit, not between them** — that is the whole
    difference between a cut and a slideshow. Nine cuts on the beat table the
    score shares, each photo pushing in slowly, directions alternating so
    consecutive cuts do not all drift the same way.
  - **A tinting overlay must sit UNDER the type.** The magenta 2X wash was at
    `z-index:7` against the scenes' 5, so it tinted the headline too and
    "DOUBLE POINTS." rendered grey and ghosted over a lit photograph. It is
    `z-index:4` now — it belongs to the picture.
  - **Type over a photograph needs a surface, not just a shadow.** Four
    standings rows over four lit torsos were unreadable on a gradient alone;
    they sit on a `.plate` with a lime top rule. The scrim is also heavier
    from 54% down, where all the copy lives.
  - The bed is **`build-hype-audio.py`**, deliberately not the synthwave one —
    see its own notes. The recorder reads the outro's start off the page
    (`window.__outro`) rather than carrying times that go stale when the cut
    changes.
- **The 7-SECOND FINAL-ROUND CUT is `build-lastround-video.py`** (+
  `build-lastround-audio.py`, `record-lastround-video.mjs`). Four beats and one
  idea: FINAL ROUND, the top four, the sharpest gap at the top, the date and
  that it is double. Not a trim of the 18-second cut — at seven seconds there
  is no case to argue, only a fact to land and a date to leave behind.
  - **The hook is read off the table, not written in the source**: whichever of
    2nd-to-3rd or 1st-to-2nd is the smaller gap, with the copy pluralised from
    the number. On 28 Oct that was ONE POINT between 2nd and 3rd, with a prize
    boundary on it.
  - It **refuses to build** unless exactly one night remains and the season
    file has it as a double — the cut says FINAL ROUND and ONE NIGHT LEFT in
    188px type.
  - Fonts come from the repo's `brand/fonts/`, not the scratchpad: a fresh
    container has no scratchpad, and the old video builders read theirs from
    one.
  - **`.fit` is the FRAME-width pass and must never go on a flex cell.** A
    `flex:1` cell is the leftover space at any font size, so measuring its name
    against the 1080px frame let MUNTASER HASNI need 620px in a 615px cell and
    spill into the points column. `.fitcell` is the second pass, bounded by the
    cell's own `clientWidth` — safe because `flex:1;min-width:0` makes that
    width independent of the content. Same trap as the standings post.
  - Rows are absolutely positioned and **each needs an explicit `top`**:
    without one they all take the same static position and the four stack on
    each other. The recorder's overlap check caught it.
  - Energy must be **clamped at the point it is made**. The beat window opens
    20ms before the hit so the flash is not late, which makes `(1-u)^3` exceed
    one and a shock-ring radius of `(1-h)*R` negative — `IndexSizeError` from
    `arc()` mid-capture.
  - `/opt/pw-browsers/chromium-1194` is gone; use the `/opt/pw-browsers/chromium`
    symlink, as the other harnesses here do. `numpy` is on **python3.13** in
    this container, not the default `python3` (3.11).
- **The 15-SECOND STORY CUT is `build-story-video.py`** (+
  `build-story-audio.py`, `record-story-video.mjs`). The 7-second cut is a
  reminder; this is the sell, and it ends on two asks — PLAY (the cap, the
  entry, the voucher, "drop your name in the group") and COME WATCH (the time,
  the venue, the address). Six scenes: TOMORROW, the table, the gap, the
  double, then the two CTAs.
  - **Fifteen seconds because that is ONE story card.** Longer and Instagram
    splits it, and the half that gets dropped is the half carrying both asks.
  - The start time is **parsed out of `blackout-season.json`'s own schedule
    line**, not typed: the night-9 signup sheet already went out with 5:30 PM
    and two assets quoting different times is the fault worth engineering
    against. The team cap is imported from `ops/signup-post.py` for the same
    reason. It refuses to build if the schedule line carries no time.
  - It does **not** say "every point counts twice", which the WhatsApp sheet
    does — 2X skips the streak bonus, so that sentence is very nearly true and
    still wrong. DOUBLE POINTS on its own is exactly true.
  - It also refuses unless the last night is **exactly one day away**, since
    the cut opens on the word TOMORROW.
  - Effects, all pure functions of t: chromatic split (via `text-shadow`, NOT
    stacked copies — duplicates are extra leaf text nodes sitting on top of
    each other, which is what the recorder's overlap check exists to catch),
    speed lines out of the vanishing point, shock rings, a bar-locked sweep
    band under the type, letterbox bars that punch in on each cut, clip-path
    row wipes, and points that count up.
  - **The flash frame belongs UNDER the letterbox**, at two frames and a third
    opacity. Above the bars at half for 90ms it washed the whole frame,
    including the bars, and read as a strobe rather than as a cut.
- **GROUP TIE-BREAKS: wins, then GAME DIFFERENCE, then HEAD TO HEAD, then
  games won** (owner, 23 Nov 2026, live on National's Session 8). The inherited
  order had games won before head to head, which put Hassan & Faisal (15
  games) through ahead of Majdi & Aamir (14), who had beaten them 6-3. Spliced
  as `TIEBREAK` in `build-national-app.py` (Heist inherits it), not fixed in
  the older volumes' files. `calcGroupStandingsNormalized` (uneven groups only)
  still has no head-to-head step.
- **THE SEASON'S TOP TWO NEVER SHARE A HALF** (owner, 30 Nov 2026: "always
  S1 & S2"). The four-group draw still crosses by letter, but which two
  quarter-finals feed each semi is chosen so the groups holding S1 and S2 (the
  two highest season-ranked players in the night's teams, ranked on the nights
  BEFORE it) send their winners to opposite halves: {A,B | C,D} or {A,C | B,D}.
  {A,D | B,C} is never used — a semi could replay a group match. It protects
  group WINNERS: a group's runner-up always lands in the other half from its
  winner, so S1 first and S2 second can still meet in a semi. `KO_SEEDS` in
  `build-national-app.py` (Heist inherits it); `node ops/check-ko-seeds.mjs`
  plays tonight's draw out through the real BracketTab and moves the seeds
  through all 12 group pairs — the previous build fails 6 of them.
- **THE FOUR-GROUP DRAW CROSSES BY LETTER** — A1 v D2, B1 v C2, C1 v B2,
  D1 v A2. The owner's call, live on 26 Oct 2026, correcting the bracket by
  hand mid-night.
  - What the app did instead was rank the four winners against each other and
    the four runners-up against each other and apply the standard 1v8 / 4v5 /
    3v6 / 2v7 template, which on 26 Oct produced **A1 v B2, C1 v D2, B1 v C2,
    D1 v A2**. Defensible as seeding; not the draw the club plays.
  - Two faults beyond that. It can pair two teams out of the SAME group, which
    is the only reason `seedStandardBracket` carries a clash-swap — and the
    swap fixes it by moving a team to a seed it did not earn. And it is not
    predictable from the group tables: players can read "A1 plays D2" off the
    wall before the last group match finishes, but not "the best runner-up by
    game difference plays the fourth-best winner". By letter, every
    quarter-final is two different groups and no swap can ever fire.
  - Spliced as `KO_SEED_OLD`/`KO_SEED_NEW` rather than fixed in
    `september-surge-index.html`: Vol.7 ran the merit seeding and its file
    should keep saying so.
  - **Slots 1-2 feed SF1 and 3-4 feed SF2**, so A1 and B1 are on one half and
    C1 and D1 on the other — the conventional way a letter-crossed bracket is
    written down. Tonight's hand-fixed bracket has the same four fixtures in a
    different slot order (A/D with C/B in SF1), because an in-place swap of
    the two runners-up leaves the slots where they were. If the club wants A1
    and C1 able to meet in a semi-final rather than a final, swap the middle
    two rows of `CROSS`.
  - **26 Oct's stored bracket reads "A1 v B2" against a team from group D.**
    `QFSeedingModal` is not the culprit — it keeps `s2` with the team it moves.
    `BracketEditModal` is: it was the only way to change WHO is in a match and
    it never touched `s1`/`s2`. Both editors now re-derive the label from the
    team's own group standings. The labels are cosmetic — they drive the
    bracket screen and the share cards, not the scoring — but 26 Oct's are
    still wrong in the database, which is not fixed.
  - `ops/check-seeding.mjs` runs the rule against a real night using the app's
    own normalised standings, and reads the `CROSS` table out of the shipped
    file rather than retyping it, so a build that drifts back to merit seeding
    cannot pass. `APP=<old build>` points it at another build — proved by
    flipping the table to A1 v A2, which fails on both the letter rule and on
    "no quarter-final repeats a group match".
- **The logo WITHOUT a background is `ops/render-blackout-transparent.mjs`.**
  All the shipped brand art is rendered ONTO #050505 and is opaque, so dropping
  `blackout-lockup.png` on anything that is not true black puts a black slab on
  the design. The renderer transforms the SHIPPED pages rather than redrawing
  them — strips the page background and the scan/glow overlays, which print
  lime stripes over whatever the logo is placed on — and writes five cut-outs:
  `blackout-lockup-transparent{,-dark}.png`,
  `blackout-stack-transparent{,-dark}.png` and `blackout-mark-transparent.png`.
  - **TWO INKS**, the same rule as the UPRISING lockup: a transparent file goes
    wherever somebody drops it and one ink only works on half of those places.
  - On the light version the lime OUT becomes **magenta**. Lime on white is
    about 1.4:1 — the same failure DESIGN.md already records for cream on a
    volt fill, which "looked fine in a screenshot and was very nearly
    invisible". The mark keeps its lime: it carries its own dark bars, so it
    reads on either background and needs no second version.
  - It trims to the ink and gives back a fixed 56px margin, because the source
    canvas is laid out for a dark slide and a straight export carries a wide
    transparent border on one side and almost none on the other — on a cut-out
    that reads as the logo sitting off-centre in whatever it is placed into.
  - Checks: the alpha is REAL (corners clear, not wholly transparent, under 90%
    opaque — an opaque rectangle looks perfect on a dark slide and ruins a
    white one), the margin is really clear (which is also the no-ink-at-the-crop
    check), and Archivo was drawn, measured against the same stack falling back.
    Proved by compositing all five on black, dark blue, white, cream and a
    mid-tone.
- **A CORRECTED GROUP SCORE REDRAWS THE BRACKET IN EVERY FORMAT.** Reported
  from the 26 Oct night — "if the score is incorrect after correcting it
  doesn't change who's through" — and it was true on any night that was not
  three groups.
  - The auto re-seed was deliberately limited to 3-group sessions, on the
    argument that other formats take a fixed top-N per group where a late
    result "rarely changes who is in". Wrong twice: a correction can drop a
    team from 2nd to 3rd, and on a top-2 night 3rd does not qualify at all;
    and now that the draw crosses by letter, the order inside a group IS the
    fixture, so swapping 1st and 2nd changes two quarter-finals.
  - The guards that protect real work are unchanged and are the ones that
    matter: nothing is redrawn once a knockout match has a result
    (`koLocked`), or once the organiser has arranged the bracket by hand
    (`seedManual`). Both are asserted.
  - **The re-seed is an effect inside `BracketTab`**, so it fires when the
    bracket screen is open, not the instant the score is locked on another
    tab. In practice the organiser goes and looks; it is worth knowing when
    reading the state straight out of the database.
  - When it CANNOT redraw — the knockout has started and a group result has
    changed since — the locked line now says so in magenta instead of only
    "seeding is locked". Silently showing a bracket that disagrees with the
    tables under it is how this went unnoticed for a whole night.
- **CHANGING WHO IS IN A KNOCKOUT MATCH NO LONGER DEMANDS A SCORE.** The other
  half of the same report: "when I change the names after correcting, I have
  to input scores."
  - `BracketEditModal` carries the two team pickers, but its only save was the
    one that locks a RESULT — disabled with "PICK BOTH SCORES" until a score
    is entered, always writing `...derived` plus a `celebrate()` banner saying
    somebody had gone through. Correcting a pairing on a match nobody had
    played meant inventing a score, and the match then counted as played.
  - There is now a **Save teams only — no score** action, shown once the teams
    have actually been changed. It re-derives both seed labels from the group
    tables and **clears any result already on the match**, with a line saying
    so — a score belonged to the two teams that played it, and leaving it
    attached to two different names is the same class of lie as a stale label.
  - `ops/check-ko-edit.mjs` drives both faults through the REAL components:
    `BracketTab` is a top-level function, so the page mounts it directly with
    a chosen session rather than clicking four brittle hops down from the home
    screen. It reads the session the component WROTE, not the pixels — a
    bracket row can look right while the state behind it carries a result
    nobody played. `APP=<build>` points it at another build; against the one
    before the fix, A is not redrawn and B reports "there is no way to save a
    team change without a score".
- **The standings post is `build-standings-post.py` + `render-standings-post.mjs`**
  — four 1080x1350 feed cards and a 1080x1920 story, built mid-season with
  nights still to play: the table, the gap, the form player, and what is left.
  Every figure comes from `ops/blackout-standings.mjs`, so it cannot advertise
  a total the leaderboard contradicts. Captions in `STANDINGS-CAPTIONS.txt`.
  - **It never says what a doubled night is worth in points**, the same rule
    the final-week film works under. It prints the biggest night actually
    recorded and the fact that the remaining nights are double, and lets the
    reader do the arithmetic.
  - The **form player is picked from the data** (most finals won per night
    played, among the top six), not named in the source, so next week's run
    does not keep this week's story after the facts have moved.
  - It **refuses to build** if the number of remaining nights is not two, or if
    the season file disagrees that both are double — the cards say TWO NIGHTS
    LEFT in 50px type and a post wrong on its own headline is worse than none.
  - The card shell (faces, wash, scanlines, shrink-to-fit) is imported from
    `build-announce-post.py`; two copies of it is how two posts drift apart.
  - **`data-fit` must never go on a `flex:1` element.** Its box is the full
    flex width at any font size, so the loop never sees it get narrower and
    runs to the 8px floor — every name on the table card rendered at 8px with
    the renderer's own checks green, because nothing had overflowed. The name
    is an inline-block inside the flex cell now.
  - The story's bottom block was under Instagram's reply bar (~200px); the
    address and the club line both sat inside it.
- **The prize-giving artwork is `build-blackout-certificates.py` (top 5) and
  `build-blackout-medals.py` (top 3)**, with `render-*.mjs` beside each and
  `pack-*-pdfs.py` to make the print shop's files:
  ```bash
  ssh urbanpadel 'curl -s localhost:3009/state' > $SP/bo.json
  node ops/blackout-standings.mjs $SP/bo.json $SP/bo-standings.json
  python3 build-blackout-certificates.py   # add --standings <json> to type names
  node render-blackout-certificates.mjs && python3.13 pack-blackout-certificate-pdfs.py
  python3 build-blackout-medals.py && node render-blackout-medals.mjs
  node ops/check-blackout-medals.mjs && python3.13 pack-blackout-medal-pdfs.py
  ```
  Certificates land in `brand/certificates-blackout/` (A4 landscape, 300 DPI PNG
  + PDF + a combined `bo-certificates-1-to-5.pdf`); medals in
  `brand/medals-blackout/` — 50mm and 25mm, each as a **`-disc.png` cut-out**
  (transparent outside the circle) and a `-bleed.png` artboard with 3mm bleed.
  - **WHAT IS CHECKED IN IS THE BLANK SET** — a ruled name plate, no figures,
    nothing claimed; the names go on by hand at the prize-giving. The blank
    sheet has its own spacing under `body.blank`, because without the figures
    under the name the same layout leaves a 30mm hole above the seal and reads
    top-heavy. The header is deliberately NOT unpinned to fix that: centring
    the column lets the lockup drift away from the top rule.
  - **ON THE MEDALS THE LOGO IS THE MARK WITH BLACKOUT SET UNDER IT**, the two
    centred on the disc as one stacked pair, **and the placement is a ghost**
    behind them at 20%, clipped to just inside the hairline ring (unclipped it runs into
    the bleed and you can read "1ST" sitting outside its own sticker), with the
    opacity on the GROUP — at 20% on fill and stroke separately they composite
    to ~36% where they overlap and the glyph reads as outlined, not bolder.
    **The arc therefore has to carry the placement in words at BOTH sizes**: a
    cut-out whose only claim to "1st" is a 20%-opacity shape cannot be sorted
    at the prize table, which is the whole job of a medal insert. So whether
    mono is required is read off the artwork (does the page set arc text?) and
    not assumed from the diameter — the 25mm *numeral* cut drops the arc, the
    25mm *logo* cut cannot. `--layout numeral` is the other way round.
  - **BLACKOUT is live type, fitted to the CHORD and not to the width.** The
    lockup PNG carries a sub-line that prints as grey fuzz at 50mm, so the word
    is drawn in Archivo italic `wdth` 125 / `wght` 900 in the lockup's own two
    inks. It does not sit on the diameter, so the space it has is narrower than
    the field is wide — sizing it against the field is how a wordmark ends up
    touching the ring. Fitted after `document.fonts.ready`, or it is fitted
    against the fallback face.
  - **The ghost, the word and the pair are all centred by measurement.**
    `text-anchor="middle"` centres on the ADVANCE width, and an italic glyph's
    ink is not centred inside its advance — "1ST" sat **1.4% of the disc**
    right of centre, because the `1` carries a wide left side bearing. The
    mark-and-word pair is laid out from an estimated cap height (0.72em) and
    then *placed* from the real ink box, which was 3% of the radius out.
  - **`getBBox()` IS IN THE ELEMENT'S OWN USER SPACE** and does not include its
    ancestors' transforms, so the pair's centring translate is invisible to it.
    `ops/check-blackout-medals.mjs` reads the group's transform and adds it;
    without that it reports the exact offset the page has already corrected,
    which is how this looked unfixed through two rebuilds.
  - **IF A NAME IS PRINTED IT IS READ, NEVER TYPED, AND IT REFUSES TO PRINT ONE
    WHILE A NIGHT IS STILL TO PLAY.** The names and
    every figure come from `ops/blackout-standings.mjs`, which runs the app's own
    engine over the live state, so a certificate cannot award a placement the
    leaderboard contradicts — and the top five is not a fact until the season is
    over. `--provisional` overrides it, and then the sheet says so in magenta in
    the kicker and the top rule, not in a footnote. Run with no `--standings` for
    blank name lines, which is the right thing to print *before* the last night.
  - **NO SOFT GLOWS, anywhere.** Vol.7's certificate hung a 4mm and an 18mm
    shadow off the placement numeral. `build-blackout-brand.py` already records
    why that is wrong here: Chromium tiles big blurred shadows and the seams
    print as hard-edged rectangles. Vol.8's sheet is hard edges throughout, and
    the placement is carried by size and colour alone.
  - **Placement is carried by the numeral and the label, never by fading** — the
    lesson Vol.7 recorded after stepping 4th and 5th down to a dimmer accent and
    watching it print washed out. All five sheets lead lime. What changes is the
    numeral, the label, and whether the second voice is magenta (the champion,
    because magenta is the one thing that scores) or violet (the rest, because
    violet is structure). **There is no gold/silver/bronze** — it is not in this
    palette — though `--way metal` is one flag away on the medals if they ever
    have to sit beside conventional ribbons.
  - **Violet is never set as type.** `uv` is 3.1:1 on `#050505`; it is the label
    caps, a ring in the seal and a wash under the foot, and nothing else.
  - **`ops/font_bundle.py` is why these can be rebuilt at all.** Vol.7's builders
    read a bundle from `/tmp/certs/fonts/bundle.css`, which a fresh container
    does not have. This inlines `brand/fonts/` as data URLs, so the HTML renders
    with no network and no substitution at the print shop.
  - **The mono face cannot be checked with a width probe here.** JetBrains Mono
    is installed system-wide in this container (`fc-match` resolves it), so the
    stack falls through to the system copy with the bundle stripped and the
    probe passes with nothing embedded — which is exactly how an HTML artboard
    reaches a print shop that does not have the face. Archivo gets the width
    probe (it is installed nowhere); mono is checked for being in
    `document.fonts` and loaded.
  - **The certificate's bounds check is geometric, not `scrollHeight`.** The page
    is `overflow:hidden` at a fixed mm size, so `scrollHeight` can never exceed
    `clientHeight` — Vol.7's overflow assertion was vacuous and would have passed
    a sheet whose body copy had run under the seal. Every leaf text run is
    measured with a Range and must sit inside the printed frame, and no two may
    overlap. Proved by sabotage: `SABOTAGE=nofont` goes red on the face and on
    the kicker colliding with the placement, `SABOTAGE=long` on a name clipped
    inside its plate.
  - **A cut-out's alpha is checked, not assumed** — corners clear, not wholly
    transparent, under 90% opaque, and the ink covering ~78.5% of the square
    (which is what a disc inscribed in one covers). An opaque square looks
    perfect on a dark slide and ruins a white one with nothing on screen to tell
    you which you have. `SABOTAGE=opaque` proves it goes red.
  - **`ops/check-blackout-medals.mjs` is the proof sheet**: it reports where the
    numeral actually landed (it is centred by a measurement the page makes after
    the font loads, and a pass that silently did nothing looks identical to one
    that worked) and composites all six cut-outs on black, white, cream and a
    mid-tone. It embeds the PNGs as data URLs — a page built with `setContent`
    has no base URL, so a `file://` `<img>` is blocked and every cut-out renders
    as a broken-image glyph while the screenshot still succeeds.
  - `img2pdf` and Pillow are on **python3.13** in this container, not the default
    `python3` (3.11) — the same split numpy has for the video builders.
- Still carried from Vol.7 and NOT rebuilt: the KO bracket SCREEN layout, the
  teams and groups screens, and the photo wall. **Court assignment was never built** — the
  owner said it is not needed.
- **THE WALL is `?tv=`, a ROUTE and not a tab** — the giant portrait screen
  beside the courts. `?tv=groups`, `?tv=teams`, `?tv=1` to alternate every 22s,
  `&s=<session id>` to pin a particular night. It returns early in `App()`
  beside `?public` and `?photos`, so the header, the nav, the save banner and
  pull-to-refresh are all off a screen nobody can touch.
  - It is a SEPARATE route on purpose. The obvious move was to make `GroupsTab`
    and `TeamsTab` responsive, but those are the screens a scorer uses all
    night — 10-21px type, tap targets, one group at a time behind a chip row —
    and then every wall tweak is a change to the court-side tool. The wall must
    never be able to break the phone entering the scores.
  - **Every size is `wu(n)` = n × `min(1vh, 1.78vw)`**, so one page serves a
    1080x1920 panel and a 4K portrait display with no second layout, and a TV
    somebody forgot to rotate shrinks instead of running off the bottom.
  - The wall PULLS FOR ITSELF every 20s. App's own poll is skipped entirely
    when `canScore`, and the screen beside the courts is very often the device
    that is signed in to score.
  - **Nothing is marked as qualifying before a ball is hit.** With every team
    level on nothing, the lime stripe and the ▲ are not a prediction, they are
    the draw order wearing the club's colour. Suppressed while `fx.played === 0`.
  - Each group's footer says **ON COURT** (a fixture with a match record and no
    winner — the scorer has opened it) or **NEXT** (no record yet), which is
    the one thing a spectator actually wants from a wall.
  - It draws its own faces (`WallFace`): `Avatar` takes its size as a NUMBER of
    pixels and derives its border from it, so it cannot be driven by a viewport
    unit.
  - **`ops/check-wall.mjs` is the harness** — 3 sizes × 6 states (tonight
    undrawn, a complete 4-group night, the uneven 3-group night with byes, both
    slides, the cycle). It asserts the page does not scroll, no panel leaves the
    wall, no text is clipped, **no two leaf text boxes overlap**, the face is
    really drawn, and every group's table is actually on screen.
    - The overlap check is the one that matters: a grid cell with no overflow
      rule lets a name run out over the W column instead of clipping, which
      every width assertion passes. `SABOTAGE=narrow` squeezes the team column
      and `SABOTAGE=nofont` drops the webfont; both go red, which is how they
      were proved. `ONLY=<substring>` narrows the sweep.
    - **Archivo is measured against ITSELF FALLING BACK** (`'Archivo',serif`
      against `serif`), not against serif or mono: with the webfont gone the
      stack resolves to the body's sans-serif, which is wider than serif and
      narrower than mono, so the old comparison passed with no Archivo on the
      page at all.
    - The probe must NOT carry `font-variation-settings`: the skin contains
      `[style*="wdth"]{font-family:'Archivo' !important}`, so any inline style
      mentioning the width axis has Archivo forced onto it and all three probes
      measured the same face. Found by asking the browser which important rule
      matched the probe.
    - Chromium here does not trust the agent proxy's CA, so React, Babel and
      the Google Fonts stylesheet all fail and there is no page to check at
      all. The harness serves the three CDN scripts from local copies and the
      fonts from `brand/fonts/`, and serves the real `version.txt` — served
      wrong, the app's update check reloads the page forever.
- Known: the RANK screen gates every tab, including ALL-TIME, behind "first match
  played", so the carried all-time ladder is invisible until the first Vol.8
  result is entered.

### September Surge (Vol.7 — ARCHIVED 1 Oct 2026)
- **Champion: Hamed Amri, 189. Munther Rahbi 188** — one point, and it came from
  the streak bonus cap, not from play on the night. See `archive/september-surge/`.
- Frozen by `ops/archive-surge.sh`: `/state`, `/photos`, `/session-photos` and
  `/history` are served from static JSON snapshots, every write route returns 403,
  and `september-surge-api` is **stopped and disabled** — port 3008 is free.
  surge.urbanpadel.om still renders the full app and the final table.
- Reverse it by restoring `/etc/nginx/sites-available/surge.urbanpadel.om.bak-*`
  and `systemctl enable --now september-surge-api`.
- Details below describe the volume as it ran.
- URL: https://surge.urbanpadel.om — the full tournament app, at the root
- Local copy: `september-surge-index.html`, **generated** by
  `build-september-surge-app.py` from `august-attack-index.html`. Do not hand-edit
  it: fix Vol.6 and re-run the script, which is how a volume inherits the previous
  one's markup (July Heat → August Attack → September Surge). Every rename is
  asserted, so a string that stops matching fails the build rather than shipping
  a half-rebranded app.
- API: `/opt/september-surge-api/api.js` — systemd: `september-surge-api` — port **3008**
- Tables: **`ss_*`** (`ss_tournament_state`, `ss_state_history`, `ss_player_photos`,
  `ss_session_photos`, `ss_recovery_dumps`) — same database, own rows. Vol.6's
  `aa_*` tables and port 3005 are completely separate and untouched.
- Same admin/scorer/photographer PINs as August Attack (`.env` copied, port changed).
- Deploy app: version.txt must carry the build id the page was stamped with,
  not a timestamp — the update check compares the two, so a mismatch makes every
  visitor reload once, forever:
  ```bash
  scp september-surge-index.html urbanpadel:/tmp/ss.html
  scp september-surge-index.html.version urbanpadel:/tmp/ss.version
  ssh urbanpadel 'cp /tmp/ss.html /var/www/surge.urbanpadel.om/public/index.html && \
                  cp /tmp/ss.version /var/www/surge.urbanpadel.om/public/version.txt'
  ```
- Deploy API: `scp api.js urbanpadel:/opt/september-surge-api/ && ssh urbanpadel 'systemctl restart september-surge-api'`
- Brand art: `brand/september-surge/` — the lockup carries SEPTEMBER / SURGE /
  URBAN PLAYGROUND, served WebP-first (233KB vs 1.1MB as PNG). The Vol.6 app
  carried its emblem inline as base64 three times; Vol.7 points at
  `assets/up-logo-cyan.png` instead, which halves the page (0.79MB → 0.38MB).
- The old read-only landing page is kept at
  `/var/www/surge.urbanpadel.om/public/index.html.landing-preview-20260901`.
  The vhost no longer proxies read-only into 3005 — it proxies the full route
  set into 3008, because Surge now writes its own scores.

**All-time carry-over.** Only the all-time total crosses volumes; the Vol.7
series table starts at zero. `ops/build-surge-carryover.py` generates
`ops/sync-aa-to-surge.js` (engine lifted verbatim from the Vol.6 app, so totals
match attack.urbanpadel.om), which writes each player's final Vol.6 points into
`prevSeriesPts["August Attack"]` on the Surge state, carries the roster and
profile photos, and refuses to touch Vol.7 sessions. It is idempotent —
**re-run it once Session 9's knockouts finish**, because it was first run while
Vol.6 was still in play and those totals are provisional:

```bash
scp ops/sync-aa-to-surge.js urbanpadel:/opt/september-surge-api/
ssh urbanpadel 'cd /opt/september-surge-api && DRY=1 node sync-aa-to-surge.js'   # preview
ssh urbanpadel 'cd /opt/september-surge-api && node sync-aa-to-surge.js'
```

**Carried over from Vol.6 and NOT yet reviewed for Vol.7:** the 402 OMR prize
pool, `sessionsTotal = 9`, the `[75, 45, 30]` season prizes, 7 OMR entry, and
`DOUBLE_FROM_SESSION = 8`. These ship as Vol.6's numbers — confirm before the
signup post goes out.

## Common Commands

```bash
# Health check all services
ssh urbanpadel 'systemctl is-active nginx postfix dovecot cloudflared postgresql june-fury-api wc-predictions booking-app'

# Logs
ssh urbanpadel 'journalctl -u june-fury-api -n 50'
ssh urbanpadel 'journalctl -u wc-predictions -n 50'
ssh urbanpadel 'journalctl -u booking-app -n 50'

# Disk / memory
ssh urbanpadel 'df -h / ; free -h ; uptime'

# New subdomain (static)
ssh urbanpadel 'up-subdomain <name>'

# New subdomain (proxied app on a port)
ssh urbanpadel 'up-subdomain <name> --proxy <port>'

# nginx test + reload
ssh urbanpadel 'nginx -t && systemctl reload nginx'
```

## Email

- Mailboxes: mouther@ (owner), info@, bookings@, ali@urbanpadel.om
- IMAP: `mail.urbanpadel.om:993` (SSL)
- SMTP: `mail.urbanpadel.om:465` (SSL) or `:587` (STARTTLS)
- Logs: `ssh urbanpadel 'tail -20 /var/log/mail.log'`

## Backups

| What | Where | Schedule |
|---|---|---|
| August Attack, emailed off-site | `/usr/local/bin/aa-email-backup.sh` (repo: `ops/`) | `/etc/cron.d/aa-email-backup` — hourly, **sends only when a session completes** |
| July Heat, hourly local snapshot | `/usr/local/bin/jh-backup.sh` → `/opt/backups/july-heat` | `/etc/cron.d/jh-backup` — hourly |
| National + Heist, emailed off-site | `/usr/local/bin/volume-email-backup.sh` (repo: `ops/`) | `/etc/cron.d/volume-email-backup` — hourly at :17, **one email per completed night** |
| ~~July Heat, emailed daily~~ | script still at `/usr/local/bin/jh-email-backup.sh` | **retired** — cron moved to `/root/jh-email-backup.cron.disabled` |

The August Attack job runs hourly but only mails when the count of sessions
with `completed:true` in `aa_tournament_state` exceeds the marker in
`/var/lib/aa-backup/last-completed` — so it is one email per session night,
not one a day. The marker is advanced **only after** sendmail accepts the
message, so a failed send retries on the next hour rather than silently
skipping that session's backup.

To re-send the most recent session's backup by hand:

```bash
ssh urbanpadel 'echo $(( $(cat /var/lib/aa-backup/last-completed) - 1 )) \
  > /var/lib/aa-backup/last-completed && /usr/local/bin/aa-email-backup.sh'
```

**Known gap:** `jh-backup` still snapshots the *finished* July Heat hourly,
while August Attack has no local snapshots at all — its only off-site copy
is the per-session email. Worth adding an `aa-backup.sh` mirror.

## Design

Anything touching how the apps look or move — palette, type, motion, print
assets — is in **`DESIGN.md`**. Read it before editing UI.

## Rules

- Never copy `.env` files off the server
- Never start APIs with `node api.js &` — always `systemctl restart <service>`
- Always `nginx -t` before `systemctl reload nginx`
- Use `listen 443 ssl http2;` (nginx 1.24 — standalone `http2 on;` does not exist)
- DNS is on Cloudflare under Ali's account — new subdomains need no DNS change (wildcard in place)

## Critical Lessons (Learned the Hard Way)

### Babel CDN — ALWAYS pin to @7
`@babel/standalone` v8.0.0 was released and broke every page using `<script type="text/babel">` — unpkg served v8 automatically (no version pinned). **All three sites went blank simultaneously.**

Fix applied to all sites:
```html
<!-- WRONG — will break when babel releases a new major -->
<script src="https://unpkg.com/@babel/standalone/babel.min.js"></script>

<!-- CORRECT — pin to @7 forever -->
<script src="https://unpkg.com/@babel/standalone@7/babel.min.js"></script>
```
Sites affected: `urbanpadel.om`, `americano.urbanpadel.om`, `predictions.urbanpadel.om`, local `june-fury-index.html`.

Diagnostic: `curl -sI https://unpkg.com/@babel/standalone/babel.min.js | grep location` — if it shows `@8` or higher, that's the culprit.

### Dates on UTC+4 server
Never use `new Date().toISOString().split('T')[0]` for date strings — UTC date is behind Oman local time (UTC+4). Use `getFullYear()/getMonth()/getDate()` (local methods). In `pg`, configure `types.setTypeParser(types.builtins.DATE, val => val)` so DATE columns return plain strings.

### Shell heredoc + backtick SQL
When patching API files via `ssh urbanpadel 'cat > file << EOF ... EOF'`, backtick template literals inside the heredoc cause shell variable expansion and break the patch. Workaround: write the patch as a Python script, `scp` it to the server, run with `python3`.

### PostgreSQL table ownership
`urbanpadel_app` is NOT the owner of `bookings` or other tables. Always run `ALTER TABLE` as superuser:
```bash
ssh urbanpadel "sudo -u postgres psql urbanpadel -c 'ALTER TABLE bookings ADD COLUMN IF NOT EXISTS col TEXT'"
```
New tables need explicit grants:
```bash
ssh urbanpadel "sudo -u postgres psql urbanpadel -c 'GRANT SELECT,INSERT,UPDATE ON TABLE newtable TO urbanpadel_app'"
```
