// MUSCAT HEIST · Vol.10 — THE LOOT: knockout cards (owner, 25 Nov 2026).
//
// Reach the knockout and you are dealt a card for that night; it UPGRADES as
// you win, and you keep your best one per night — so a season is at most nine
// cards, one per episode, collected into an album on the profile.
//
//   THE JOB     quarter-final        cream
//   INSIDE MAN  semi-final           orange, sunset glow
//   GETAWAY     finalist             pink foil
//   THE SCORE   champion             gold; the owner's own artwork when uploaded
//
// EVERYTHING HERE IS DERIVED FROM THE BRACKET the night already stores — D.nights
// [no].knockout, the adapter's shape, which the preview fixtures share — so
// nothing new is saved and nothing is scored (handoff rule 2). The badges are
// for show and never touch the table.
//
// SERIALS ARE REAL. "EP03 · INSIDE MAN · 2/4" means four people hold that card:
// the losing pairs of that round, in bracket order. A serial is printed only
// once every match in that round has a result — before then the card is IN
// PLAY, because it can still upgrade and the count is not yet a fact.

const MH_LOOT = [
  { id: "job", name: "The Job", round: "Quarter-final", reached: "Made the quarter-finals" },
  { id: "inside", name: "Inside Man", round: "Semi-final", reached: "Made the semi-finals" },
  { id: "getaway", name: "Getaway", round: "Finalist", reached: "Made the final" },
  { id: "score", name: "The Score", round: "Champion", reached: "Champions" },
];
const mhLootTier = id => MH_LOOT.find(t => t.id === id) || MH_LOOT[0];
const mhLootRank = id => MH_LOOT.findIndex(t => t.id === id);

// The badges: cosmetic, counted off the album.
const MH_LOOT_BADGES = [
  { id: "crew", name: "Crew", rule: "Reach the knockout on 3 nights", need: 3, count: c => c.length },
  { id: "made", name: "Made Man", rule: "Reach 3 finals", need: 3, count: c => c.filter(x => mhLootRank(x.tier) >= 2).length },
  { id: "mastermind", name: "Mastermind", rule: "Win a night — hold The Score", need: 1, count: c => c.filter(x => x.tier === "score").length },
  { id: "full", name: "Full Heist", rule: "Reach the knockout on all nine nights", need: 0, count: c => c.length },
];

