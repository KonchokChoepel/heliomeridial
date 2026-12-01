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
    txt(ax, 16, 13.5, "Overleaf: Uranus, Neptune and Pluto, for the Invisible Planet Pack.", 6, va="top", color="#555")
    pdf.savefig(fig); plt.close(fig)

def outer_sheet(pdf):
    """Overleaf: the invisible planets, by the same four steps."""
    fig, ax = page()
    txt(ax, 16, 289, "Overleaf: the invisible planets", 14, weight="bold", va="top")
    txt(ax, 16, 282.4, "For the Invisible Planet Pack of the 36 Calendars: Uranus, Neptune and Pluto, by the same four steps. "
        "An optional addition.", 7.2, va="top", color="#555")
    heading(ax, 16, 275, "The same four steps", 9)
    lines(ax, 16, 269.8, [
        "§1–2|  Earth = the Sun's degree + 180°; the planet's degree from its own calendar (one box a season or a half-year:",
        "   the same rule, (box − 1) ÷ boxes in the month × 30); separation = from the Earth forward to the planet.",
        "§3–4|  Add the correction below (♇: near, mean or far by its sign). So far out, the correction never passes 3°,",
        "   and the planet is retrograde for about five months of every year, around opposition (separation 0°).",
    ], fs=6.7, step=3.5)
    heading(ax, 16, 251, "The Correction: degrees to add to the calendar degree", 9)
    head = ["separation"]; widths = [17]
    for n in OUTER:
        c = cols(n)
        if len(c) == 3:
            head += [f"{GL[n]} near", f"{GL[n]} mean", f"{GL[n]} far"]; widths += [13.5, 13.5, 13.5]
        else:
            head += [f"{GL[n]}"]; widths += [13.5]
    rows = []
    for d in range(0, 360, 10):
        r = [f"{d}°"]
        for n in OUTER:
            R = "R" if retro(n, d) else ""
            for v in TABLE(n)[d]:
                r.append((f"{v:+d}" if v else "0") + R)
        rows.append(r)
    table(ax, 16, 246.6, head, rows, widths, fs=5.9, rh=3.95)
    X, Y = 120, 246.6
    heading(ax, X, Y + 4.4, "♇: column by sign", 8.6)
    names = ["near", "mean", "far"]
    srows = [[GLYPH[sg], names[column_for("Pluto", sg)]] for sg in range(12)]
    table(ax, X, Y, ["sign", "column"], srows, [10, 13], fs=6, rh=3.6)
    # worked example: 1 December 2026, read off the pack's sheets
    sun, pl = 249, 306
    earth = (sun + 180) % 360; sep = (pl - earth) % 360
    c = round(lookup("Pluto", sep, pl // 30)); col = names[column_for("Pluto", pl // 30)]
    lo = sep // 10 * 10
    heading(ax, 16, 92, "Example: 1 December 2026", 8.6)
    lines(ax, 16, 87, [
        f"Sun ♐9 ({sun}°), so the Earth stands at ♊9 ({earth}°). Pluto, from its calendar: 8th month ♒, box 9 of 39,",
        f"(9 − 1) ÷ 39 × 30 = 6, ♒6 ({pl}°). Separation {pl} − {earth} = {sep}°. Pluto in ♒ uses the {col} column: between",
        f"{lo}° ({TABLE('Pluto')[lo][column_for('Pluto', pl // 30)]:+d}) and {lo + 10}° ({TABLE('Pluto')[(lo + 10) % 360][column_for('Pluto', pl // 30)]:+d}), "
        f"{c:+d}. Pluto from Earth: {pl} {c:+d} = {pl + c}°, {GLYPH[(pl + c) // 30]}{(pl + c) % 30}. The ephemeris gives ♒4.",
    ], fs=6.7, step=3.5)
    txt(ax, 16, 70, OUTER_CHECK[0], 6, va="top", color="#555")
    txt(ax, 16, 66.6, OUTER_CHECK[1], 6, va="top", color="#555")
    txt(ax, 16, 61, "Mean orbits, J2000. Pluto's oval orbit takes it from 30 to 49 times the Earth's distance; "
        "the near and far columns hold it.", 6, va="top", color="#555")
    pdf.savefig(fig); plt.close(fig)

OUTER_CHECK = ("Checked against a planetary ephemeris every five days from 1900 to 2100, with true heliocentric degrees:",
               "half of all readings within 0.2° of the planet's degree from Earth, every one within ¾°.")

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
