# read off the tracks themselves: Covert Affair is .8825 s a beat, its first big hit at 1.81 s; Undaunted is .632 s a beat with hits at 25.28, 27.81 and 30.33 s
if KN == "final": TRACK, BT, HIT, BACK, END = "Undaunted", .632, (2., 6.), 9.85, 10.4; M0 = 25.28 - 2 * BT
else: TRACK, BT, HIT, BACK, END = "Covert_Affair", .8825, (1., 3.), 5.6, 9.2; M0 = 1.81 - BT + (17.65 if KN == "semi2" else 0)
