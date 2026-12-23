
# ================================================================ lustig edit
def click(f=1800, d=0.1): m = int(d * SR); return tone(d, f, dec=50) + bp(noise(m), 2000, 9000)[:len(tone(d, f, dec=50))] * env(m, 0.001, d * 0.8)
def thud(d=0.5): return boom(d, 120, 48, click=0.5)
def stamp(): m = int(0.5 * SR); tt = t_of(m); return norm(boom(0.5, 150, 55, click=0.9) + lp(noise(m), 900) * np.exp(-tt * 30) * 1.2)
def ding(f=1318, d=1.6): return tone(d, f, dec=3.0, harm=((1, 1), (2.0, 0.45), (3.01, 0.2), (4.2, 0.1)))
def pops(f=520): m = int(0.11 * SR); tt = t_of(m); return (np.sin(2 * np.pi * np.cumsum(f * (1 + 2.2 * tt / 0.11)) / SR) * np.exp(-tt * 30)).astype(np.float32)
def paper(d=0.35, seed=4): m = int(d * SR); return norm(crackle(d, 260, seed, 4200) + bp(noise(m), 1800, 8000) * env(m, d * 0.3, d * 0.5) * 0.35)
def coin(k=0): return tone(0.5, (2637, 3136, 3520, 2960)[k % 4], dec=9, harm=((1, 1), (1.51, 0.6), (2.76, 0.4)))
def metalhit(f=420, d=1.2): return tone(d, f, dec=4, harm=((1, 1), (1.47, .7), (2.09, .6), (2.83, .45), (4.1, .3)))
def kaching(t0, g=0.2):
    put(click(2600, 0.08), t0, g); put(ding(2093, 1.4), t0 + 0.05, g * 0.55); put(ding(2637, 1.4), t0 + 0.11, g * 0.6)
    for k in range(5): put(coin(k), t0 + 0.12 + 0.05 * k, g * 0.25, pan=-0.3 + 0.15 * k)


def step(t0, g=0.2, pan=0): m = int(0.14 * SR); put(lp(noise(m), 1400) * env(m, 0.003, 0.12) + tone(0.14, 150, dec=30) * 0.8, t0, g, pan)
def bed(d, lo, hi, color='pink', a=0.15, r=0.2): m = int(d * SR); return norm(bp(noise(m, color), lo, hi)) * env(m, a, r)
def drone(d, f, a=0.4): m = int(d * SR); tt = t_of(m); return (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.5 * tt) + 0.25 * np.sin(2 * np.pi * f * 2.003 * tt)).astype(np.float32) * env(m, a, 0.4)
def pizz(f, t0, g=0.1, pan=0): put(tone(0.45, f, dec=11, harm=((1, 1), (2, 0.55), (3, 0.28), (4, 0.12))), t0, g, pan)


CUTS = dict(zip([2.25, 4.55, 7.0, 9.35, 11.15, 14.7, 16.55, 18.1, 20.15, 22.95, 26.9, 28.85, 33.5, 36.0, 39.95, 44.05, 46.15, 47.85, 49.45, 54.0, 56.05, 58.65, 59.7, 64.95, 67.0, 71.65, 72.95, 74.35, 78.5],
                'h f h h v z f v h z c h h z c f h z c f h z c h h f v c f'.split()))
for i, (c, k) in enumerate(CUTS.items()):
    if k in 'hv': put(whoosh(0.40, 350, 5500 if i % 2 else 4200), c - 0.23, 0.34, pan=-0.25 if i % 2 else 0.25)
    if k == 'z': put(whoosh(0.5, 200, 3000), c - 0.36, 0.34); put(boom(0.7, 80, 40, click=0.1), c, 0.22)
    if k == 'f': put(whoosh(0.35, 600, 7000), c - 0.26, 0.28); put(thud(0.6), c, 0.25)

# sneaky pizzicato motif under the planning scenes (A minor, very light)
A_ = 220.0; seq = [0, 7, 3, 7, 0, 8, 7, 3]
for a, b, st in ((7.0, 16.4, 0.36), (16.6, 28.8, 0.36), (36.0, 43.9, 0.36), (60.0, 64.8, 0.48)):
    k = 0
    while a + k * st < b: pizz(A_ * 2 ** (seq[k % 8] / 12) * (0.5 if k % 4 == 0 else 1), a + k * st, 0.050, pan=0.25 * (-1) ** k); k += 1

