"""Heliomeridial Survivor: the sky writes its own dial.

One sheet, no moving parts: a level disc and a gnomon one fifth of its diameter
tall. Altitude rings and rim bearings are the same at every latitude; everything
else (meridian, latitude, date, hours, zodiac) the Sun and stars draw on it.
Pages 2-3 are the method and the almanac, also for drawing it full size on the ground.

Code GPL-3.0, content CC BY-SA 4.0, Aidan John Walsh.
"""
import math
import argparse
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle, Rectangle, Polygon

INK = "#111111"; ACC = "#800000"; GREY = "#8a8a8a"; FONT = "DejaVu Sans"
EPS = 23.44
G = 36.0            # gnomon height, mm (to the pinhole)
R = 2.5 * G         # disc radius: two and a half gnomons (gnomon = 20% of diameter)
RIM_ALT = math.degrees(math.atan(G / R))   # 21.80°: the sun the rim still catches
GLYPH = "♈♉♊♋♌♍♎♏♐♑♒♓"
CRED = "Heliomeridial Survivor · Aidan John Walsh · github.com/KonchokChoepel · CC BY-SA 4.0"
TITLE = "Heliomeridial Survivor: the sky writes its own dial"

# ---------------------------------------------------------------- astronomy
def cot(a): return 1 / math.tan(math.radians(a))
def ring_r(alt, g=G): return g * cot(alt)               # spot on this ring <=> Sun at alt
def decl(lam): return math.degrees(math.asin(math.sin(math.radians(EPS)) * math.sin(math.radians(lam))))
def amplitude(dec, lat):                                 # rising bearing from the E-W line
    x = math.sin(math.radians(dec)) / math.cos(math.radians(lat))
    return None if abs(x) > 1 else math.degrees(math.asin(x))
def hour_angle_line(lat, H):                             # hour line at the pole point, from the meridian
    return math.degrees(math.atan(math.sin(math.radians(lat)) * math.tan(math.radians(H))))
def ra(lam):
    l = math.radians(lam); e = math.radians(EPS)
    return math.degrees(math.atan2(math.sin(l) * math.cos(e), math.cos(l))) % 360
def oblique_asc(lam, lat):
    x = math.tan(math.radians(decl(lam))) * math.tan(math.radians(lat))
    return None if abs(x) > 1 else (ra(lam) - math.degrees(math.asin(x))) % 360
def sign_minutes(i, lat):
    a, b = oblique_asc(30*i, lat), oblique_asc(30*i + 30, lat)
    return round(((b - a) % 360) * 4)
def tip(lat, dec, H):                                    # shadow tip / spot, gnomon units, (east, poleward)
    p, d, h = map(math.radians, (lat, dec, H))
    e = -math.cos(d) * math.sin(h)
    n = math.cos(p) * math.sin(d) - math.sin(p) * math.cos(d) * math.cos(h)
    u = math.sin(p) * math.sin(d) + math.cos(p) * math.cos(d) * math.cos(h)
    if u <= 1e-9: return None
    return -e / u, -n / u

# ---------------------------------------------------------------- drawing
def page():
    fig = plt.figure(figsize=(210/25.4, 297/25.4))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 210); ax.set_ylim(0, 297)
    ax.set_aspect("equal"); ax.axis("off")
    ax.text(105, 5, CRED, ha="center", fontsize=5.5, color="#555", family=FONT)
    return fig, ax

def P(cx, cy, r, th):                                    # th: degrees clockwise from top
    t = math.radians(th); return cx + r*math.sin(t), cy + r*math.cos(t)

def line(ax, a, b, **kw):
    kw.setdefault("color", INK); kw.setdefault("lw", 0.4)
    ax.plot([a[0], b[0]], [a[1], b[1]], solid_capstyle="butt", **kw)

def txt(ax, x, y, s, fs=7, **kw):
    kw.setdefault("family", FONT); kw.setdefault("color", INK)
    ax.text(x, y, s, fontsize=fs, **kw)

