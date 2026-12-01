"""Heliomeridial Bridge: from the 36 Calendars to the sky.

The 36 Calendars count each planet's heliocentric degree; the sky shows it from
the Earth. One whole-number table, keyed by the planet's separation from the
Earth and its distance from the Sun, turns the one into the other.

Code GPL-3.0, content CC BY-SA 4.0, Aidan John Walsh.
"""
import math
import argparse
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from heliomeridial_survivor import txt, table, heading, lines, line, INK, ACC, GLYPH, FONT

CRED = "Heliomeridial Bridge · Aidan John Walsh · github.com/KonchokChoepel · CC BY-SA 4.0"

# mean elements, J2000: semi-major axis (AU), eccentricity, longitude of perihelion, period (days)
EL = {"Mercury": (0.38710, 0.20563, 77.46, 87.969),
      "Venus":   (0.72333, 0.00677, 131.60, 224.701),
      "Mars":    (1.52368, 0.09340, 336.04, 686.980),
      "Jupiter": (5.20260, 0.04849, 14.75, 4332.59),
      "Saturn":  (9.55491, 0.05551, 92.43, 10759.2),
      # the invisible planets (optional, for the Invisible Planet Pack of the 36 Calendars)
      "Uranus":  (19.18917, 0.04726, 170.95, 30688.5),
      "Neptune": (30.06992, 0.00859, 44.96, 60182.0),
      "Pluto":   (39.48212, 0.24882, 224.07, 90560.0)}
EARTH_DAYS = 365.256
ORDER = ["Mercury", "Venus", "Mars", "Jupiter", "Saturn"]
OUTER = ["Uranus", "Neptune", "Pluto"]
GL = {"Mercury": "☿", "Venus": "♀", "Mars": "♂", "Jupiter": "♃", "Saturn": "♄", "Uranus": "♅", "Neptune": "♆", "Pluto": "♇"}

def wrap(x): return (x + 180) % 360 - 180

def corr(rho, d):
    """Geocentric minus heliocentric longitude, for a planet rho AU out (Earth = 1), d ahead of Earth."""
    t = math.degrees(math.atan2(rho*math.sin(math.radians(d)), rho*math.cos(math.radians(d)) - 1))
    return wrap(t - d)

def cols(n):
    a, e, _, _ = EL[n]
    return [a] if e < 0.06 else [a*(1 - e), a, a*(1 + e)]       # near, mean, far

def dist(n, lam):
    a, e, w, _ = EL[n]
    return a*(1 - e*e)/(1 + e*math.cos(math.radians(lam - w)))

def column_for(n, sign):
    """Which distance column a planet uses while in this heliocentric sign."""
    c = cols(n); r = dist(n, 30*sign + 15)
    return min(range(len(c)), key=lambda i: abs(c[i] - r))

def TABLE(n):
    return {d: [round(corr(rho, d)) for rho in cols(n)] for d in range(0, 360, 10)}

def retro(n, d):
    """Mean orbits: is the planet's geocentric motion backward at separation d?"""
    a = EL[n][0]; nP = 360/EL[n][3]; nE = 360/EARTH_DAYS; dt = 0.01
    def geo(t):
        lp = d + nP*t; le = nE*t
        return le + math.degrees(math.atan2(a*math.sin(math.radians(lp - le)), a*math.cos(math.radians(lp - le)) - 1))
    return wrap(geo(dt) - geo(-dt)) < 0

def lookup(n, d, sign):
    """The sheet's procedure: interpolate between rows, in the sign's column."""
    T = TABLE(n); ci = column_for(n, sign)
    lo = int(d//10)*10 % 360; hi = (lo + 10) % 360; f = (d - lo)/10
    a, b = T[lo][ci], T[hi][ci]
    if b - a > 180: b -= 360
    if a - b > 180: b += 360
    return wrap((1 - f)*a + f*b)

def page():
    fig = plt.figure(figsize=(210/25.4, 297/25.4))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 210); ax.set_ylim(0, 297)
    ax.set_aspect("equal"); ax.axis("off")
    ax.text(105, 5, CRED, ha="center", fontsize=5.5, color="#555", family=FONT)
    return fig, ax

