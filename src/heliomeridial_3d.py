"""Heliomeridial: Calendar Compass Clock — 3D-printable parts.

Builds the mechanical parts as STL files (and one 3MF holding them all) from the
same geometry as the printed scales, which are glued onto the parts.

    python3 heliomeridial_3d.py --out ../3d

Aidan John Walsh · github.com/KonchokChoepel · code GPL-3.0, content CC BY-SA 4.0
"""
import argparse, math, os
import numpy as np
import trimesh
from manifold3d import Manifold, CrossSection, FillRule
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties

EPS = 23.44          # obliquity: the droplet
SEG = 256            # circle resolution
ROD = 3.0            # axle: 3 mm steel rod or bamboo skewer
BORE = ROD + 0.25    # free-turning bore (meridian pole bearings)
GRIP = ROD + 0.10    # snug bore (disc hub, ankh handle)
MER_T = 6.0          # meridian ring thickness: the axle bearings run inside it
SLOT = MER_T + 0.4   # slots the meridian ring passes through
T = 3.0              # ring thickness

# radii (mm), matching the printed scales
HOR_RI, HOR_PAPER_RO, HOR_RO, HOR_T = 76.0, 94.0, 102.0, 4.0
MER_RI, MER_RO, POLE_R = 64.0, 78.0, 68.0
EQU_RI, EQU_RO, TAB_R = 51.0, 63.5, 67.0
DISC_R, DISC_T = 50.0, 3.2
C = 88.0             # height of the centre (horizon plane) above the table
PILLAR_R, PILLAR_D = 98.0, 10.0


def annulus(ri, ro, h):
    return (CrossSection.circle(ro, SEG) - CrossSection.circle(ri, SEG)).extrude(h)

def cyl(r, h, center=False):
    return Manifold.cylinder(h, r, r, SEG // 2, center)

def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])

def text(s, size):
    tp = TextPath((0, 0), s, size=size, prop=FontProperties(family="DejaVu Sans", weight="bold"))
    polys = [np.asarray(p) for p in tp.to_polygons() if len(p) > 2]
    cs = CrossSection(polys, FillRule.EvenOdd)
    b = cs.bounds()
    return cs.translate([-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2])

def polar(r, az):  # azimuth clockwise from +Y (north)
    a = math.radians(az); return r * math.sin(a), r * math.cos(a)


# ---------------------------------------------------------------- horizon ring
def horizon():
    m = annulus(HOR_RI, HOR_RO, HOR_T)
    m -= annulus(HOR_RI - 1, HOR_PAPER_RO, 0.3).translate([0, 0, HOR_T - 0.3])     # seat for the paper scale
    for s in (1, -1):                                                              # N and S notches
        m -= box(-SLOT / 2, SLOT / 2, s * (HOR_RI - 1) if s > 0 else -(HOR_PAPER_RO + 1),
                 HOR_PAPER_RO + 1 if s > 0 else -(HOR_RI - 1), -1, HOR_T + 1)
    for az in (45, 135, 225, 315):                                                 # pillar sockets
        x, y = polar(PILLAR_R, az); m -= cyl(1.75, 3.2).translate([x, y, -0.2])
    for az, s in ((0, "N"), (90, "E"), (180, "S"), (270, "W")):                    # engraved cardinals
        x, y = polar(PILLAR_R, az)
        g = text(s, 5.5).rotate(-az).extrude(0.8).translate([x, y, HOR_T - 0.8])
        m -= g
    for k in range(16):                                                            # half-wind ticks
        if k % 2:
            az = k * 22.5; x, y = polar(PILLAR_R, az)
            m -= box(-0.35, 0.35, -2, 2, 0, 1).rotate([0, 0, -az]).translate([x, y, HOR_T - 0.8])
    return m


# --------------------------------------------------------------------- stand
def stand():
    m = annulus(86, 104, 4) + box(-6, 6, -95, 95, 0, 4) + box(-95, 95, -6, 6, 0, 4)
    for az in (45, 135, 225, 315):
        x, y = polar(PILLAR_R, az)
        m += cyl(PILLAR_D / 2, C - HOR_T - 4).translate([x, y, 4])
        m += cyl(1.5, 2.8).translate([x, y, C - HOR_T])                            # pegs
    # cradle: the meridian ring's rim rides in a groove centred on the instrument's centre
    cr = box(-9, 9, -40, 40, 4, C - 70)
    groove = Manifold.cylinder(SLOT, MER_RO + 0.1, MER_RO + 0.1, SEG, True).rotate([0, 90, 0]).translate([0, 0, C])
    cheeks = Manifold.cylinder(20, MER_RO - 3, MER_RO - 3, SEG, True).rotate([0, 90, 0]).translate([0, 0, C])
    m += (cr - groove - cheeks)
    return m


# -------------------------------------------------------------- meridian ring
def meridian():
    """Meridian ring, lying in the plane of the axle: at each pole a bearing
    runs radially through the ring's width, on its mid-plane."""
    m = annulus(MER_RI, MER_RO, MER_T)
    for s in (1, -1):
        bore = Manifold.cylinder(MER_RO - MER_RI + 4, BORE / 2, BORE / 2, 32).rotate([-90, 0, 0])
        bore = bore.translate([0, MER_RI - 2, MER_T / 2]) if s > 0 else bore.rotate([0, 0, 180]).translate([0, -(MER_RI - 2), MER_T / 2])
        m -= bore                                                                  # pole bearings
        m -= box(s * (MER_RI - 1) if s > 0 else -TAB_R - 0.2, TAB_R + 0.2 if s > 0 else -(MER_RI - 1),
                 -1.6, 1.6, -1, MER_T + 1)                                         # EQ slots for the equator tabs
        g = text("N" if s > 0 else "S", 4).extrude(0.6).translate([6, s * (POLE_R + 4), MER_T - 0.6])
        m -= g                                                                     # engraved pole letters
    return m