def scalebar(ax, x, y, L=100, label="check: this bar must measure 100 mm (print at 100%, no scaling)"):
    line(ax, (x, y), (x+L, y), lw=0.8)
    for k in range(0, int(L)+1, 10): line(ax, (x+k, y), (x+k, y+(2 if k % 50 else 3.5)), lw=0.5)
    txt(ax, x+L/2, y-3, label, 5.8, ha="center")

def disc(ax, cx, cy):
    ax.add_patch(Circle((cx, cy), R, fill=False, lw=1.1, ec=INK))
    # altitude rings
    for A in range(25, 90, 5):
        r = ring_r(A)
        major = A % 10 == 0
        ax.add_patch(Circle((cx, cy), r, fill=False, lw=0.45 if major else 0.3,
                            ec="#444" if major else GREY, ls="-" if major else (0, (2, 1.5))))
        if A in (75, 85): continue
        for side in (1, -1):
            yy = cy + side*r
            txt(ax, cx + 1.2, yy + (0.9 if side > 0 else -0.9), f"{A}°", 4.6,
                ha="left", va="bottom" if side > 0 else "top", color=ACC if A == 45 else INK)
    # meridian and E-W line
    line(ax, (cx, cy-R), (cx, cy+R), lw=0.55)
    line(ax, (cx-R, cy), (cx+R, cy), lw=0.4, ls=(0, (3, 2)))
    # rim bearings: degrees from the E-W line
    for b in range(0, 360, 1):
        L = 3.5 if b % 10 == 0 else (2.2 if b % 5 == 0 else 1.0)
        line(ax, P(cx, cy, R, b), P(cx, cy, R-L, b), lw=0.35 if b % 5 == 0 else 0.2)
    for b in range(0, 360, 10):
        v = abs(90 - (b % 180))      # 0 on the E-W line, 90 on the meridian
        if b % 90 == 0: continue
        x, y = P(cx, cy, R-6, b)
        ax.text(x, y, f"{v}", ha="center", va="center", fontsize=4.6, rotation=-b,
                family=FONT, rotation_mode="anchor", color=INK)
    # sides
    txt(ax, cx-2, cy+R+1.6, "POLE SIDE", 7, ha="right", va="bottom", weight="bold")
    txt(ax, cx+2, cy+R+1.6, "toward the pole you raise", 5.2, ha="left", va="bottom")
    txt(ax, cx-2, cy-R-1.6, "EQUATOR SIDE", 7, ha="right", va="top", weight="bold")
    txt(ax, cx+2, cy-R-1.6, "the pole point: the night thread", 5.2, ha="left", va="top")
    for th, s in ((270, "W  in the north\nE  in the south"), (90, "E  in the north\nW  in the south")):
        x, y = P(cx, cy, R-17, th)
        txt(ax, x, y, s, 5, ha="center", va="center", linespacing=1.3)
    # rim note and the 45° ring
    x, y = P(cx, cy, R+2.2, 315)
    txt(ax, x, y, "rim: Sun at 21.8°", 5.2, ha="right", va="bottom", color=ACC, rotation=45)
    x, y = P(cx, cy, ring_r(45)+1.5, 225)
    txt(ax, x, y, "45° ring = one gnomon", 4.6, ha="right", va="top", color=ACC)
    # centre
    ax.add_patch(Circle((cx, cy), 1.4, fill=False, lw=0.5, ec=INK))
    line(ax, (cx-3, cy), (cx+3, cy), lw=0.5); line(ax, (cx, cy-3), (cx, cy+3), lw=0.5)

