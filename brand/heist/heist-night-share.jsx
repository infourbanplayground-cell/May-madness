// MUSCAT HEIST · Vol.10 — a NIGHT's posts: line-up, the draw, group tables,
// the bracket, champions and tonight's points, as 1080x1920 stories.
//
// These replace the inherited canvas painters behind POSTS and LINE-UP, which
// were Vol.9's compositions re-coloured. They are DOM, built from the same
// glass, display type and faces as the screens, and they go out through the
// same export as the campaign poster (mhExportStory): the frame on screen is
// the file that is posted. Every name and number is the night data the
// session screen shows — the engine's standings, its qualifying set, its
// per-night points — so a post cannot disagree with the app.

const MH_NIGHT_KINDS = [["lineup", "Line-up"], ["draw", "The draw"], ["tables", "Tables"],
  ["bracket", "Bracket"], ["champions", "Champions"], ["points", "Tonight"]];
const MH_ROUND_NAME = { qf: "Quarter-final", sf: "Semi-final", final: "The final" };

// the chrome every night story shares: art at the top fading to navy, the club
// mark and the episode, a kicker and a headline, the venue line at the foot
// mission voice (owner, 1 Dec 2026, after the teaser): "EP.07" is MISSION 07
const mhMission = s => String(s.code || "").replace(/^EP\.?\s*/i, "Mission ");
// THE BACKGROUND IS ONE OF THE OWNER'S LOADING POSTERS, full-bleed and darkened
// (owner, 1 Dec 2026: "change the background" -> "your loading posters"), not
// the episode painting fading to a flat navy block. Each kind of post takes its
// own poster so a night's set does not repeat one picture six times; an
// uploaded line-up artwork (bg) replaces it for that match.
// the clubhouse poster (slot 0) carries its own lettering low down: never under a score
const MH_KIND_SLOT = { lineup: 1, draw: 1, tables: 2, bracket: 3, champions: 3, points: 2 };
function mhPoster(D, slot) {
  const L = (D && D.loadingArt) || [];
  return L.length ? L[((slot % L.length) + L.length) % L.length] : null;
}
function MhNightBg({ D, s, slot, bg, wash }) {
  const P = bg ? { src: bg, pos: "center center" } : (mhPoster(D, slot) || { src: s.art, pos: s.artPos || "center 30%" });
  return <>
    <div className="mh-nsbg"><MhArt src={P.src} pos={P.pos || "center 30%"} eager /></div>
    <div className="mh-nswash" data-wash={wash || (bg ? "light" : undefined)} aria-hidden="true" />
  </>;
}
// a player as a tilted trading card — never a circle (owner, 1 Dec 2026: "why
// circles still" -> "tilted trading cards"). The rim is the loot cards' colours.
function MhNCard({ p, w = 28, tilt = 0, rim, name, dim }) {
  const h = Math.round(w * 1.25);
  return (
    <div className="mh-tcard" data-dim={dim ? "" : undefined}
      style={{ width: w, height: h, transform: tilt ? `rotate(${tilt}deg)` : undefined, background: rim || "linear-gradient(135deg,#FF2D78,#FF7A3D)",
        padding: Math.max(2, Math.round(w / 34)), borderRadius: Math.max(4, Math.round(w / 9)) }}>
      <div className="mh-tcimg" style={{ borderRadius: Math.max(3, Math.round(w / 11)), fontSize: Math.round(w / 5) }}><MhArt src={p.photo} name={p.name} pos="center 12%" /></div>
      {name && <div className="mh-tcname" style={{ fontSize: Math.round(w / 6.5) }}>{p.first}</div>}
    </div>
  );
}
const MH_RIM_GOLD = "linear-gradient(135deg,#FFE08A,#FFC24A 45%,#FF7A3D)";
function MhNCards({ t, w = 26, dim, gold }) {
  return <div className="mh-ncards">{t && t.players.map((p, i) => <MhNCard key={p.id} p={p} w={w} tilt={i ? 5 : -5} dim={dim} rim={gold ? MH_RIM_GOLD : undefined} />)}</div>;
}
function MhNightFrame({ D, s, kicker, title, children, label, logo, slot = 0 }) {
  return (
    <MhStoryFrame label={label || `${MH.name} · ${s.code} · ${title}`}>
      <MhNightBg D={D} s={s} slot={slot} />
      <div className="mh-nstop">
        <img src={D.logo || "up-logo-tight.png"} alt="Urban Playground" style={{ height: 24 }} />
        <span className="mn-label" style={{ color: "var(--mn-sand)" }}>{mhMission(s)} · {s.title}</span>
      </div>
      <div className="mh-nshead">
        <div className="mn-label" style={{ color: "var(--mn-peach)" }}>{kicker}</div>
        <div className="mn-display mh-nstitle mh-gold">{title}</div>
      </div>
      <div className="mh-nsbody" style={logo ? { bottom: 128 } : undefined}>{children}</div>
      {logo && <div className="mh-nslogo"><MhTitleLockup size={32} center meta={false} /></div>}
      <div className="mh-nsfoot">
        <span>{mhDay(s.date)}</span>
        <span>{(MH.stories || {}).url || MH.host}</span>
      </div>
    </MhStoryFrame>
  );
}
const mhPairName = t => t ? t.players.map(p => p.first).join(" & ") : "TBD";
function MhNPair({ t, size = 22, stacked }) {
  return (
    <div className="mh-npair">
      <MhNCards t={t} w={size} />
      {stacked && t
        ? <div className="mh-nnames"><div>{t.players[0].first}</div><div>{t.players[1].first}</div></div>
        : <div className="mh-nname">{mhPairName(t)}</div>}
    </div>
  );
}