// mhLoot(D) -> { byPlayer: { pid: [card] }, of(pid, no) }
// A card: { pid, no, tier, name, first, photo, partner, code, title, art, artPos,
//           date, doubled, settled, serial, of, beat, score, custom }
function mhLoot(D) {
  if (D.__loot) return D.__loot;
  const byPlayer = {};
  const total = (D.sessions || []).length;
  (D.sessions || []).forEach(sv => {
    const N = (D.nights || {})[sv.no], K = N && N.knockout;
    if (!K) return;
    const best = {};                                   // pid -> { tier, team, partner, match }
    const deal = (team, tier, extra) => (team && team.players || []).forEach((p, i, all) => {
      if (!p || !p.id) return;
      if (best[p.id] && mhLootRank(best[p.id].tier) >= mhLootRank(tier)) return;
      best[p.id] = Object.assign({ tier, p, partner: all[1 - i] || null }, extra);
    });
    const rounds = [["job", K.qf || []], ["inside", K.sf || []], ["getaway", K.final ? [K.final] : []]];
    rounds.forEach(([tier, ms]) => ms.forEach(m => { deal(m && m.ta, tier, { m }); deal(m && m.tb, tier, { m }); }));
    const F = K.final;
    if (F && F.winner) deal(F.winner === "a" ? F.ta : F.tb, "score", { m: F });

    // serials: the losers of each round in bracket order (the champions for The Score)
    const serial = {};
    const holders = (tier, ms) => {
      const real = ms.filter(m => m && m.ta && m.tb);
      const decided = real.length > 0 && real.every(m => m.winner);
      const list = [];
      real.forEach(m => {
        const lose = tier === "score" ? (m.winner === "a" ? m.ta : m.tb) : (m.winner === "a" ? m.tb : m.winner === "b" ? m.ta : null);
        (lose && lose.players || []).forEach(p => p && list.push(p.id));
      });
      serial[tier] = { decided, of: real.length * 2, list };
    };
    holders("job", K.qf || []); holders("inside", K.sf || []);
    holders("getaway", F ? [F] : []); holders("score", F ? [F] : []);

    Object.keys(best).forEach(pid => {
      const b = best[pid], S = serial[b.tier], m = b.m;
      const mine = m && (m.ta && m.ta.players.some(p => p && p.id === pid) ? "a" : "b");
      const opp = m && (mine === "a" ? m.tb : m.ta);
      const settled = b.tier === "score" || (m && !!m.winner && m.winner !== mine) || sv.state === "done";
      const idx = S.list.indexOf(pid);
      const card = {
        pid, no: sv.no, tier: b.tier, name: b.p.name, first: b.p.first || mhFirstName(b.p.name), photo: b.p.photo,
        partner: b.partner ? { name: b.partner.name, first: b.partner.first || mhFirstName(b.partner.name), photo: b.partner.photo } : null,
        code: sv.code, title: sv.title, art: sv.art, artPos: sv.artPos, date: sv.date, doubled: !!sv.doublePoints,
        settled, serial: S.decided && idx >= 0 ? idx + 1 : null, of: S.decided ? S.of : null,
        opp: opp ? opp.players.map(p => p && (p.first || mhFirstName(p.name))).join(" & ") : null,
        score: m && m.ga != null ? (mine === "a" ? `${m.ga}-${m.gb}` : `${m.gb}-${m.ga}`) : null,
        // the champion's own art first; else the final's line-up artwork, which
        // both finalists' cards for that night wear (owner, 2 Dec 2026)
        custom: b.tier === "score" ? ((D.lootArt || {})[`${sv.no}/${pid}`] || (D.lootArt || {})[`${sv.no}/final`] || null)
          : b.tier === "getaway" ? ((D.lootArt || {})[`${sv.no}/final`] || null) : null,
        // the result ON the card, as the posts print it (owner, 2 Dec: "it should
        // also show their scores"): this round's score from the player's side,
        // whether they won it, and their run through the knockout
        won: m && m.winner ? m.winner === mine : null,
        run: rounds.map(([, ms], ri) => {
          const x = ms.find(q => q && [q.ta, q.tb].some(t => t && (t.players || []).some(p => p && p.id === pid)));
          if (!x || x.ga == null || !x.winner) return null;
          const side = x.ta && x.ta.players.some(p => p && p.id === pid) ? "a" : "b";
          return { r: ["QF", "SF", "F"][ri], score: side === "a" ? `${x.ga}-${x.gb}` : `${x.gb}-${x.ga}`, won: x.winner === side };
        }).filter(Boolean),
      };
      (byPlayer[pid] = byPlayer[pid] || []).push(card);
    });
  });
  Object.values(byPlayer).forEach(l => l.sort((a, b) => a.no - b.no));
  const out = { byPlayer, total, of: (pid, no) => (byPlayer[pid] || []).find(c => c.no === +no) || null };
  try { Object.defineProperty(D, "__loot", { value: out, enumerable: false }); } catch (e) {}
  return out;
}
const mhFirstName = n => /^big \w/i.test(n || "") ? n : (n || "").split(/\s+/)[0];

// ── RANK CARDS — unlocked by season points (owner, 29 Nov 2026: "once you reach
// a level you unlock"). A second row beside the knockout cards, so everybody who
// keeps coming collects something, not only the sixteen who reach a knockout.
// The lines live in heist-season.json (`milestones`). DERIVED, NEVER STORED:
// the night a card was unlocked is the first night the player's season total
// (the engine's own, D.climbOf) stood at or over the line; a line crossed during
// a night still being played is dealt on that night, IN PLAY until it is done.
const MH_RANKS = () => ((typeof MH !== "undefined" && MH.milestones) || []).map((r, i) => Object.assign({ level: i + 1 }, r));
function mhRanks(D, pid) {
  const key = "__ranks:" + pid;
  if (D[key]) return D[key];
  const p = (D.players || []).find(x => x.id === pid) || {};
  const climb = D.climbOf ? D.climbOf(pid) : [];
  const ss = D.sessions || [];
  const holders = r => (D.players || []).filter(x => (x.points || 0) >= r.need).length;
  const out = MH_RANKS().map(r => {
    let k = climb.findIndex(v => v != null && v >= r.need);
    const live = k < 0 && (p.points || 0) >= r.need;
    if (live) { const L = ss.find(x => x.state === "live"); k = L ? ss.indexOf(L) : ss.length - 1; }
    const sv = k >= 0 ? ss[k] : null;
    const card = sv ? {
      pid, no: "r-" + r.id, rank: r, tier: "rank", name: p.name, first: mhFirstName(p.name), photo: p.photo, partner: null,
      code: sv.code, title: sv.title, art: sv.art, artPos: sv.artPos, date: sv.date, doubled: false,
      settled: !live, of: holders(r), serial: null, unlockedNo: sv.no,
    } : null;
    return Object.assign({}, r, { points: p.points || 0, card });
  });
  try { Object.defineProperty(D, key, { value: out, enumerable: false }); } catch (e) {}
  return out;
}
const mhRankCard = (D, pid, rid) => { const r = mhRanks(D, pid).find(x => x.id === rid); return r ? r.card : null; };
const mhBadgeNeed = (b, total) => b.need || total;
function mhLootBadges(cards, total) {
  return MH_LOOT_BADGES.map(b => { const n = b.count(cards), need = mhBadgeNeed(b, total);
    return Object.assign({}, b, { n: Math.min(n, need), need, earned: n >= need }); });
}
const mhLootSerial = c => c.serial ? `${c.serial}/${c.of}` : c.settled ? "" : "in play";

