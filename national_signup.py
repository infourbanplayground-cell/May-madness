# -*- coding: utf-8 -*-
"""THE SIGN-UP POST SAID "Sun 29 Nov", NO 2X AND NO FINAL (owner, 29 Nov 2026:
"why is the list so bland — no double points or final round").

  - The draft post defaulted its date to TOMORROW. Drafted on Sat 28 for the
    Mon 30 final, it printed Sun 29 — and 2X is keyed to the date, so the
    double night lost its 2X with it. It now opens on the next night of the
    schedule (SEASON_NIGHTS[n-1]); tomorrow is only the fallback.
  - "+ New session" defaulted to today in UTC and set 2X by a session-number
    threshold. It now opens on the scheduled night and takes 2X from
    DOUBLE_NIGHTS, following the date until the organiser touches the toggle.
  - The post never knew it was the last night: it printed "1 session left" on
    the final itself. It now says FINAL ROUND, carries the double, the season
    prizes and the gaps at the top — never what a 2X night is worth.

Spliced by build-national-app.py (Heist inherits it through national-index).
"""


def _once(s, a, b, what):
    assert s.count(a) == 1, f"signup fix '{what}': anchor found {s.count(a)} times"
    return s.replace(a, b)


DRAFT_OLD = """  const [date, setDate] = useState(() => {
    const d = new Date(); d.setDate(d.getDate() + 1);
    return [d.getFullYear(), String(d.getMonth()+1).padStart(2,"0"), String(d.getDate()).padStart(2,"0")].join("-");
  });"""
DRAFT_NEW = """  const [date, setDate] = useState(() => {
    // the next night ON THE SCHEDULE, not tomorrow: drafted on Sat 28 for the
    // Mon 30 final, "tomorrow" printed Sun 29 and lost the night's 2X with it
    // the first scheduled night not yet PLAYED: a volume whose nights were
    // created ahead (Heist seeds all nine) has no "next session to add"
    const played = new Set((state.sessions || []).filter(x => x.completed).map(x => x.date));
    const due = SEASON_NIGHTS.find(x => !played.has(x));
    if (due) return due;
    const d = new Date(); d.setDate(d.getDate() + 1);
    return [d.getFullYear(), String(d.getMonth()+1).padStart(2,"0"), String(d.getDate()).padStart(2,"0")].join("-");
  });"""

CREATE_OLD = """  const [d, setD] = useState(new Date().toISOString().slice(0, 10));
  const [doublePoints, setDoublePoints] = useState(sessionNo >= DOUBLE_FROM_SESSION);"""
CREATE_NEW = """  // the scheduled night for this session number; today (LOCAL, not UTC) only
  // past the end of the schedule. 2X follows the date from DOUBLE_NIGHTS until
  // the organiser touches the toggle.
  const [d, setD] = useState(() => {
    if (SEASON_NIGHTS[count]) return SEASON_NIGHTS[count];
    const t = new Date();
    return [t.getFullYear(), String(t.getMonth()+1).padStart(2,"0"), String(t.getDate()).padStart(2,"0")].join("-");
  });
  const [doublePoints, setDoublePoints0] = useState(() => DOUBLE_NIGHTS.includes(SEASON_NIGHTS[count] || ""));
  const touched2x = React.useRef(false);
  const setDoublePoints = v => { touched2x.current = true; setDoublePoints0(v); };
  React.useEffect(() => { if (!touched2x.current) setDoublePoints0(DOUBLE_NIGHTS.includes(d)); }, [d]);"""