// ── THE DRAW ──────────────────────────────────────────────────────────────
function MhNightDraw({ D, s, N }) {
  const gs = Object.keys(N.groups || {});
  return (
    <MhNightFrame D={D} s={s} kicker={`${(N.teams || []).length} crews · ${Object.keys(N.groups || {}).length} groups`} title="The draw" logo slot={MH_KIND_SLOT.draw}>
      <div className="mh-ngrid" data-n={gs.length}>
        {gs.map(g => (
          <div key={g} className="mh-npanel">
            <div className="mh-npanelhead"><span className="mh-nletter">{g}</span>Group {g}</div>
            {N.groups[g].standings.slice().sort((a, b) => a.team.localeCompare(b.team)).map(r => <MhNPair key={r.id} t={r} size={24} stacked />)}
          </div>
        ))}
      </div>
    </MhNightFrame>
  );
}

// ── GROUP TABLES ──────────────────────────────────────────────────────────
function MhNightTables({ D, s, N }) {
  const gs = Object.keys(N.groups || {});
  const done = gs.every(g => N.groups[g].done);
  return (
    <MhNightFrame D={D} s={s} kicker={done ? "Groups complete" : "Group stage · live"} title="Group tables" slot={MH_KIND_SLOT.tables}>
      <div className="mh-ngrid" data-n={gs.length}>
        {gs.map(g => (
          <div key={g} className="mh-npanel">
            <div className="mh-npanelhead"><span className="mh-nletter">{g}</span>Group {g}<span className="mh-nhcols">W&nbsp;&nbsp;Pts</span></div>
            {N.groups[g].standings.map(r => (
              <div key={r.id} className="mh-ntrow" data-q={N.started && r.q ? "" : undefined}>
                <span className="mh-npos">{r.pos}</span>
                {/* five groups (20 teams, 7 Dec 2026) do not fit two lines a pair: one line each */}
                {gs.length > 4
                  ? <div className="mh-nnames"><div>{r.players[0].first} &amp; {r.players[1].first}</div></div>
                  : <div className="mh-nnames"><div>{r.players[0].first}</div><div>{r.players[1].first}</div></div>}
                <span className="mh-nw">{r.w}</span><b className="mn-display">{r.pts}</b>
              </div>
            ))}
          </div>
        ))}
      </div>
      {N.started && <div className="mh-nkey"><i /> {done ? "through to the knockout" : "in a qualifying place right now"}</div>}
    </MhNightFrame>
  );
}

