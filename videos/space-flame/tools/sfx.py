"""Clean cinematic sound: soft whooshes on cuts, low hits on the key words, airy beds per place. put(sound, seconds, gain, pan)."""
from sfx_lib import *
transitions()


def igniteS(d=0.9): m = int(d * SR); tt = t_of(m); return norm(lp(noise(m, 'pink'), 900) * np.exp(-tt * 5) * np.clip(tt / 0.03, 0, 1) + bp(noise(m), 1500, 6000) * np.exp(-tt * 16) * 0.4)
def bloom(d=1.2, f=110): m = int(d * SR); tt = t_of(m); return norm(np.sin(2 * np.pi * np.cumsum(f * (1 + 0.9 * np.exp(-tt * 5))) / SR) * np.exp(-tt * 3.2) * np.clip(tt / 0.04, 0, 1) + 0.25 * np.sin(2 * np.pi * f * 4 * tt) * np.exp(-tt * 4))
def shimmer(d=2.0, seed=1):
    m = int(d * SR); x = np.zeros(m, np.float32); r = np.random.default_rng(seed)
    for k in range(9):
        i = int(r.uniform(0, d * 0.45) * SR); y = tone(d * 0.5, r.choice((1568, 1760, 2093, 2637, 3136)), dec=5, harm=((1, 1), (2, .2)), att=0.02); y = y[:m - i]; x[i:i + len(y)] += y * r.uniform(.4, 1)
    return norm(x)
def candleS(d, seed=1): m = int(d * SR); return (norm(crackle(d, 9, seed, 2500)) * 0.5 + bed(d, 90, 420, a=0.2)[:m] * 0.6) * env(m, 0.1, 0.15)
def station_hum(d): m = int(d * SR); return (hum(d, 58)[:m] * 0.35 + bed(d, 180, 1100, a=0.12)[:m] * 0.65) * env(m, 0.1, 0.15)
def beepS(f=1040, d=0.16): m = int(d * SR); tt = t_of(m); return (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(4 * np.pi * f * tt)).astype(np.float32) * env(m, 0.006, 0.03)


