# FORTS: the Ramadan 2027 season (saved with the owner, 22 Dec 2026)

NOT for January. Mockups: `ops/mock-forts.py`, this folder (their numbers are invented).
Ramadan 2027 is expected about Mon 8 Feb to Tue 9 Mar (moon sighting decides).

## Agreed with the owner
- **Pay per session, 9 OMR** (owner's call; 8 was suggested, because the match count is Heist's and Heist is 7).
- **Partner anyone from any house.** You belong to one house all season; your points go to your own house.
- **Every pair plays 3 to 6 matches**, with knockouts.

## The night (32 players, 16 pairs, 4 courts, about 3.5 hours)
1. First stage: 3 matches each. First drawn at random, then winners meet winners.
   Exactly 8 of 16 pairs finish with 2+ wins, so "win 2 of your 3 and you're through". No tie-breaks needed.
2. Quarter-finals, semi-finals, final: 7 matches, 31 in all.
- Timed: 20 minutes on one clock, 3 to change over; level at the buzzer = one last point.
  Why timed: Heist's real matches took 22 to 29 minutes each (six nights, resultAt), so untimed nights run very long.
- A win is 3 points for the player and their house, knockouts included.
- Land: a house's score is the AVERAGE points per player that night. Best house takes 3 forts, second takes 1.
  A house needs at least 4 players that night to take land. Houses have no size limit; new players go where needed.

## Proposed, not yet confirmed
- Nine nights: opening Sat 6 Feb (5:30 PM, before Ramadan); then after Taraweeh Wed 10, Sat 13, Mon 15, Wed 17,
  Sat 20, Mon 22, Wed 24, finale Fri 26 Feb with double land (UPRISING skips that Friday). Ends before the last ten nights.
- Finale: one last match for the capital between the best pairs of the two leading houses.
- Prizes, about 520: winning house a session voucher each for members with 4+ nights (cap 200 in total);
  best player per house 15 voucher (60); top three 60/40/20 on each player's best 5 nights; night's champions a
  9 voucher each (162). Vouchers valid the season AFTER Ramadan. Trophy, printed map, team photo, first choice of places.
- Paid places: money back after noon only if the place is taken by someone else.
- Four house sponsors at 200 (a guess). Sponsor-funded prizes also keep prize money out of the entry fees.