def ankh_gnomon(ax, x, yfold):
    """Cut-out ankh gnomon: pinhole at the loop's centre, exactly G above the fold."""
    half = math.radians(EPS); rr = 8.0; c = rr / math.sin(half)       # droplet apex 46.88°
    yc = yfold + G; apex = yc - c
    pts = [(x, apex)]
    for k in range(101):
        a = -half + (math.pi + 2*half)*k/100          # tangent to tangent, over the top
        pts.append((x + rr*math.cos(a), yc + rr*math.sin(a)))
    pts.append((x, apex))
    ax.add_patch(Polygon(pts, closed=True, fill=False, lw=0.8, ec=INK))
    ax.add_patch(Rectangle((x-13, apex-5.5), 26, 5.5, fill=False, lw=0.8, ec=INK))   # crossbar
    ax.add_patch(Rectangle((x-3, yfold), 6, apex-5.5-yfold, fill=False, lw=0.8, ec=INK))
    ax.add_patch(Rectangle((x-10, yfold-8), 20, 8, fill=False, lw=0.8, ec=INK))     # foot
    line(ax, (x-10, yfold), (x+10, yfold), lw=0.5, ls=(0, (1.2, 1)))
    ax.add_patch(Circle((x, yc), 0.45, color=INK))
    ax.add_patch(Circle((x, yc), 2.2, fill=False, lw=0.3, ec=ACC))
    txt(ax, x-2.2, apex+2.5, "46.88°", 4.2, ha="right", va="center", color=ACC)
    txt(ax, x, yfold-4, "glue foot", 4.6, ha="center", va="center")
    txt(ax, x+11.5, yfold+0.4, "fold", 4.6, ha="left", va="center")
    txt(ax, x-9.5, yc, "pierce:\npinhole", 4.6, ha="right", va="center", color=ACC, linespacing=1.2)
    # height check
    line(ax, (x+16, yfold), (x+16, yc), lw=0.5, color=ACC)
    line(ax, (x+14.5, yc), (x+17.5, yc), lw=0.5, color=ACC); line(ax, (x+14.5, yfold), (x+17.5, yfold), lw=0.5, color=ACC)
    txt(ax, x+17.5, (yfold+yc)/2, f"{G:.0f} mm", 4.8, ha="left", va="center", color=ACC, rotation=90)

def table(ax, x, y, cols, rows, widths, fs=5.6, rh=3.3, head_fs=None):
    head_fs = head_fs or fs
    cx = x
    for c, w in zip(cols, widths):
        txt(ax, cx + w - 0.5, y, c, head_fs, ha="right", va="top", weight="bold")
        cx += w
    line(ax, (x, y - rh + 0.3), (x + sum(widths), y - rh + 0.3), lw=0.3)
    yy = y - rh - 0.4
    for r in rows:
        cx = x
        for k, (v, w) in enumerate(zip(r, widths)):
            txt(ax, cx + w - 0.5, yy, v, fs, ha="right", va="top")
            cx += w
        yy -= rh
    return yy

def heading(ax, x, y, s, fs=9):
    txt(ax, x, y, s, fs, weight="bold", va="top", color=ACC)

def lines(ax, x, y, body, fs=7.2, step=3.75):
    """One line each. '§head|rest' sets head in bold; '§text' sets the line bold."""
    for l in body:
        if l.startswith("§") and "|" in l:
            head, rest = l[1:].split("|", 1)
            t = ax.text(x, y, head, fontsize=fs, va="top", weight="bold", family=FONT, color=INK)
            r = ax.figure.canvas.get_renderer()
            bb = t.get_window_extent(r).transformed(ax.transData.inverted())
            txt(ax, bb.x1, y, rest, fs, va="top")
        elif l.startswith("§"):
            txt(ax, x, y, l[1:], fs, va="top", weight="bold")
        else:
            txt(ax, x, y, l, fs, va="top")
        y -= step
    return y

def atlas(ax, x0, y0, r=8.4, gap=19):
    """The year's record at every 10° of latitude, gnomon 20% of the diameter."""
    s = r / 2.5
    for i, lat in enumerate(range(0, 91, 10)):
        cx, cy = x0 + i*gap, y0
        ax.add_patch(Circle((cx, cy), r, fill=False, lw=0.4, ec=INK))
        for Hh in range(-180, 181, 15):
            pts = [tip(lat, d/4, Hh) for d in range(-94, 95, 4)]
            pts = [q for q in pts if q and q[0]**2 + q[1]**2 <= 6.25]
            if len(pts) > 1:
                line(ax, (cx+pts[0][0]*s, cy+pts[0][1]*s), (cx+pts[-1][0]*s, cy+pts[-1][1]*s), lw=0.2, color=GREY)
        for dec, ls in ((-EPS, "-"), (EPS, "-"), (0, (0, (1.5, 1)))):
            seg = []
            for k in range(-720, 721):
                q = tip(lat, dec, k/4)
                if q and q[0]**2 + q[1]**2 <= 6.25: seg.append((cx+q[0]*s, cy+q[1]*s))
                elif len(seg) > 1:
                    ax.plot(*zip(*seg), lw=0.6, color=ACC, ls=ls); seg = []
                else: seg = []
            if len(seg) > 1: ax.plot(*zip(*seg), lw=0.6, color=ACC, ls=ls)
        if 0 < lat:
            c = cot(lat)
            if c <= 2.5: ax.add_patch(Circle((cx, cy - c*s), 0.7, fill=False, lw=0.4, ec=INK))
        ax.add_patch(Circle((cx, cy), 0.35, color=INK))
        txt(ax, cx, cy - r - 1.6, f"{lat}°", 5.5, ha="center", va="top")

