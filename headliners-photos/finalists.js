/* HEADLINERS: the finalists' phone photos (required by /opt/headliners-art/api.js, port 3015).
 *   GET  /api/finalists       each night whose final is drawn: its four players, photo in? portrait made?
 *   POST /api/raw/:id {image, ok:true}   Bearer token; ok = "18 or over, and said yes"
 * The photos are PRIVATE: /opt/headliners-art/raw, never under the web root, no route returns one.
 * ops/headliners-finalists.py collects them over ssh. A replaced photo goes to history/. */
const fs = require("fs"), path = require("path");
module.exports = (app, { get, authed, jpegSize, LOOT, HIST, LOG }) => {
  const RAW = path.join(__dirname, "raw"); fs.mkdirSync(RAW, { recursive: true, mode: 0o700 });
  const file = id => path.join(RAW, id + ".jpg"), at = f => fs.existsSync(f) ? Math.floor(fs.statSync(f).mtimeMs) : 0;
  const nights = () => JSON.parse(fs.readFileSync(path.join(__dirname, "season.json"), "utf8")).nights;
  async function finals() {
    const st = (await get(3014, "/state")).state || {}, name = Object.fromEntries((st.players || []).map(p => [p.id, p.name]));
    return nights().map((date, i) => {
      const s = (st.sessions || []).find(x => x.date === date), f = s && (s.bracket || {}).final, team = id => ((s || {}).teams || []).find(t => t.id === id);
      const a = f && team(f.team1Id), b = f && team(f.team2Id); if (!a || !b) return null;
      const side = (t, k) => [t.p1Id, t.p2Id].map(id => ({ id, name: name[id] || id, won: f.winner ? f.winner === k : null, photo: at(file(id)),
        art: (v => v ? `/loot/ep${String(i + 1).padStart(2, "0")}-${id}.jpg?v=${v}` : null)(at(path.join(LOOT, `ep${String(i + 1).padStart(2, "0")}-${id}.jpg`))) }));
      return { no: i + 1, date, decided: !!f.winner, players: [...side(a, "team1"), ...side(b, "team2")].sort((x, y) => !!y.won - !!x.won) };
    }).filter(Boolean).reverse();
  }
  app.get("/api/finalists", async (req, res) => {
    try { res.set("Cache-Control", "no-store").json({ ok: true, nights: await finals() }); } catch (e) { res.status(503).json({ ok: false, error: "the season could not be read" }); }
  });
  app.post("/api/raw/:id", async (req, res) => {
    const role = authed(req), no = (c, error) => res.status(c).json({ ok: false, error });
    if (!role) return no(401, "sign in first");
    let all; try { all = await finals(); } catch (e) { return no(503, "the season could not be read"); }
    const p = all.flatMap(n => n.players).find(x => x.id === req.params.id);
    if (!p) return no(400, "only a night's finalists");
    if ((req.body || {}).ok !== true) return no(400, "tick that they said yes and are 18 or over");
    const m = /^data:image\/jpeg;base64,([A-Za-z0-9+/=]+)$/.exec(req.body.image || ""); if (!m) return no(400, "send a JPEG");
    const buf = Buffer.from(m[1], "base64"); let d = null; try { d = jpegSize(buf); } catch (e) {}
    if (buf.length > 6 * 1024 * 1024 || buf[0] !== 0xff || !d) return no(400, "not a JPEG, or too large");
    if (Math.min(d.w, d.h) < 700) return no(400, `too small (${d.w}x${d.h}): take it with the phone's camera`);
    const f = file(p.id); if (fs.existsSync(f)) fs.renameSync(f, path.join(HIST, `raw-${p.id}.${Date.now()}.replaced.jpg`));
    fs.writeFileSync(f + ".tmp", buf, { mode: 0o600 }); fs.renameSync(f + ".tmp", f);
    fs.appendFileSync(LOG, `${new Date().toISOString()}\t${role}\traw\t${p.id}\t${buf.length}\tok18\n`);
    res.json({ ok: true });
  });
};