// ── THE BRACKET ───────────────────────────────────────────────────────────
function MhNMini({ m, big }) {
  const row = (t, sd, g, win, lose, label) => (
    <div className="mh-nmrow" data-win={win ? "" : undefined} data-lose={lose ? "" : undefined}>
      {big && <MhNCards t={t} w={26} dim={lose} gold={win} />}
      {sd && <span className="mh-nseed">{sd}</span>}
      <span className="mh-nname">{t ? mhPairName(t) : label || "TBD"}</span>
      <b className="mn-display">{g == null ? "" : g}</b>
    </div>
  );
  return (
    <div className="mh-nmini" data-big={big ? "" : undefined}>
      {row(m.ta, m.sa, m.ga, m.winner === "a", m.winner === "b", m.tbd && m.a)}
      {row(m.tb, m.sb, m.gb, m.winner === "b", m.winner === "a", m.tbd && m.b)}
    </div>
  );
}
function MhNightBracket({ D, s, N }) {
  const K = N.knockout || {};
  return (
    <MhNightFrame D={D} s={s} kicker={N.champion ? "Knockout · decided" : "Knockout"} title="The bracket" logo slot={MH_KIND_SLOT.bracket}>
      {(K.qf || []).length > 0 && <><div className="mh-nround">Quarter-finals</div>
        <div className="mh-ngrid" data-n="4" data-tight="">{K.qf.map((m, i) => <MhNMini key={i} m={m} />)}</div></>}
      {(K.sf || []).length > 0 && <><div className="mh-nround">Semi-finals</div>
        <div className="mh-ngrid" data-n="2" data-tight="">{K.sf.map((m, i) => <MhNMini key={i} m={m} />)}</div></>}
      {K.final && <><div className="mh-nround" style={{ color: "var(--mn-gold)" }}>The final</div><MhNMini m={K.final} big /></>}
      {N.champion && (
        <div className="mh-nchampline">
          <span className="mn-label" style={{ color: "var(--mn-gold)" }}>Champions</span>
          <b className="mn-display">{mhPairName(N.champion.team)}</b>
        </div>
      )}
    </MhNightFrame>
  );
}

// ── LINE-UP: one match, a versus screen ─────────────────────────────────
// Each pair is two tilted trading cards with the names beside them, the two
// sides mirrored either side of a huge VS (or the score). Behind it the owner's
// own artwork for THIS match when uploaded on /photos/ (key: qf1.. sf1.. final,
// or the group and its number), else a loading poster.
const mhMatchKey = m => !m ? "" : m.round ? (m.round === "final" ? "final" : m.round + m.n) : `g${m.group}${m.n}`;
function MhNightLineup({ D, s, m, bg, N, ns }) {
  if (!m) return null;
  // only THE FINAL is led by the artwork (owner, 2 Dec: "this is only for the final", "rest remain")
  if (bg && m.round === "final") return <MhNightLineupArt D={D} s={s} m={m} bg={bg} N={N || {}} ns={ns} />;
  if (m.round === "sf" || m.round === "final") return <MhNightLineupKO D={D} s={s} m={m} bg={bg} N={N || {}} ns={ns} />;
  const decided = !!m.winner;
  const side = (t, sd, k, flip) => (
    <div className="mh-nside2" data-flip={flip ? "" : undefined} data-win={m.winner === k ? "" : undefined} data-lose={decided && !ns && m.winner !== k ? "" : undefined}>
      <div className="mh-nside2cards">{t && t.players.map((p, i) => <MhNCard key={p.id} p={p} w={112} tilt={(i ? 6 : -6) * (flip ? -1 : 1)}
        rim={m.winner === k ? MH_RIM_GOLD : undefined} />)}</div>
      <div className="mh-nside2names">
        {sd && <div className="mn-label" style={{ color: "var(--mn-peach)" }}>{sd}</div>}
        <div className="mn-display mh-gold" data-tone={m.winner === k ? "gold" : "sand"}><span className="mh-fitline">{t ? t.players[0].first : "TBD"}</span></div>
        <div className="mn-display mh-gold" data-tone={m.winner === k ? "gold" : "sand"}><span className="mh-fitline">{t ? t.players[1].first : ""}</span></div>
      </div>
    </div>
  );
  const label = m.round ? `${MH_ROUND_NAME[m.round]}${m.round !== "final" ? " " + m.n : ""}` : `Group ${m.group} · match ${m.n}`;
  return (
    <MhStoryFrame label={`${MH.name} line-up: ${mhPairName(m.ta)} v ${mhPairName(m.tb)}`}>
      <MhNightBg D={D} s={s} slot={MH_KIND_SLOT.lineup + (m.n || 0)} bg={bg} />
      <div className="mh-nlulogo"><MhTitleLockup size={36} center meta={false} /></div>
      <div className="mh-nluhead">
        <MhSceneTag>{label}</MhSceneTag>
        {s.doublePoints && <span className="mh-n2x">2X</span>}
        <span className="mn-label" style={{ color: "var(--mn-sand)", marginLeft: "auto" }}>{mhMission(s)} · {s.title}</span>
      </div>
      <div className="mh-nlu2">
        {side(m.ta, m.sa, "a", false)}
        <div className="mh-nvs mh-gold">{decided && !ns ? <><span>{m.ga}</span><i>–</i><span>{m.gb}</span></> : "VS"}</div>
        {side(m.tb, m.sb, "b", true)}
      </div>
      <div className="mh-nlufoot">
        <div className="mn-label" style={{ color: decided ? "var(--mn-gold)" : "var(--mn-sand)", textAlign: "center" }}>
          {decided ? (m.round === "final" ? "Champions crowned" : "Score settled") : `${mhDay(s.date)} · ${s.time}`}</div>
      </div>
    </MhStoryFrame>
  );
}

