// THE MUSCAT HEIST SIGN-UP POST (owner, 1 Dec 2026: "sign up list could be
// much better"). ONE function, used by the app's sign-up sheet (spliced in by
// build-heist-app.py in place of the inherited generateReminderText body) and
// by ops/heist-signup.py through node, so the WhatsApp post and the app's
// draft cannot drift apart.
//
// Every fact is read from the season file (S = heist-season.json /
// window.MH_SEASON): the episode, the date and time, the venue, the entry,
// the voucher, the derived pot, the doubles, the first rank card. It never
// says what a 2X night is worth in points (2X skips the streak bonus).
//
//   S  the season
//   o  { date, double, slots[], waitlist[], table:[{name, pts}], played:[dates] }
function mhSignupText(S, o) {
  const nights = S.nights || [];
  const date = o.date || "";
  const at = nights.indexOf(date);
  const n = at >= 0 ? at + 1 : (o.no || 1);
  const ep = (S.episodes || [])[n - 1] || { code: "EP." + String(n).padStart(2, "0"), title: "" };
  const isDouble = !!o.double || (S.doubleNights || []).includes(date);
  const isFinal = date === S.finalsDate || n === nights.length;
  const played = new Set(o.played || []);
  const when = date ? new Date(date + "T12:00:00").toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short" }) : "";
  const [hh, mm] = String(S.time || "17:30").split(":").map(Number);
  const clock = `${((hh + 11) % 12) + 1}:${String(mm).padStart(2, "0")} ${hh < 12 ? "AM" : "PM"}`;
  const pot = S.voucher * 2 * S.sessions + S.seasonPrizes.reduce((a, b) => a + b, 0);
  const strip = nights.map(x => x === date ? "🎯" : played.has(x) ? "🟧" : (S.doubleNights || []).includes(x) ? "🩷" : "⬛").join("");
  const left = Math.max(0, nights.length - n);
  const dblLeft = nights.slice(n).filter(x => (S.doubleNights || []).includes(x)).length;
  const slots = o.slots && o.slots.length ? o.slots : Array(16).fill("");
  const wl = o.waitlist && o.waitlist.length ? o.waitlist : Array(3).fill("");
  const cap = slots.length;
  const taken = slots.filter(x => String(x || "").trim()).length;
  const first = (S.milestones || [])[0];
  const RULE = "━━━━━━━━━━━━━━";
  const L = [];

  L.push(`🎭 *${S.name.toUpperCase()}* — *${ep.code} · ${String(ep.title).toUpperCase()}*`);
  L.push(`_Urban Social Series · ${S.volumeLabel.replace("VOL.", "Vol.")} · night ${n} of ${nights.length}_`);
  L.push(strip);
  L.push("");
  if (isFinal) L.push("🏁 *THE FINAL NIGHT* 🏁");
  if (isDouble) L.push("⚡ *DOUBLE POINTS NIGHT* ⚡");
  if (isFinal || isDouble) L.push("");
  L.push(`🗓️ *${when}${when ? " · " : ""}${clock}*`);
  L.push(`📍 ${S.venue}`);
  L.push(`💳 ${S.entry} OMR entry`);
  L.push(RULE);
  L.push(`🏆 Win the night → ${S.voucher} OMR voucher each`);
  L.push(`🃏 Reach the knockout → you're dealt a loot card`);
  if (first) L.push(`🔓 Bank points → rank cards (${first.name} at ${first.need})`);
  if (isFinal) L.push(`💰 Season prizes decided tonight: *${S.seasonPrizes.join(" / ")} OMR*`);
  else L.push(`💰 Season pot ${pot} OMR · top three ${S.seasonPrizes.join(" / ")}`);
  if (!isFinal && left) L.push(`📊 ${left} night${left !== 1 ? "s" : ""} left after this one${dblLeft === 1 ? " · the last one pays double" : dblLeft ? ` · the last ${dblLeft} pay double` : ""}`);
  L.push(RULE);

  const top = (o.table || []).slice(0, 5);
  if (top.length) {
    const medal = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣"];
    L.push("");
    L.push(`*🚨 MOST WANTED ${isFinal ? "— going into the final" : "right now"}*`);
    top.forEach((e, i) => L.push(`${medal[i]} ${e.name} — ${e.pts} pts${i ? `  _(−${top[0].pts - e.pts})_` : ""}`));
    if (top.length > 1) {
      const g = top[0].pts - top[1].pts;
      L.push(`🔥 ${g} point${g !== 1 ? "s" : ""} between 1st and 2nd${isDouble ? " — and tonight pays double" : ""}`);
    }
  } else if (n === 1) {
    L.push("");
    L.push("🆕 Everyone starts at zero. Night one sets the table.");
  }

  L.push("");
  if (taken >= cap) L.push(`🚫 *FULL* — ${cap} of ${cap} teams. Waitlist below 👇`);
  else if (cap - taken <= 3 && taken) L.push(`🔴 *LAST ${cap - taken} SPOT${cap - taken !== 1 ? "S" : ""}* — ${taken} of ${cap} teams in`);
  else if (taken) L.push(`🟩 ${taken} of ${cap} teams in · ${cap - taken} spots left`);
  L.push(`👥 *Name + partner* 👇`);
  L.push("");
  slots.forEach((s, i) => L.push(`${i + 1}- ${String(s || "").trim()}`.trimEnd()));
  L.push("");
  L.push("⏳ *Waitlist*");
  wl.forEach((s, i) => L.push(`${i + 1}- ${String(s || "").trim()}`.trimEnd()));
  L.push("");
  L.push(`⚠️ ${cap} teams · first come, first served`);
  L.push(`🔗 Your card & rank: https://${S.host}`);
  L.push(`_Now loading Muscat._ 🎭`);
  return L.join("\n");
}
if (typeof module !== "undefined") module.exports = { mhSignupText };
