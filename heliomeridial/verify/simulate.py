"""Proof of the Heliomeridial's geometry.

Models the assembled instrument (horizon, polar axis, equator ring, ecliptic disc)
as vectors, sets it the way the printed instructions say, and compares what it
shows with the standard chart formulas. Run:  python3 verify/simulate.py
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from astro import *

def frame(lat):
    p = D(lat)
    return (0, math.cos(p), math.sin(p)), (0, -math.sin(p), math.cos(p)), (-1, 0, 0)  # pole, upper equator, west

def eq(l):
    return D(ra_of(l)), math.asin(math.sin(D(EPS))*math.sin(D(l)))

def point(l, ramc, lat):
    n, U, W = frame(lat); a, d = eq(l); h = D(ramc) - a
    return [math.cos(d)*(U[i]*math.cos(h)+W[i]*math.sin(h)) + math.sin(d)*n[i] for i in range(3)]

def read_disc(ramc, lat):
    """Read the Ascendant (rim meets horizon, east) and MC (rim meets meridian, above)."""
    asc_ = mc_ = None
    for k in range(36000):
        l, l2 = k/100, (k+1)/100
        v, v2 = point(l, ramc, lat), point(l2, ramc, lat)
        if (v[2] <= 0 < v2[2] or v[2] >= 0 > v2[2]) and v[0] > 0: asc_ = l
        n, U, W = frame(lat)
        if v[0]*v2[0] <= 0 and sum(v[i]*U[i] for i in range(3)) > 0: mc_ = l   # meridian, on the ▲ side
    return asc_, mc_

def set_by_clock(j, clock_h, lon, zone_meridian):
    """Readings A: today's date mark (RA of the mean Sun) on the clock hour."""
    lmt = clock_h + (lon - zone_meridian)/15
    return (mean_lon(j) + (lmt - 12)*15) % 360

def edge_on(j, ramc, lat):
    """Cosine between sunlight and the disc's normal: 0 means edge-on."""
    s = point(sun_lon(j), ramc, lat)
    n, U, W = frame(lat); h = D(ramc - 270); dp = D(90 - EPS)
    pole = [math.cos(dp)*(U[i]*math.cos(h)+W[i]*math.sin(h)) + math.sin(dp)*n[i] for i in range(3)]
    return sum(s[i]*pole[i] for i in range(3))

CASES = [  # name, (y, m, d, UT hours), clock hours (standard time), lat, lon, zone meridian
    ("Cape Town 1 Dec 2026 15:00 SAST", (2026, 12, 1, 13), 15, -33.92, 18.42, 30),
    ("London 21 Jun 2027 09:00 GMT",    (2027, 6, 21, 9),   9,  51.51, -0.13, 0),
    ("New York 20 Mar 2027 12:00 EST",  (2027, 3, 20, 17), 12,  40.71, -74.0, -75),
    ("Quito 1 Sep 2027 08:00 ECT",      (2027, 9, 1, 13),   8,  -0.18, -78.47, -75),
]

worst = 0
for name, t, clock, lat, lon, zm in CASES:
    j = jd(*t); ramc = set_by_clock(j, clock, lon, zm); true = lst(j, lon)
    a, m = read_disc(ramc, lat)
    da = abs((a - asc(true, lat) + 180) % 360 - 180); dm = abs((m - mc(true)) + 180) % 360 - 180
    worst = max(worst, da, abs(dm))
    print(f"{name:34s} ASC {fmt(a):22s} formula {fmt(asc(true, lat)):22s}"
          f" MC {fmt(m):22s} formula {fmt(mc(true)):22s} edge-on {edge_on(j, ramc, lat):+.4f}")
# Beyond the polar circles the ecliptic can cross the eastern horizon while descending;
# the instrument then shows the true eastern crossing, chart software its own convention.
j = jd(2027, 1, 1, 11); r = set_by_clock(j, 12, 18.96, 15); a, m = read_disc(r, 69.65)
print(f"\nTromsø 1 Jan 2027 12:00 CET (polar): eastern crossing {fmt(a)}, MC {fmt(m)} (formula {fmt(mc(lst(j, 18.96)))})")
print(f"\nlargest difference: {worst:.2f}°  (set by the 0.01° search step and the low-precision Sun)")
