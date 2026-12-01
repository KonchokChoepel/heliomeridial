"""Proof of the Heliomeridial Chart sheet.

1. The Moon tables: at random moments over two centuries, in any time zone, follow the four
   printed steps (tables A to E: the New Moon and perigee counts with their previous-year
   rule) and compare with the Moon's true place (PyEphem).
2. The worked chart, read off the 36 Calendars' own sheets: every body in its true sign.
Run:  python3 verify/check_chart.py      (needs: pip install ephem)
"""
import math, os, sys, random, datetime
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import ephem
import heliomeridial_chart as C
from astro import jd

def wrap(x): return (x + 180) % 360 - 180
ok = True
random.seed(7)
moon, sun = ephem.Moon(), ephem.Sun()
errs, base = [], []
for _ in range(20000):
    day = datetime.date(1900, 1, 1) + datetime.timedelta(days=random.randrange(0, 200*365))
    clock = random.uniform(0, 24); zone = random.randint(-10, 12)
    ut = clock - zone
    t = ephem.Date(f"{day:%Y/%m/%d}") + ut/24
    if not (1900 <= ephem.Date(t).datetime().year <= 2100): continue
    sun.compute(t, epoch=t); moon.compute(t, epoch=t)
    s = math.degrees(ephem.Ecliptic(sun, epoch=t).lon) % 360
    m = math.degrees(ephem.Ecliptic(moon, epoch=t).lon) % 360
    got, parts = C.moon_by_hand(s, day, clock, zone)            # the printed four steps, own counts
    errs.append(abs(wrap(got - m)))
    base.append(abs(wrap(s + C.MOON_DAY*parts["nm"]/24 - m)))  # 12° a day from the New Moon alone
for e in (errs, base): e.sort()
q = lambda e, f: e[int(f*(len(e) - 1))]
print(f"Moon tables:      half within {q(errs,.5):.2f}°, nine in ten {q(errs,.9):.2f}°, all {errs[-1]:.2f}°")
print(f"12° a day alone:  half within {q(base,.5):.2f}°, nine in ten {q(base,.9):.2f}°, all {base[-1]:.2f}°")
ok &= q(errs, .5) <= 0.85 and q(errs, .9) <= 1.7 and errs[-1] <= 3.1 and q(base, .5) >= 4 and base[-1] >= 10

rows, bodies, A, M = C.example()
G = {g: i for i, g in enumerate(C.GLYPH)}
def back(s): return 30*G[s[0]] + int(s[1:])
worst = max(abs(wrap(back(r[4]) - back(r[5]))) for r in rows)
signs = all(r[4][0] == r[5][0] for r in rows)
print(f"worked chart, read off the 36 Calendars: every body in its true sign: {signs}; within {worst:.0f}° of the ephemeris")
ok &= signs and worst <= 6
print("\nALL PASS" if ok else "\nFAILED")
sys.exit(0 if ok else 1)