// ── THE SEMIS AND THE FINAL: the players as their KNOCKOUT CARDS ─────────
// (owner, 2 Dec 2026: "enhanced cards posts for lineups for the semis and
// final"). Each player is drawn as the loot card the round deals — INSIDE MAN
// for a semi, GETAWAY for the final — and the winners' cards upgrade once the
// score is in (Getaway, then THE SCORE in gold). Under each pair: how they got
// here (group place and every knockout score, from the bracket); at the foot,
// what the match is for. Every figure is the bracket's own; nothing is stored.
const MH_KO_TIER = { sf: ["inside", "getaway"], final: ["getaway", "score"] };
function mhKoRoad(N, m, t) {
  const K = N.knockout || {}, ids = t ? new Set(t.players.map(p => p.id)) : new Set();
  const prior = m.round === "final" ? [["QF", K.qf || []], ["SF", K.sf || []]] : [["QF", K.qf || []]];
  return prior.map(([r, ms]) => {
    const x = ms.find(q => q && q.winner && [q.ta, q.tb].some(tt => tt && tt.players.some(p => ids.has(p.id))));
    if (!x) return null;
    const mine = x.ta && x.ta.players.some(p => ids.has(p.id)) ? "a" : "b";
    return { r, score: mine === "a" ? `${x.ga}–${x.gb}` : `${x.gb}–${x.ga}`, opp: mhPairName(mine === "a" ? x.tb : x.ta) };
  }).filter(Boolean);
}
function MhNightLineupKO({ D, s, m, bg, N, ns }) {
  const decided = !!m.winner, [held, up] = MH_KO_TIER[m.round];
  const card = (p, k) => ({ pid: p.id, no: s.no, tier: m.winner === k ? up : held, name: p.name, first: p.first, photo: p.photo,
    code: s.code, title: s.title, art: s.art, artPos: s.artPos, date: s.date, doubled: !!s.doublePoints, settled: true });
  const pair = (t, sd, k, flip) => (
    <div className="mh-kopair" data-flip={flip ? "" : undefined} data-win={m.winner === k ? "" : undefined} data-lose={decided && !ns && m.winner !== k ? "" : undefined}>
      <div className="mh-kocards">{t && t.players.map((p, i) => (
        <div key={p.id} className="mh-kocard" style={{ transform: `rotate(${(i ? 5 : -5) * (flip ? -1 : 1)}deg)` }}>
          <MhLootCard card={card(p, k)} size={104} still plain /></div>))}</div>
      <div className="mh-kotext">
        {sd && <div className="mn-label" style={{ color: "var(--mn-peach)" }}>{sd}</div>}
        {t && t.players.map(p => <div key={p.id} className="mn-display mh-koname" data-tone={m.winner === k ? "gold" : undefined}><span className="mh-fitline">{p.first}</span></div>)}
        <div className="mh-koroad">{mhKoRoad(N, m, t).map(x => <div key={x.r}><b>{x.r}</b> {ns ? "" : x.score + " "}<span>v {x.opp}</span></div>)}</div>
      </div>
    </div>
  );
  const K = N.knockout || {};
  const other = m.round === "sf" ? (K.sf || []).find(x => x.n !== m.n) : null;
  const otherWin = other && other.winner && !other.tbd ? mhPairName(other.winner === "a" ? other.ta : other.tb) : null;
  const winT = decided ? (m.winner === "a" ? m.ta : m.tb) : null;
  const stakes = m.round === "final"
    ? (decided ? <>Champions · <b>{mhPairName(winT)}</b> take The Score</> : <>Winners take <b>The Score</b> · {MH.voucher} OMR voucher each</>)
    : (decided ? <><b>{mhPairName(winT)}</b> go through to the final</>
      : <>Winner plays <b>{otherWin || `the winner of SF${other ? other.n : m.n === 1 ? 2 : 1}`}</b> in the final</>);
  const label = m.round === "final" ? "The final" : `Semi-final ${m.n}`;
  return (
    <MhStoryFrame label={`${MH.name} ${label}: ${mhPairName(m.ta)} v ${mhPairName(m.tb)}`}>
      <MhNightBg D={D} s={s} slot={m.round === "final" || m.n === 2 ? 1 : 2} bg={bg} />
      <div className="mh-nlulogo"><MhTitleLockup size={36} center meta={false} /></div>
      <div className="mh-nluhead">
        <MhSceneTag>{label}</MhSceneTag>
        {s.doublePoints && <span className="mh-n2x">2X</span>}
        <span className="mn-label" style={{ color: "var(--mn-sand)", marginLeft: "auto" }}>{mhMission(s)} · {s.title}</span>
      </div>
      <div className="mh-kolu" data-final={m.round === "final" ? "" : undefined}>
        {pair(m.ta, m.sa, "a", false)}
        <div className="mh-nvs mh-gold">{decided && !ns ? <><span>{m.ga}</span><i>–</i><span>{m.gb}</span></> : "VS"}</div>
        {pair(m.tb, m.sb, "b", true)}
      </div>
      <div className="mh-kostakes" data-final={m.round === "final" ? "" : undefined}>
        <div className="mh-kostake">{stakes}</div>
        <div className="mn-label" style={{ color: "var(--mn-sand)" }}>{mhDay(s.date)}{decided ? "" : ` · ${s.time}`}</div>
      </div>
    </MhStoryFrame>
  );
}

