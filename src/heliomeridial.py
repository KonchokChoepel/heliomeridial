import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle, Wedge, Rectangle, Polygon
from astro import eot_min, jd, sun_lon, mean_lon, lam_of_ra
import datetime
import argparse
LON, ZM, ZONE, PLACE = None, None, None, None   # set by main(); None = universal edition

INK = "#111111"; ACC = "#800000"; FONT = "DejaVu Sans"
EPS = 23.44
GLYPH = "♈♉♊♋♌♍♎♏♐♑♒♓"
CRED = "Heliomeridial: Calendar Compass Clock · Aidan John Walsh · github.com/KonchokChoepel · CC BY-SA 4.0"


def _clock():
    from astro import jd as J
    rows = []
    for k in range(0, 366*4):
        j = J(2027, 3, 1) + k*0.25
        rows.append((sun_lon(j), lam_of_ra(mean_lon(j)), j))
    out = []
    for deg in range(360):
        best = min(rows, key=lambda r: abs(((r[0]-deg+180) % 360)-180))
        out.append((deg, best[1]))
    months = []
    for m in range(1, 13):
        d = datetime.date(2027, m, 1); j = J(2027, m, 1, 12)
        months.append((d.strftime("%b"), lam_of_ra(mean_lon(j))))
    return out, months
CLOCK, MONTHS = _clock()

def page():
    fig = plt.figure(figsize=(210/25.4, 297/25.4))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 210); ax.set_ylim(0, 297)
    ax.set_aspect("equal"); ax.axis("off")
    ax.text(105, 6, CRED, ha="center", fontsize=5.5, color="#555", family=FONT)
    return fig, ax

def P(cx, cy, r, th):  # th: degrees clockwise from top
    t = math.radians(th); return cx + r*math.sin(t), cy + r*math.cos(t)

def ring(ax, cx, cy, ro, ri, lw=0.8):
    ax.add_patch(Circle((cx, cy), ro, fill=False, lw=lw, ec=INK))
    if ri: ax.add_patch(Circle((cx, cy), ri, fill=False, lw=lw, ec=INK))

def tick(ax, cx, cy, r0, r1, th, lw=0.3, c=INK):
    a, b = P(cx, cy, r0, th), P(cx, cy, r1, th)
    ax.plot([a[0], b[0]], [a[1], b[1]], lw=lw, color=c, solid_capstyle="butt")

FS = 1.0        # font scale (Lite prints the parts at reduced size)
LITE = False

def T(ax, *a, keep=False, **kw):
    """Text inside a part: scaled with the part; Lite keeps titles only."""
    fs = kw.get("fontsize", 10)
    if LITE and fs < 9 and not keep: return
    kw["fontsize"] = fs*FS
    ax.text(*a, **kw)

def lab(ax, cx, cy, r, th, s, fs, c=INK, w="normal", upright=False):
    fs = fs*FS
    x, y = P(cx, cy, r, th)
    rot = 0 if upright else -th
    ax.text(x, y, s, ha="center", va="center", fontsize=fs, rotation=rot, color=c,
            fontweight=w, family=FONT, rotation_mode="anchor")

def scalebar(ax, x, y):
    ax.plot([x, x+100], [y, y], lw=0.8, color=INK)
    for k in range(0, 101, 10): ax.plot([x+k, x+k], [y, y+(2 if k % 50 else 3.5)], lw=0.5, color=INK)
    ax.text(x+50, y-3, "check: this bar must measure 100 mm (print at 100%, no scaling)", ha="center", fontsize=6, family=FONT)

def cross(ax, cx, cy, s=3):
    ax.plot([cx-s, cx+s], [cy, cy], lw=0.4, color=INK); ax.plot([cx, cx], [cy-s, cy+s], lw=0.4, color=INK)

