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
const js = `window.HL_TOUR=${JSON.stringify(due.map(g => ({ n: g.night, genre: g.genre, album: g.album })))};\n`;
if (process.env.DRY) { process.stdout.write(js); process.exit(0); }
const copy = (a, b) => { fs.mkdirSync(b, { recursive: true }); for (const f of fs.readdirSync(a)) {
  const src = path.join(a, f), dst = path.join(b, f), body = fs.readFileSync(src);
  if (!fs.existsSync(dst) || !fs.readFileSync(dst).equals(body)) { fs.writeFileSync(dst + ".tmp", body); fs.renameSync(dst + ".tmp", dst); } } };
// the look first, then the announcement of it: a page must never be told of a look it cannot fetch
for (const g of due) { const d = path.join(__dirname, "looks", "n" + g.night); if (fs.existsSync(d)) copy(d, path.join(WEB, "looks", "n" + g.night)); }
const out = path.join(WEB, "tour.js"), was = fs.existsSync(out) ? fs.readFileSync(out, "utf8") : "";
if (was !== js) { fs.writeFileSync(out + ".tmp", js); fs.renameSync(out + ".tmp", out); console.log(new Date().toISOString(), "revealed:", due.map(g => g.night).join(",") || "none"); }