// ── A LINE-UP ON THE OWNER'S OWN ARTWORK: the picture is the post ─────────
// (owner, 2 Dec 2026: "too cluttered", "I want it to be main while the cards
// are secondary"). The artwork is shown WHOLE — contained, never cropped, with
// a blurred copy of itself filling any margin — and the match is one slim
// strip under it: small cards in the round's colour, first names, VS or the
// score, and one line on what is at stake.
const MH_TIER_RIM = { job: "linear-gradient(135deg,#F6EAD3,#D9C6A5)", inside: "linear-gradient(135deg,#FFB067,#FF7A3D)",
  getaway: "linear-gradient(135deg,#FF7AB0,#FF2D78)", score: MH_RIM_GOLD };
function MhNightLineupArt({ D, s, m, bg, N, ns }) {
  const decided = !!m.winner;
  const tiers = m.round === "qf" ? ["job", "inside"] : (MH_KO_TIER[m.round] || [null, null]);
  const rim = k => tiers[0] ? MH_TIER_RIM[m.winner === k ? tiers[1] : tiers[0]] : (m.winner === k ? MH_RIM_GOLD : undefined);
  const side = (t, k, flip) => (
    <div className="mh-alu-side" data-flip={flip ? "" : undefined} data-lose={decided && !ns && m.winner !== k ? "" : undefined}>
      <div className="mh-alu-cards">{t && t.players.map((p, i) => <MhNCard key={p.id} p={p} w={46} tilt={(i ? 5 : -5) * (flip ? -1 : 1)} rim={rim(k)} />)}</div>
      <div className="mh-alu-names">{t ? t.players.map(p => <div key={p.id} className="mn-display" data-tone={m.winner === k ? "gold" : undefined}><span className="mh-fitline">{p.first}</span></div>) : "TBD"}</div>
    </div>
  );
  const K = N.knockout || {}, winT = decided ? (m.winner === "a" ? m.ta : m.tb) : null;
  const other = m.round === "sf" ? (K.sf || []).find(x => x.n !== m.n) : null;
  const otherWin = other && other.winner && !other.tbd ? mhPairName(other.winner === "a" ? other.ta : other.tb) : null;
  const stakes = m.round === "final"
    ? (decided ? <><b>{mhPairName(winT)}</b> take The Score</> : <>Winners take <b>The Score</b> · {MH.voucher} OMR voucher each</>)
    : m.round === "sf" ? (decided ? <><b>{mhPairName(winT)}</b> go through to the final</> : <>Winner plays <b>{otherWin || `the winner of SF${m.n === 1 ? 2 : 1}`}</b> in the final</>)
    : m.round === "qf" ? (decided ? <><b>{mhPairName(winT)}</b> go through to the semis</> : <>Winner goes through to the semis</>)
    : null;
  const label = m.round ? `${MH_ROUND_NAME[m.round]}${m.round !== "final" ? " " + m.n : ""}` : `Group ${m.group} · match ${m.n}`;
  return (
    <MhStoryFrame label={`${MH.name} ${label}: ${mhPairName(m.ta)} v ${mhPairName(m.tb)}`}>
      <div className="mh-alu-fill" aria-hidden="true"><img src={bg} alt="" /></div>
      <div className="mh-alu">
        <div className="mh-alu-pic"><img src={bg} alt="" /></div>
        <div className="mh-alu-strip" data-final={m.round === "final" ? "" : undefined}>
          <div className="mh-alu-head">
            <MhSceneTag>{label}</MhSceneTag>
            {s.doublePoints && <span className="mh-n2x">2X</span>}
            <span className="mn-label" style={{ color: "var(--mn-sand)", marginLeft: "auto" }}>{mhMission(s)} · {mhDay(s.date)}</span>
          </div>
          <div className="mh-alu-row">
            {side(m.ta, "a", false)}
            <div className="mh-alu-vs mn-display">{decided && !ns ? <><span>{m.ga}</span><i>–</i><span>{m.gb}</span></> : "VS"}</div>
            {side(m.tb, "b", true)}
          </div>
          {stakes && <div className="mh-alu-stake">{stakes}</div>}
        </div>
      </div>
      <div className="mh-alu-logo"><MhTitleLockup size={26} center meta={false} /></div>
    </MhStoryFrame>
  );
}

