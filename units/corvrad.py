"""Informer: a low radar car on two rear track pods and two small front ones, with a wide dish on a post.

The dish spins about a post at z -2.6 and sweeps a drum of radius 11 above y 10. So the parts on the hull stay lower than that, and what is
taller stands behind z 9 or goes with the dish. The model's pieces called right are those on the x side, which is the near one in the picture."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from parts import GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, stripe, tube, wedge

PLATE = ("graynoise2", "graynoise3", "graynoise3", "noise6d")
SIDES = ((1, "right"), (-1, "left"))


def armour(out, spec):
    """A sloped casing over each rear pod, with a skirt outside it, and a smaller one over each front pod."""
    for s, name in SIDES:
        l, r = (.3, 2.1) if s > 0 else (2.1, .3)
        lo, hi = sorted((s * 8.9, s * 14))
        a, b = sorted((s * 13, s * 14.6))
        p, q = sorted((s * 9.7, s * 11.4))
        out.body("rear" + name, "arm", wedge((lo, 3.2, .2), (hi, 8, 16.8), PLATE, l, r, 3.2, 2.4)
                 + wedge((a, 1.1, 2.4), (b, 5, 14.8), PLATE, 0 if s > 0 else .5, .5 if s > 0 else 0, 1, 1)
                 + wedge((p, 7.95, 8.8), (q, 8.25, 13.6), TEAM))
        out.band("rear" + name, "arm", lambda t: wedge((lo - (.15 if s < 0 else 0), 3.2, 4.6), (hi + (.15 if s > 0 else 0), 8.25, 7.8), t, l, r)
                 + wedge((a - .15, 1, 4.8), (b + .15, 5, 7.6), t, 0 if s > 0 else .5, .5 if s > 0 else 0))
        lo, hi = sorted((s * 3.4, s * 6.9))
        out.body("for" + name, "arm", wedge((lo, 2, -12.6), (hi, 6.5, -4), PLATE, l * .7, r * .7, 2.2, .8))
    out.broken("rearright", "arm", box((9, 5.5, 2.6), (13.9, 6.8, 11.6), RUST, .92, -.16) + box((10, 6.6, 5), (13, 7.6, 9), RUST, 1, -.16))


def speed(out, spec):
    """Two exhausts leaning back from the hull's tail, on a manifold. Scrap: a split pipe hanging off it."""
    out.body("base", "spd", wedge((-3.7, 3.6, 3.6), (3.7, 8, 10.6), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .4, .4, .4, 2))
    for s, _ in SIDES:
        p, q = np.array([s * 2.2, 6.2, 7.4]), np.array([s * 4.2, 14.8, 14.8])
        at = lambda n: p + (q - p) * n
        out.body("base", "spd", tube(p, at(.56), 1.6, 1.7, GUN) + tube(at(.76), q, 1.85, 2.2, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.56), at(.76), 2.15, 2.15, t))
    out.broken("base", "spd", tube((3.6, 6.6, 1.4), (5, 7, 8.4), 1.6, 1.6, RUST, 6) + tube((5, 7.1, 8), (6.6, 9.6, 12.4), 1.4, 1.3, RUST, 6))


def repair(out, spec):
    """A nano tank along each strut, between the hull and the rear pod."""
    y, m, l = 7.1, 7, 4.3
    for s, name in SIDES:
        x = s * 6.5
        at = lambda n: (x, y, m + l * n)
        out.body("rear" + name, "rep", wedge((x - 1.2, 4, m - 2.4), (x + 1.2, y - .6, m + 2.4), GUN) + tube(at(.55), at(-.55), 1.95, 1.95, NANO)
                 + sum((tube(at(e), at(e * .54), 1.4, 2.1, TEAM) for e in (1, -1)), []))
        out.band("rear" + name, "rep", lambda t: sum((tube(at(e * .38), at(e * .6), 2.3, 2.3, t) for e in (1, -1)), []))


def crest(out, spec):
    """Legendary's fins stand against the back of the dish, which is at z -4 to -4.4 there, and turn with it."""
    for x in (2, -2):
        out.legendary("dish", box((x - .5, 12, -4), (x + .5, 15.4, -.9), stripe(LEGENDARY)) + wedge((x - .5, 15.4, -4), (x + .5, 21, -.9), stripe(LEGENDARY), .15, .15, 1.2, .3, 1.7))


SPEC = dict(guns=[], pads=[], mat=PLATE, makers=dict(arm=armour, spd=speed, rep=repair), crest=crest,
            moves=[{"dish": (0, 45, 0)}, {"dish": (0, 90, 0)}, {"dish": (0, 180, 0)}, {"dish": (0, 290, 0)}])

HORIZON = 15                 # the original's rows above its ground
CROP = (5.6, 11, 85)         # the game's button is this part of the picture: its left, its top and its width
# what the car and its shadow cover in the original picture, and the shadow by itself
CAR = [(9, 58), (13, 36), (14, 28), (40, 27), (54, 32), (54, 43), (62, 46), (82, 45), (90, 52), (86, 66), (62, 68), (56, 80), (34, 73), (12, 68)]
SHADOW = [(24, 62), (34, 70), (46, 71), (55, 77), (56, 68), (68, 66), (84, 62), (80, 54), (50, 52), (30, 56)]


def scene(unit, size):
    """The original's hills and grass, with the car's place in it sown again from the columns left of it, and the shadow on that."""
    from gui import pcx
    p, r = np.array(pcx(f"unitpics/{unit.name}.pcx").convert("RGB")), np.random.default_rng(4)
    hole = Image.new("L", (96, 96))
    ImageDraw.Draw(hole).polygon(CAR, fill=1, outline=1)
    hole, o = np.array(hole).astype(bool), p.copy()
    for y in range(HORIZON, 96):
        x = 0
        while x < 96:
            w = min(int(r.integers(2, 6)), 96 - x)
            row = min(94, max(HORIZON, y + int(r.integers(-1, 2))))
            at = int(r.integers(1, 10 - w))
            o[y, x:x + w] = np.where(hole[y, x:x + w, None], p[row, at:at + w], o[y, x:x + w])
            x += w
    x0, y0, wide = CROP if size == 64 else (0, 0, 96)
    k = size / wide
    ground = Image.fromarray(o).resize((size, size), Image.NEAREST, box=(x0, y0, x0 + wide, y0 + wide))
    dark = Image.new("L", (size, size))
    ImageDraw.Draw(dark).polygon([((x - x0) * k, (y - y0) * k) for x, y in SHADOW], fill=255)
    return Image.composite(ground.point(lambda c: round(c * .16)), ground, dark.filter(ImageFilter.GaussianBlur(2 * k)))


PICTURE = dict(
    yaw=2.3, el=.535, far=110,
    stance={"dish": (0, 4, 0)},
    scale=1.566, foot=(28.2, 36.4), large=dict(scale=1.392, foot=(28.9, 39.9)),
    scene=scene, shadow=False, light=(80, 1.2, 64),
    paint={"cocam11b": "corv01a", "cocam12c": "camob3", "noise3a": "noise3d", "armpanel1": "graynoise3", "armv01a": "graynoise3", "armv01b": "graynoise3", "32xlogos": "arctcam2",
           "32xgouraud": "graynoise4"},  # the nose had a second yellow window, and the dish was plain and dark
)


def adjust(mods, tier):
    """A little smaller with the casings on, which come close to the frame on the right."""
    return dict(scale=1.51, foot=(27.8, 36.4)) if "arm" in mods and tier else {}
