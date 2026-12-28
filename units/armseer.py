"""Seer: a low tracked radar tank with a wide dish on its deck.

The dish spins about a post at z 1.5 and sweeps a drum of radius 14 above y 13 (14.6 at its rim). So the parts on the hull stay lower than that,
and what is taller stands behind z 16 or goes with the dish."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from parts import GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, stripe, tube, wedge

PLATE = ("graynoise2", "graynoise3", "graynoise3", "noise6d")
SIDES = (1, -1)  # its left first: the near one in the picture


def armour(out, spec):
    """A sloped casing over each track, with a skirt outside it."""
    for s in SIDES:
        l, r = (0, 2.4) if s > 0 else (2.4, 0)
        lo, hi = sorted((s * 7.4, s * 13.2))
        a, b = sorted((s * 12.3, s * 13.8))
        p, q = sorted((s * 8.2, s * 10.4))
        out.body("base", "arm", wedge((lo, 4.5, -11.2), (hi, 9.2, 11.6), PLATE, l, r, 3.6, 1.8)
                 + wedge((a, 1.6, -8.4), (b, 6, 9.4), PLATE, 0 if s > 0 else .5, .5 if s > 0 else 0, 1.2, 1)
                 + wedge((p, 9.15, 2.2), (q, 9.45, 9), TEAM))
        out.band("base", "arm", lambda t: wedge((lo - (.15 if s < 0 else 0), 4.6, -5.6), (hi + (.15 if s > 0 else 0), 9.5, -2.2), t, l, r)
                 + wedge((a - .15, 1.5, -5.4), (b + .15, 6, -2.4), t, 0 if s > 0 else .5, .5 if s > 0 else 0))
    out.broken("base", "arm", box((7.8, 5, -10.4), (13, 6.3, -.6), RUST, .92, -.16) + box((8.8, 6.1, -7), (12, 7.1, -2.6), RUST, 1, -.16))


def speed(out, spec):
    """Two exhausts leaning back from the slope of the stern, on a manifold. Scrap: a split pipe on a track."""
    out.body("base", "spd", wedge((-6, 4.8, 13), (6, 10.4, 17.4), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .5, .5, .4, 2))
    for s in SIDES:
        p, q = np.array([s * 4, 8, 15.4]), np.array([s * 5.6, 17.2, 21])
        at = lambda n: p + (q - p) * n
        out.body("base", "spd", tube(p, at(.56), 1.8, 1.9, GUN) + tube(at(.76), q, 2.05, 2.4, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.56), at(.76), 2.35, 2.35, t))
    out.broken("base", "spd", tube((9.8, 5.9, 2.4), (9.8, 5.9, 9.4), 1.7, 1.7, RUST, 6) + tube((9.8, 6, 9), (12, 4.6, 14.6), 1.5, 1.4, RUST, 6))


def repair(out, spec):
    """A nano tank along each edge of the deck, under the dish."""
    y, m, l = 11.2, 3.6, 7.6
    for s in SIDES:
        x = s * 7.6
        at = lambda n: (x, y, m + l * n)
        out.body("base", "rep", wedge((x - 1.2, 9.2, m - 2.6), (x + 1.2, y - .6, m + 2.6), GUN) + tube(at(.55), at(-.55), 2.05, 2.05, NANO)
                 + sum((tube(at(e), at(e * .54), 1.5, 2.2, TEAM) for e in (1, -1)), []))
        out.band("base", "rep", lambda t: sum((tube(at(e * .4), at(e * .6), 2.4, 2.4, t) for e in (1, -1)), []))


def crest(out, spec):
    """Legendary's fins stand on the back of the dish and turn with it."""
    for x in (2.3, -2.3):
        out.legendary("dish", wedge((x - .7, 15.6, -.4), (x + .7, 24, 3.2), stripe(LEGENDARY), .25, .25, 1.6, .4, 2))


SPEC = dict(guns=[], pads=[], mat=PLATE, makers=dict(arm=armour, spd=speed, rep=repair), crest=crest,
            moves=[{"dish": (0, 45, 0)}, {"dish": (0, 90, 0)}, {"dish": (0, 180, 0)}, {"dish": (0, 290, 0)}])

HORIZON = 14                # the original's rows above its ground
CROP = (8, 17, 73)          # the game's button is this part of the picture: its left, its top and its width
# what the tank and its shadow cover in the original picture, and the shadow by itself
TANK = [(13, 56), (24, 40), (22, 25), (40, 24), (50, 32), (58, 37), (78, 33), (95, 32), (95, 68), (76, 75), (34, 75), (20, 66)]
SHADOW = [(22, 63), (36, 71), (52, 72), (68, 72), (82, 68), (93, 62), (96, 50), (94, 38), (82, 35), (68, 42), (48, 54)]


def scene(unit, size):
    """The original's mountains and ground, with the tank's place in it sown again from the columns left of it, and the shadow on that."""
    from gui import pcx
    p, r = np.array(pcx(f"unitpics/{unit.name}.pcx").convert("RGB")), np.random.default_rng(4)
    hole = Image.new("L", (96, 96))
    ImageDraw.Draw(hole).polygon(TANK, fill=1, outline=1)
    hole, o = np.array(hole).astype(bool), p.copy()
    for y in range(HORIZON, 96):
        x = 0
        while x < 96:
            w = min(int(r.integers(3, 7)), 96 - x)
            row = min(94, max(HORIZON, y + int(r.integers(-1, 2))))
            at = int(r.integers(1, 13 - w))
            o[y, x:x + w] = np.where(hole[y, x:x + w, None], p[row, at:at + w], o[y, x:x + w])
            x += w
    x0, y0, wide = CROP if size == 64 else (0, 0, 96)
    k = size / wide
    ground = Image.fromarray(o).resize((size, size), Image.NEAREST, box=(x0, y0, x0 + wide, y0 + wide))
    dark = Image.new("L", (size, size))
    ImageDraw.Draw(dark).polygon([((x - x0) * k, (y - y0) * k) for x, y in SHADOW], fill=255)
    return Image.composite(ground.point(lambda c: round(c * .42)), ground, dark.filter(ImageFilter.GaussianBlur(3 * k)))


PICTURE = dict(
    yaw=2.045, el=.344, far=187,
    stance={"dish": (0, -5, 0)},
    scale=1.575, foot=(31.9, 40.4), large=dict(scale=1.198, foot=(29.6, 42)),
    scene=scene, shadow=False, light=(80, 1.1, 88),
    paint={"corv04b": "graynoise4", "camoc02": "graynoise4"},  # the dish's front and back lie in one plane, so both take one paint
)


def adjust(mods, tier):
    """Smaller with the exhausts, or the split pipe, behind it."""
    if "spd" in mods:
        return dict(scale=1.42, foot=(28.4, 40.8), large=dict(scale=1.198, foot=(28.6, 42)))
    return {}
