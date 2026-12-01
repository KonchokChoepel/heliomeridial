"""Proof of the Heliomeridial Bridge.

Takes each planet's true heliocentric degree and the Earth's from an independent
planetary theory (PyEphem, VSOP87), follows the sheet's four steps exactly as
printed, and compares the result with the planet's geocentric degree.
Run:  python3 verify/check_bridge.py      (needs: pip install ephem)
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import ephem
from heliomeridial_bridge import lookup, ORDER, OUTER, wrap, retro

ok = True
OUTER_MAX = 0.75; worst_outer = 0
sun = ephem.Sun()
print("planet    half within  9 in 10 within  all within   retrograde marks right")
for n in ORDER + OUTER:
    b = getattr(ephem, n)(); errs = []; rmarks = []
    t0 = ephem.Date("1900/1/1")
    for k in range(0, 200*365, 5):
        t = ephem.Date(t0 + k)
        b.compute(t, epoch=t); sun.compute(t, epoch=t)
        hl = math.degrees(b.hlon); earth = math.degrees(sun.hlon)
        geo = math.degrees(ephem.Ecliptic(b, epoch=t).lon)
        d = (hl - earth) % 360                              # step 2
        errs.append(abs(wrap(hl + lookup(n, d, int(hl // 30)) - geo)))   # steps 3-4
        b.compute(ephem.Date(t + 1), epoch=t); g2 = math.degrees(ephem.Ecliptic(b, epoch=t).lon)
        rmarks.append(retro(n, round(d / 10) * 10 % 360) == (wrap(g2 - geo) < 0))
    errs.sort()
    q = lambda f: errs[int(f*(len(errs) - 1))]
    right = sum(rmarks) / len(rmarks)
    print(f"{n:8s}  {q(.5):6.2f}°      {q(.9):6.2f}°       {errs[-1]:6.2f}°       {100*right:.0f}%")
    if n in OUTER: ok &= errs[-1] <= OUTER_MAX and right >= 0.9; worst_outer = max(worst_outer, errs[-1])
    else: ok &= q(.5) <= 0.55 and q(.9) <= 2 and errs[-1] <= 6 and right >= 0.9
print(f"\nALL PASS: half within about ½°, nine in ten within 2°, every one within 6°, R marks right 9 in 10; the invisible planets every one within {worst_outer:.2f}°" if ok else "\nFAILED")
sys.exit(0 if ok else 1)