// ── the card ─────────────────────────────────────────────────────────────
// 4:5, the same proportion as a Heist portrait and the owner's champion art, so
// an uploaded picture drops in exactly. size: "S" (album), "M", "L" (screen, story)
const MH_LOOT_W = { S: 104, M: 168, L: 264 };
function MhLootCard({ card, size = "L", onClick, still, plain, noScore }) {
  const w = MH_LOOT_W[size] || size, small = w < 140;
  const t = card.rank ? { name: card.rank.name, round: `${card.rank.need}+ pts` } : mhLootTier(card.tier);
  const body = (
    <div className="mh-loot" data-tier={card.tier} data-level={card.rank ? card.rank.level : undefined} data-size={small ? "s" : "l"} data-still={still ? "" : undefined}
      style={{ width: w, height: Math.round(w * 1.25), fontSize: w / 264 * 16 }}>
      {card.custom ? (
        <><div className="mh-loot-custom"><MhArt src={card.custom} pos="center 30%" eager={!small} /></div>
          {!small && <div className="mh-loot-fade" data-custom="" aria-hidden="true" />}</>
      ) : <>
        <div className="mh-loot-scene"><MhArt src={card.art} pos={card.artPos} sizes={small ? "120px" : "300px"} /></div>
        <div className="mh-loot-wash" aria-hidden="true" />
        <div className="mh-loot-face"><MhArt src={card.photo} name={card.name} pos="center 0%" sizes={small ? "120px" : "300px"} /></div>
        <div className="mh-loot-fade" aria-hidden="true" />
      </>}
      {(card.tier === "getaway" || card.tier === "score" || (card.rank && card.rank.level >= 4)) && <div className="mh-loot-foil" aria-hidden="true" />}
      <div className="mh-loot-top">
        <span className="mh-loot-code">{card.code}</span>
        {card.rank && <span className="mh-loot-lv">LV.{card.rank.level}</span>}
        {card.doubled && <span className="mh-loot-2x">2X</span>}
      </div>
      <div className="mh-loot-foot">
        <div className="mh-loot-tier"><span className="mh-fitline">{t.name}</span></div>
        {small && !card.rank && !plain && !noScore && (() => {
          // the album's small card carries the deciding round's score too (owner, 2 Dec)
          const r = { job: "QF", inside: "SF", getaway: "F", score: "F" }[card.tier];
          return <div className="mh-loot-sres" data-won={card.won === true ? "" : undefined} data-lost={card.won === false ? "" : undefined}>
            {card.score && card.won != null ? <>{r} <b>{card.score.replace("-", "–")}</b></> : <>{r} · in play</>}
          </div>;
        })()}
        {!small && <>
          <div className="mh-loot-name"><span className="mh-fitline">{card.name}</span></div>
          {card.partner && <div className="mh-loot-with">with {card.partner.first}</div>}
          {!card.rank && card.opp && <div className="mh-loot-res" data-won={card.won === true ? "" : undefined} data-lost={card.won === false ? "" : undefined}>
            {noScore ? null : card.score && card.won != null ? <b>{card.score.replace("-", "–")}</b> : <b>VS</b>}
            <span className="mh-fitline">{card.won === false ? "lost to " : card.won ? "beat " : "v "}{card.opp}</span>
          </div>}
          <div className="mh-loot-meta"><span>{!noScore && card.run && card.run.length ? card.run.map(x => `${x.r} ${x.score.replace("-", "–")}`).join(" · ") : t.round}</span><span>{card.rank ? (card.settled ? `${card.of} hold it` : "in play") : mhLootSerial(card)}</span></div>
        </>}
      </div>
    </div>
  );
  return onClick
    ? <button type="button" className="mh-lootbtn" onClick={onClick} aria-label={`${card.code} ${t.name}, ${card.name}`}>{body}</button>
    : body;
}

