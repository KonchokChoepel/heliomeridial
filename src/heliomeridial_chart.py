"""Heliomeridial Chart: casting a chart by hand.

The 36 Calendars give the bodies, the Bridge brings the planets to the Earth's view,
the Moon tables bring the Moon to her true degree, the Heliomeridial gives the
angles; the wheel holds the chart. Worked through for one birth, then blank.

Code GPL-3.0, content CC BY-SA 4.0, Aidan John Walsh.
"""
import math
import argparse
import datetime
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle
from heliomeridial_survivor import txt, table, heading, lines, line, INK, ACC, GREY, GLYPH, FONT
from heliomeridial_bridge import lookup as bridge, column_for
from astro import jd, lst, asc, mc

CRED = "Heliomeridial Chart · Aidan John Walsh · github.com/KonchokChoepel · CC BY-SA 4.0"
SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio",
         "Sagittarius", "Capricorn", "Aquarius", "Pisces"]

# ---------------------------------------------------------------- the Moon
J2000 = 2451545.0
SYN, ANO = 29.530588853, 27.554549878             # synodic and anomalistic months, days
D0, M0 = 297.8501921, 134.9633964                 # mean elongation, mean anomaly at J2000
PERIHELION = 282.94                               # longitude of the Sun's perigee
MOON_DAY = 360 / SYN                               # 12.19° east of the Sun per day

def elong(n):
    """Moon east of the Sun at the 18:00 that begins day n of the Moon–Sun sheet (New Moon mid-box 1)."""
    d = MOON_DAY * (n - 1.5)
    return d + 0.658 * math.sin(math.radians(2 * d))          # with the variation

def oval(k):
    """Days since the Moon's perigee -> her oval orbit's push (equation of centre)."""
    return 6.289 * math.sin(math.radians(360 / ANO * k))

def sun_term(sign):
    """The Sun sheet counts the true Sun; the Moon's mean motion runs from the mean Sun."""
    m = 30 * sign + 15 - PERIHELION
    return -1.915 * math.sin(math.radians(m))

def first_perigee(year):
    """The year's first mean perigee, as January day and tenths (Universal Time)."""
    j0 = jd(year, 1, 1)                     # 0h UT, 1 January
    m = (M0 + 360 / ANO * (j0 - J2000)) % 360
    return 1 + ((360 - m) % 360) / (360 / ANO)

OFFSETS = [round(ANO * n, 1) for n in range(14)]

def doy(date):
    return date.timetuple().tm_yday

