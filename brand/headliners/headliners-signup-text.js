// THE HEADLINERS SIGN-UP POST. One function for the app's sign-up sheet (spliced over Heist's by build-headliners-app.py) and for
// ops/headliners-signup.py, so the two cannot drift. Every fact is read from the season. A night's sound is named only once it has been
// revealed (S.episodes[n].title is that night's genre from the reveal on, and "Night n" before). It never says what a 2X night is worth.
function mhSignupText(S, o) {
  const nights = S.nights || [], date = o.date || "", at = nights.indexOf(date), n = at >= 0 ? at + 1 : (o.no || 1);
  const ep = (S.episodes || [])[n - 1] || {}, sound = o.sound || (ep.title && !/^night\b|^\?/i.test(ep.title) ? ep.title : "");
  const isDouble = !!o.double || (S.doubleNights || []).includes(date), isFinal = date === S.finalsDate || n === nights.length;
  const when = date ? new Date(date + "T12:00:00").toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long" }).replace(",", "") : "";
  const clk = t => { const [h, m] = String(t).split(":").map(Number); return `${((h + 11) % 12) + 1}${m ? ":" + String(m).padStart(2, "0") : ""} ${h < 12 ? "AM" : "PM"}`; };
  const slots = o.slots && o.slots.length ? o.slots : Array(16).fill(""), wl = o.waitlist && o.waitlist.length ? o.waitlist : Array(3).fill("");
  const cap = slots.length, taken = slots.filter(x => String(x || "").trim()).length, eb = S.earlyBonus, L = [];
  L.push(`🎤 *${S.name}: NIGHT ${n} OF ${nights.length}*`);
  L.push(sound ? `🔊 The sound: *${sound}*` : "🤫 The sound is secret until the day before");
  if (isFinal) L.push(`🏁 *LAST NIGHT*${isDouble ? " · ⚡ *DOUBLE POINTS*" : ""}`); else if (isDouble) L.push("⚡ *DOUBLE POINTS*");
  L.push(`🗓️ ${when}, ${clk(S.time || "17:30")}`);
  L.push(`💳 ${S.entry} OMR per player`);
  L.push(`🏆 Win the night: ${S.voucher} OMR voucher each, and your own album cover`);
  if (eb && eb.by) L.push(`✅ Soundcheck: check in by ${clk(eb.by)}, get +${eb.points} points`);
  if (isFinal) L.push(`💰 Season prizes decided tonight: ${S.seasonPrizes.join(" / ")} OMR`);
  L.push(`🔗 https://${S.host}`);
  const top = (o.table || []).slice(0, 3);
  if (top.length) L.push("📈 The charts: " + top.map((e, i) => `${i + 1}. ${e.name.split(" ")[0]} ${e.pts}`).join("  "));
  if (taken >= cap) L.push("🚫 *FULL* · waitlist below"); else if (taken && cap - taken <= 3) L.push(`🔴 *LAST ${cap - taken} SPOT${cap - taken !== 1 ? "S" : ""}*`); else if (taken) L.push(`${taken} of ${cap} teams in`);
  L.push("", "Who's on the line-up? 👇 name + partner");
  slots.forEach((s, i) => L.push(`${i + 1}- ${String(s || "").trim()}`.trimEnd()));
  L.push("", "Waitlist");
  wl.forEach((s, i) => L.push(`${i + 1}- ${String(s || "").trim()}`.trimEnd()));
  return L.join("\n");
}
if (typeof module !== "undefined") module.exports = { mhSignupText };