// ── CHAMPIONS ────────────────────────────────────────────────────────────
// THE CHAMPIONS ON THE OWNER'S OWN PAIR PHOTO (owner, 2 Dec 2026: "can we do
// both, so I can post on insta"): each champion keeps their own card art, and a
// picture of the two together leads this post, shown WHOLE with one slim strip.
function MhNightChampionsArt({ D, s, N, ns, bg }) {
  const C = N.champion, T = N.tonight ? N.tonight() : [];
  const ptsOf = id => (T.find(p => p.id === id) || {}).points;
  return (
    <MhStoryFrame label={`${MH.name} champions: ${mhPairName(C.team)}`}>
      <div className="mh-alu-fill" aria-hidden="true"><img src={bg} alt="" /></div>
      <div className="mh-alu">
        <div className="mh-alu-pic"><img src={bg} alt="" /></div>
        <div className="mh-alu-strip" data-final="">
          <div className="mh-alu-head">
            <MhSceneTag>Champions</MhSceneTag>
            {s.doublePoints && <span className="mh-n2x">2X</span>}
            <span className="mn-label" style={{ color: "var(--mn-sand)", marginLeft: "auto" }}>{mhMission(s)} · {mhDay(s.date)}</span>
          </div>
          <div className="mh-alu-champ">
            <div className="mh-alu-cards">{C.team.players.map((p, i) => <MhNCard key={p.id} p={p} w={46} tilt={i ? 5 : -5} rim={MH_RIM_GOLD} />)}</div>
            <div className="mh-alu-names">
              <div className="mn-display" data-tone="gold"><span className="mh-fitline">{C.team.players.map(p => p.first).join(" & ")}</span></div>
              <div className="mh-alu-cline">{ns ? "beat " : <><b>{C.score.replace("-", "–")}</b> v </>}{mhPairName(C.beat)}{ns ? " in the final" : ""}</div>
            </div>
          </div>
          <div className="mh-alu-stake">Mission passed · <b>{MH.voucher} OMR voucher</b> each{C.team.players.every(p => ptsOf(p.id) != null) ? ` · +${ptsOf(C.team.players[0].id)} pts tonight` : ""}</div>
        </div>
      </div>
      <div className="mh-alu-logo"><MhTitleLockup size={26} center meta={false} /></div>
    </MhStoryFrame>
  );
}
function MhNightChampions({ D, s, N, ns, bg }) {
  const C = N.champion; if (!C) return null;
  if (bg) return <MhNightChampionsArt D={D} s={s} N={N} ns={ns} bg={bg} />;
  const T = N.tonight ? N.tonight() : [];
  const ptsOf = id => (T.find(p => p.id === id) || {}).points;
  return (
    <MhStoryFrame label={`${MH.name} champions: ${mhPairName(C.team)}`}>
      <MhNightBg D={D} s={s} slot={MH_KIND_SLOT.champions} />
      <div className="mh-nstop">
        <img src={D.logo || "up-logo-tight.png"} alt="Urban Playground" style={{ height: 24 }} />
        <span className="mn-label" style={{ color: "var(--mn-sand)" }}>{mhMission(s)} · {s.title}</span>
      </div>
      <div className="mh-nchhead">
        <div className="mn-label" style={{ color: "var(--mn-gold)" }}>Mission passed · {s.title}</div>
        <div className="mn-display mh-nchword">Champions</div>
      </div>
      <div className="mh-nchpics">
        {C.team.players.map((p, i) => (
          <div key={p.id} className="mh-nchpic" style={{ transform: `rotate(${i ? 3 : -3}deg)` }}>
            <div className="mh-nchphoto"><MhArt src={p.photo} name={p.name} pos="center 22%" /></div>
            <div className="mn-display mh-nchname">{p.first}</div>
            {ptsOf(p.id) != null && <div className="mn-label" style={{ color: "var(--mn-peach)" }}>+{ptsOf(p.id)} pts tonight</div>}
          </div>
        ))}
      </div>
      <div className="mh-nchscore">
        {!ns && <div className="mn-display" style={{ fontSize: 58, color: "var(--mn-gold)" }}>{C.score.replace("-", "–")}</div>}
        <div className="mn-serif" style={{ fontSize: 16, color: "var(--mn-sand)" }}>{ns ? "beat " + mhPairName(C.beat) + " in the final" : "in the final against " + mhPairName(C.beat)}</div>
        <div className="mn-label" style={{ color: "var(--mn-sand)", marginTop: 10 }}>{MH.voucher} OMR voucher each</div>
      </div>
      <div className="mh-nslogo"><MhTitleLockup size={32} center meta={false} /></div>
      <div className="mh-nsfoot"><span>{mhDay(s.date)}</span><span>{(MH.stories || {}).url || MH.host}</span></div>
    </MhStoryFrame>
  );
}

