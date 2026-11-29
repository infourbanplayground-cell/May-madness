// Heist's saved state carried National's subtitle, "URBAN SOCIAL SERIES · VOL. 9"
// (copied when the volume was stood up), so the sign-up post read VOL. 9.
// Sets it to VOL. 10. Run on the server with the season API's .env sourced,
// DRY=1 first. Backup row in he_state_history and /root/heist-subtitle-backup-*.
const { Pool } = require("/opt/national-api/node_modules/pg");
const fs = require("fs");
const pool = new Pool(process.env.DATABASE_URL ? { connectionString: process.env.DATABASE_URL } : {});
const WANT = "URBAN SOCIAL SERIES · VOL. 10";
(async () => {
  const c = await pool.connect();
  try {
    await c.query("BEGIN");
    const cur = await c.query("SELECT data, version FROM he_tournament_state WHERE id = 1 FOR UPDATE");
    const before = JSON.parse(JSON.stringify(cur.rows[0].data)), version = cur.rows[0].version;
    if ((before.sessions || []).some(s => s.completed)) throw new Error("a Heist night is already completed; not touching a live season");
    console.log(`seasonSubtitle: "${before.seasonSubtitle}" -> "${WANT}"`);
    if (before.seasonSubtitle === WANT) { console.log("already right"); await c.query("ROLLBACK"); return; }
    if (process.env.DRY) { console.log(`DRY: version ${version} -> ${version + 1}`); await c.query("ROLLBACK"); return; }
    fs.writeFileSync(`/root/heist-subtitle-backup-${Date.now()}.json`, JSON.stringify(before));
    await c.query("INSERT INTO he_state_history (data, player_ct, match_ct, role) VALUES ($1,$2,$3,$4)",
      [before, (before.players || []).length, 0, "fix-subtitle"]);
    const data = { ...before, seasonSubtitle: WANT };
    await c.query("UPDATE he_tournament_state SET data = $1, version = $2, updated_at = NOW() WHERE id = 1", [data, version + 1]);
    await c.query("COMMIT");
    console.log(`written, version ${version} -> ${version + 1}`);
  } catch (e) { await c.query("ROLLBACK"); console.error(e.message); process.exit(1); }
  finally { c.release(); await pool.end(); }
})();
