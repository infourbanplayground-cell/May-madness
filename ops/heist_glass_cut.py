# The Last Glass: the cut, shared by ops/heist-glass-film.py (picture) and ops/heist-glass-finish.py (words and sound). Beats of Mixkit 76 "Epic Games", 103.5 BPM; its drop lands on wall three.
import numpy as np
BT, FPS = .57971, 30; HIT = [b * BT for b in (3, 7, 10, 13, 16, 18, 20, 22, 24)]          # the racket, then walls 1 to 8
TOUCH = 31 * BT; END = 32 * BT; DUR = END; N3D = int(round(END * FPS)); FILM = END + 9 * BT                                  # the ball touches the ninth glass; the title