# ---------------------------------------------------------------- pages
def front(pdf):
    fig, ax = page()
    txt(ax, 105, 291, TITLE, 13, ha="center", va="top", weight="bold")
    txt(ax, 105, 284.6, "one sheet, no moving parts · works at any latitude, either hemisphere · "
        "the full-size ground version and the almanac overleaf", 6.2, ha="center", va="top", color="#555")
    cx, cy = 105, 184
    disc(ax, cx, cy)
    ankh_gnomon(ax, 26, 24)
    txt(ax, 8, 86, "ANKH GNOMON", 7.5, weight="bold", va="top")
    lines(ax, 8, 82, ["Cut out on card. Fold the foot back", "square at the dots; glue it with the",
                      "pinhole straight over the centre cross", "(sight it from two sides). No card?",
                      "A pin from beneath, its tip 36 mm up."], fs=5.2, step=2.6)
    X = 52
    heading(ax, X, 86, "Read the disc: from the sky, no clock", 8.4)
    y = lines(ax, X, 80.6, [
        "§1 Set.|  Level (water stands still on it), the pinhole above the centre, in sun.",
        "§2 Meridian.|  Mark the light spot's crossing of one ring before noon and after; lay a thread on",
        "   the ground along the halfway bearing. Turn the disc onto it, POLE SIDE to the raised pole.",
        "§3 Sun's height.|  The ring under the spot is the Sun's altitude, any moment of the day.",
        "§4 Latitude by day.|  At an equinox, the noon ring A gives latitude 90 − A.",
        "§5 Latitude by night.|  A thread from the pinhole, taut to the meridian on the EQUATOR SIDE. Disc at",
        "   a table's edge, sight up the thread from below; slide its end until it points at the sky's pivot.",
        "   The ring under the end is your latitude.",
        "§6 Date and sign.|  Noon ring A: A − (90 − latitude) is the Sun's declination toward your raised pole",
        "   (− toward the other); spot on the equator side, 90 + latitude − A. Its degree: below.",
        "§7 Sunrise.|  The first shadow crosses the rim at the sunrise bearing from the E–W line.",
        "§8 Stars.|  The thread from ring A points at altitude A: a star's highest gives its declination, as §6.",
        "§9 Hours, Ascendant, MC.|  Draw them from your marks: overleaf.",
    ], fs=5.85, step=2.95)
    def nm(l): return f"{GLYPH[int(l//30) % 12]}{int(l % 30)}"
    cols = ["declination"] + [f"{decl(10*k):.1f}°" for k in range(10)]
    rows = [["toward the north pole"] + [" ".join(nm(l) for l in sorted({10*k, (180-10*k) % 360})) for k in range(10)],
            ["toward the south pole"] + [" ".join(nm(l) for l in sorted({180+10*k, (360-10*k) % 360})) for k in range(10)]]
    txt(ax, X, y - 1.2, "The Sun's degree from its declination (each decan of the 36 Calendars):", 5.9, va="top", weight="bold")
    table(ax, X, y - 5.4, cols, rows, [25] + [12.3]*10, fs=5.5, rh=3.3)
    scalebar(ax, 100, 13)
    line(ax, (56, 13), (56+G, 13), lw=0.8, color=ACC)
    for k in (0, G): line(ax, (56+k, 13), (56+k, 16), lw=0.5, color=ACC)
    txt(ax, 56+G/2, 10, "gnomon: 36 mm", 5.8, ha="center", color=ACC)
    pdf.savefig(fig); plt.close(fig)
    return fig

