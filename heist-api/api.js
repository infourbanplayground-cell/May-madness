/* Muscat Heist API — part 1: the player photos.
 *
 * heist.urbanpadel.om/photos/ lists every player with the photo the apps hold
 * today; the organiser makes a Heist-format portrait (ChatGPT, from that
 * photo and the style prompt on the page) and uploads it against the player.
 * The page crops and sizes it in the browser (4:5, 1080x1350) before it is
 * sent, so what is previewed is exactly what is stored.
 *
 *   GET    /api/roster            everyone, ordered: playing now first, most nights first
 *   GET    /api/ref/:id           the player's CURRENT photo (from the live volume), as a file
 *   POST   /api/login {pin}       -> { token }   admin or photographer PIN
 *   POST   /api/photo/:id {image} Bearer token; image = data:image/jpeg;base64,...
 *   DELETE /api/photo/:id         Bearer token; the previous Heist photo goes to history
 *   GET    /api/loot              the nights, their champions, and the champion art uploaded
 *   POST   /api/loot/:no/:id      Bearer token; the owner's art for night <no>'s champion <id>
 *   DELETE /api/loot/:no/:id      Bearer token; the art goes to history, the card goes back to automatic
 *   GET    /api/loot/brief        the champions still WAITING for art, with the prompt, for ChatGPT
 *
 * Photos are files: /var/www/heist.urbanpadel.om/public/players/<id>.jpg, served
 * by nginx, with every replaced one kept in /opt/heist-api/history/ — an
 * upload is never destructive. The roster is READ LIVE from the National API
 * (the same ids every volume uses since June) and the Americano app's guests,
 * so it cannot drift from the apps.
 *
 * env: ADMIN_PIN, PHOTOGRAPHER_PIN, TOKEN_SECRET, PORT (3012)
 */
const express = require("express");
const crypto = require("crypto");
const fs = require("fs");
const path = require("path");
const http = require("http");

const PORT = +process.env.PORT || 3012;
const PUB = "/var/www/heist.urbanpadel.om/public/players";
const HIST = path.join(__dirname, "history");
const LOG = path.join(__dirname, "uploads.log");
const CURRENT_FROM = "2026-10-01";      // "playing now": a team since Blackout began, or an UPRISING night
const TOKEN_TTL = 60 * 60 * 24 * 30;
const MAX = 6 * 1024 * 1024;            // a 1080x1350 JPEG is ~300KB; this is a guard, not a target
const LOOT = "/var/www/heist.urbanpadel.om/public/loot";
const NA_FROZEN = "/var/www/national.urbanpadel.om/public";
fs.mkdirSync(PUB, { recursive: true });
fs.mkdirSync(LOOT, { recursive: true });
fs.mkdirSync(HIST, { recursive: true });

const app = express();
app.use(express.json({ limit: "10mb" }));

const get = (port, p) => new Promise((ok, no) => {
  http.get({ host: "127.0.0.1", port, path: p, timeout: 15000 }, r => {
    let b = ""; r.setEncoding("utf8"); r.on("data", c => b += c);
    r.on("end", () => { try { ok(JSON.parse(b)); } catch (e) { no(e); } });
  }).on("error", no).on("timeout", function () { this.destroy(new Error("timeout")); });
});

