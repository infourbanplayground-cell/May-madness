// THE MUSCAT HEIST SIGN-UP POST — MISSION STYLE (owner, 1 Dec 2026: "could
// be much better", then "a bit too long", "mission style", "just the date",
// "remove the masks", "make the payment and vouchers clearer").
//
// ONE function, used by the app's sign-up sheet (spliced in by
// build-heist-app.py in place of the inherited generateReminderText body) and
// by ops/heist-signup.py through node, so the WhatsApp post and the app's
// draft cannot drift apart. Every fact is read from the season file
// (S = heist-season.json / window.MH_SEASON). It never says what a 2X night
// is worth in points (2X skips the streak bonus).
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
  const when = date ? new Date(date + "T12:00:00").toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short" }) : "";
  const [hh, mm] = String(S.time || "17:30").split(":").map(Number);
  const clock = `${((hh + 11) % 12) + 1}:${String(mm).padStart(2, "0")} ${hh < 12 ? "AM" : "PM"}`;
  const slots = o.slots && o.slots.length ? o.slots : Array(16).fill("");
  const wl = o.waitlist && o.waitlist.length ? o.waitlist : Array(3).fill("");
  const cap = slots.length, taken = slots.filter(x => String(x || "").trim()).length;
  const L = [];

  L.push(`*NEW MISSION: ${String(ep.title).toUpperCase()}*`);
  L.push(`_${S.name} · ${ep.code} of ${String(nights.length).padStart(2, "0")}_`);
  if (isFinal) L.push(`🏁 *FINAL NIGHT*${isDouble ? " · ⚡ *DOUBLE POINTS*" : ""}`);
  else if (isDouble) L.push(`⚡ *DOUBLE POINTS*`);
  L.push(`🗓️ ${when}${when ? " · " : ""}${clock}`);
  L.push(`💳 Entry: ${S.entry} OMR per player`);
  L.push(`🏆 Win the night: ${S.voucher} OMR voucher for each winner`);
  // the +2 early bonus (16 Dec 2026), from EP.05 on
  if (date >= "2026-12-16") L.push("✅ Check in on the kiosk by 6 PM: +2 season points");
  if (isFinal) L.push(`💰 Season prizes decided tonight: ${S.seasonPrizes.join(" / ")} OMR`);
  L.push(`🃏 Make the knockout, get a card`);
  // The link, in full (https://, so WhatsApp makes it tappable and unfurls the
  // og-card), ABOVE the list where the preview renders — owner, 1 Dec: "the
  // link is missing".
  L.push(`🔗 https://${S.host || "heist.urbanpadel.om"}`);

  const top = (o.table || []).slice(0, 3);
  if (top.length) L.push("🚨 " + top.map((e, i) => `${e.name.split(" ")[0]} ${e.pts}${i ? ` (−${top[0].pts - e.pts})` : ""}`).join(" · "));

  if (taken >= cap) L.push(`🚫 *FULL* · waitlist below`);
  else if (taken && cap - taken <= 3) L.push(`🔴 *LAST ${cap - taken} SPOT${cap - taken !== 1 ? "S" : ""}*`);
  else if (taken) L.push(`🟩 ${taken} of ${cap} teams in`);

  L.push("");
  L.push(`Crew up 👇 name + partner`);
  slots.forEach((s, i) => L.push(`${i + 1}- ${String(s || "").trim()}`.trimEnd()));
  L.push("");
  L.push("⏳ Waitlist");
  wl.forEach((s, i) => L.push(`${i + 1}- ${String(s || "").trim()}`.trimEnd()));
  return L.join("\n");
}
if (typeof module !== "undefined") module.exports = { mhSignupText };
