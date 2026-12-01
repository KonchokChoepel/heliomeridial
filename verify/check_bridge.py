"""Proof of the Heliomeridial Bridge.

Takes each body's true heliocentric degree and the Earth's from an independent
planetary theory (PyEphem, VSOP87), follows the sheet's four steps exactly as
printed, and compares the result with the body's geocentric degree.

Front: Mercury to Saturn, every five days from 1900 to 2100.
Overleaf, beyond Saturn, by the distance table: Uranus, Neptune and Pluto (PyEphem), and the six
centaurs, every five days from 1950 to 2100. The centaurs' true places come from their JPL orbits
(two-body); with the Swiss Ephemeris data files on SE_EPHE_PATH, Chiron and Pholus come from
the Swiss Ephemeris instead, which carries the planets' pull on them.
Run:  python3 verify/check_bridge.py      (needs: pip install ephem; optional: pyswisseph)
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import ephem
from heliomeridial_bridge import lookup, ORDER, BEYOND, wrap, retro, far_lookup, far_retro, RHO, rho_col

# the centaurs' JPL orbits (epoch JD 2461200.5): e, a, i, node, perihelion argument, mean anomaly, period (d)
JPL = {"Chiron":   (.3797656311453571, 13.68426760850124, 6.930574468846328, 209.2961258613147, 339.2878326589729, 216.7198966018106, 18489.73832227898),
       "Chariklo": (.1708195854003942, 15.73437332078415, 23.43190431353433, 300.4768909592962, 241.2066068296425, 130.0890828375457, 22796.73244821369),
       "Asbolus":  (.6173477845441102, 18.05538325863325, 17.61794439245444, 6.071492125526565, 290.4882833178889, 112.3214546365659, 28022.60429522473),
       "Pholus":   (.574687297345862, 20.28965436859272, 24.76068786783861, 119.2863897155665, 354.7809055877317, 136.5004029381056, 33381.84992120905),
       "Nessus":   (.5183868586909086, 24.50511638516284, 15.65459788833251, 31.25704516888737, 170.3580626917882, 102.1502944814468, 44308.14630968574),
       "Hylonome": (.2466388431178337, 24.94639898718384, 4.144566098499054, 178.1818133924658, 5.379027768059655, 90.24743668201118, 45510.35497699735)}
SWE = None
if os.environ.get("SE_EPHE_PATH"):
    try:
        import swisseph as swe
        swe.set_ephe_path(os.environ["SE_EPHE_PATH"]); SWE = {"Chiron": swe.CHIRON, "Pholus": swe.PHOLUS}
    except ImportError:
        pass

def jpl_xyz(n, jd):
    """heliocentric ecliptic J2000 position (AU) from the JPL orbit, two-body"""
    e, a, inc, om, w, ma, per = JPL[n]
    M = math.radians((ma + 360 / per * (jd - 2461200.5)) % 360); E = M
    for _ in range(60): E = E - (E - e * math.sin(E) - M) / (1 - e * math.cos(E))
    nu = 2 * math.atan2(math.sqrt(1 + e) * math.sin(E / 2), math.sqrt(1 - e) * math.cos(E / 2)); r = a * (1 - e * math.cos(E))
    u = nu + math.radians(w); O = math.radians(om); I = math.radians(inc)
    return (r * (math.cos(O) * math.cos(u) - math.sin(O) * math.sin(u) * math.cos(I)),
            r * (math.sin(O) * math.cos(u) + math.cos(O) * math.sin(u) * math.cos(I)),
            r * math.sin(u) * math.sin(I))

def centaur(n, t):
    """(heliocentric degree, geocentric degree), both J2000"""
    jd = float(t) + 2415020.0
    if SWE and n in SWE:
        h = swe.calc_ut(jd, SWE[n], swe.FLG_SWIEPH | swe.FLG_HELCTR | swe.FLG_J2000)[0][0]
        g = swe.calc_ut(jd, SWE[n], swe.FLG_SWIEPH | swe.FLG_J2000)[0][0]
        return h, g
    x, y, z = jpl_xyz(n, jd)
    sun.compute(t, epoch="2000/1/1"); L = sun.hlon; R = sun.earth_distance
    return math.degrees(math.atan2(y, x)) % 360, math.degrees(math.atan2(y - R * math.sin(L), x - R * math.cos(L))) % 360

ok = True
sun = ephem.Sun()
def report(n, errs, rmarks):
    errs.sort(); q = lambda f: errs[int(f * (len(errs) - 1))]; right = sum(rmarks) / len(rmarks)
    print(f"{n:9s} {q(.5):6.2f}°      {q(.9):6.2f}°       {errs[-1]:6.2f}°       {100*right:.0f}%")
    return q(.5), q(.9), errs[-1], right

print("body      half within  9 in 10 within  all within   retrograde marks right")
for n in ORDER:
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
    h, n9, worst, right = report(n, errs, rmarks)
    ok &= h <= 0.55 and n9 <= 2 and worst <= 6 and right >= 0.9

print("beyond Saturn, by the distance table, 1950-2100:")
far = []
for n in BEYOND:
    errs = []; rmarks = []
    t0 = ephem.Date("1950/1/1")
    for k in range(0, 150*365, 5):
        t = ephem.Date(t0 + k)
        if n in ("Uranus", "Neptune", "Pluto"):
            b = getattr(ephem, n)(); b.compute(t, epoch=t); sun.compute(t, epoch=t)
            hl = math.degrees(b.hlon); geo = math.degrees(ephem.Ecliptic(b, epoch=t).lon); earth = math.degrees(sun.hlon)
            b.compute(ephem.Date(t + 1), epoch=t); g2 = math.degrees(ephem.Ecliptic(b, epoch=t).lon)
        else:
            hl, geo = centaur(n, t); g2 = centaur(n, ephem.Date(t + 1))[1]
            sun.compute(t, epoch="2000/1/1"); earth = math.degrees(sun.hlon)
        d = (hl - earth) % 360
        errs.append(abs(wrap(hl + far_lookup(n, d, int(hl // 30)) - geo)))
        rmarks.append(far_retro(RHO[rho_col(n, int(hl // 30))], round(d / 10) * 10 % 360) == (wrap(g2 - geo) < 0))
    far.append(report(n, errs, rmarks))
fh = max(x[0] for x in far); f9 = max(x[1] for x in far); fw = max(x[2] for x in far); fr = min(x[3] for x in far)
ok &= fh <= 0.5 and f9 <= 1.5 and fr >= 0.9
src = "Chiron and Pholus from the Swiss Ephemeris" if SWE else "centaurs from their JPL orbits"
print(f"\nALL PASS: half within about ½°, nine in ten within 2°, every one within 6°, R marks right 9 in 10; "
      f"beyond Saturn half within {fh:.2f}°, nine in ten within {f9:.2f}°, all within {fw:.2f}° ({src})" if ok else "\nFAILED")
sys.exit(0 if ok else 1)