## The money (9 nights, all 32 places filled, before staff)
Entry 32 x 9 x 9 = 2,592, less prizes about 520 = **about 2,070**. The same court hours booked out at 10 OMR an hour
(owner's average): about 1,170. Break-even about 21 players a night. Sponsors would add up to 800.

## Strategy layer (mocked up 22 Dec: ft-vote, ft-powers, ft-bet, ft-reveal; `ops/mock-forts-play.py`). Proposed, not agreed
- Target vote by 5 PM, plus one piece of own land to guard. Best house takes its target + 2 next door; second takes its
  target only, and nothing if it was guarded. Only the best house breaks a guard.
- Fort powers, one use each: shield (Izki), raid (Sinaw), dhow (Sur), lookout (Khasab).
- Secret bet: one of a pair's first three matches counts double for its houses (+3 each); lose it and the extra goes to the winners' houses.
- Strategy moves LAND only: personal points and prizes come from winning matches.
- Ideas held back: truces, spies.
The plan for discussion is `plan/` here (Word and PDF, English and Arabic; `plan-docx.js`). The owner could not open the online doc.

## The month (owner, 22 Dec: "it could be a whole month thing"): SUPERSEDES the nine nights above
Land is CUMULATIVE, never resets (only the nightly house score does). Eleven nights: opening Sat 6 Feb; Wed 10, Sat 13, Mon 15;
Wed 17, Sat 20, Mon 22; Wed 24, Fri 26 Feb; Mon 1 Mar; finale Sat 6 Mar (double land + capital match). One new move a week:
vote, then powers, then bet. Last-place house sees the others' targets, votes until 5:30. Not agreed yet; the money above is for nine nights.
The files in `plan/` are format only: no prices, by the owner's instruction.

## Captains and the draft (owner, 22 Dec: "add captains and the draft to the files")
Four captains + vices, chosen by the club for turning up, not for being the best. They draft, break tied votes, play the fort cards and
name the capital-match pair; they never choose who plays a night. Draft Wed 3 Feb after the HEADLINERS final: four levels by points,
random first pick, order reverses each round, last level drawn at random, friends = two picks. Late joiners go to the smallest active house.

## THE SIMPLE RULES (owner, 2 Jan 2027: "make the rules simpler", "don't worry about that last 10"): SUPERSEDES everything above that disagrees
Proposed to the owner, not confirmed line by line:
1. Four houses, drafted, one house all month. 2. Any partner from any house; 3 matches, win 2 and you are in the knockouts.
3. Every win = 1 point for you and 1 for your house. 4. Each night 8 places a house, so points are simply added (no averages); spare places
go to anyone, who plays that night for the short house. 5. Most points takes any 3 forts on the map, empty or another house's, chosen on the spot.
6. Last night takes 6. Most forts wins. House tie = one point on court, winner takes it.
GONE: target vote, guard, fort powers, secret bet, second-place land, averages, capital match, one-new-move-a-week.
Nine nights, Wed and Sat, 6 Feb to 6 Mar (clear of UPRISING's Fridays). Map of about 18 forts, all empty at the start: free land
first, stealing after (simulated 2 Jan; if every fort is owned from night 1 the early nights hardly matter).
The Word/PDF files and the mock-ups still show the OLD rules.

### Under discussion, 2 Jan (not agreed)
- Big forts: Muscat, Sohar, Sur, Salalah = 3 points each; 14 small = 1. A night's winner takes 1 big + 2 small (last night 2 + 4). Most points on the map wins.
- Redemption: a house losing a big fort plays ONE point on court to keep it, once a night.
- Night champions 9 OMR voucher each. A win = 1 point for the player and 1 for the house (62 house points a night, a player can make 0 to 6).
- Players change: captain + 3 regulars fixed, the other 4 places a house open each night; a guest's point counts for the house played for.
- `python3 ops/forts-sim.py` (6 s). Four houses: halfway leader wins 29 to 36%, last place alive 87 to 97%, a third of players swapped mid-season changes nothing,
  losing a house's two best takes its chance from 27% to 16%. Eight houses of four: 31% of houses never win a night, 1 night in 5 tied, halfway leader 14 to 22%: advise against.

## HOUSE AGAINST HOUSE (2 Jan, latest; replaces the points, big forts, redemption and pairs-league ideas above). Proposed, the owner asked "how do we do it"
Four houses of 16. Nine nights (Wed and Sat, 6 Feb to 6 Mar), 8 of each house play. Partners are from your OWN house only and can change every night.
Three rounds: each house meets the other three, 4 matches each. More matches won = take one fort from that house; 2-2 = one point on court.
32 forts, 8 each at the start; last night every win takes 2. Most forts wins. No points, no tables.
(The owner found the pairs league with partners across houses confusing: "I don't see how that works".)
Draft Thu 4 Feb 8 PM; sign-ups 20 to 31 Jan; captains named 1 Feb, introduced at the HEADLINERS final 3 Feb.
`python3 ops/forts-house-sim.py`: halfway leader wins 55%, the lead changes hands on the last night 34%, 4 in 10 house meetings end 2-2.

## WEEKENDS, SIX TEAMS (2 Jan, newest). Owner: "6 players max", "48-64 depending on how many", "the normal social series and this on weekends"
The normal Mon/Wed series runs through Ramadan too; FORTS is its own weekend event. Proposed: five Saturdays, 6, 13, 20, 27 Feb and 6 Mar.
Six teams, 6 forts each, 8 to 11 players a team, 6 play a night (3 pairs). 3 battles a night, best of 3 matches, win 2 = take a fort, EVERY night (doubling the last night changed the leader in half of all seasons and left a team on 0 in two thirds: dropped). First place tied (1 season in 5) = one last match.
Exactly three meetings with every rival. 27 matches, about 2h40 on 4 courts. `ops/forts-six-sim.py`.
Start: first match 9:00 PM on all five Saturdays (owner, 2 Jan). 7 slots of 20 + 3 minutes on 4 courts: last buzzer 11:38 PM. Courts booked 8:45 PM to midnight.
TEAM SIZE (owner, 2 Jan): "all players need to play so 6 per team". A team is exactly 6 and all six play every night: six teams = 36 players, no bench.
One shared reserve list covers absences (a reserve plays for the team that is short). 48 sign-ups = eight teams, 36 matches, ends about 12:25 AM.

### Money for the six-team version (owner's figures, 2 Jan; never on format files or posts except the entry and the prizes)
Entry 30 for all five nights. Winners 75 each (450), second 30 each (180): 1,080 in, 450 left. Normal bookings: 65 court hours, 80% full, 10 an hour = 520.
So -70 without sponsors, +5 with one at 75, +380 with six. No sponsor: second gets 15 each = +20. Second's prize and the sponsors are proposals. Staff not counted.

### Opportunity cost analysis (2 Jan): `plan/FORTS-analysis.pdf` (OWNER ONLY: it holds the club's money), from `ops/forts-economics.py` + `ops/forts-analysis.py`
Entry 30 for the month. Best format with teams of six: EIGHT teams, 15-minute matches, 4 courts, 9:00 to 11:39 PM: +290 over bookings. Six teams at 20 minutes: -70.
Under 48 paid: six teams, 15 minutes, second 15 each (+100). Under 36: do not run it. A normal social night on Saturday would make about +260. Not confirmed by the owner yet.

### Owner, 2 Jan: "I need to maximize the revenue". A pay-per-night social at 9 beats FORTS at 30 a month (`ops/social-economics.py`): 32 players +580, 48 players with 15-minute matches +1,260 (ends 12:33 AM). FORTS eight teams at 45 a month +1,010.

### TWO SHIFTS (proposed 2 Jan): 48 players, 20-minute matches, done by 12:24 AM. Owner: 15-minute matches are too big a change; 48 with knockouts runs too late.
Early shift 24 players 9:00 to 10:52 PM, late shift 24 players 10:32 PM to 12:24 AM. 12 pairs a shift, 3 matches each, 36 matches = 9 slots on 4 courts.
Matches 1 and 2 are drawn; match 3 is by results, the two best pairs meet in it = the shift's final. Two champion pairs a night.
9 a player: 2,160 in, 360 prizes, 640 bookings = +1,160. On paper only, the order of matches in the late shift is not tested.