def moon_by_hand(sun_deg, n, h, date, clock_h, zone_h):
    """The sheet's Moon procedure, exactly as printed. Returns (Moon, parts)."""
    e = round(elong(n), 1) + round(MOON_DAY / 24, 2) * h
    fp = round(first_perigee(date.year), 1)
    t = doy(date) + (clock_h - zone_h) / 24
    since = t - fp
    if since < 0:
        fp = round(first_perigee(date.year - 1), 1)
        t += (datetime.date(date.year - 1, 12, 31).timetuple().tm_yday)
        since = t - fp
    k = round(since - max(o for o in OFFSETS if o <= since)) % 28
    p = round(oval(k), 1)
    s = round(sun_term(int(sun_deg // 30)), 1)
    return (sun_deg + e + p + s) % 360, dict(e=e, k=k, p=p, s=s, since=since)

# ---------------------------------------------------------------- drawing
def page():
    fig = plt.figure(figsize=(210/25.4, 297/25.4))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 210); ax.set_ylim(0, 297)
    ax.set_aspect("equal"); ax.axis("off")
    ax.text(105, 5, CRED, ha="center", fontsize=5.5, color="#555", family=FONT)
    return fig, ax

def deg(l):
    l %= 360
    return f"{GLYPH[int(l // 30)]}{int(l % 30)}"

def wheel(ax, cx, cy, R, chart=None):
    """Whole-sign wheel: house 1 from the left, counter-clockwise; 30 ticks a house."""
    r_out, r_tick, r_in, r_core = R, R - 5, R - 9, R * 0.30
    for r, lw in ((r_out, 1.0), (r_tick, 0.4), (r_in, 0.7), (r_core, 0.5)):
        ax.add_patch(Circle((cx, cy), r, fill=False, lw=lw, ec=INK))
    def at(r, a):
        return cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))
    for hse in range(12):
        a0 = 180 + 30 * hse
        line(ax, at(r_core, a0), at(r_out, a0), lw=0.8 if hse % 3 == 0 else 0.45)
        for d in range(1, 30):
            L = 2.2 if d % 10 == 0 else (1.5 if d % 5 == 0 else 0.8)
            line(ax, at(r_out, a0 + d), at(r_out - L, a0 + d), lw=0.25)
        x, y = at(r_core - 4, a0 + 15)
        txt(ax, x, y, str(hse + 1), 6.5, ha="center", va="center", color=GREY)
        if chart:
            x, y = at((r_tick + r_in) / 2, a0 + 15)
            txt(ax, x, y, GLYPH[(chart["s1"] + hse) % 12], 9, ha="center", va="center", color=ACC)
    if not chart:
        return
    s1 = chart["s1"] * 30
    def pos(l): return 180 + ((l - s1) % 360)
    for name, l, w in (("AC", chart["asc"], 1.3), ("MC", chart["mc"], 1.3)):
        a = pos(l)
        line(ax, at(r_core, a), at(r_out + 4, a), lw=w, color=ACC)
        x, y = at(r_out + 8.5, a)
        txt(ax, x, y, f"{name}\n{deg(l)}", 6.2, ha="center", va="center", color=ACC, weight="bold", linespacing=1.1)
        a2 = pos(l + 180)
        line(ax, at(r_core, a2), at(r_in, a2), lw=0.6, color=ACC, ls=(0, (2, 1.5)))
    placed = []
    rr = r_in - 7
    for g, l in sorted(chart["bodies"], key=lambda b: pos(b[1])):
        a = pos(l); show = a
        while any(abs(((show - pa + 180) % 360) - 180) < 9 for pa in placed):
            show += 9                       # fan neighbours out round the wheel; the tick keeps the degree
        placed.append(show)
        line(ax, at(r_in, a), at(r_in - 2.5, a), lw=0.6)
        if show != a: line(ax, at(r_in - 2.5, a), at(rr + 3, show), lw=0.3, color=GREY)
        x, y = at(rr, show)
        txt(ax, x, y, g, 10, ha="center", va="center")
        x, y = at(rr - 5, show)
        txt(ax, x, y, f"{int(l % 30)}", 5.4, ha="center", va="center")

# ---------------------------------------------------------------- the worked chart
BIRTH = dict(name="Aidan John Walsh", place="Benoni", lat=-26.19, lon=28.32, zone=2,
             date=datetime.date(1981, 1, 8), clock=18 + 41/60)

# The 36 Calendars, read for the worked birth: the box dated 9 January 1981 (the day began
# at 18:00 on the 8th and takes the date it ends in). Month, its sign, day, days in the month.
SHEETS = {
    "Sun":     (10, 9, 20, 30),
    "Moon":    (6, None, 4, 29),          # the Moon–Sun sheet: the 1st is the New Moon
    "Mercury": (6, 10, 3, 8),
    "Venus":   (10, 8, 1, 19),
    "Mars":    (2, 10, 34, 48),
    "Jupiter": (4, 6, 2, 13),             # slow sheet: one box a lunation
    "Saturn":  (1, 6, 6, 31),             # slow sheet
    "Nodes":   (11, 4, 13, 19),           # slow sheet, counted backwards
}
ORDN = ["1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th", "9th", "10th", "11th", "12th"]

def sheet_degree(name):
    m, sg, day, ml = SHEETS[name]
    if name == "Sun": return 30*sg + day - 1
    share = (day - 0.5) / ml * 30
    return 30*sg + (30 - share if name == "Nodes" else share)

def where(name):
    m, sg, day, ml = SHEETS[name]
    return f"{ORDN[m - 1]} {GLYPH[sg] if sg is not None else 'month'}, day {day} of {ml}"

