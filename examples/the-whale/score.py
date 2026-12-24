"""The Whale's score and its clock: four bars of Satie's first Gymnopedie (1888, public domain), arranged for our own band. No recording is used.

The times are a pianist's, not a machine's: every action in the picture starts on one of NOTES, and the sea sways once in each of BARS.
"""
from chalkshorts.sound import *

FPS, N = 8, 77                                                       # 9.625 s, and round again
SECONDS = N / FPS
NOTES = [.998, 1.806, 2.575, 3.353, 4.121, 4.859, 5.668, 6.446, 7.214, 8.042]
BARS = [.03, 2.575, 4.859, 7.214, .03 + SECONDS]
TUNE = (78, 81, 79, 78, 73, 71, 73, 74, 69)
G, D = (43, (59, 62, 66)), (38, (57, 61, 66))


def score():
    """Twice as long as the loop: what is still ringing at the end is laid over the beginning."""
    b = Band(2 * SECONDS)
    for m, t in zip(TUNE, NOTES):
        b.add(marimba(m), t, .34, .1), b.add(glock(m), t, .05, .15)
    for (root, chord), t, on in zip((G, D, G, D), BARS, (NOTES[0], NOTES[3], NOTES[6], NOTES[9])):
        b.add(pluck(root), t, .42, -.15), b.add(pluck(root + 12), t, .12, -.15)
        for n in chord:
            b.add(pluck(n), on, .10, -.05)
    return b.room(.22, .9)