# rooms
for a, b in ((0, 3.35), (16.4, 38.15), (39.7, 42.0), (43.65, 46.75), (53.15, 55.2), (65.45, 68.2)): put(station_hum(b - a), a, 0.050)
for a, b, s in ((3.35, 8.6, 1), (8.6, 13.55, 2)): put(candleS(b - a, s), a, 0.10)
# s01-s02 hook: lighter click, ignition, bloom into the ball
put(click(2400, 0.08), 0.02, 0.40, 0.3); put(crackle(0.35, 300, 7, 5000), 0.04, 0.20, 0.2); put(igniteS(), 0.10, 0.50); put(whoosh(0.5, 2500, 300), 0.75, 0.10, 0.5)
put(riser(0.9, 180, 900), 1.80, 0.10); put(bloom(1.4, 98), 2.62, 0.55); put(shimmer(1.6, 3), 2.68, 0.10)
# Earth: heat pulses, rising air, inflow, stretch
for k in range(3): put(bloom(0.6, 70), 4.80 + 0.5 * k, 0.16)
for k in range(4): put(whoosh(0.7, 350, 3200), 6.50 + 0.52 * k, 0.12, -0.3 + 0.2 * k)
put(whoosh(0.9, 3500, 260), 8.70, 0.26, -0.3); put(whoosh(0.9, 3500, 260), 9.25, 0.20, 0.3); put(riser(0.9, 160, 700), 10.55, 0.12); put(igniteS(0.8), 11.35, 0.28); put(ding(1318, 1.2), 11.68, 0.05)
# soot
put(whoosh(0.9, 250, 2600), 12.60, 0.16); put(bed(2.7, 80, 420, 'brown', 0.3, 0.3), 13.60, 0.20); put(crackle(2.6, 26, 5, 3000), 13.65, 0.09)
for k in range(5): put(pops(700 + 130 * k), 13.75 + 0.42 * k, 0.07, 0.5 * (-1) ** k)
put(shimmer(1.2, 6), 15.20, 0.08)
# no up: slow turn, arrows crumble, ripples, sphere
put(drone(2.2, 65, 0.5), 16.45, 0.10); put(whoosh(1.5, 180, 1200), 16.9, 0.20); put(ding(988, 1.3), 18.16, 0.06)
put(crackle(0.5, 260, 9, 3800), 19.37, 0.22); put(thud(0.6), 19.37, 0.28)
for k in range(5): put(bloom(0.9, 82 + 8 * k), 20.45 + 0.42 * k, 0.17)
for k in range(7): put(pops(440 + 45 * k), 21.80 + 0.05 * k, 0.09, -0.6 + 0.2 * k)
put(riser(0.8, 180, 900), 23.35, 0.10); put(bloom(1.5, 98), 24.12, 0.50); put(shimmer(1.4, 4), 24.16, 0.08)
# oxygen: soft glassy blips; cooling
for k in range(14): put(tone(0.25, 900 + 190 * ((k * 5) % 7), dec=14, harm=((1, 1), (2, .25)), att=0.01), 25.1 + 0.27 * k, 0.045, 0.7 * np.sin(k * 2.3))
put(whoosh(2.4, 2200, 240), 29.10, 0.13); put(drone(2.6, 98, 0.8), 31.6, 0.07); put(bloom(1.6, 74), 32.56, 0.34); put(shimmer(2.0, 8), 32.60, 0.09)
# exhaust: murky build
put(bed(4.4, 60, 300, 'brown', 0.8, 0.5), 33.8, 0.24); put(drone(4.3, 49, 0.8), 33.85, 0.11); put(boom(1.4, 62, 34, 0.05), 37.36, 0.40)
# fan winding down
m = int(1.4 * SR); tt = t_of(m); f = 96 * np.clip(1 - tt / 1.25, 0.05, 1); fan = norm(bp(noise(m, 'pink'), 160, 2400) * (0.55 + 0.45 * np.sin(2 * np.pi * np.cumsum(f * 0.28) / SR)) * np.clip(1 - tt / 1.3, 0, 1) + 0.4 * np.sin(2 * np.pi * np.cumsum(f * 1.6) / SR).astype(np.float32) * np.clip(1 - tt / 1.3, 0, 1)); put(fan, 38.15, 0.26); put(click(700, 0.12), 39.35, 0.18)
# smother: heartbeat, last puff
for k in range(3): put(thud(0.35), 39.9 + 0.62 * k, 0.24); put(thud(0.3), 40.08 + 0.62 * k, 0.15)
put(igniteS(0.5), 41.55, 0.18); put(whoosh(0.5, 1800, 200), 41.60, 0.14)
# ISS outside: deep, wide
put(boom(2.4, 52, 28, 0.05), 42.02, 0.42); put(drone(1.7, 55, 0.3), 42.0, 0.14); put(shimmer(1.6, 2), 42.6, 0.06)
put(ding(784, 1.4), 45.98, 0.06); put(boom(1.0, 60, 36, 0.0), 46.0, 0.24)
# droplet
put(igniteS(), 46.85, 0.36); put(bloom(1.2, 110), 46.90, 0.26); put(bed(2.3, 120, 700, a=0.2), 46.9, 0.06); put(whoosh(0.5, 2800, 200), 49.62, 0.22); put(pops(240), 50.02, 0.34); put(drone(0.9, 62, 0.3), 50.0, 0.09)
# thermal view switches on
put(beepS(1240, 0.07), 50.90, 0.10); put(beepS(1660, 0.09), 51.00, 0.10); put(bed(2.2, 2500, 6000, a=0.05), 50.92, 0.018); put(hum(2.2, 87) * env(int(2.2 * SR), 0.1, 0.2), 50.92, 0.08)
for k in range(4): put(bloom(0.7, 88), 51.0 + 0.55 * k, 0.17)
put(shimmer(1.2, 5), 51.86, 0.07)
# alarm + fire
for k in range(9): put(beepS(880 if k % 2 else 698, 0.24), 55.30 + 0.42 * k, 0.060, 0.4 * (-1) ** k)
put(bed(3.7, 90, 900, a=0.1), 55.25, 0.13); put(crackle(3.7, 40, 11, 2600), 55.25, 0.15); put(igniteS(1.0), 57.42, 0.32); put(boom(1.2, 66, 34), 57.44, 0.36)
put(thud(0.35), 59.10, 0.50); put(tone(0.5, 210, dec=9), 59.10, 0.10); put(creak(0.4, 90, 4), 59.62, 0.07); put(bed(1.3, 100, 700, a=0.1), 58.95, 0.05)
put(lp(beepS(698, 0.24), 700), 59.3, 0.05); put(lp(beepS(880, 0.24), 700), 59.75, 0.05); put(boom(2.2, 48, 27, 0.0), 60.34, 0.42); put(whoosh(1.5, 1600, 120), 60.35, 0.24)
# birthday: warm bed, breath, blow, wisp
put(bed(2.1, 250, 1400, a=0.3), 62.1, 0.025); put(candleS(1.3, 4), 62.1, 0.08); put(bp(noise(int(0.5 * SR), 'pink'), 900, 4200) * env(int(0.5 * SR), 0.35, 0.1), 62.35, 0.05); put(norm(bp(noise(int(0.75 * SR), 'pink'), 350, 3200)) * env(int(0.75 * SR), 0.10, 0.45), 62.92, 0.30); put(igniteS(0.4), 63.42, 0.10)
for k, q in enumerate((523, 659, 784)): put(tone(1.4, q, dec=3.5, harm=((1, 1), (2, .3), (3, .1)), att=0.01), 64.70 + 0.07 * k, 0.06, -0.3 + 0.3 * k)
put(whoosh(1.2, 400, 2600), 64.25, 0.07)
# back to space
put(bloom(1.6, 98), 65.50, 0.40); put(shimmer(2.2, 3), 65.60, 0.09); put(bloom(1.0, 82), 66.45, 0.20); put(riser(0.8, 200, 800), 67.35, 0.07)
finish()
