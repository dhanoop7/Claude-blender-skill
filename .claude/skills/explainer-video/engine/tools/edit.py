"""THE EDIT: everything timed to the voiceover except the 3D itself. Used by post.py (picture) and sfx.py (sound). Seconds."""
WHT, YEL, LIM, REDH = 'white', '0xFFD21F', '0x3DFF6E', '0xFF4A3D'
END_T = 6.0
# transition into each cut: h/v = whip blur sideways/vertical, f = white flash, z = zoom punch, c = plain cut
KIND = {2.0: 'h', 4.0: 'z'}
# start, end, WORDS, colour. One to three words, key words in colour, on the spoken word
CAPS = [(0.1, 1.0, 'THIS IS', WHT), (1.0, 1.95, 'A TEST', YEL), (2.1, 3.9, 'CLOSE UP', LIM), (4.1, 5.9, 'FULL ROOM', REDH)]
# (start, end, y) moves the caption (0-1920, default 1400) off a face or the thing being shown
YPOS = [(2.0, 4.0, 1600)]
HITS = [0.5]              # impacts that get a tiny zoom kick
POPS = [(0.0, 2.0)]       # bright flat-colour shots that skip the cinematic grade
