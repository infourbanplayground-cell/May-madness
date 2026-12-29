"""EP.09, THE VAULT: when everything happens, in seconds. Read by the pictures and by the words and the sound."""
FPS = 24
PLAYERS = [("AAMIR", "189"), ("HASSAN", "187"), ("ALMUNTASER", "161"), ("QUSAI", "153"), ("HAMED", "149")]      # Heist's own table after EP.08
BT = .5797; DROP = 20.62      # Mixkit 76: a beat, and where the track drops
ARR = [round(10.1 - n * BT, 3) for n in (15, 12, 9, 7, 5, 4, 3, 2, 0)]; SLIDE = [.9, .75, .6, .5, .45, .38, .38, .38]      # every bolt is home on a beat
LEAVE, LOCK = 11.2, 12.7
#        comes in, turns, goes out
KEYT = [(12.6, 13.9, 14.75), (15.0, 16.1, 16.9), (17.0, 17.65, 18.05), (18.1, 18.65, 19.0), (19.05, 19.6, 20.0), (22.9, 24.6, None)]
IN = [.95, .8, .5, .45, .45, 1.3]; GO = [.5, .45, .4, .4, .45, 0]; TURN = [52, 46, 40, 38, 36]
HUSH, BLANK, OPEN, PULL, PULLT, DOOR = 20.0, 22.9, 25.1, 25.0, 2.4, 26.4
RENDERED = int(30.0 * FPS); END = 32.5