def sheet(pdf):
    fig, ax = page()
    txt(ax, 16, 289, "Heliomeridial Bridge: from the 36 Calendars to the sky", 14, weight="bold", va="top")
    txt(ax, 16, 282.4, "The calendars count each planet around the Sun; the sky shows it from the Earth. "
        "This sheet turns the one into the other.", 7.2, va="top", color="#555")

    heading(ax, 16, 275, "Four Steps: whole numbers", 9)
    lines(ax, 16, 269.8, [
        "§1 Earth.|  Read the Sun's degree from the Sun calendar. The Earth stands opposite: add 180°.",
        "§2 Separation.|  Read the planet's degree from its own calendar. Count forward through the zodiac from",
        "   the Earth's degree to the planet's: 0° to 360°.",
        "§3 Correction.|  Find the separation in the table (between two rows, take the share between them), in",
        "   the column for the planet's sign (☿ and ♂: near, mean or far, from the small table). Add it.",
        "§4 Read the sky.|  The result is the planet's degree as seen from Earth: set it on the Heliomeridial",
        "   disc for its rising, culmination and setting. Its distance from the Sun's degree is its elongation.",
        "§R|  beside a number: the planet appears to move backward through the zodiac at that separation.",
        "§±180|  (☿ and ♀ passing between Sun and Earth): +180 toward the 10° row, −180 toward the 350° row.",
        "§Sun, Moon, Nodes:|  their calendars already count from the Earth; read them directly.",
    ], fs=6.7, step=3.5)

    heading(ax, 16, 230, "The Correction: degrees to add to the calendar degree", 9)
    head = ["separation"]
    widths = [17]
    for n in ORDER:
        c = cols(n)
        if len(c) == 3:
            head += [f"{GL[n]} near", f"{GL[n]} mean", f"{GL[n]} far"]; widths += [13.5, 13.5, 13.5]
        else:
            head += [f"{GL[n]}"]; widths += [15]
    rows = []
    for d in range(0, 360, 10):
        r = [f"{d}°"]
        for n in ORDER:
            T = TABLE(n)[d]; R = "R" if retro(n, d) else ""
            for v in T:
                r.append(("±180" if abs(v) == 180 else f"{v:+d}" if v else "0") + R)
        rows.append(r)
    table(ax, 16, 225.6, head, rows, widths, fs=5.9, rh=3.95)

    # columns by sign
    X = 16; Y = 75
    heading(ax, X, Y, "☿ and ♂: column by sign", 8.6)
    names = ["near", "mean", "far"]
    srows = []
    for n in ("Mercury", "Mars"):
        srows.append([GL[n]] + [names[column_for(n, s)] for s in range(12)])
    table(ax, X, Y - 4.4, [""] + list(GLYPH), srows, [8] + [11.5]*12, fs=6, rh=3.6)
    txt(ax, X, Y - 16.5, "the planet's own (heliocentric) sign, from its calendar", 5.6, va="top", color="#555")

    # worked example
    heading(ax, 16, 52, "Example: 1 December 2026", 8.6)
    lines(ax, 16, 47, [
        "Sun ♐9 (249°), so the Earth stands at ♊9 (69°). Mars, from its calendar, ♋25 (115°).",
        "Separation 115 − 69 = 46°. Mars in ♋ uses the far column: between 40° (+36) and 50° (+37), six tenths",
        "of the way, +37. Mars from Earth: 115 + 37 = 152°, ♌2. Elongation 249 − 152 = 97°, behind the Sun:",
        "a morning planet, rising some six hours before it. The ephemeris gives ♌2.",
    ], fs=6.7, step=3.5)
    txt(ax, 16, 28, "Checked against a planetary ephemeris every five days from 1900 to 2100, with true "
        "heliocentric degrees: half of all readings within about ½°,", 6, va="top", color="#555")
    txt(ax, 16, 24.6, "nine in ten within 2°, every one within 6°. The worst cases fall at inferior conjunction "
        "and closest approach, when the planet is near and fast.", 6, va="top", color="#555")
    txt(ax, 16, 18, "Mean orbits, J2000. The near and far columns hold Mercury's and Mars's own oval orbits; "
        "Venus, Jupiter and Saturn keep to one. R marks: right 19 times in 20.", 6, va="top", color="#555")
    txt(ax, 16, 13.5, "Overleaf: Uranus, Neptune, Pluto and the centaurs, for the Invisible Planet Pack.", 6, va="top", color="#555")
    pdf.savefig(fig); plt.close(fig)

