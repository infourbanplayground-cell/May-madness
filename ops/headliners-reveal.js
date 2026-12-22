// THE REVEAL. The genres are secret until the day before each night, so they
// are never in the page, in /state or in the web root ahead of time: a player
// who opens the page source must find nothing. The full tour lives in this
// folder (/opt/headliners-api/tour, outside the web root) and this script, run
// every minute by /etc/cron.d/headliners-reveal, copies out only what is due:
//   <web>/tour.js          window.HL_TOUR = [{n, genre, album}, ...revealed]
//   <web>/looks/n<N>/...   that night's stylesheet and artwork
// Due = 12:00 Muscat on the night's `reveal` date (headliners-season.json).
// It never un-reveals and writes only on a change. NOW=2027-01-10T12:00 DRY=1 previews.
const fs = require("fs"), path = require("path");
const S = JSON.parse(fs.readFileSync(path.join(__dirname, "headliners-season.json"), "utf8"));
const WEB = process.env.WEB || "/var/www/headliners.urbanpadel.om/public";
const at = process.env.NOW ? Date.parse(process.env.NOW + ":00+04:00") : Date.now();
const due = S.genres.filter(g => at >= Date.parse(`${g.reveal}T${S.revealTime || "12:00"}:00+04:00`));
// look = the stylesheet's own hash (a new URL when it changes); heads = its look.json says so
const look = n => { const d = path.join(__dirname, "looks", "n" + n), f = path.join(d, "look.css"); if (!fs.existsSync(f)) return {};
  return { look: require("crypto").createHash("sha256").update(fs.readFileSync(f)).digest("hex").slice(0, 8), ...JSON.parse(fs.readFileSync(path.join(d, "look.json"), "utf8")) }; };
// PEEK=<key>: the owner's own preview. Every night whose look is BUILT, in <web>/peek/<key>/, for /preview/?peek=<key>
if (process.env.PEEK) { const K = process.env.PEEK, L = path.join(__dirname, "looks"); if (!/^[a-f0-9]{10,}$/.test(K)) throw new Error("the key must be long and random");
  const built = S.genres.filter(g => fs.existsSync(path.join(L, "n" + g.night, "look.css"))); copyTo(K, built); process.exit(0); }
const js = `window.HL_TOUR=${JSON.stringify(due.map(g => ({ n: g.night, genre: g.genre, album: g.album, ...look(g.night) })))};\n`;
if (process.env.DRY) { process.stdout.write(js); process.exit(0); }
function copy(a, b) { fs.mkdirSync(b, { recursive: true }); for (const f of fs.readdirSync(a)) {
  const src = path.join(a, f), dst = path.join(b, f); if (fs.statSync(src).isDirectory()) { copy(src, dst); continue; }
  const body = fs.readFileSync(src);
  if (!fs.existsSync(dst) || !fs.readFileSync(dst).equals(body)) { fs.writeFileSync(dst + ".tmp", body); fs.renameSync(dst + ".tmp", dst); } } }
function copyTo(K, built) { const base = "/peek/" + K; for (const g of built) copy(path.join(__dirname, "looks", "n" + g.night), path.join(WEB, base, "n" + g.night));
  fs.writeFileSync(path.join(WEB, base, "tour.js"), `window.HL_TOUR=${JSON.stringify(built.map(g => ({ n: g.night, genre: g.genre, album: g.album, base, ...look(g.night) })))};\n`); console.log("peek:", built.map(g => g.night).join(",")); }
// the look first, then the announcement of it: a page must never be told of a look it cannot fetch
for (const g of due) { const d = path.join(__dirname, "looks", "n" + g.night); if (fs.existsSync(d)) copy(d, path.join(WEB, "looks", "n" + g.night)); }
const out = path.join(WEB, "tour.js"), was = fs.existsSync(out) ? fs.readFileSync(out, "utf8") : "";
if (was !== js) { fs.writeFileSync(out + ".tmp", js); fs.renameSync(out + ".tmp", out); console.log(new Date().toISOString(), "revealed:", due.map(g => g.night).join(",") || "none"); }