# s01-s03 hook
put(pops(300), 0.02, 0.35); put(whoosh(0.35, 300, 3000), 0.0, 0.25)
for i in range(4): put(pops(480 + 90 * i), 0.12 + 0.07 * i, 0.28, pan=-0.3 + 0.2 * i)
put(ding(1568, 1.4), 0.38, 0.07)
for k in range(8): put(tick(1500), 0.4 + k * 0.23, 0.035)
put(whoosh(0.5, 2500, 250), 2.55, 0.30); put(thud(1.4), 2.95, 0.60); put(metalhit(130, 1.8), 2.95, 0.20); put(bed(2.3, 250, 1500), 2.25, 0.05)
for k in range(3): put(creak(0.35, 130 + 20 * k, seed=k), 3.2 + 0.4 * k, 0.05, pan=0.2)
put(stamp(), 4.72, 0.35); kaching(4.80, 0.14); put(whoosh(0.45, 500, 6000), 5.80, 0.30); put(ding(2093, 1.2), 6.28, 0.13); put(pops(700), 6.30, 0.25); put(crackle(0.5, 200, 3, 6000), 6.32, 0.12)
# s04 file
put(paper(0.35), 7.02, 0.28); put(click(900, 0.12), 7.30, 0.16); put(stamp(), 8.66, 0.6); put(boom(1.2, 55, 30, click=0), 8.66, 0.22)
# s05 cafe + newspaper
put(bed(1.8, 300, 1800, a=0.2), 9.35, 0.045); put(paper(0.5, 7), 9.5, 0.22); put(paper(0.3, 8), 10.5, 0.14); put(tone(0.5, 3300, dec=8), 9.9, 0.03, pan=0.5)
# s06 rust + money
put(creak(1.2, 90, seed=5), 11.25, 0.22); put(crackle(2.2, 130, 12, 3500), 11.35, 0.20); put(metalhit(95, 2.2), 11.2, 0.14); put(drone(3.5, 55), 11.15, 0.07)
for k in range(16): put(bp(noise(int(0.09 * SR)), 2000, 7000) * env(int(0.09 * SR), 0.02, 0.06), 12.45 + 0.13 * k, 0.07, pan=0.6 * np.sin(k * 2))
for k in range(9): put(coin(k), 13.05 + 0.13 * k, 0.04, pan=0.5 * np.sin(k))
# s07 idea
put(paper(0.45, 9), 14.8, 0.20); put(pops(600), 15.50, 0.25); put(click(2400, 0.06), 15.62, 0.22); put(ding(1760, 1.6), 15.64, 0.16); put(ding(2217, 1.6), 15.72, 0.10); put(bed(0.8, 3000, 9000), 15.62, 0.02)
# s08 forgery
put(paper(0.35, 10), 16.6, 0.20); put(crackle(0.5, 90, 4, 5000), 16.75, 0.08); put(stamp(), 17.35, 0.75); put(boom(1.0, 60, 32, click=0), 17.35, 0.25)
# s09 walk + s10 room
for k in range(5): step(18.3 + 0.46 * k, 0.26, pan=0.15 * (-1) ** k)
put(ding(1046, 1.2), 18.35, 0.05); put(bed(6.7, 200, 1200, a=0.4), 20.15, 0.045)
for k in range(5): put(tone(0.5, 2800 + 250 * k, dec=8), 20.5 + 0.47 * k, 0.025, pan=-0.5 + 0.25 * k)
# s11 secret + collapse
put(drone(2.9, 73.4, 0.6), 22.95, 0.10); put(riser(1.3, 160, 900) * 0.7, 24.5, 0.12); put(creak(0.45, 110, seed=8), 25.45, 0.25); put(boom(1.8, 70, 30, click=0.6), 25.82, 0.50)
rg = np.random.default_rng(5)
for k in range(38): put(metalhit(rg.uniform(380, 1700), 0.4), 25.82 + 0.75 * rg.random() ** 0.8, rg.uniform(0.04, 0.12), pan=rg.uniform(-0.6, 0.6))
put(pops(420), 26.30, 0.25)
# s12 hush
put(bed(1.95, 80, 400, 'brown'), 26.9, 0.06); put(bp(noise(int(0.7 * SR)), 2500, 8000) * env(int(0.7 * SR), 0.12, 0.45), 27.35, 0.10)
for t0 in (27.0, 27.75, 28.5): put(lp(boom(0.3, 70, 45, click=0), 200), t0, 0.20); put(lp(boom(0.3, 60, 40, click=0), 200), t0 + 0.2, 0.14)
# s13 spotlight + crown
for t0, p in ((28.9, -0.5), (29.2, -0.2), (29.47, 0.5), (29.8, 0.0)): put(click(700, 0.12), t0, 0.22 if p else 0.34, pan=p)
put(boom(1.0, 70, 36, click=0.2), 29.8, 0.32); put(riser(1.4, 300, 1100) * 0.5, 30.9, 0.06); put(whoosh(0.35, 3000, 500), 32.2, 0.15); put(metalhit(1250, 0.9), 32.57, 0.20); put(metalhit(1500, 0.6), 32.78, 0.08)
for k in range(5): put(ding(1318 * 2 ** ((0, 4, 7, 12, 16)[k] / 12), 1.0), 32.62 + 0.06 * k, 0.045)
# s14 wife
put(bed(2.5, 150, 900), 33.5, 0.03)
for k, t0 in enumerate((34.88, 35.04, 35.20)): put(pops(330 - 40 * k), t0, 0.30, pan=-0.3 + 0.3 * k)
put(tone(0.7, 233, dec=4) + tone(0.7, 247, dec=4) * 0.8, 35.2, 0.08)
# s15 bribe
put(bed(3.9, 150, 700), 36.0, 0.03); put(riser(1.6, 180, 700) * 0.5, 37.0, 0.07); put(whoosh(0.5, 300, 2000), 38.4, 0.18); put(boom(1.4, 58, 30, click=0.1), 38.98, 0.30)
for k in range(5): put(bp(noise(int(0.06 * SR)), 1500, 5000) * env(int(0.06 * SR), 0.02, 0.03), 39.1 + 0.15 * k, 0.07)
# s16 thought
for k in range(3): put(pops(380 + 110 * k), 40.07 + 0.12 * k, 0.24)
put(whoosh(0.4, 200, 1800), 40.35, 0.16); put(whoosh(0.5, 500, 4000), 41.35, 0.14); put(ding(1568, 1.3), 41.52, 0.11); put(stamp(), 43.37, 0.60); put(ding(2093, 1.0), 43.42, 0.12)
# s17 payment
put(thud(0.7), 44.47, 0.50); put(paper(0.25, 14), 44.48, 0.20)
for k in range(27): put(boom(0.16, 150, 70, click=0.8), 45.62 + 0.021 * k, 0.13, pan=0.5 * np.sin(k * 1.7))
put(boom(1.2, 60, 30, click=0.2), 46.0, 0.30); kaching(45.95, 0.22)
# s18 train
for k in range(13): m = int(0.11 * SR); put(bp(noise(m), 300, 3200) * env(m, 0.01, 0.09), 46.2 + 0.125 * k, 0.17 if k % 4 == 0 else 0.10)
wm = int(0.75 * SR); wt = t_of(wm); wh = sum(np.sin(2 * np.pi * f * wt) for f in (740, 880, 1109)).astype(np.float32) / 3 + bp(noise(wm), 1500, 5000) * 0.25; put(wh * env(wm, 0.05, 0.2), 46.75, 0.07, pan=0.2)
# s19 case
put(click(1600, 0.08), 47.88, 0.28); put(click(1900, 0.08), 47.95, 0.28); put(creak(0.25, 220, seed=3), 48.0, 0.10); put(whoosh(0.5, 400, 6000), 48.1, 0.28); kaching(48.22, 0.24)
for k in range(5): put(ding(1046 * 2 ** ((0, 4, 7, 12, 16)[k] / 12), 1.2), 48.2 + 0.05 * k, 0.05)
# s20 shame: rain, clock, sad low notes
rn = bed(4.55, 900, 7000, a=0.5, r=0.3); put(rn, 49.45, 0.07); put(crackle(4.4, 60, 21, 3500), 49.5, 0.04)
for k in range(8): put(tick(1900 if k % 2 else 2300), 49.75 + 0.5 * k, 0.07, pan=0.3)
for f, t0 in ((220, 50.2), (207.65, 51.3), (174.6, 52.3)): put(tone(1.6, f, dec=1.8, harm=((1, 1), (2, 0.3), (3, 0.1))), t0, 0.08)
# s21 again
for k in range(4): step(54.15 + 0.45 * k, 0.22, pan=0.12 * (-1) ** k)
put(whoosh(0.35, 3000, 250), 54.85, 0.26); put(thud(1.2), 55.15, 0.50); put(ding(2093, 1.2), 55.2, 0.10)
# s22 phone + siren
for k in range(2): m = int(0.5 * SR); tt = t_of(m); put((tone(0.5, 1900, dec=1) + tone(0.5, 2350, dec=1)) * (np.sin(2 * np.pi * 22 * tt) > 0).astype(np.float32) * env(m, 0.005, 0.1), 56.08 + 0.55 * k, 0.07)
put(click(1200, 0.1), 56.95, 0.22); m = int(1.6 * SR); tt = t_of(m); f = 620 + 240 * np.sin(2 * np.pi * 1.1 * tt - 1.5); put(lp((np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)).astype(np.float32), 2500) * env(m, 0.15, 0.3), 57.12, 0.10)
# s23 vanish
put(boom(0.9, 90, 36, click=0.7), 58.99, 0.50); put(bed(0.8, 600, 6000, a=0.01, r=0.7), 58.99, 0.25); put(lp(boom(0.2, 170, 90, click=0.5), 1500), 59.62, 0.16)
# s24 Capone
put(drone(5.2, 49, 0.8), 59.7, 0.16); put(crackle(5.0, 22, 31, 4000), 59.8, 0.05)
for t0 in (60.2, 61.2, 62.2): put(lp(boom(0.3, 62, 42, click=0), 180), t0, 0.22); put(lp(boom(0.3, 55, 40, click=0), 180), t0 + 0.22, 0.15)
put(riser(0.9, 120, 600) * 0.7, 62.15, 0.12); put(boom(2.2, 58, 27, click=0.3), 63.05, 0.50); put(metalhit(98, 2.2), 63.05, 0.14)
# s25 slide, slide back
for t0, p in ((65.1, -0.3), (66.15, 0.3)): put(bed(0.48, 500, 3500, a=0.1, r=0.2), t0, 0.22, pan=p); put(boom(0.25, 130, 70, click=0.4), t0 + 0.45, 0.22, pan=p)
put(ding(1760, 1.0), 66.65, 0.09)
# s26 reward
put(bed(4.6, 150, 800), 67.0, 0.025); put(whoosh(0.5, 300, 3000), 69.75, 0.18); put(boom(0.4, 110, 60, click=0.4), 70.3, 0.20); kaching(70.55, 0.24)
for k in range(6): put(ding(1046 * 2 ** ((0, 4, 7, 12, 16, 19)[k] / 12), 1.3), 70.6 + 0.06 * k, 0.05)
# s27 cuffs
for k in range(6): put(click(2600 + 120 * k, 0.04), 71.90 + 0.032 * k, 0.20)
put(metalhit(1150, 0.7), 72.10, 0.40); put(click(1500, 0.12), 72.10, 0.40); put(metalhit(1500, 0.4), 72.25, 0.10)
# s28 Alcatraz
m = int(1.45 * SR); tt = t_of(m); put(lp(noise(m, 'pink'), 900) * (0.6 + 0.4 * np.sin(2 * np.pi * tt * 0.7)).astype(np.float32) * env(m, 0.1, 0.2), 72.95, 0.12); fh = int(0.9 * SR); ft = t_of(fh); put(lp((np.sin(2 * np.pi * 110 * ft) + 0.5 * np.sin(2 * np.pi * 220 * ft) + 0.3 * np.sin(2 * np.pi * 331 * ft)).astype(np.float32), 900) * env(fh, 0.1, 0.4), 73.0, 0.13)
put(boom(1.6, 80, 32, click=0.8), 73.97, 0.60); put(metalhit(210, 1.8), 73.97, 0.32); put(metalhit(330, 1.4), 74.02, 0.16)
# s29 certificate
put(drone(4.1, 65.4, 0.6), 74.35, 0.06); put(paper(0.3, 16), 74.45, 0.12)
for k in range(8): put(click(1400, 0.07), 77.23 + 0.062 * k, 0.34, pan=-0.35 + 0.1 * k); put(boom(0.12, 200, 100, click=1), 77.23 + 0.062 * k, 0.12)
put(ding(2349, 1.4), 77.78, 0.14); put(bp(noise(int(0.4 * SR)), 1500, 6000) * env(int(0.4 * SR), 0.1, 0.15), 77.8, 0.13)
# s30 close
put(pops(300), 78.52, 0.32); put(whoosh(0.3, 3000, 400), 78.95, 0.20); put(stamp(), 79.20, 0.75); put(boom(1.8, 65, 30, click=0.3), 79.20, 0.45); kaching(79.28, 0.24)
for k in range(5): put(ding(1046 * 2 ** ((0, 4, 7, 12, 16)[k] / 12), 1.6), 79.3 + 0.06 * k, 0.06)

