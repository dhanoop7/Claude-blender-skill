"""Sound effects for this video: put(sound, seconds, gain, pan)."""
from sfx_lib import *
transitions()
put(stamp(), 0.5, 0.5); put(ding(1568, 1.4), 0.6, 0.08); put(pops(520), 2.1, 0.25); put(bed(2.0, 200, 1200, a=0.4), 4.0, 0.05)
finish()