// ── the roster, live, cached for a minute ───────────────────────────────
let cache = { at: 0, data: null, refs: {} };
async function roster() {
  if (cache.data && Date.now() - cache.at < 60000) return cache;
  // Heist's own roster first (3013) — it carries every National player since
  // the post-final sync. National was ARCHIVED on 1 Dec 2026 and its API
  // stopped, so its nights come from the frozen snapshot beside its page;
  // a live 3011 is still preferred if the archive is ever reversed.
  const frozen = f => { try { return JSON.parse(fs.readFileSync(path.join(NA_FROZEN, f), "utf8")); } catch (e) { return {}; } };
  const [he, na, bo, am, ph] = await Promise.all([
    get(3013, "/state"),
    get(3011, "/state").catch(() => frozen("state.json")),
    get(3009, "/state").catch(() => ({})), get(3007, "/state").catch(() => ({})),
    get(3011, "/photos").catch(() => frozen("photos.json")),
  ]);
  const people = new Map();
  for (const st of [he.state || {}, na.state || {}])
    for (const p of st.players || []) if (!people.has(p.id)) people.set(p.id, { id: p.id, name: p.name, nights: 0, uprising: 0, last: null });
  for (const st of [na.state || {}, bo.state || {}, he.state || {}]) {
    for (const s of st.sessions || []) {
      const ids = new Set();
      for (const t of s.teams || []) { ids.add(t.p1Id); ids.add(t.p2Id); }
      for (const i of ids) {
        const r = people.get(i); if (!r) continue;
        r.nights++; if (s.date && (!r.last || s.date > r.last)) r.last = s.date;
      }
    }
  }
  const A = am.state || {};
  const guests = new Map((A.guests || []).map(g => [g.id, g.name]));
  for (const t of A.tournaments || []) for (const i of t.playerIds || []) {
    if (!people.has(i) && guests.has(i)) people.set(i, { id: i, name: guests.get(i), nights: 0, uprising: 0, last: null, walkIn: true });
    if (people.has(i)) people.get(i).uprising++;
  }
  const refs = (ph.photos) || {};
  const fold = s => (s || "").normalize("NFKD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/\b(al|el)[\s-]+/g, "al").replace(/[^a-z0-9]+/g, "") || s;
  const byName = {};
  for (const r of people.values()) (byName[fold(r.name)] = byName[fold(r.name)] || []).push(r.id);
  const data = [...people.values()].map(r => {
    const f = path.join(PUB, r.id + ".jpg");
    const has = fs.existsSync(f);
    return { ...r, now: r.uprising > 0 || (r.last || "") >= CURRENT_FROM, ref: !!refs[r.id],
      sameName: (byName[fold(r.name)] || []).length > 1,
      heist: has ? `/players/${r.id}.jpg?v=${Math.floor(fs.statSync(f).mtimeMs)}` : null };
  }).sort((a, b) => (b.now - a.now) || (b.nights + b.uprising - a.nights - a.uprising) || a.name.localeCompare(b.name));
  cache = { at: Date.now(), data, refs };
  return cache;
}

const STUDIO = process.env.STUDIO || "/var/www/headliners.urbanpadel.om/public/studio";
app.get("/api/roster", async (req, res) => {
  try {
    let players = (await roster()).data;
    // HEADLINERS has its own studio portraits; Heist keeps the painted ones. A newer upload on /photos/ still wins.
    if (/^headliners\./.test(req.headers.host || "")) players = players.map(r => {
      try { const t = fs.statSync(path.join(STUDIO, r.id + ".jpg")).mtimeMs, h = path.join(PUB, r.id + ".jpg"); if (!fs.existsSync(h) || t >= fs.statSync(h).mtimeMs) return { ...r, heist: `/studio/${r.id}.jpg?v=${Math.floor(t)}` }; } catch (e) {}
      return r;
    });
    res.set("Cache-Control", "no-store").json({ ok: true, players });
  }
  catch (e) { res.status(502).json({ ok: false, error: "roster unavailable: " + e.message }); }
});

app.get("/api/ref/:id", async (req, res) => {
  const { refs, data } = await roster();
  const url = refs[req.params.id];
  if (!url) return res.status(404).json({ ok: false, error: "no current photo" });
  const m = /^data:(image\/[a-z]+);base64,(.*)$/s.exec(url);
  if (!m) return res.status(404).end();
  const p = data.find(x => x.id === req.params.id);
  const name = (p ? p.name : req.params.id).replace(/[^\w .-]+/g, "").trim() || req.params.id;
  res.set("Content-Type", m[1]).set("Content-Disposition", `inline; filename="${name}.${m[1].split("/")[1]}"`)
    .set("Cache-Control", "no-store").send(Buffer.from(m[2], "base64"));
});

// ── the brief: one page ChatGPT can read ────────────────────────────────
// The style prompt (the SAME file the page shows) and every player still to
// do, with the link to their current photo and the exact file name to save
// the result as — a file named that way goes straight in through the page's
// batch upload. A name two players share is given as the id instead, which
// is the only file name the batch will accept for them.
const STYLE_FILE = "/var/www/heist.urbanpadel.om/public/photos/style.txt";
app.get("/api/brief", async (req, res) => {
  try {
    const { data } = await roster();
    const all = req.query.all != null;
    const todo = data.filter(p => (all || p.now) && !p.heist);
    const host = "https://heist.urbanpadel.om";
    const fname = p => (p.sameName ? p.id : p.name.replace(/[\\/:*?"<>|]+/g, "").trim()) + ".png";
    const withRef = todo.filter(p => p.ref), noRef = todo.filter(p => !p.ref);
    const style = fs.existsSync(STYLE_FILE) ? fs.readFileSync(STYLE_FILE, "utf8").trim() : "";
    const out = [
      "# MUSCAT HEIST — player portraits", "",
      "For EACH player below: open their photo link, make ONE portrait of that person following the style prompt, " +
      "and save it with the exact file name given. Do one player at a time so faces never mix. " +
      "Then upload the files at " + host + "/photos/ (Upload a batch).", "",
      "## Style prompt", "", style, "",
      `## To do — ${withRef.length} players with a photo`, "",
      ...withRef.map((p, i) => `${i + 1}. ${p.name} — photo: ${host}/api/ref/${p.id} — save as: ${fname(p)}`), "",
      `## Need a photo first — ${noRef.length} players`, "",
      "No current photo, so no likeness to work from. Ask the player for a selfie, or take one on the night.", "",
      ...noRef.map(p => `- ${p.name}`), "",
      `_${data.filter(p => p.heist).length} portraits done. ${all ? "Everyone on the roster." : "Players playing now (on a team since 1 Oct, or at an UPRISING night). Add ?all for everyone."}_`, "",
    ];
    res.set("Content-Type", "text/plain; charset=utf-8").set("Cache-Control", "no-store").send(out.join("\n"));
  } catch (e) { res.status(502).send("roster unavailable: " + e.message); }
});

// ── auth: the club's own PINs, the same token shape as every volume ─────
const hmac = d => crypto.createHmac("sha256", process.env.TOKEN_SECRET).update(d).digest("base64url");
const sign = role => { const exp = Math.floor(Date.now() / 1000) + TOKEN_TTL; return `${role}.${exp}.${hmac(role + "." + exp)}`; };
function authed(req) {
  const t = (req.get("authorization") || "").replace(/^Bearer /, "");
  const [role, exp, sig] = t.split(".");
  if (!role || !exp || !sig || +exp < Date.now() / 1000) return null;
  const want = hmac(role + "." + exp);
  if (sig.length !== want.length || !crypto.timingSafeEqual(Buffer.from(sig), Buffer.from(want))) return null;
  return ["admin", "photographer"].includes(role) ? role : null;
}
const tries = new Map();
app.post("/api/login", (req, res) => {
  const ip = req.get("x-real-ip") || req.ip;
  const n = (tries.get(ip) || []).filter(t => Date.now() - t < 10 * 60000);
  if (n.length >= 10) return res.status(429).json({ ok: false, error: "too many tries — wait ten minutes" });
  const pin = String((req.body || {}).pin || "");
  let role = null;
  if (process.env.ADMIN_PIN && pin === String(process.env.ADMIN_PIN)) role = "admin";
  else if (process.env.PHOTOGRAPHER_PIN && pin === String(process.env.PHOTOGRAPHER_PIN)) role = "photographer";
  if (!role) { n.push(Date.now()); tries.set(ip, n); return res.status(401).json({ ok: false, error: "wrong PIN" }); }
  res.json({ ok: true, role, token: sign(role) });
});

// ── upload / remove ──────────────────────────────────────────────────────
const JPEG = Buffer.from([0xff, 0xd8, 0xff]);
function jpegSize(b) {                     // width/height from the SOF marker
  let i = 2;
  while (i < b.length) {
    if (b[i] !== 0xff) return null;
    const m = b[i + 1], len = b.readUInt16BE(i + 2);
    if (m >= 0xc0 && m <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(m)) return { h: b.readUInt16BE(i + 5), w: b.readUInt16BE(i + 7) };
    i += 2 + len;
  }
  return null;
}
function keep(id, why) {
  const f = path.join(PUB, id + ".jpg");
  if (fs.existsSync(f)) fs.renameSync(f, path.join(HIST, `${id}.${Date.now()}.${why}.jpg`));
}
app.post("/api/photo/:id", async (req, res) => {
  const role = authed(req);
  if (!role) return res.status(401).json({ ok: false, error: "sign in first" });
  const { data } = await roster();
  const p = data.find(x => x.id === req.params.id);
  if (!p) return res.status(404).json({ ok: false, error: "no such player" });
  const m = /^data:image\/jpeg;base64,(.+)$/s.exec((req.body || {}).image || "");
  if (!m) return res.status(400).json({ ok: false, error: "send a JPEG data URL" });
  const buf = Buffer.from(m[1], "base64");
  if (buf.length > MAX || !buf.subarray(0, 3).equals(JPEG)) return res.status(400).json({ ok: false, error: "not a JPEG, or too large" });
  const d = jpegSize(buf);
  if (!d || d.w !== 1080 || d.h !== 1350) return res.status(400).json({ ok: false, error: `must be 1080x1350, got ${d ? d.w + "x" + d.h : "unreadable"}` });
  keep(p.id, "replaced");
  const tmp = path.join(PUB, `.${p.id}.tmp`);
  fs.writeFileSync(tmp, buf); fs.renameSync(tmp, path.join(PUB, p.id + ".jpg"));
  fs.appendFileSync(LOG, `${new Date().toISOString()}\t${role}\tput\t${p.id}\t${p.name}\t${buf.length}\n`);
  cache.at = 0;
  res.json({ ok: true, url: `/players/${p.id}.jpg?v=${Date.now()}` });
});
app.delete("/api/photo/:id", (req, res) => {
  const role = authed(req);
  if (!role) return res.status(401).json({ ok: false, error: "sign in first" });
  if (!/^[\w-]+$/.test(req.params.id)) return res.status(400).end();
  keep(req.params.id, "removed");
  fs.appendFileSync(LOG, `${new Date().toISOString()}\t${role}\tdel\t${req.params.id}\n`);
  cache.at = 0;
  res.json({ ok: true });
});

// ── champion art: the owner's picture for a night's champions (THE SCORE card) ──
// A knockout card is derived in the app from the bracket; only the champions'
// can be replaced by art. The nights come from heist-season.json (copied beside
// this file by the deploy) and the champions from the season API on 3013, so an
// upload is refused for anyone who did not win that night.
const SEASON_FILE = path.join(__dirname, "heist-season.json");
const season = () => { try { return JSON.parse(fs.readFileSync(SEASON_FILE, "utf8")); } catch (e) { return {}; } };
const nights = () => season().nights || [];
const lootFile = (no, id) => path.join(LOOT, `ep${String(no).padStart(2, "0")}-${id}.jpg`);
async function champions() {
  const st = ((await get(3013, "/state").catch(() => ({}))).state) || {};
  const byId = Object.fromEntries((st.players || []).map(p => [p.id, p.name]));
  const eps = season().episodes || [];
  const portrait = id => { const f = path.join(PUB, id + ".jpg"); return fs.existsSync(f) ? `/players/${id}.jpg?v=${Math.floor(fs.statSync(f).mtimeMs)}` : null; };
  return nights().map((date, i) => {
    const s = (st.sessions || []).find(x => x.date === date), f = s && (s.bracket || {}).final;
    const w = f && f.winner, t = w && (s.teams || []).find(x => x.id === (w === "team1" ? f.team1Id : f.team2Id));
    const l = w && (s.teams || []).find(x => x.id === (w === "team1" ? f.team2Id : f.team1Id));
    const score = w && f.score ? (w === "team1" ? `${f.score.t1}-${f.score.t2}` : `${f.score.t2}-${f.score.t1}`) : "";
    const ep = eps[i] || {};
    return { no: i + 1, date, code: ep.code || `EP.${String(i + 1).padStart(2, "0")}`, title: ep.title || "", completed: !!(s && s.completed), score,
      beat: l ? [l.p1Id, l.p2Id].map(id => byId[id] || id).join(" & ") : "",
      champions: t ? [t.p1Id, t.p2Id].map(id => ({ id, name: byId[id] || id, heist: portrait(id) })) : [] };
  });
}
// Who is OWED art: every champion of a night with a decided final and no
// picture uploaded yet, newest night first. This is the admin's to-do list —
// the page shows it at the top, the brief hands it to ChatGPT, and the
// morning-after posts print it — so nobody has to work it out from the bracket.
function lootArt() {
  const art = {};
  for (const f of fs.readdirSync(LOOT)) {
    const m = /^ep(\d\d)-([\w-]+)\.jpg$/.exec(f); if (!m) continue;
    art[`${+m[1]}/${m[2]}`] = `/loot/${f}?v=${Math.floor(fs.statSync(path.join(LOOT, f)).mtimeMs)}`;
  }
  return art;
}
const lootTodo = (ns, art) => ns.filter(n => n.champions.length).reverse()
  .flatMap(n => n.champions.filter(c => !art[`${n.no}/${c.id}`]).map(c => ({ no: n.no, code: n.code, title: n.title, date: n.date, id: c.id, name: c.name, heist: c.heist,
    partner: (n.champions.find(x => x.id !== c.id) || {}).name || "", score: n.score, beat: n.beat })));
app.get("/api/loot", async (req, res) => {
  const art = lootArt(), ns = await champions();
  const todo = lootTodo(ns, art), owed = ns.reduce((a, n) => a + n.champions.length, 0);
  res.set("Cache-Control", "no-store").json({ ok: true, art, nights: ns, todo, owed, done: owed - todo.length });
});
const CHAMP_STYLE_FILE = "/var/www/heist.urbanpadel.om/public/photos/champion-style.txt";
app.get("/api/loot/brief", async (req, res) => {
  const art = lootArt(), todo = lootTodo(await champions(), art);
  const host = "https://heist.urbanpadel.om";
  const style = fs.existsSync(CHAMP_STYLE_FILE) ? fs.readFileSync(CHAMP_STYLE_FILE, "utf8").trim() : "";
  const out = [
    "# MUSCAT HEIST — champion art (THE SCORE cards)", "",
    "Each champion below won a night. For EACH one: open their portrait link, make ONE picture of that person following the prompt, " +
    "and save it with the file name given. One person at a time so faces never mix. " +
    `Then upload each at ${host}/photos/#loot (the Upload art button under their name).`, "",
    "## Prompt", "", style, "",
    `## Waiting for art — ${todo.length}`, "",
    ...(todo.length ? todo.map((c, i) => `${i + 1}. ${c.name} — ${c.code} ${c.title}, won ${c.score ? c.score + " " : ""}with ${c.partner} — ` +
      (c.heist ? `portrait: ${host}${c.heist.split("?")[0]}` : `NO PORTRAIT YET (make their player photo first: ${host}/api/ref/${c.id})`) +
      ` — save as: ${c.code.replace(".", "")}-${c.name.replace(/[\\/:*?"<>|]+/g, "").trim()}.png`) : ["Nobody: every champion has their art."]), "",
  ];
  res.set("Content-Type", "text/markdown; charset=utf-8").set("Cache-Control", "no-store").send(out.join("\n"));
});
app.post("/api/loot/:no/:id", async (req, res) => {
  const role = authed(req);
  if (!role) return res.status(401).json({ ok: false, error: "sign in first" });
  const no = +req.params.no, night = (await champions()).find(n => n.no === no);
  if (!night) return res.status(404).json({ ok: false, error: "no such night" });
  const who = night.champions.find(c => c.id === req.params.id);
  if (!who) return res.status(400).json({ ok: false, error: "only that night's champions have a SCORE card" });
  const m = /^data:image\/jpeg;base64,(.+)$/s.exec((req.body || {}).image || "");
  if (!m) return res.status(400).json({ ok: false, error: "send a JPEG data URL" });
  const buf = Buffer.from(m[1], "base64");
  if (buf.length > MAX || !buf.subarray(0, 3).equals(JPEG)) return res.status(400).json({ ok: false, error: "not a JPEG, or too large" });
  const d = jpegSize(buf);
  if (!d || d.w !== 1080 || d.h !== 1350) return res.status(400).json({ ok: false, error: `must be 1080x1350, got ${d ? d.w + "x" + d.h : "unreadable"}` });
  const f = lootFile(no, who.id);
  if (fs.existsSync(f)) fs.renameSync(f, path.join(HIST, `loot-${path.basename(f, ".jpg")}.${Date.now()}.replaced.jpg`));
  fs.writeFileSync(f + ".tmp", buf); fs.renameSync(f + ".tmp", f);
  fs.appendFileSync(LOG, `${new Date().toISOString()}\t${role}\tloot\t${no}\t${who.id}\t${who.name}\t${buf.length}\n`);
  res.json({ ok: true, url: `/loot/${path.basename(f)}?v=${Date.now()}` });
});
app.delete("/api/loot/:no/:id", (req, res) => {
  const role = authed(req);
  if (!role) return res.status(401).json({ ok: false, error: "sign in first" });
  if (!/^\d+$/.test(req.params.no) || !/^[\w-]+$/.test(req.params.id)) return res.status(400).end();
  const f = lootFile(+req.params.no, req.params.id);
  if (fs.existsSync(f)) fs.renameSync(f, path.join(HIST, `loot-${path.basename(f, ".jpg")}.${Date.now()}.removed.jpg`));
  fs.appendFileSync(LOG, `${new Date().toISOString()}\t${role}\tloot-del\t${req.params.no}\t${req.params.id}\n`);
  res.json({ ok: true });
});

// ── line-up artwork (owner, 1 Dec 2026: "what if I wanna upload my own artwork
// for the line ups"). One picture per MATCH, keyed by its round and slot — qf1..4,
// sf1/sf2, final, or the group and its number (gA3) — never by the bracket's
// match id, which a re-seed regenerates. The app lays the pairs, the round and
// the score over it. 1080x1920 (a story), cut in the page like the photos.
const LINEUP = "/var/www/heist.urbanpadel.om/public/lineup";
fs.mkdirSync(LINEUP, { recursive: true });
const LU_KEY = /^(qf[1-4]|sf[12]|final|champions|g[A-H]\d{1,2})$/;   // champions: the pair photo for the Champions post
const luFile = (no, key) => path.join(LINEUP, `ep${String(no).padStart(2, "0")}-${key}.jpg`);
function lineupArt() {
  const art = {};
  for (const f of fs.readdirSync(LINEUP)) {
    const m = /^ep(\d\d)-([\w]+)\.jpg$/.exec(f); if (!m) continue;
    art[`${+m[1]}/${m[2]}`] = `/lineup/${f}?v=${Math.floor(fs.statSync(path.join(LINEUP, f)).mtimeMs)}`;
  }
  return art;
}
// every match of every night, numbered exactly as the app numbers them
// (heist-adapter.jsx: a group's matches in stored order, the bracket by slot)
async function lineupMatches() {
  const st = ((await get(3013, "/state").catch(() => ({}))).state) || {};
  const byId = Object.fromEntries((st.players || []).map(p => [p.id, p.name]));
  const eps = season().episodes || [];
  const pair = (s, id) => { const t = (s.teams || []).find(x => x.id === id); return t ? [t.p1Id, t.p2Id].map(p => (byId[p] || "?").split(" ")[0]).join(" & ") : "TBD"; };
  return nights().map((date, i) => {
    const s = (st.sessions || []).find(x => x.date === date) || {};
    const out = [];
    [...new Set((s.teams || []).map(t => t.group).filter(Boolean))].sort().forEach(g => {
      const ids = new Set((s.teams || []).filter(t => t.group === g).map(t => t.id));
      (s.groupMatches || []).filter(m => ids.has(m.team1Id)).forEach((m, k) =>
        out.push({ key: `g${g}${k + 1}`, label: `Group ${g} · ${k + 1}`, a: pair(s, m.team1Id), b: pair(s, m.team2Id) }));
    });
    const B = s.bracket || {};
    (B.qf || []).forEach((m, k) => out.push({ key: `qf${k + 1}`, label: `Quarter-final ${k + 1}`, a: pair(s, m.team1Id), b: pair(s, m.team2Id) }));
    (B.sf || []).forEach((m, k) => out.push({ key: `sf${k + 1}`, label: `Semi-final ${k + 1}`, a: pair(s, m.team1Id), b: pair(s, m.team2Id) }));
    if (B.final) out.push({ key: "final", label: "The final", a: pair(s, B.final.team1Id), b: pair(s, B.final.team2Id) });
    if (B.final && B.final.winner) out.push({ key: "champions", label: "Champions post · both of them", a: pair(s, B.final.winner === "team1" ? B.final.team1Id : B.final.team2Id), b: "" });
    const ep = eps[i] || {};
    return { no: i + 1, date, code: ep.code || `EP.${String(i + 1).padStart(2, "0")}`, title: ep.title || "", matches: out };
  });
}
app.get("/api/lineup", async (req, res) => {
  const art = lineupArt();
  const ns = req.query.nights === undefined ? undefined : await lineupMatches();
  res.set("Cache-Control", "no-store").json({ ok: true, art, nights: ns });
});
app.post("/api/lineup/:no/:key", async (req, res) => {
  const role = authed(req);
  if (!role) return res.status(401).json({ ok: false, error: "sign in first" });
  const no = +req.params.no, key = req.params.key;
  if (!(no >= 1 && no <= nights().length) || !LU_KEY.test(key)) return res.status(400).json({ ok: false, error: "no such night or match" });
  const m = /^data:image\/jpeg;base64,(.+)$/s.exec((req.body || {}).image || "");
  if (!m) return res.status(400).json({ ok: false, error: "send a JPEG data URL" });
  const buf = Buffer.from(m[1], "base64");
  if (buf.length > MAX || !buf.subarray(0, 3).equals(JPEG)) return res.status(400).json({ ok: false, error: "not a JPEG, or too large" });
  const d = jpegSize(buf);
  // kept whole (owner, 2 Dec 2026): 1080 wide, any height from 720 to 1920
  if (!d || d.w !== 1080 || d.h < 720 || d.h > 1920) return res.status(400).json({ ok: false, error: `must be 1080 wide and 720-1920 tall, got ${d ? d.w + "x" + d.h : "unreadable"}` });
  const f = luFile(no, key);
  if (fs.existsSync(f)) fs.renameSync(f, path.join(HIST, `lineup-${path.basename(f, ".jpg")}.${Date.now()}.replaced.jpg`));
  fs.writeFileSync(f + ".tmp", buf); fs.renameSync(f + ".tmp", f);
  fs.appendFileSync(LOG, `${new Date().toISOString()}\t${role}\tlineup\t${no}\t${key}\t${buf.length}\n`);
  res.json({ ok: true, url: `/lineup/${path.basename(f)}?v=${Date.now()}` });
});
app.delete("/api/lineup/:no/:key", (req, res) => {
  const role = authed(req);
  if (!role) return res.status(401).json({ ok: false, error: "sign in first" });
  if (!/^\d+$/.test(req.params.no) || !LU_KEY.test(req.params.key)) return res.status(400).end();
  const f = luFile(+req.params.no, req.params.key);
  if (fs.existsSync(f)) fs.renameSync(f, path.join(HIST, `lineup-${path.basename(f, ".jpg")}.${Date.now()}.removed.jpg`));
  fs.appendFileSync(LOG, `${new Date().toISOString()}\t${role}\tlineup-del\t${req.params.no}\t${req.params.key}\n`);
  res.json({ ok: true });
});

// ── what a big screen saw: the wall and the kiosk report errors and two probes
// here, so a screen that goes black on a device we cannot run (an iPhone: no
// WebKit in the build container) says why. Small, rate-limited, append-only.
const CLIENT_LOG = path.join(__dirname, "client.log");
const clientHits = new Map();
app.post("/api/client-log", (req, res) => {
  const ip = req.headers["cf-connecting-ip"] || req.ip;
  const n = (clientHits.get(ip) || []).filter(t => Date.now() - t < 10 * 60000);
  if (n.length >= 40) return res.status(429).end();
  n.push(Date.now()); clientHits.set(ip, n);
  const line = JSON.stringify(req.body || {}).slice(0, 6000).replace(/\s+/g, " ");
  try { if (!fs.existsSync(CLIENT_LOG) || fs.statSync(CLIENT_LOG).size < 5e6) fs.appendFileSync(CLIENT_LOG, `${new Date().toISOString()}\t${line}\n`); } catch (e) {}
  res.status(204).end();
});

app.listen(PORT, "127.0.0.1", () => console.log(`Muscat Heist API :${PORT}`));
