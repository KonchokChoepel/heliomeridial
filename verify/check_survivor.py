"""Proof of the Heliomeridial Survivor.

Places a Sun (and a sky) over a level disc with a vertical gnomon of height 1 and
checks every printed scale and table against what the light spot, the shadow and
the thread actually do. Run:  python3 verify/check_survivor.py
"""
import math, os, sys, random
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import heliomeridial_survivor as S
from astro import jd, sun_lon

D, Rd = math.radians, math.degrees
ok = True
def check(name, cond, detail=""):
    global ok
    ok &= cond
    print(("PASS " if cond else "FAIL ") + name + (f"  ({detail})" if detail else ""))

def sun_vec(lat, dec, H):
    """Unit vector to the Sun: (east, poleward, up). Poleward = toward the raised pole."""
    p, d, h = D(abs(lat)), D(dec if lat >= 0 else -dec), D(H)
    return (-math.cos(d)*math.sin(h),
            math.cos(p)*math.sin(d) - math.sin(p)*math.cos(d)*math.cos(h),
            math.sin(p)*math.sin(d) + math.cos(p)*math.cos(d)*math.cos(h))

def spot(v):
    """Where the ray through the nodus (0,0,1) lands on the disc."""
    return (-v[0]/v[2], -v[1]/v[2]) if v[2] > 0 else None

random.seed(1)
# 1. altitude rings: the spot's ring is the Sun's altitude, anywhere, any time
worst = 0
for _ in range(20000):
    lat = random.uniform(-89, 89); dec = random.uniform(-23.44, 23.44); H = random.uniform(-180, 180)
    v = sun_vec(lat, dec, H)
    if v[2] <= 0.01: continue
    q = spot(v); alt = Rd(math.asin(v[2]))
    worst = max(worst, abs(math.hypot(*q) - S.ring_r(alt, 1)))
check("altitude rings: ring under the spot = Sun's altitude", worst < 1e-9, f"max error {worst:.1e} gnomons")
check("rim at 2.5 gnomons catches the Sun down to 21.80°", abs(S.RIM_ALT - 21.801) < 0.001, f"{S.RIM_ALT:.3f}°")

# 2. the pole point: the line from it through the nodus points at the celestial pole
worst = 0
for lat in range(22, 90):
    c = S.cot(lat)                                 # on the equator side: (0, -c) on the disc
    d = (0, c, 1); n = math.hypot(*d)
    worst = max(worst, abs(Rd(math.asin(d[2]/n)) - lat))
check("pole point on ring φ sights the pole (elevation φ, poleward)", worst < 1e-9, f"max {worst:.1e}°")

# 3. meridian by equal rings, equinox line, noon ring
worst = 0
for lat in (-60, -34, -10, 0, 20, 45, 66):
    for dec in (-20, -5, 0, 12, 23):
        a, b = spot(sun_vec(lat, dec, -40)), spot(sun_vec(lat, dec, 40))
        if a and b: worst = max(worst, abs(a[0] + b[0]), abs(a[1] - b[1]))