def example():
    import ephem
    b = BIRTH; ut = b["clock"] - b["zone"]
    t = ephem.Date(f"{b['date']:%Y/%m/%d} {int(ut):02d}:{round((ut % 1)*60):02d}")
    def geo(o):
        o.compute(t, epoch=t); return math.degrees(ephem.Ecliptic(o, epoch=t).lon) % 360
    rows = []; bodies = []
    sun_deg = sheet_degree("Sun")
    rows.append(["☉ Sun", "Sun: " + where("Sun"), deg(sun_deg), "", deg(sun_deg), deg(geo(ephem.Sun()))])
    bodies.append(("☉", sun_deg))
    n = SHEETS["Moon"][2]; h = (b["clock"] - 18)
    moon, parts = moon_by_hand(sun_deg, n, h, b["date"], b["clock"], b["zone"])
    rows.append(["☽ Moon", f"Moon–Sun: {where('Moon')}, {round(h*60)} min", f"☉ + {parts['e']:.1f}",
                 f"{parts['p']:+.1f} {parts['s']:+.1f}", deg(round(moon)), deg(geo(ephem.Moon()))])
    bodies.append(("☽", round(moon)))
    earth = (sun_deg + 180) % 360
    for g, nm in (("☿", "Mercury"), ("♀", "Venus"), ("♂", "Mars"), ("♃", "Jupiter"), ("♄", "Saturn")):
        hel = round(sheet_degree(nm)) % 360
        sep = (hel - earth) % 360
        c = round(bridge(nm, sep, int(hel // 30)))
        rows.append([f"{g} {nm}", f"{nm}: {where(nm)}", deg(hel), f"{c:+d} ({sep}°)", deg(hel + c),
                     deg(geo(getattr(ephem, nm)()))])
        bodies.append((g, (hel + c) % 360))
    j = jd(b["date"].year, b["date"].month, b["date"].day, ut)
    T = (j - J2000) / 36525
    node = round(sheet_degree("Nodes"))
    rows.append(["☊ Node", "Nodes: " + where("Nodes"), deg(node), "", deg(node), deg((125.04452 - 1934.136261*T) % 360)])
    bodies.append(("☊", node))
    r = lst(j, b["lon"])
    A, M = asc(r, b["lat"]), mc(r)
    return rows, bodies, A, M

# ---------------------------------------------------------------- pages
def method(pdf, rows, A, M, chart):
    fig, ax = page()
    txt(ax, 16, 289, "Heliomeridial Chart: casting a chart by hand", 14, weight="bold", va="top")
    txt(ax, 16, 282.4, "The 36 Calendars give the bodies, the Bridge and the Moon tables bring them to the "
        "Earth's view, the Heliomeridial gives the angles.", 7.2, va="top", color="#555")
    heading(ax, 16, 275, "Seven Steps: from the moment to the wheel", 9)
    lines(ax, 16, 269.8, [
        "§1 The moment.|  Date, clock time, place. Local mean time = clock + 4 min × (longitude − zone meridian);",
        "   in summer time, take one hour off the clock first.",
        "§2 The Sun.|  Sun sheet: the month is the sign, the day less one the degree. The day begins at 18:00.",
        "§3 The Moon.|  Moon–Sun sheet and the Moon tables overleaf: about 1° from her true place.",
        "§4 The planets.|  Own sheet: the month's sign, and the share of it gone, (day − ½) ÷ days in the month × 30.",
        "   Then the Bridge, to the Earth's view.",
        "§5 The Nodes.|  Nodes sheet: the North Node's sign, its degree counted backwards; the South Node opposite.",
        "§6 The angles.|  The Heliomeridial, reading A: set today's mark to the local mean time and read the",
        "   Ascendant (AC) on the eastern horizon, the MC on the meridian.",
        "§7 The wheel.|  Write the AC's sign in house 1 and the rest in order round the wheel; place each body",
        "   at its degree on the 30 ticks of its sign's house; draw the AC and MC lines.",
    ], fs=6.8, step=3.55)
    heading(ax, 16, 226, "Houses: three ways, one wheel", 9)
    lines(ax, 16, 220.8, [
        "§Whole sign|  (the wheel's own): each sign is a house, the AC's sign the first. Nothing to calculate.",
        "§Equal from the AC:|  each cusp 30° on from the AC's degree; mark the cusps on the same ticks.",
        "§Equal from the MC:|  the MC's degree begins the 10th; each cusp 30° on from there.",
        "§Aspects by sign:|  same sign, conjunct; 2 signs apart, sextile; 3, square; 4, trine; 6, opposite.",
    ], fs=6.8, step=3.55)
    b = BIRTH
    heading(ax, 16, 201, f"Worked: {b['name']}, {b['date']:%-d %B %Y}, {int(b['clock']):02d}:{round(b['clock'] % 1 * 60):02d} "
            f"SAST, {b['place']} ({abs(b['lat']):.2f}° S, {b['lon']:.2f}° E)", 8.6)
    lmt = b["clock"] + 4 * (b["lon"] - 15 * b["zone"]) / 60
    txt(ax, 16, 195.6, f"Local mean time {int(lmt):02d}:{round(lmt % 1 * 60):02d}. After 18:00, so every sheet is read "
        "on its box dated 9 January; the planets' sheets count around the Sun.", 6.4, va="top", color="#555")
    yy = table(ax, 16, 190.8, ["body", "from", "sheet", "correction", "by hand", "ephemeris"], rows,
               [18, 52, 18, 26, 18, 20], fs=6.4, rh=4.1)
    table(ax, 16, yy - 2.5, ["angle", "from", "", "", "by hand", ""],
          [["AC", "Heliomeridial, reading A", "", "", deg(A), ""], ["MC", "Heliomeridial, reading A", "", "", deg(M), ""]],
          [18, 52, 18, 26, 18, 20], fs=6.4, rh=4.1)
    s1 = int(A // 30)
    lines(ax, 16, yy - 17, [
        f"§Houses, whole sign:|  1st {SIGNS[s1]}, 10th {SIGNS[(s1 + 9) % 12]}, the MC ({deg(M)}) in the "
        f"{((int(M // 30) - s1) % 12) + 1}th house.",
    ], fs=6.6, step=3.6)
    wheel(ax, 105, 74, 44, chart)
    txt(ax, 16, 24, "Red: the angles, the AC's sign the first house. Overleaf: the Moon tables and a blank wheel.",
        6.4, va="top", color="#555")
    pdf.savefig(fig); plt.close(fig)

def moon_page(pdf):
    fig, ax = page()
    txt(ax, 16, 289, "The Moon: from the count to her true place", 14, weight="bold", va="top")
    txt(ax, 16, 282.4, "The 29- and 30-day months keep the Moon's phase on the right day for life. Her oval "
        "orbit and the hour of the day do the rest: three small additions.", 7.2, va="top", color="#555")
    heading(ax, 16, 275, "Four Steps", 9)
    lines(ax, 16, 269.8, [
        "§1 East of the Sun.|  Day n of the Moon–Sun sheet, and h hours since the 18:00 that began it:",
        "   table A, plus 0.51° for each hour.",
        "§2 Her oval.|  The year's first perigee from table C; subtract it from the day of the year (with the",
        "   hour, in tenths of a day, Universal Time), take off the largest step in table D; table B, by those days.",
        "   Before the year's first perigee, use last year's and add 365 (366 after a leap year).",
        "§3 The Sun's oval.|  Table E, by the Sun's sign.",
        "§4 Add.|  Moon = the Sun's degree + A + B + E.",
    ], fs=6.8, step=3.55)
    # A: elongation by day
    heading(ax, 16, 244, "A  East of the Sun, at 18:00", 8.4)
    rowsA = [[str(n), f"{elong(n):.1f}", str(n + 15), f"{elong(n + 15):.1f}"] for n in range(1, 16)]
    table(ax, 16, 239.8, ["day", "°", "day", "°"], rowsA, [9, 13, 9, 13], fs=6.2, rh=3.5)
    # B: oval by days since perigee
    heading(ax, 66, 244, "B  Her oval", 8.4)
    rowsB = [[str(k), f"{oval(k):+.1f}", str(k + 14), f"{oval(k + 14):+.1f}"] for k in range(14)]
    table(ax, 66, 239.8, ["days", "°", "days", "°"], rowsB, [9, 12, 9, 12], fs=6.2, rh=3.5)
    # E: sun term
    heading(ax, 116, 244, "E  The Sun's oval", 8.4)
    rowsE = [[GLYPH[s], f"{sun_term(s):+.1f}"] for s in range(12)]
    table(ax, 116, 239.8, ["Sun in", "°"], rowsE, [11, 12], fs=6.2, rh=3.5)
    # D: perigee steps
    heading(ax, 148, 244, "D  Perigee steps", 8.4)
    rowsD = [[str(n), f"{OFFSETS[n]:.1f}"] for n in range(14)]
    table(ax, 148, 239.8, ["n", "days"], rowsD, [8, 13], fs=6.2, rh=3.5)
    txt(ax, 172, 239.8, "Day of year\nbefore each\nmonth:", 5.8, va="top", linespacing=1.3)
    cum = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    for i, c in enumerate(cum):
        txt(ax, 172, 228.5 - 3.3 * i, f"{datetime.date(2001, i + 1, 1):%b} {c}", 5.9, va="top")
    txt(ax, 172, 188.5, "leap years:\n+1 from Mar", 5.6, va="top", linespacing=1.3, color="#555")
    # C: first perigee by year
    heading(ax, 16, 180, "C  The year's first perigee: January day and tenths, Universal Time", 8.4)
    cols = ["year"] + [f"+{i}" for i in range(10)]
    rowsC = []
    for dec in range(1900, 2101, 10):
        r = [str(dec)]
        for i in range(10):
            y = dec + i
            r.append(f"{first_perigee(y):.1f}" if y <= 2100 else "")
        rowsC.append(r)
    table(ax, 16, 175.6, cols, rowsC, [12] + [15.5]*10, fs=6.1, rh=3.55)
    p81, p80 = round(first_perigee(1981), 1), round(first_perigee(1980), 1)
    since = 8.7 + 366 - p80
    step = max(o for o in OFFSETS if o <= since)
    lines(ax, 16, 94, [
        f"§Example:|  8 January 1981, 18:41 SAST = 16:41 UT, day 8.7. Before 1981's first perigee ({p81:.1f}): take 1980's,",
        f"   {p80:.1f}, and add 366 (1980 was a leap year): 8.7 + 366 − {p80:.1f} = {since:.1f}; less step {OFFSETS.index(step)} "
        f"({step:.1f}) leaves {since - step:.1f}: {round(since - step)} days in table B, {oval(round(since - step)):+.1f}°.",
    ], fs=6.6, step=3.6)
    txt(ax, 16, 76, "Checked against the Moon's true place for 200 years, the day boxes set on the mean New Moon: "
        "half of all readings within 0.9°, nine in ten within 1.6°,", 6, va="top", color="#555")
    txt(ax, 16, 72.6, "every one within 3°. By the 12°-a-day count alone: half within 4°, the worst 16°. The sheet's own wobble "
        "(at most 11½ hours, 6°) adds where it falls.", 6, va="top", color="#555")
    pdf.savefig(fig); plt.close(fig)

def wheel_page(pdf, title, chart, foot):
    fig, ax = page()
    txt(ax, 16, 289, title, 14, weight="bold", va="top")
    wheel(ax, 105, 172, 82, chart)
    y = 76
    if chart is None:
        heading(ax, 16, y, "Name, date, clock time, place", 8.6)
        for i in range(3): line(ax, (16, y - 9 - 7*i), (194, y - 9 - 7*i), lw=0.3, color=GREY)
        heading(ax, 16, y - 33, "Bodies and angles: sign and degree", 8.6)
        names = ["☉", "☽", "☿", "♀", "♂", "♃", "♄", "☊", "AC", "MC"]
        for i, nme in enumerate(names):
            x = 16 + 18 * i
            txt(ax, x + 6, y - 40, nme, 9, ha="center", va="center")
            line(ax, (x, y - 48), (x + 13, y - 48), lw=0.3, color=GREY)
    else:
        lines(ax, 16, y, foot, fs=6.8, step=3.6)
    pdf.savefig(fig); plt.close(fig)

def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default="../print/Heliomeridial_Chart.pdf")
    a = ap.parse_args()
    rows, bodies, A, M = example()
    with PdfPages(a.out) as pdf:
        chart = dict(s1=int(A // 30), asc=A, mc=M, bodies=bodies)
        method(pdf, rows, A, M, chart)
        moon_page(pdf)
        wheel_page(pdf, "The Wheel: whole sign, by hand", None, None)
    print("wrote", a.out)

if __name__ == "__main__":
    main()