REMINDER = r'''function generateReminderText(session, state, leaderboard) {
  const slots = session.signupSlots || Array(16).fill("");
  const waitlist = session.signupWaitlist || Array(3).fill("");
  const dateStr = session.date
    ? new Date(session.date + "T12:00:00").toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short" })
    : "";
  const seriesName = state.seasonName || "56 NATIONAL SERIES";
  const vol = state.seasonSubtitle?.match(/VOL\.\s*\d+/i)?.[0] || "Vol. 9";
  // which night THIS is: its place on the schedule by date; failing that,
  // its place among the saved nights, or the next one for an unsaved draft
  const all = state.sessions || [];
  const onSched = SEASON_NIGHTS.indexOf(session.date);
  const at = session.id ? all.findIndex(x => x.id === session.id) : -1;
  const no = onSched >= 0 ? onSched + 1 : at >= 0 ? at + 1 : all.length + 1;
  const isFinal = session.date === FINALS_DATE || no >= SESSIONS_TOTAL;
  const isDouble = !!session.doublePoints || DOUBLE_NIGHTS.includes(session.date);
  const after = Math.max(0, SESSIONS_TOTAL - no);
  const top5 = [...(leaderboard || [])].filter(e => e.stats.groupPlayed > 0 || e.stats.qfReached > 0).slice(0, 5);
  const rankEmoji = ["🥇","🥈","🥉","4️⃣","5️⃣"];

  let text = "";
  if (isFinal) {
    text += `🏁🏁 *FINAL ROUND* 🏁🏁\n`;
    text += `*${seriesName} · Night ${no} of ${SESSIONS_TOTAL}*\n`;
  } else {
    text += `🔥 *${seriesName} · Night ${no} of ${SESSIONS_TOTAL}* 🔥\n`;
  }
  text += `_Urban Social Series · ${vol}_\n\n`;
  if (isDouble) text += `⚡⚡ *DOUBLE POINTS NIGHT* ⚡⚡\n\n`;
  text += `🗓️ ${dateStr ? dateStr + " · " : ""}5:30 PM\n`;
  text += `📍 Urban Playground\n`;
  text += `💸 7 OMR\n\n`;
  text += `🏆 Win the night = 14 OMR voucher each\n`;
  if (isFinal) {
    text += `💰 Season prizes on the line: *${SEASON_PRIZES.join(" / ")} OMR*\n`;
    text += `👑 The champion is crowned *on the night*\n`;
  } else {
    const dl = SEASON_NIGHTS.slice(no).filter(x => DOUBLE_NIGHTS.includes(x)).length;
    text += `📊 ${after} night${after !== 1 ? "s" : ""} left after this one${dl ? ` · ${dl} of them double` : ""}\n`;
  }
  if (top5.length > 0) {
    text += `\n*📈 ${isFinal ? "Going into the final" : "The table right now"}:*\n`;
    top5.forEach((e, i) => {
      const gap = i === 0 ? "" : `  _(−${top5[0].totalPts - e.totalPts})_`;
      text += `${rankEmoji[i]} ${e.player.name} — ${e.totalPts} pts${gap}\n`;
    });
    if (top5.length > 1) {
      const g = top5[0].totalPts - top5[1].totalPts;
      text += isDouble
        ? `\n🔥 ${g} point${g !== 1 ? "s" : ""} at the top — and the night pays double\n`
        : `\n🔥 ${g} point${g !== 1 ? "s" : ""} between 1st and 2nd\n`;
    }
  }
  text += `\n🎾 Full table & your own rank: https://national.urbanpadel.om\n`;
  text += `\nDrop name + partner below 👇\n\n`;
  slots.forEach((s, i) => { text += `${i + 1}- ${s}\n`; });
  text += `\n⏳ Waitlist\n`;
  waitlist.forEach((s, i) => { text += `${i + 1}- ${s}\n`; });
  text += `\n⚠️ *16 teams max* · first come, first served\n`;
  text += `💥 *One flag. One court.* 👑`;
  return text;
}
'''


def signup_fixes(s, report):
    s = _once(s, DRAFT_OLD, DRAFT_NEW, "draft date")
    s = _once(s, CREATE_OLD, CREATE_NEW, "new session date + 2X")
    a0 = s.index("function generateReminderText(session, state, leaderboard) {")
    a1 = s.index("\nfunction generateSessionShareText(", a0)
    s = s[:a0] + REMINDER + s[a1:]
    report("signup: draft + new-session date from the schedule, 2X by date, FINAL ROUND post")
    return s