# ---------- 1. Horizon ring ----------
def horizon(ax, cx, cy):
    ro, ri, notch = 94, 76, 79
    ring(ax, cx, cy, ro, ri)
    for a in range(360):
        L = 1.2 if a % 5 else (2.2 if a % 10 else 3.2)
        tick(ax, cx, cy, ri, ri+L, a, lw=0.25 if a % 10 else 0.45)
    for a in range(0, 360, 10):
        if a % 90: lab(ax, cx, cy, ri+5.2, a, f"{a}", 4.6)
    pts = ["N","NNE","NE","ENE","E","ESE","SE","SSE","S","SSW","SW","WSW","W","WNW","NW","NNW"]
    for i, p in enumerate(pts):
        a = i*22.5; big = len(p) == 1
        lab(ax, cx, cy, ri+11.5, a, p, 11 if big else 6, c=ACC if big else INK, w="bold" if big else "normal")
    lab(ax, cx, cy, ri+16, 90, "rising", 5.5, c=ACC); lab(ax, cx, cy, ri+16, 270, "setting", 5.5, c=ACC)
    for a in (0, 180):   # notches for the meridian ring
        x0, y0 = P(cx, cy, ri, a);
        w = 2.5
        if a == 0: ax.add_patch(Rectangle((cx-w/2, cy+ri), w, notch-ri, fc="#bbb", ec=INK, lw=0.4))
        else: ax.add_patch(Rectangle((cx-w/2, cy-notch), w, notch-ri, fc="#bbb", ec=INK, lw=0.4))
    T(ax, cx, cy+12, "HORIZON RING", ha="center", fontsize=10, fontweight="bold", family=FONT)
    T(ax, cx, cy+4, "cut on the outer and inner circles;\ncut out the two grey notches\n(card thickness, 3 mm deep)",
            ha="center", va="top", fontsize=6.5, family=FONT, linespacing=1.4)
    T(ax, cx, cy-14, "top face · read the Ascendant\nwhere the disc's rim meets\nthis ring's plane in the east",
            ha="center", va="top", fontsize=6.5, family=FONT, color=ACC, linespacing=1.4)

# ---------- 2. Meridian ring ----------
def meridian(ax, cx, cy):
    ro, ri, rh = 78, 64, 68
    ring(ax, cx, cy, ro, ri)
    # scale: angular distance from the nearer pole (0 at pole, 90 at equator), both sides
    for th in range(360):
        d = th % 180; dist = d if d <= 90 else 180-d
        L = 1.3 if dist % 5 else (2.4 if dist % 10 else 3.4)
        tick(ax, cx, cy, ro-L, ro, th, lw=0.25 if dist % 10 else 0.45)
        if dist % 10 == 0 and dist not in (0, 90):
            lab(ax, cx, cy, ro-6, th, f"{dist}", 5)
    for th in range(0, 360, 10):   # declination from EQ, inner edge
        d = th % 180; dec = abs(90 - d) if d <= 180 else 0
        dec = 90 - (d if d <= 90 else 180 - d)
        if 0 < dec < 90:
            hemi = "N" if (th < 90 or th > 270) else "S"
            lab(ax, cx, cy, ri+3.4, th, f"{dec}{hemi}", 4.2, c=ACC)
    for th, s in ((0, "N"), (180, "S")):
        # straw slot: the axle lies in this ring's plane, so it runs along the ring's width
        w = 3.0
        sgnp = 1 if th == 0 else -1
        x0 = cx - w; x1 = cx + w
        y0 = cy + sgnp*ri; y1 = cy + sgnp*74
        ax.plot([x0, x0, x1, x1], [y0, y1, y1, y0], lw=0.6, color=ACC, ls=(0, (1.5, 1)))
        ax.plot([cx, cx], [y0, cy + sgnp*(ro+3)], lw=0.4, color=ACC)
        lab(ax, cx, cy, ri-4.5, th, f"{s} POLE", 6.5, c=ACC, w="bold")
        lab(ax, cx, cy, ro+2.2, th, "straw slot", 4.5, c=ACC)
    for th in (90, 270):
        tick(ax, cx, cy, ri, ro, th, lw=0.9, c=ACC); lab(ax, cx, cy, ri-3.2, th, "EQ", 6, c=ACC, w="bold")
    T(ax, cx, cy+16, "MERIDIAN RING", ha="center", fontsize=10, fontweight="bold", family=FONT)
    T(ax, cx, cy+8, "black (outer) = degrees from the nearer pole.\nred (inner) = declination, from EQ.\nSet your latitude: the horizon ring's top face\nreads your latitude beside the pole you raise\n(S pole for the Southern Hemisphere,\nN pole for the Northern).",
            ha="center", va="top", fontsize=6.3, family=FONT, linespacing=1.4)
    T(ax, cx, cy-22, "cut the two straw slots (dashed) at the poles.\nread the MC where the disc's rim crosses\nthis ring's plane on the equator ring's ▲ side.",
            ha="center", va="top", fontsize=6.3, family=FONT, color=ACC, linespacing=1.4)