// an empty slot: the night's painting, darkened, and what the slot is waiting for
function MhLootSlot({ s, label }) {
  return (
    <div className="mh-loot mh-loot-empty" style={{ width: MH_LOOT_W.S, height: Math.round(MH_LOOT_W.S * 1.25) }}>
      <div className="mh-loot-scene"><MhArt src={s.art} pos={s.artPos} sizes="120px" /></div>
      <div className="mh-loot-top"><span className="mh-loot-code">{s.code}</span></div>
      <div className="mh-loot-lock">{label}</div>
    </div>
  );
}

// a rank not reached yet: a darkened scene, the line, and how far off it is
function MhRankSlot({ r, D }) {
  const sc = (D.scenes || [])[(r.level * 2) % Math.max(1, (D.scenes || []).length)] || {};
  const pct = Math.min(100, Math.round(100 * r.points / r.need));
  return (
    <div className="mh-loot mh-loot-empty" data-level={r.level} style={{ width: MH_LOOT_W.S, height: Math.round(MH_LOOT_W.S * 1.25) }}>
      <div className="mh-loot-scene"><MhArt src={sc.src} pos={sc.pos} sizes="120px" /></div>
      <div className="mh-loot-top"><span className="mh-loot-lv">LV.{r.level}</span></div>
      <div className="mh-rank-lock">
        <div className="mh-rank-name">{r.name}</div>
        <div className="mh-rank-bar"><i style={{ width: pct + "%" }} /></div>
        <div className="mh-rank-need">{r.points}/{r.need} pts</div>
      </div>
    </div>
  );
}

// ── the album ────────────────────────────────────────────────────────────
function MhAlbum({ D, pid, go, title = "The loot" }) {
  const L = mhLoot(D), cards = L.byPlayer[pid] || [];
  const badges = mhLootBadges(cards, L.total);
  const ranks = mhRanks(D, pid);
  const count = id => cards.filter(c => c.tier === id).length;
  return (
    <section className="mh-col mh-album" aria-label="Knockout cards" style={{ gap: 10 }}>
      <div className="mh-split">
        <MhLabel tone="peach">{title}</MhLabel>
        <MhLabel>{cards.length} of {L.total} nights</MhLabel>
      </div>
      <div className="mh-album-grid">
        {D.sessions.map(s => {
          const c = cards.find(x => x.no === s.no);
          if (c) return <MhLootCard key={s.no} card={c} size="S" onClick={() => go("loot", `${pid}.${s.no}`)} />;
          return <MhLootSlot key={s.no} s={s} label={s.state === "done" ? "No card" : s.state === "live" ? "Tonight" : mhDay(s.date)} />;
        })}
      </div>
      <div className="mh-album-tally">
        {MH_LOOT.map(t => <span key={t.id} className="mh-chip" data-loot={t.id}>{t.name} · {count(t.id)}</span>)}
      </div>
      {ranks.length > 0 && <>
        <div className="mh-split" style={{ marginTop: 6 }}>
          <MhLabel tone="peach">Rank cards</MhLabel>
          <MhLabel>{ranks.filter(r => r.card).length} of {ranks.length} · {ranks[0].points} pts</MhLabel>
        </div>
        <div className="mh-album-grid" data-ranks="">
          {ranks.map(r => r.card
            ? <MhLootCard key={r.id} card={r.card} size="S" onClick={() => go("loot", `${pid}.r-${r.id}`)} />
            : <MhRankSlot key={r.id} r={r} D={D} />)}
        </div>
      </>}
      <div className="mh-badges">
        {badges.map(b => (
          <div key={b.id} className="mh-badge" data-earned={b.earned ? "" : undefined}>
            <div className="mn-display">{b.name}</div>
            <div className="mh-badge-rule">{b.rule}</div>
            <div className="mh-badge-n">{b.earned ? "Earned" : `${b.n}/${b.need}`}</div>
          </div>
        ))}
      </div>
    </section>
  );
}