# ---------------------------------------------------------------- beyond Saturn: one table by distance
# The correction depends only on how far out the body is and on its separation from the Earth, so one table,
# by distance, serves every body of the Invisible Planet Pack; a small table gives each body's distance by sign.
RHO = [7, 9, 11, 14, 18, 23, 30, 40]                 # AU, the columns
BEYOND = ["Uranus", "Neptune", "Pluto", "Chiron", "Chariklo", "Asbolus", "Pholus", "Nessus", "Hylonome"]
BGL = {"Uranus": "♅", "Neptune": "♆", "Pluto": "♇", "Chiron": "⚷", "Chariklo": "Ck", "Asbolus": "As", "Pholus": "Ph", "Nessus": "Ns", "Hylonome": "Hy"}
# heliocentric ecliptic J2000 orbits: a, e, i, node, perihelion argument (deg); planets from J2000 mean elements, centaurs JPL 2026
ORB3 = {"Uranus":   (19.18917, 0.04726, 0.773, 74.017, 96.999),
        "Neptune":  (30.06992, 0.00859, 1.770, 131.784, 273.188),
        "Pluto":    (39.48212, 0.24882, 17.140, 110.303, 113.763),
        "Chiron":   (13.68426760850124, .3797656311453571, 6.930574468846328, 209.2961258613147, 339.2878326589729),
        "Chariklo": (15.73437332078415, .1708195854003942, 23.43190431353433, 300.4768909592962, 241.2066068296425),
        "Asbolus":  (18.05538325863325, .6173477845441102, 17.61794439245444, 6.071492125526565, 290.4882833178889),
        "Pholus":   (20.28965436859272, .574687297345862, 24.76068786783861, 119.2863897155665, 354.7809055877317),
        "Nessus":   (24.50511638516284, .5183868586909086, 15.65459788833251, 31.25704516888737, 170.3580626917882),
        "Hylonome": (24.94639898718384, .2466388431178337, 4.144566098499054, 178.1818133924658, 5.379027768059655)}

def orbit_point(n, nu):
    """heliocentric ecliptic longitude and distance at true anomaly nu (deg)"""
    a, e, inc, om, w = ORB3[n]
    r = a * (1 - e * e) / (1 + e * math.cos(math.radians(nu)))
    u = math.radians(nu + w); O = math.radians(om); I = math.radians(inc)
    x = math.cos(O) * math.cos(u) - math.sin(O) * math.sin(u) * math.cos(I)
    y = math.sin(O) * math.cos(u) + math.cos(O) * math.sin(u) * math.cos(I)
    return math.degrees(math.atan2(y, x)) % 360, r