// ── TONIGHT'S POINTS ─────────────────────────────────────────────────────
function MhNightPoints({ D, s, N }) {
  const T = (N.tonight ? N.tonight() : []).slice(0, 8);
  return (
    <MhNightFrame D={D} s={s} kicker={`Points earned · ${s.doublePoints ? "2X night" : "tonight"}`} title="Tonight's take" slot={MH_KIND_SLOT.points}>
      <div className="mh-npanel" style={{ padding: "4px 14px" }}>
        {T.map((p, i) => (
          <div key={p.id} className="mh-nprow">
            <span className="mh-npos" style={{ fontSize: 17 }}>{i > 0 && T[i - 1].points === p.points ? "" : i + 1}</span>
            <MhNCard p={p} w={34} tilt={i % 2 ? 4 : -4} rim={i === 0 ? MH_RIM_GOLD : undefined} />
            <div style={{ minWidth: 0, flex: 1 }}><div className="mh-nname" style={{ fontSize: 15 }}>{p.name}</div>{p.outcome && <div className="mh-nsub">{p.outcome}</div>}</div>
            <b className="mn-display">+{p.points}</b>
          </div>
        ))}
      </div>
      <div className="mh-nkey" style={{ justifyContent: "center" }}>streak bonus not included · it counts across the season</div>
    </MhNightFrame>
  );
}