# ---------- 3. Equator ring (two faces) ----------
def equator(ax, cx, cy, face):
    ro, ri = 63, 51
    ring(ax, cx, cy, ro, ri)
    sgn = 1 if face == "N" else -1        # north face: hours run clockwise
    uni = LON is None
    off = 0 if uni else LON - ZM          # degrees: zone clock -> local mean time
    for m in range(0, 24*60, 10):
        th = sgn*(((m/60) - 12)*15 + off)
        L = 1.4 if m % 30 else (2.4 if m % 60 else 3.6)
        tick(ax, cx, cy, ro-L, ro, th, lw=0.25 if m % 60 else 0.5)
    for h in range(24):
        th = sgn*((h-12)*15 + off)
        lab(ax, cx, cy, ro-7, th, f"{h}", 7 if h % 6 else 9, c=ACC if h in (0, 12) else INK, w="bold" if h % 6 == 0 else "normal")
        if not uni:
            thl = sgn*(h-12)*15
            tick(ax, cx, cy, ri, ri+1.2, thl, lw=0.3, c="#777")
            lab(ax, cx, cy, ri+2.8, thl, f"{h}", 4, c="#777")
    lab(ax, cx, cy, ri+5.6, 0, "▲ up", 4.2, c=ACC)
    T(ax, cx, cy+12, "EQUATOR RING", ha="center", fontsize=10, fontweight="bold", family=FONT)
    T(ax, cx, cy+4, (f"{'NORTH' if face=='N' else 'SOUTH'} FACE · faces the {'N' if face=='N' else 'S'} pole\n" + ("local mean time" if uni else f"bold: {ZONE} clock ({PLACE} edition)\ngrey: local mean time (anywhere)")),
            ha="center", va="top", fontsize=6.2, family=FONT, linespacing=1.4)
    T(ax, cx, cy-16, "glue faces back to back, ▲ on ▲.\nTape the ▲ point and its opposite to the\nmeridian ring's EQ marks, ▲ above.",
            ha="center", va="top", fontsize=5.8, family=FONT, linespacing=1.4)