def manual(pdf):
    fig, ax = page()
    txt(ax, 16, 289, "Heliomeridial Survivor: the method", 14, weight="bold", va="top")
    txt(ax, 16, 282.2, "A level disc, a gnomon one fifth of its diameter tall, a cord, pebbles. "
        "The sky draws the rest, the same at every latitude.", 7.2, va="top", color="#555")
    y = 275
    blocks = [
        ("Make It: on paper, or full size on the ground", [
            "Paper: the front of this sheet, glued to card, with its ankh gnomon. Or scale it: any gnomon,",
            "and the rim at two and a half gnomons (lay the gnomon down twice, then fold it in half once more).",
            "Ground: a straight stick for the gnomon, plumbed true with a stone on a cord, a notch or loop at",
            "its top as the nodus; the ground levelled until water stands still. Knot a cord at every gnomon",
            "length and half length and scribe the rings from the foot (radii in the almanac, overleaf).",
            "The bigger the gnomon, the finer every reading; a loop or pinhole beats a bare tip, because",
            "a shadow's end blurs by the width of the Sun, and a pinhole's spot does not.",
        ]),
        ("First Day: the meridian", [
            "Mark the spot where it crosses a ring in the morning, and again where it crosses the same ring in",
            "the afternoon. Halve the angle between the two: that is the meridian, the line of every noon.",
            "At right angles lies east–west. Each day the spot comes nearest the foot on the meridian.",
        ]),
        ("First Night: the pole point, and your latitude", [
            "Lie with your eye at the ground on the equator side of the gnomon, on the meridian. Move in or",
            "out until the stars circle the nodus and the point they circle sits on it. That is the pole",
            "point; the ring there is your latitude. On paper, sight up a thread from the pinhole (front, §5).",
            "In the south, the pole lies where the Southern Cross's long axis, extended, meets the line",
            "bisecting the Pointers at right angles. In the north, Polaris is within a degree of it.",
            "Below 22° latitude the pole point lies beyond the rim: extend the meridian on the ground.",
        ]),
        ("The Polar Cord: Earth's axis, made", [
            "Stretch a cord taut from the nodus to the pole point. It lies parallel to Earth's axis: by day",
            "its shadow is the hour hand at any latitude, by night the sky turns about it.",
        ]),
        ("The Hours: compass and cord", [
            "Divide a circle into 24: step its radius six times round it, then halve each part twice (15°).",
            "Hold it square to the polar cord to read the cord's shadow, or draw the hour lines on the disc:",
            "from the pole point, at the almanac's angles from the meridian, morning lines on the west side.",
            "By hand: the equinox line crosses the meridian at the noon spot Q (ring 90 − latitude). Stretch",
            "the cord from the nodus to Q, lay that length along the meridian from Q toward the pole point to",
            "find C, and from C draw rays every 15°. Join each ray's crossing of the equinox line to the pole",
            "point: the hour lines, in Sun time. Before 6 and after 18, extend the opposite hour (5 am on 5 pm).",
        ]),
        ("The Year: let the Sun write", [
            "Mark the noon spot every day, one pebble a day. The two turning points are the solstices; the",
            "noon spots crowd there and spread at the equinoxes. An equinox is the day the sunrise and",
            "sunset shadows lie on one straight line, east–west. Count the days: about 186 with the Sun north",
            "of the equator, 179 south of it; the difference is Earth's oval orbit.",
            "Each noon, §6 on the front gives the declination; the almanac turns it into the degree, ten by ten:",
            "36 decans of about ten days each, one pebble a decan, the 36 Calendars on the ground.",
        ]),
        ("The Rim: sunrise and starrise", [
            "The first shadow of the day crosses the rim at the sunrise bearing, on the far side; the almanac",
            "gives the bearing of every decan for your latitude, so the rim becomes your zodiac ring. A star",
            "rises at the same bearing every night of your life, and 3 min 56 s earlier each night.",
        ]),
        ("At Night: the Ascendant and the MC", [
            "Ascendant: with the pinhole as a foresight level on the eastern horizon, the ecliptic degree now",
            "rising is the one whose bearing (almanac) matches where the Moon's path, a planet or an ecliptic",
            "star comes up. Two degrees share each bearing; the MC decides between them.",
            "MC: the ecliptic star crossing the meridian, sighted over the pinhole from the equator side.",
            "Rising times: how long each sign takes to cross the horizon at your latitude (almanac).",
        ]),
        ("The Moon: a second, wider band", [
            "Full moonlight casts a faint shadow: high in winter, low in summer, the Sun's opposite. In these",
            "years near the major standstill its band runs past the solstice curves, out to about ±28°.",
        ]),
    ]
    for head, body in blocks:
        heading(ax, 16, y, head, 9)
        y = lines(ax, 16, y - 5.3, body, fs=7.6, step=3.95) - 2.6
    pdf.savefig(fig); plt.close(fig)