// ── the sheet ────────────────────────────────────────────────────────────
// What can be posted is what the night has: a draw once there are teams, the
// tables and points once a ball is hit, the bracket once it is drawn, the
// champions once the final is won. Line-ups are the knockout's matches, or —
// before it — the group matches still to play.
function mhLineups(N) {
  const K = N.knockout;
  const ko = K ? [...(K.qf || []), ...(K.sf || []), ...(K.final ? [K.final] : [])].filter(m => m && !m.tbd && m.ta && m.tb) : [];
  if (ko.length) return ko;
  return Object.entries(N.groups || {}).flatMap(([g, G]) => G.matches.map(m => ({ ...m, group: g }))).filter(m => m.ta && m.tb);
}
function MhNightShare({ D, go, no, kind }) {
  const s = D.sessions.find(x => x.no === +no) || D.sessions[0];
  const N = (D.nights && D.nights[s.no]) || {};
  const L = mhLineups(N);
  const has = { lineup: L.length > 0, draw: (N.teams || []).length > 0, tables: !!N.started, bracket: !!N.knockout,
    champions: !!N.champion, points: !!N.started && N.tonight && N.tonight().length > 0 };
  const kinds = MH_NIGHT_KINDS.filter(([k]) => has[k]);
  const [k, setK] = React.useState(has[kind] ? kind : (kinds[0] || [])[0]);
  // the first undecided match is the one about to be played
  const [li, setLi] = React.useState(() => Math.max(0, L.findIndex(m => !m.winner)));
  const [busy, setBusy] = React.useState(false), [err, setErr] = React.useState("");
  const ref = React.useRef(null);
  const m = L[Math.min(li, L.length - 1)];
  const [score, setScore] = React.useState("on");      // the sharer's choice (owner, 2 Dec)
  const ns = score === "off";
  const [ready, setReady] = React.useState(null);      // two taps: see heist-stories.jsx, MhShareReady
  // the owner's own line-up artwork, uploaded on /photos/ (heist-api /api/lineup)
  const [luArt, setLuArt] = React.useState({});
  React.useEffect(() => { fetch("/api/lineup", { cache: "no-store" }).then(r => r.json()).then(j => setLuArt((j && j.art) || {})).catch(() => {}); }, []);
  const luKey = m ? `${s.no}/${mhMatchKey(m)}` : "";
  const run = async () => {
    setBusy(true); setErr("");
    try {
      const blob = await mhExportStory(ref.current.firstChild);
      const tag = k === "lineup" && m ? (m.round ? m.round + (m.round !== "final" ? m.n : "") : `g${m.group}${m.n}`) : k;
      window.__mhLastExport = blob;                       // for the harness
      setReady({ blob, url: URL.createObjectURL(blob), filename: `muscat-heist-${s.code.replace(/\W/g, "").toLowerCase()}-${tag}.png`,
        text: `${MH.name || "Muscat Heist"} · ${s.code} ${s.title}` });
    } catch (e) { setErr("Couldn't make the image. Try again."); }
    setBusy(false);
  };
  const body = !k ? null : k === "lineup" ? <MhNightLineup D={D} s={s} m={m} bg={luArt[luKey]} N={N} ns={ns} /> : k === "draw" ? <MhNightDraw D={D} s={s} N={N} />
    : k === "tables" ? <MhNightTables D={D} s={s} N={N} /> : k === "bracket" ? <MhNightBracket D={D} s={s} N={N} />
    : k === "champions" ? <MhNightChampions D={D} s={s} N={N} ns={ns} bg={luArt[`${s.no}/champions`]} /> : <MhNightPoints D={D} s={s} N={N} />;
  return (
    <div className="mh-page">
      <main className="mh-body" data-bare="" style={{ padding: "56px 20px 0", display: "flex", flexDirection: "column", minHeight: "100dvh" }}>
        <div className="mh-split">
          <MhLabel>{s.code} · posts</MhLabel>
          <button type="button" className="mh-close mn-serif" onClick={() => go("session", s.no)}>close ✕</button>
        </div>
        {kinds.length ? <>
          <div style={{ marginTop: 10 }}><MhPills label="What to post" items={kinds} value={k} onChange={setK} /></div>
          {k === "lineup" && L.length > 1 && (
            <div className="mh-lupick">
              <button type="button" className="mh-act" aria-label="Previous match" disabled={li <= 0} onClick={() => setLi(i => Math.max(0, i - 1))}>‹</button>
              <select className="mh-luselect" value={li} onChange={e => setLi(+e.target.value)} aria-label="Match">
                {L.map((x, i) => <option key={i} value={i}>
                  {(x.round ? `${MH_ROUND_NAME[x.round]}${x.round !== "final" ? " " + x.n : ""}` : `Group ${x.group} · ${x.n}`)} — {mhPairName(x.ta)} v {mhPairName(x.tb)}{x.winner ? " ✓" : ""}
                </option>)}
              </select>
              <button type="button" className="mh-act" aria-label="Next match" disabled={li >= L.length - 1} onClick={() => setLi(i => Math.min(L.length - 1, i + 1))}>›</button>
            </div>
          )}
          {(k === "champions" || (k === "lineup" && m && m.winner)) && typeof MH_SCORE_PILLS !== "undefined" &&
            <div style={{ marginTop: 8 }}><MhPills label="Score" items={MH_SCORE_PILLS} value={score} onChange={setScore} /></div>}
          <div className="mh-sharepreview"><div ref={ref} className="mh-sharescale">{body}</div></div>
          <MhLabel style={{ textAlign: "center" }}>1080 × 1920 · Instagram story</MhLabel>
          {k === "lineup" && m && <a className="mh-luart" href={`/photos/#lineup-${s.no}-${mhMatchKey(m)}`} target="_blank" rel="noopener">
            {luArt[luKey] ? "Change this match's artwork" : "Use your own artwork for this match"} →</a>}
          {k === "champions" && <a className="mh-luart" href={`/photos/#lineup-${s.no}-champions`} target="_blank" rel="noopener">
            {luArt[`${s.no}/champions`] ? "Change the champions' photo" : "Use your own photo of the champions"} →</a>}
          {err && <MhSerif size={14} tone="coral" style={{ textAlign: "center" }}>{err}</MhSerif>}
          <div className="mh-momentfoot" style={{ padding: "12px 0 26px" }}>
            <MhButton live onClick={run} disabled={busy}>{busy ? "Making the image…" : "Share image"}</MhButton>
            {typeof MhWhatsApp === "function" && <MhWhatsApp text={`${MH.name || "Muscat Heist"} · ${s.code} ${s.title}`} label="Send the link on WhatsApp" />}
          </div>
          <MhShareReady ready={ready} onClose={() => setReady(null)} />
        </> : <MhGlass style={{ marginTop: 14 }}><MhSerif size={15}>Nothing to post yet — the draw is made on the night.</MhSerif></MhGlass>}
      </main>
    </div>
  );
}