// ── one card, big — #loot/<pid>.<no> (one route argument, so the app shell and
// the preview hand it over the same way) ──
function MhLootScreen({ D, go, id }) {
  const L = mhLoot(D);
  const [pid, no] = String(id || "").split(".");
  const isRank = /^r-/.test(no || "");
  const card = isRank ? mhRankCard(D, pid, no.slice(2)) : L.of(pid, no);
  const fresh = D.meId === pid && D.sessions.filter(s => s.state === "done").slice(-1).some(s => s.no === (isRank ? card && card.unlockedNo : +no));
  if (!card) {
    return (
      <MhPage D={D} tab="me" onTab={go} nav={false} pad="92px 20px 0">
        <div className="mh-col">
          <div className="mh-split"><MhLabel>{isRank ? "Rank card" : "Knockout card"}</MhLabel>
            <button type="button" className="mh-close mn-serif" onClick={() => go("back")}>close ✕</button></div>
          <MhGlass><MhSerif size={15}>{isRank ? "Not unlocked yet." : "No card for this night."}</MhSerif></MhGlass>
        </div>
      </MhPage>
    );
  }
  const t = isRank ? { name: card.rank.name } : mhLootTier(card.tier);
  const line = isRank ? `${card.settled ? "Reached" : "Reaching"} ${card.rank.need} season points on ${card.code}`
    : card.tier === "score"
    ? `Won the final ${card.score || ""}${card.opp ? " against " + card.opp : ""}`
    : card.settled && card.opp ? `${t.reached} · lost ${card.score || ""} to ${card.opp}` : t.reached;
  return (
    <MhPage D={D} tab="me" onTab={go} nav={false} pad="92px 20px 0">
      <div className="mh-col">
        <div className="mh-split">
          <MhLabel tone={fresh ? "gold" : undefined}>{fresh ? (isRank ? "New rank card" : "New knockout card") : (isRank ? "Rank card" : "Knockout card")}</MhLabel>
          <button type="button" className="mh-close mn-serif" onClick={() => go("back")}>close ✕</button>
        </div>
        <div className="mh-loot-stage" data-tier={card.tier} data-fresh={fresh ? "" : undefined}><MhLootCard card={card} size="L" /></div>
        <div style={{ textAlign: "center" }}>
          <MhSerif size={16}>{card.code} · {card.title}</MhSerif>
          <MhLabel style={{ marginTop: 4 }}>{line}</MhLabel>
          {card.serial && <MhLabel tone="peach" style={{ marginTop: 4 }}>One of {card.of} {t.name} cards from this night</MhLabel>}
          {isRank && card.settled && <MhLabel tone="peach" style={{ marginTop: 4 }}>{card.of === 1 ? "The only one holding it" : `One of ${card.of} holding it`} · level {card.rank.level} of {MH_RANKS().length}</MhLabel>}
        </div>
        <MhButton live onClick={() => go("share", `loot/${pid}.${card.no}`)}>Share to story</MhButton>
        <MhAlbum D={D} pid={pid} go={(to, a) => to === "loot" ? location.replace(`#loot/${a}`) : go(to, a)}
          title={D.meId === pid ? "Your loot" : `${mhFirstName(card.name)}'s loot`} />
      </div>
    </MhPage>
  );
}

// ── the story — the share sheet's "Knockout card" ──────────────────────
function MhStoryLoot({ D, id, noScore }) {
  const [pid, no] = String(id || "").split(".");
  const isRank = /^r-/.test(no || "");
  const card = isRank ? mhRankCard(D, pid, no.slice(2)) : mhLoot(D).of(pid, no);
  if (!card) return <MhStoryFrame label={isRank ? "Rank card" : "Knockout card"}><div /></MhStoryFrame>;
  const t = isRank ? { name: card.rank.name } : mhLootTier(card.tier);
  return (
    <MhStoryFrame label={`${card.name}: ${t.name}, ${card.code}`}>
      <MhMomentBack src={card.custom || card.art} pos={card.custom ? "center 30%" : card.artPos} dim={.55}
        glow={card.tier === "score" || (card.rank && card.rank.level === 5) ? "gold" : "coral"} at="50% 42%" />
      <div className="mh-lootstory">
        <MhLabel tone="peach">{isRank ? `Rank card · ${card.rank.need}+ season pts` : `Knockout card · ${card.code}`}</MhLabel>
        <MhLootCard card={card} size={300} still noScore={noScore} />
        <MhLabel tone="sand" style={{ marginTop: 6 }}>{card.title ? card.title + " · " : ""}{mhDay(card.date)}</MhLabel>
        <div style={{ marginTop: 6 }}><MhTitleLockup size={50} center meta={false} /></div>
        <MhLabel tone="sand" style={{ marginTop: 2 }}>{(MH.stories || {}).url || MH.host}</MhLabel>
      </div>
    </MhStoryFrame>
  );
}