def almanac(pdf):
    fig, ax = page()
    txt(ax, 16, 289, "Heliomeridial Survivor: the almanac", 14, weight="bold", va="top")
    heading(ax, 16, 280, "What the Disc Writes: a year at every 10° of latitude", 8.6)
    txt(ax, 16, 275.6, "Pole side up. Red: the solstice curves and the equinox line; grey: hours; "
        "small circle: the pole point.", 6, va="top", color="#555")
    atlas(ax, 20.5, 260)
    y = 243
    lines(ax, 16, y, [
        "0°: noon shadow north half the year, south the other; none at the equinoxes; parallel hours.",
        "10–20°: two shadowless noons, closing on the solstice toward 23.44°.   30–40°: the pole point "
        "on the disc; the noon shadow always poleward.",
        "50°: the winter tip leaves the rim for about 11 weeks; 60°: about 4½ months.   70–80°: under the "
        "midnight Sun the day curves close into ellipses.",
        "90°: no noon, no meridian; day curves are circles, the hours 24 even spokes; the year a ring "
        "at the rim, about six weeks long.",
    ], fs=5.9, step=3.1)

    # decans: declination and sunrise bearing
    heading(ax, 16, 228, "The Decans: declination and rising bearing", 8.6)
    txt(ax, 16, 223.8, "Degrees north of the equator +, south −. Bearing: from the E–W line, toward "
        "the + (north) pole when δ is +. For the Sun, the stars of the ecliptic, the Moon near it.", 5.6, va="top", color="#555")
    lats = [0, 10, 20, 30, 34, 40, 50, 60]
    rows = []
    for k in range(10):
        lam = 10*k
        plus = [lam, 180 - lam] if 0 < lam < 90 else [lam]
        minus = [(180 + l) % 360 for l in plus]
        def nm(l): return f"{GLYPH[int(l//30)]}{int(l % 30)}"
        lab = " ".join(nm(l) for l in plus) + "  |  " + " ".join(nm(l) for l in minus)
        d = decl(lam)
        row = [lab, f"±{d:.1f}°"]
        for lat in lats:
            a = amplitude(d, lat); row.append("—" if a is None else f"{a:.1f}")
        rows.append(row)
    table(ax, 16, 219.6, ["degrees  + | −", "δ"] + [f"{l}°" for l in lats], rows,
          [44, 13] + [15]*8, fs=5.7, rh=3.25)

    # sign rising times
    heading(ax, 16, 181, "Rising Times: minutes for each sign to cross the horizon", 8.6)
    txt(ax, 16, 176.8, "north / south of the equator", 5.6, va="top", color="#555")
    pairs = [(0, 11), (1, 10), (2, 9), (3, 8), (4, 7), (5, 6)]
    rows = []
    for lat in [0, 10, 20, 30, 34, 40, 50, 60]:
        rows.append([f"{lat}°"] + [f"{sign_minutes(a, lat)} / {sign_minutes(a, -lat)}" for a, b in pairs])
    table(ax, 16, 172.6, ["lat"] + [f"{GLYPH[a]} {GLYPH[b]}" for a, b in pairs], rows, [10] + [17]*6, fs=5.7, rh=3.25)

    # ground ring radii
    heading(ax, 132, 181, "Ground Rings", 8.6)
    txt(ax, 132, 176.8, "radius in gnomons, from the foot", 5.6, va="top", color="#555")
    alts = [25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80]
    rows = [[f"{a}°", f"{cot(a):.2f}", f"{b}°", f"{cot(b):.2f}"] for a, b in zip(alts[:6], alts[6:])]
    rows.append(["rim", f"{2.5:.2f}", "(21.8°)", ""])
    table(ax, 132, 172.6, ["ring", "radius", "ring", "radius"], rows, [12, 14, 12, 14], fs=5.7, rh=3.25)
    txt(ax, 132, 145, "The same table is the pole point's distance\nfor each latitude, and the noon spot's for\n"
        "a Sun at that altitude.", 5.6, va="top", linespacing=1.4)

    # hour lines
    heading(ax, 16, 136, "Hour Lines: angle from the meridian at the pole point", 8.6)
    txt(ax, 16, 131.8, "Sun time. Morning lines west of the meridian, afternoon east;\n6 and 18 run east–west "
        "through the pole point.", 5.6, va="top", color="#555", linespacing=1.4)
    hours = [(11, 13), (10, 14), (9, 15), (8, 16), (7, 17)]
    rows = []
    for lat in [10, 20, 30, 34, 40, 50, 60, 70, 80, 90]:
        rows.append([f"{lat}°"] + [f"{hour_angle_line(lat, 15*(12-a)):.1f}°" for a, b in hours])
    table(ax, 16, 124.2, ["lat"] + [f"{a} | {b}" for a, b in hours], rows, [10] + [17]*5, fs=5.7, rh=3.25)

    # polar regions
    heading(ax, 122, 136, "Above the Polar Circles", 8.6)
    lines(ax, 122, 131.8, [
        "66.56°: once a day the ecliptic lies flat on the",
        "horizon, and half the zodiac rises at once.",
        "70–80°: part of the zodiac never sets and the opposite",
        "part never rises. Around ♍ ♎ in the north, ♓ ♈ in the",
        "south, the signs cross the eastern horizon in reverse",
        "order: the Ascendant runs backward.",
        "90°: nothing rises. The ecliptic meets the horizon",
        "at ♈0 and ♎0, always.",
    ], fs=5.9, step=3.1)

    # 24-part circle construction
    heading(ax, 16, 86, "The 24-part Circle: cord only", 8.6)
    cx, cy, rr = 40, 52, 22
    ax.add_patch(Circle((cx, cy), rr, fill=False, lw=0.7, ec=INK))
    for k in range(24):
        th = 15*k
        major = k % 4 == 0
        line(ax, (cx, cy), P(cx, cy, rr, th), lw=0.5 if major else 0.25, color=INK if major else GREY)
    for k in range(6):
        ax.add_patch(Circle(P(cx, cy, rr, 60*k), 1.0, fill=False, lw=0.5, ec=ACC))
    for k in range(24):
        h = k % 24
        x, y = P(cx, cy, rr + 3.2, 15*k)
        txt(ax, x, y, f"{h}", 4.6, ha="center", va="center")
    lines(ax, 70, 76, [
        "1  Scribe a circle with the cord.",
        "2  Keep the cord at that radius and step it round the circle: six steps (red) close it.",
        "3  Halve each sixth by crossing two equal arcs from its ends: twelve.",
        "4  Halve again: twenty-four, fifteen degrees each.",
        "5  Set it square to the polar cord, the cord through its centre and 12 at its lowest",
        "   point. The cord's shadow gives the hour on the face the Sun lights; on the other",
        "   face the hours run the other way round. Laid level, it gives bearings in 15° steps.",
    ], fs=6.4, step=3.5)
    lines(ax, 70, 44, [
        "§Gnomon 20% of the diameter: the rim catches the Sun down to 21.8°, one degree",
        "§below Earth's tilt. Every number on this sheet holds for any size: only the ratio counts.",
    ], fs=6.2, step=3.4)
    pdf.savefig(fig); plt.close(fig)

def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default="../print/Heliomeridial_Survivor.pdf")
    a = ap.parse_args()
    with PdfPages(a.out) as pdf:
        front(pdf); manual(pdf); almanac(pdf)
    print("wrote", a.out)

if __name__ == "__main__":
    main()