_DBS = {}
def dist_by_sign(n):
    """the body's mean distance while in each heliocentric sign (sampled along its orbit)"""
    if n in _DBS: return _DBS[n]
    acc = [[] for _ in range(12)]
    for k in range(3600):
        lon, r = orbit_point(n, k / 10)
        acc[int(lon // 30)].append(r)
    _DBS[n] = [sum(v) / len(v) if v else None for v in acc]
    return _DBS[n]

def rho_col(n, sign):
    r = dist_by_sign(n)[sign]
    return min(range(len(RHO)), key=lambda i: abs(RHO[i] - r))

def far_retro(rho, d):
    """at distance rho (AU), on a circular orbit: is the body's motion from Earth backward at separation d?"""
    nP = 360 / (365.256 * rho ** 1.5); nE = 360 / EARTH_DAYS; dt = 0.01
    def geo(t):
        lp = d + nP * t; le = nE * t
        return le + math.degrees(math.atan2(rho * math.sin(math.radians(lp - le)), rho * math.cos(math.radians(lp - le)) - 1))
    return wrap(geo(dt) - geo(-dt)) < 0

def far_lookup(n, d, sign):
    """the sheet's procedure beyond Saturn: the column for the body's distance in this sign, between rows"""
    rho = RHO[rho_col(n, sign)]
    lo = int(d // 10) * 10 % 360; hi = (lo + 10) % 360; f = (d - lo) / 10
    return (1 - f) * round(corr(rho, lo)) + f * round(corr(rho, hi))

def outer_sheet(pdf):
    """Overleaf: beyond Saturn, by the same four steps."""
    fig, ax = page()
    txt(ax, 16, 289, "Overleaf: beyond Saturn", 14, weight="bold", va="top")
    txt(ax, 16, 282.4, "For the Invisible Planet Pack of the 36 Calendars: Uranus, Neptune, Pluto and the six centaurs, by the same "
        "four steps. An optional addition.", 7.2, va="top", color="#555")
    heading(ax, 16, 275, "The same four steps", 9)
    lines(ax, 16, 269.8, [
        "§1–2|  Earth = the Sun's degree + 180°; the body's degree from its own calendar, (box − 1) ÷ boxes in the month × 30;",
        "   separation = from the Earth forward to the body.",
        "§3|  Find the body's distance for its sign in the small table, and add the correction from that column.",
        "§4|  The result is its degree from Earth. Out here the correction never passes 9°, and R marks the stretch",
        "   around opposition (separation 0°) when the body is retrograde: about five months of every year.",
    ], fs=6.7, step=3.5)
    heading(ax, 16, 247, "The Correction: degrees to add, by distance from the Sun (AU, the Earth's = 1)", 9)
    head = ["separation"] + [f"{r} AU" for r in RHO]; widths = [17] + [13] * len(RHO)
    rows = []
    for d in range(0, 360, 10):
        rows.append([f"{d}°"] + [(f"{round(corr(r, d)):+d}" if round(corr(r, d)) else "0") + ("R" if far_retro(r, d) else "") for r in RHO])
    table(ax, 16, 242.6, head, rows, widths, fs=5.9, rh=3.85)
    heading(ax, 16, 94, "Distance by sign: the column to use", 8.6)
    srows = [[f"{BGL[n]} {n}"] + [f"{RHO[rho_col(n, sg)]}" for sg in range(12)] for n in BEYOND]
    table(ax, 16, 89.6, [""] + list(GLYPH), srows, [24] + [12.5] * 12, fs=6, rh=3.45)
    # worked example: 1 December 2026, read off the pack's sheets
    sun, ch = 249, 28
    earth = (sun + 180) % 360; sep = (ch - earth) % 360; col = RHO[rho_col("Chiron", ch // 30)]
    c = round(far_lookup("Chiron", sep, ch // 30)); lo = sep // 10 * 10
    heading(ax, 16, 52, "Example: 1 December 2026", 8.6)
    lines(ax, 16, 47, [
        f"Sun ♐9 ({sun}°), so the Earth stands at ♊9 ({earth}°). Chiron, from its calendar: 8th month ♈, box 35 of 36,",
        f"(35 − 1) ÷ 36 × 30 = 28, ♈28. Separation {ch} − {earth} + 360 = {sep}°. Chiron in ♈: the {col} AU column, between {lo}° "
        f"({round(corr(col, lo)):+d})",
        f"and {lo + 10}° ({round(corr(col, lo + 10)):+d}): {c:+d}. Chiron from Earth: {ch} {c:+d} = {(ch + c) % 360}°, "
        f"{GLYPH[((ch + c) % 360) // 30]}{(ch + c) % 30}. The ephemeris gives ♈27.",
    ], fs=6.7, step=3.5)
    txt(ax, 16, 30, OUTER_CHECK[0], 6, va="top", color="#555")
    txt(ax, 16, 26.6, OUTER_CHECK[1], 6, va="top", color="#555")
    txt(ax, 16, 21, "Distances from each body's orbit, sign by sign: planets J2000 mean elements, centaurs JPL's orbits of 2026.",
        6, va="top", color="#555")
    pdf.savefig(fig); plt.close(fig)

OUTER_CHECK = ("Checked against an ephemeris every five days from 1950 to 2100, with true heliocentric degrees: half of all readings within",
               "¼° of the body's degree from Earth, nine in ten within ⅔°, every one within 1¾°.")

def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default="../print/Heliomeridial_Bridge.pdf")
    a = ap.parse_args()
    with PdfPages(a.out) as pdf:
        sheet(pdf)
        outer_sheet(pdf)
    print("wrote", a.out)

if __name__ == "__main__":
    main()