check("morning and afternoon spots on one ring mirror about the meridian", worst < 1e-9)
worst = 0
for lat in (5, 20, 34, 50, 68):
    ys = [spot(sun_vec(lat, 0, H))[1] for H in range(-80, 81, 5)]
    worst = max(worst, max(ys) - min(ys), abs(ys[len(ys)//2] - S.ring_r(90 - lat, 1)))
check("equinox spots lie on one straight E-W line, at ring 90 − latitude", worst < 1e-9)
worst = 0
for lat in (-50, -34, 0, 15, 40, 60):
    for dec in (-23.44, -11.47, 0, 11.47, 20.15, 23.44):
        v = sun_vec(lat, dec, 0)
        if v[2] <= 0: continue
        A = Rd(math.asin(v[2])); toward = dec if lat >= 0 else -dec
        got = (A - (90 - abs(lat))) if spot(v)[1] >= 0 else (90 + abs(lat) - A)
        worst = max(worst, abs(got - toward))
check("§6: declination from the noon ring, on either side of the foot", worst < 1e-9)

# 4. hour lines through the pole point at the printed angles, morning to the west
worst = 0
for lat in (25, 34, 45, 60, 75):
    P = (0, -S.cot(lat))
    for H in (-75, -45, -15, 15, 45, 75):
        th = S.hour_angle_line(lat, abs(H))
        for dec in (-20, 0, 20):
            q = spot(sun_vec(lat, dec, H))
            if not q or math.hypot(*q) > 2.5: continue
            ang = Rd(math.atan2(q[0] - P[0], q[1] - P[1]))   # from the meridian, + east
            worst = max(worst, abs(abs(ang) - th))
            if (H < 0) != (ang < 0): worst = 99
check("hour lines: the table's angles at the pole point; mornings west", worst < 1e-6, f"max {worst:.1e}°")
# the by-hand construction: from C, NQ beyond Q, rays every 15° meet the equinox line at the hour points
worst = 0
for lat in (25, 34, 50, 70):
    NQ = 1 / math.cos(D(lat))                          # cord from the nodus to the noon equinox spot
    for H in (15, 30, 45, 60, 75):
        q = spot(sun_vec(lat, 0, H))
        worst = max(worst, abs(q[0] - NQ*math.tan(D(H))))
check("C-construction: hour points on the equinox line at NQ·tan H", worst < 1e-9)

# 5. sunrise: the shadow crosses the rim at the tabled bearing
worst = 0
for lat in (0, 10, 20, 30, 34, 40, 50, 60):
    for k in range(10):
        dec = S.decl(10*k)
        a = S.amplitude(dec, lat)
        if a is None: continue
        H = -Rd(math.acos(max(-1, min(1, -math.tan(D(lat))*math.tan(D(dec))))))
        v = sun_vec(lat, dec, H)
        b = Rd(math.atan2(v[1], v[0]))                 # Sun's bearing from east, toward the pole +
        worst = max(worst, abs(abs(b) - abs(a)))
check("rising bearings: every decan at every tabled latitude", worst < 1e-6, f"max {worst:.1e}°")

# 6. rising times, against a sky turned step by step
worst = 0
for lat in (-60, -34, 0, 20, 34, 50, 60):
    def rise(lam):
        dec = D(S.decl(lam)); a = D(S.ra(lam)); p = D(lat)
        lo, hi = 0.0, 360.0                           # LST at which it crosses the eastern horizon
        f = lambda t: math.sin(p)*math.sin(dec) + math.cos(p)*math.cos(dec)*math.cos(D(t) - a)
        t = Rd(a) + 180
        for _ in range(3600):
            if f(t) < 0 <= f(t + 0.1): break
            t += 0.1
        lo, hi = t, t + 0.1
        for _ in range(60):
            m = (lo + hi)/2
            lo, hi = (m, hi) if f(m) < 0 else (lo, m)
        return lo % 360
    for i in range(12):
        mins = ((rise(30*i + 30) - rise(30*i)) % 360) * 4
        worst = max(worst, abs(mins - S.sign_minutes(i, lat)))
check("rising times: each sign's minutes, both hemispheres", worst < 0.6, f"max {worst:.2f} min")

# 7. the year: days with the Sun north of the equator
j0 = jd(2027, 1, 1); north = 0
for k in range(365):
    if math.sin(D(sun_lon(j0 + k + 0.5))) > 0: north += 1
check("about 186 days with the Sun north of the equator, 179 south", north in (186, 187), f"{north} / {365 - north}")

# 8. the 20% ratio: winter tips off the rim at 50° and 60°
for lat, weeks in ((50, 11), (60, 19.5)):
    off = sum(1 for k in range(365) if 90 - lat + S.decl(sun_lon(j0 + k)) < S.RIM_ALT
              and S.decl(sun_lon(j0 + k)) < 0)
    check(f"{lat}°: noon spot off the disc about {weeks} weeks", abs(off/7 - weeks) < 1.5, f"{off/7:.1f} weeks")

print("\nALL PASS" if ok else "\nSOME CHECKS FAILED")
sys.exit(0 if ok else 1)