# ---------- 4. Heliomeridial disc (two faces) ----------
def disc(ax, cx, cy, face):
    R = 50
    sgn = -1 if face == "N" else 1        # north face: longitude runs anticlockwise
    ax.add_patch(Circle((cx, cy), R, fill=False, lw=0.8, ec=INK))
    ax.add_patch(Circle((cx, cy), 40, fill=False, lw=0.5, ec=INK))
    for l in range(360):
        th = sgn*l
        L = 1.3 if l % 5 else (2.3 if l % 10 else 3.3)
        if l % 30 == 0: tick(ax, cx, cy, 40, R, th, lw=0.7)
        else: tick(ax, cx, cy, R-L, R, th, lw=0.22 if l % 10 else 0.4)
        if l % 10 == 0 and l % 30: lab(ax, cx, cy, R-5.6, th, f"{l % 30}", 4.2)
    for k in range(12):
        th = sgn*(k*30+15)
        lab(ax, cx, cy, 43.6, th, GLYPH[k] + "︎", 8, c=ACC if k in (0, 3, 6, 9) else INK)
    # clock band: for each Sun degree, the point whose RA is the mean Sun's (absorbs the equation of time)
    ax.add_patch(Circle((cx, cy), 32, fill=False, lw=0.4, ec=INK))
    for deg, pos in CLOCK:
        th = sgn*pos
        L = 1.2 if deg % 5 else (2.2 if deg % 10 else 3.6)
        tick(ax, cx, cy, 40-L, 40, th, lw=0.25 if deg % 10 else 0.45, c=ACC)
        if deg % 30 in (10, 20): lab(ax, cx, cy, 34.8, th, f"{deg%30}", 3.6, c=ACC)
        if deg % 30 == 0: lab(ax, cx, cy, 34.6, th, GLYPH[deg//30] + "\uFE0E", 5, c=ACC)
    for mname, pos in MONTHS:
        th = sgn*pos; tick(ax, cx, cy, 30.5, 32, th, lw=0.45)
        lab(ax, cx, cy, 28.4, th, mname, 3.6)
    # Aries–Libra hinge and Cancer–Capricorn tilt line
    a, b = P(cx, cy, 26, 0), P(cx, cy, 26, 180)
    ax.plot([a[0], b[0]], [a[1], b[1]], lw=0.5, color=INK, ls=(0, (2, 2)))
    a, b = P(cx, cy, 26, sgn*90), P(cx, cy, 26, sgn*270)
    ax.plot([a[0], b[0]], [a[1], b[1]], lw=0.6, color=ACC)
    lab(ax, cx, cy, 21, sgn*90, "tilts to N pole", 4.6, c=ACC)
    lab(ax, cx, cy, 21, sgn*270, "tilts to S pole", 4.6, c=ACC)
    lab(ax, cx, cy, 22, 0, "hinge: square to the axis", 4)
    cross(ax, cx, cy, 2.5)
    T(ax, cx, cy-10, f"HELIOMERIDIAL\n{'NORTH' if face=='N' else 'SOUTH'} FACE\nfaces the {'N' if face=='N' else 'S'} pole",
            ha="center", va="center", fontsize=5.5, keep=True, family=FONT, linespacing=1.3)

def gauge(ax, x, y, short=False):
    b = 22; h = b*math.tan(math.radians(66.56))
    ax.add_patch(Polygon([(x, y), (x+b, y), (x, y+h)], closed=True, fill=False, lw=0.8, ec=INK))
    ax.add_patch(Rectangle((x, y), 3, 3, fill=False, lw=0.4, ec=INK))
    ax.text(x+b-7.5, y+1.6, "66.56°", fontsize=5.5, family=FONT, color=ACC)
    ax.text(x+0.8, y+h-9, "23.44°", fontsize=5.5, family=FONT, color=ACC)
    ax.text(x+b/2+3, y+h/2+1, "skewer edge", fontsize=5.5, family=FONT, rotation=-66.56, ha="center", va="center")
    ax.text(x+b/2, y-2.5, "disc edge (red line → ♋)", fontsize=5.5, family=FONT, ha="center", va="top")
    if short:
        ax.text(x+b/2, y-7, "DROPLET GAUGE", fontsize=7, fontweight="bold", family=FONT, ha="center", va="top")
        return
    ax.text(x+b+6, y+h-2, "DROPLET GAUGE", fontsize=8, fontweight="bold", family=FONT, va="top")
    ax.text(x+b+6, y+h-8, "cut out on card. Lay the long edge on\nthe skewer, pointing to the N-pole end,\nand the bottom edge along the disc's red\nline toward ♋. Half your ankh droplet.",
            fontsize=5.8, family=FONT, va="top", linespacing=1.4)

# ---------- text pages ----------
def textpage(pdf, title, blocks):
    fig, ax = page()
    ax.text(18, 280, title, fontsize=15, fontweight="bold", family=FONT, va="top")
    y = 266
    for head, body in blocks:
        if head:
            ax.text(18, y, head, fontsize=10.5, fontweight="bold", family=FONT, va="top", color=ACC); y -= 6.5
        for line in body:
            ax.text(18, y, line, fontsize=8.4, family=FONT, va="top"); y -= 4.6
        y -= 3.5
    pdf.savefig(fig); plt.close(fig)

def ankh(ax, x, y):
    half = math.radians(23.44); rr = 8; c = rr/math.sin(half)   # droplet: apex angle 46.88°
    apex = (x, y+28)
    cxl, cyl = x, apex[1]+c
    tang = math.pi/2 + half
    pts = [apex]
    for k in range(0, 101):
        t = -half + (math.pi+2*half)*k/100   # around the top of the circle
        a = -math.pi/2 - half - (2*math.pi - (math.pi - 2*half))*k/100
        pts.append((cxl + rr*math.cos(a), cyl + rr*math.sin(a)))
    pts.append(apex)
    ax.add_patch(Polygon(pts, closed=True, fill=False, lw=0.8, ec=INK))
    ax.add_patch(Circle((cxl, cyl), 4.5, fill=False, lw=0.6, ec=INK))
    ax.add_patch(Rectangle((x-14, y+22), 28, 6, fill=False, lw=0.8, ec=INK))   # crossbar
    ax.add_patch(Rectangle((x-3, y-12), 6, 34, fill=False, lw=0.8, ec=INK))    # shaft
    ax.plot([x-3, x+3], [apex[1], apex[1]], lw=0.4, color=INK, ls=(0, (1, 1)))
    ax.text(x, apex[1]+2.2, "46.88°", ha="center", fontsize=4.5, family=FONT, color=ACC)
    ax.text(x+18, y+40, "ANKH SIGHT", fontsize=8, fontweight="bold", family=FONT, va="top")
    ax.text(x+18, y+34, "cut out (and the hole).\nTape the shaft along the\nraised pole end of the\nskewer; fold the loop\nsquare at the dotted line\nto sight along the axis.\nThe droplet's point is\ntwice Earth's tilt.",
            fontsize=5.6, family=FONT, va="top", linespacing=1.4)

def build(out):
    with PdfPages(out) as pdf:
        textpage(pdf, "Heliomeridial: Calendar Compass Clock", [
            ("What It Is: the sky's working model", [
                "A battery-free model of the sky at your place, made to sit beside the 36 Calendars.",
                "The disc is the ecliptic, the Sun's own plane: set right, it stands edge-on to the Sun.",
                "From any one of clock, Sun or calendar, it gives the others, plus the angles of the chart.",
            ]),
            ("You Need: household parts", [
                "Pages 4–7 printed at 100% (check the 100 mm bar) · cereal-box card · glue stick · tape",
                "a 3 mm bamboo skewer · craft knife · 40 cm of thread · a bowl or box with an opening",
                "16–18 cm wide and 9 cm deep · Blu-Tack or hot glue",
            ]),
            ("Build: inside out", [
                "1  Glue prints onto card; cut out. Glue the disc faces back to back (♈ on ♈) and the",
                "   equator faces back to back (▲ on ▲).",
                "2  Pierce the disc centre. Cut the meridian ring's two dashed straw slots and glue a",
                "   12 mm piece of drinking straw into each, lying in the ring's plane along the pole line.",
                "3  Skewer through the disc. Using the droplet gauge, fix the disc at 66.56° to the",
                "   skewer: red line toward ♋ leans to the N-pole end, NORTH face toward the N pole.",
                "4  Tie the thread round the skewer beside the disc centre.",
                "5  Thread the skewer through the two straws, disc at the exact centre,",
                "   turning with the skewer. Tape the ankh sight on the end you will raise.",
                "6  Tape the equator ring inside the meridian ring at right angles: ▲ and its opposite",
                "   on the two EQ marks, NORTH face toward the N pole.",
                "7  Rest the horizon ring on the bowl, the meridian ring standing in its N and S notches;",
                "   prop its lowest point on folded card so it sits snug. (Within 10° of the equator,",
                "   widen the notches so the straws can pass.)",
            ]),
            ("Set Up: once per place", [
                "Slide the meridian ring until the horizon's top face reads your latitude (black scale)",
                "beside the pole you raise: S pole in the south (Cape Town 34°), N pole in the north.",
                "Level the horizon ring. Point its N roughly north (a magnet, or Reading C below).",
            ]),
            ("Your Clock: one adjustment", CLOCKTEXT),
        ])
        textpage(pdf, "Readings: one move each", [
            ("A  The Sky Now: from the clock", [
                "Find today on the disc's inner month band (or the Sun calendar's degree on the red band).",
                "Sighting along the skewer, turn it until that mark sits on the clock time.",
                "ASCENDANT: eye level with the horizon ring, read the rim where it crosses, in the east.",
                "MC: eye level with the meridian ring, read the rim where it crosses, on the ▲ side.",
            ]),
            ("B  The Time: from the Sun, no clock", [
                "Turn the skewer until the disc stands edge-on to the Sun (its shadow thins to a line)",
                "with the Sun's degree on the sunward rim. Today's month mark now points at the clock",
                "time, and the chart's angles read as in A.",
            ]),
            ("C  True North: from the Sun and the clock", [
                "Set the disc as in A, then turn the whole bowl until the disc stands edge-on to the Sun.",
                "The horizon ring's N now points to true north.",
            ]),
            ("D  Your Latitude: from the Sun", [
                "Set as in A with N true, then slide the meridian ring until the disc stands edge-on.",
                "The black scale at the horizon reads your latitude.",
            ]),
            ("E  Any Body: from the 36 Calendars", [
                "Find its sign and degree on the rim (the Moon may sit up to 5° off the disc).",
                "Declination: turn its degree to the meridian ring; read the red scale.",
                "Rises, culminates, sets: turn its degree to the eastern horizon, the meridian, the",
                "western horizon; today's month mark points at the clock time of each.",
                "Direction: stretch the thread from the centre over its degree; read the horizon ring.",
                "Earth: the heliocentric Earth sits on the degree opposite the Sun.",
            ]),
            ("F  Night: the pole", [
                "Sight along the skewer through the ankh loop: it points at the celestial pole. In the",
                "south, that is about four and a half Southern Cross lengths beyond its foot.",
            ]),
        ])
        textpage(pdf, "Worked Examples: checking your build", EXAMPLES)
        fig, ax = page(); horizon(ax, 105, 160); scalebar(ax, 55, 30); pdf.savefig(fig); plt.close(fig)
        fig, ax = page(); meridian(ax, 105, 180); gauge(ax, 20, 38); ankh(ax, 145, 40); scalebar(ax, 55, 17); pdf.savefig(fig); plt.close(fig)
        fig, ax = page(); equator(ax, 105, 218, "N"); equator(ax, 105, 82, "S"); pdf.savefig(fig); plt.close(fig)
        fig, ax = page(); disc(ax, 105, 215, "N"); disc(ax, 105, 92, "S"); scalebar(ax, 55, 25); pdf.savefig(fig); plt.close(fig)

LS = 0.55   # Lite scale

def part(fig, x, y, R, fn, *args):
    """Draw a full-size part, centred at page (x, y) mm, at Lite scale."""
    w = 2*R*LS
    ax = fig.add_axes([(x - w/2)/210, (y - w/2)/297, w/210, w/297])
    ax.set_xlim(-R, R); ax.set_ylim(-R, R); ax.set_aspect("equal"); ax.axis("off")
    fn(ax, 0, 0, *args)

def build_lite(out):
    global LITE, FS
    with PdfPages(out) as pdf:
        fig, ax = page()
        LITE, FS = True, LS
        part(fig, 58, 236, 96, horizon)
        part(fig, 156, 236, 80, meridian)
        part(fig, 45, 145, 64, equator, "N")
        part(fig, 124, 145, 64, equator, "S")
        part(fig, 40, 74, 51, disc, "N")
        part(fig, 104, 74, 51, disc, "S")
        LITE, FS = False, 1.0
        gauge(ax, 160, 52, short=True)
        scalebar(ax, 55, 30)
        ax.text(105, 18, "Heliomeridial Lite: the sky on one sheet", ha="center", fontsize=12, fontweight="bold", family=FONT)
        ax.text(105, 12.5, "instructions overleaf · the full instrument: github.com/KonchokChoepel/heliomeridial",
                ha="center", fontsize=6.5, family=FONT, color="#555")
        pdf.savefig(fig); plt.close(fig)
        textpage(pdf, "Heliomeridial Lite: the sky on one sheet", [
            ("What It Is: the chart's angles by hand", [
                "A working model of the sky at your place. Set your latitude, set the date to the time,",
                "and read the Ascendant and the MC off the rings. It works the same in both hemispheres.",
            ]),
            ("You Need: household parts", [
                "the parts sheet printed at 100% (check the 100 mm bar) · card · glue stick · tape",
                "a bamboo skewer · craft knife · a jar, tin or small bowl 9–10 cm across, 5 cm deep",
            ]),
            ("Build: six steps", [
                "1  Glue the sheet onto card and cut out. Glue the two discs back to back (♈ on ♈),",
                "   and the two equator rings back to back (▲ on ▲).",
                "2  Pierce the disc centre. Cut the meridian ring's dashed slots as wide as a straw;",
                "   glue a short piece of straw into each, in the ring's plane along the pole line.",
                "3  Skewer through the disc. With the droplet gauge, fix the disc at 66.56° to the",
                "   skewer: the red line toward ♋ leans to the N-pole end; NORTH face toward the N pole.",
                "4  Run the skewer through the two straws, disc at the exact centre.",
                "5  Tape the equator ring at right angles inside the meridian ring: ▲ and its opposite",
                "   on the two EQ marks, NORTH face toward the N pole.",
                "6  Rest the horizon ring on the jar, the meridian ring hanging in its N and S notches",
                "   (widen the notches to fit your card); prop its lowest point on folded card.",
            ]),
            ("Set Up: once per place", [
                "Slide the meridian ring until the horizon's top face reads your latitude (black scale)",
                "beside the pole you raise: the S pole in the south, the N pole in the north. Level it,",
                "and point the horizon's N to the north.",
                "Your minutes: the rings read local mean time = clock + 4 min × (your longitude − your",
                "zone's meridian). Cape Town: clock − 46 min. Johannesburg: − 8 min. Durban: + 4 min.",
                "London: 0. New York: + 4 min. Write yours on the equator ring. In summer time, take",
                "one hour off the clock first.",
            ]),
            ("Read A: the angles, from the clock", [
                "Find today on the disc's inner month band. Sighting along the skewer, turn it until",
                "that mark sits on your local mean time on the equator ring.",
                "ASCENDANT: eye level with the horizon ring, read the disc's rim where it crosses, east.",
                "MC: eye level with the meridian ring, read the rim where it crosses, on the ▲ side.",
            ]),
            ("Read B: the time, from the Sun", [
                "Turn the skewer until the disc stands edge-on to the Sun (its shadow thins to a line),",
                "the Sun's degree on the sunward rim. Today's month mark points at local mean time.",
            ]),
            ("Check: Cape Town, 1 Dec 2026, 15:00 SAST", [
                "Latitude 34°, S pole raised, local mean time 14:14.",
                "Expected: ASCENDANT 12° Aries · MC 13° Capricorn. Expect to land within a few degrees.",
            ]),
        ])

def main():
    global LON, ZM, ZONE, PLACE, CLOCKTEXT, EXAMPLES
    ap = argparse.ArgumentParser(description="Print the Heliomeridial for any place.")
    ap.add_argument("--place", help="place name for a clock edition, e.g. 'Cape Town'")
    ap.add_argument("--lon", type=float, help="longitude, degrees east positive")
    ap.add_argument("--zone-meridian", type=float, help="time-zone meridian, degrees (UTC+2 = 30)")
    ap.add_argument("--zone", help="zone name for the label, e.g. SAST")
    ap.add_argument("--out", default="Heliomeridial.pdf")
    ap.add_argument("--lite", action="store_true", help="the one-sheet Lite edition")
    a = ap.parse_args()
    if a.lite:
        build_lite(a.out); return
    if a.lon is not None:
        LON, ZM, ZONE, PLACE = a.lon, a.zone_meridian, a.zone, a.place
        CLOCKTEXT = [
            f"The bold hours read {ZONE} clock time at {PLACE}'s longitude. Anywhere else, use the",
            "grey local-mean-time numbers: clock + 4 min × (your longitude − zone meridian).",
            "Daylight saving in force: take one hour off the clock first.",
        ]
    else:
        CLOCKTEXT = [
            "The hours read local mean time: clock + 4 min × (your longitude − zone meridian),",
            "a fixed number of minutes for your place; write yours on the ring. Daylight saving in",
            "force: take one hour off the clock first. A ring reading your own clock directly can be",
            "printed from the project page.",
        ]
    ct = (lambda: "15:00 SAST on the bold ring") if LON is not None and abs(LON-18.42) < 0.01 else (lambda: "local mean time 14:14 (15:00 − 46 min)")
    EXAMPLES = [
        ("Cape Town: 1 Dec 2026, 15:00 SAST", [
            f"Latitude 34°, S pole raised. Set {ct()}.",
            "Sun 9° Sagittarius. Expected: ASCENDANT 12° Aries · MC 13° Capricorn.",
        ]),
        ("London: 21 Jun 2027, 10:00 BST", [
            "Latitude 51.5°, N pole raised. Daylight saving: 09:00 GMT; local mean time 09:00.",
            "Sun 30° Gemini. Expected: ASCENDANT 28° Leo · MC 17° Taurus.",
        ]),
        ("New York: 20 Mar 2027, 13:00 EDT", [
            "Latitude 40.7°, N pole raised. 12:00 EST; local mean time 12:04 (74°W, zone 75°W).",
            "Sun 30° Pisces (equinox). Expected: ASCENDANT 18° Cancer · MC 29° Pisces.",
        ]),
        ("Accuracy: what to expect", [
            "The geometry is exact: a perfect instrument reproduces the chart formulas to the degree",
            "(see verify/ in the repository). A card build lands within a few degrees; wood or brass,",
            "closer. Builders' readings are welcome as issues on the repository.",
        ]),
    ]
    build(a.out)

if __name__ == "__main__":
    main()