# --------------------------------------------------------------- equator ring
def equator():
    m = annulus(EQU_RI, EQU_RO, T)
    for s in (1, -1):
        m += box(s * (EQU_RO - 1.5) if s > 0 else -TAB_R, TAB_R if s > 0 else -(EQU_RO - 1.5), -5, 5, 0, T)
    m -= cyl(1.0, T + 2).translate([TAB_R - 2.2, 0, -1])                            # hole marks the ▲ tab
    return m


# ------------------------------------------------------------------- the disc
def disc():
    """Ecliptic disc. Local frame: ♈ at +Y, NORTH face +Z, ♋ at −X.
    The axle leans 23.44° from the disc's normal toward ♋ (the droplet)."""
    m = cyl(DISC_R, DISC_T, True)
    for k in range(12):                                                            # sign boundaries, rim notches
        az = -k * 30; w = 2.0 if k == 0 else 1.0
        m -= box(-w / 2, w / 2, DISC_R - 1.0, DISC_R + 1, -3, 3).rotate([0, 0, -az])
    hub = Manifold.cylinder(18, 4.5, 4.5, 64, True).rotate([0, -EPS, 0])
    bore = Manifold.cylinder(40, GRIP / 2, GRIP / 2, 48, True).rotate([0, -EPS, 0])
    return (m + hub) - bore


# ------------------------------------------------------------- the ankh handle
def ankh():
    """Turning handle for the raised end of the axle, its droplet at twice Earth's tilt.
    Lies flat to print; the axle enters the foot of the shaft along +Y."""
    half = math.radians(EPS); r = 9.0; c = r / math.sin(half); apex = 20.0
    pts = [(0.0, apex)]
    for k in range(121):                       # tangent point (right), over the top, tangent point (left)
        t = -half + (math.pi + 2 * half) * k / 120
        pts.append((r * math.cos(t), apex + c + r * math.sin(t)))
    loop = CrossSection([np.array(pts)], FillRule.NonZero) - CrossSection.circle(r - 2.5, 64).translate([0, apex + c])
    plate = (loop + CrossSection.square([26, 4]).translate([-13, apex - 4])).extrude(4)
    m = plate + box(-3.5, 3.5, 0, apex - 2, 0, 7)
    m -= Manifold.cylinder(apex - 4, GRIP / 2, GRIP / 2, 32).rotate([-90, 0, 0]).translate([0, -0.1, 3.5])
    return m


PARTS = {
    "1_stand": stand, "2_horizon_ring": horizon, "3_meridian_ring": meridian,
    "4_equator_ring": equator, "5_heliomeridial_disc": disc, "6_ankh_handle": ankh,
}


def tm(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts))


def frames(lat, ramc):
    """World directions (X east, Y north, Z up) of the pole, the upper equator point, and the ecliptic."""
    p = math.radians(lat)
    n = np.array([0, math.cos(p), math.sin(p)])          # north celestial pole
    U = np.array([0, -math.sin(p), math.cos(p)])         # upper point of the equator
    W = np.array([-1.0, 0, 0])
    def sky(ra, dec):
        h = math.radians(ramc - ra); d = math.radians(dec)
        return math.cos(d) * (U * math.cos(h) + W * math.sin(h)) + math.sin(d) * n
    return n, U, sky


def placed(m, cols, origin):
    M = np.zeros((3, 4)); M[:, :3] = np.column_stack(cols); M[:, 3] = origin
    return m.transform(M)


def assembly(lat=-33.92, ramc=0.0):
    """Every part placed in the working instrument."""
    n, U, sky = frames(lat, ramc)
    E = np.array([1.0, 0, 0]); O = np.array([0, 0, C]); up = 1 if lat >= 0 else -1
    aries, cancer, epole = sky(0, 0), sky(90, EPS), sky(270, 90 - EPS)
    return {
        "stand": stand(),
        "horizon": horizon().translate([0, 0, C - HOR_T]),
        "meridian": placed(meridian().translate([0, 0, -MER_T / 2]), [U, n, -E], O),
        "equator": placed(equator().translate([0, 0, -T / 2]), [U, E, n], O),
        "disc": placed(disc(), [-cancer, aries, epole], O),
        # the axle, cut flush at the lowered pole, running 15 mm past the raised one
        "rod": placed(Manifold.cylinder(2 * MER_RO + 14.5, ROD / 2, ROD / 2, 24, True).translate([0, 0, 7.5 * up]), [U, E, n], O),
    }


def main():
    ap = argparse.ArgumentParser(description="3D-printable Heliomeridial parts")
    ap.add_argument("--out", default="../3d")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    scene = trimesh.Scene()
    for i, (name, fn) in enumerate(PARTS.items()):
        mesh = tm(fn())
        assert mesh.is_watertight, name
        mesh.export(os.path.join(a.out, f"{name}.stl"))
        laid = mesh.copy(); laid.apply_translation([(i % 3) * 230 - laid.bounds[0][0], (i // 3) * 230 - laid.bounds[0][1], -laid.bounds[0][2]])
        scene.add_geometry(laid, node_name=name)                                  # side by side, on the bed
        print(f"{name:24s} {mesh.extents.round(1)} mm  volume {mesh.volume/1000:.1f} cm³")
    scene.export(os.path.join(a.out, "Heliomeridial_all_parts.3mf"))


if __name__ == "__main__":
    main()
