"""Voyeur: a radar Kbot. A flat dish stands on its deck and spins about a post at z 2.8 while the radar is on.

The dish sweeps a drum of radius 7.2 from the deck (y 12) up to 22.7. So nothing stands on the deck: the parts are on the nose ahead of the drum,
on the two arm boxes, on the thighs outside it and on the deck's back edge behind it.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from parts import GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

PLATE = ("graynoise2", "graynoise3", "graynoise3", "noise6d")
SIDES = (1, -1)
BOX = [(4, 5, 6, 7), (0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def slab(s, foot, top, y0, y1, tx):
    """A plate with four corners (x, z) at its foot and four at its top, on side s."""
    return solid([(s * x, y0, z) for x, z in foot] + [(s * x, y1, z) for x, z in top], BOX, tx)


def armour(out, spec):
    """A sloped cap over each arm box with a skirt outside it, and a plate over each thigh."""
    for s, arm, thigh in ((1, "arm2", "thigh2"), (-1, "arm1", "thigh1")):
        cap = [(2.7, -8.7), (8.1, -10.9), (10.1, -4.4), (2.7, -4.4)]
        lid = [(3.6, -7.5), (7, -8.9), (8.1, -5.1), (3.6, -5.1)]
        mix = lambda a, b, k: [(p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k) for p, q in zip(a, b)]
        out.body(arm, "arm", slab(s, cap, cap, 11.4, 13.4, PLATE) + slab(s, cap, lid, 13.4, 15.4, PLATE)
                 + slab(s, [(7.9, -10.6), (8.8, -10.9), (10.8, -4.6), (9.9, -4.6)], [(7.9, -10.6), (8.3, -10.8), (10.3, -4.5), (9.9, -4.5)], 7.9, 12.6, PLATE))
        out.band(arm, "arm", lambda t: slab(s, mix(cap, lid, .5), mix(cap, lid, .75), 14.3, 15.8, t))
        a, b = sorted((s * 6.5, s * 10.9))
        l, r = (.9, 1.5) if s > 0 else (1.5, .9)
        out.body(thigh, "arm", wedge((a, 11.6, -1.8), (b, 14.6, 8), PLATE, l, r, 1.4, 1.2))
        out.band(thigh, "arm", lambda t: wedge((a - .1, 11.5, 2.1), (b + .1, 15, 4.3), t, l, r))
    out.broken("arm2", "arm", box((3, 12.8, -9.4), (9, 14.2, -4.6), RUST, .92, -.2) + box((4.4, 14, -8), (7.6, 15, -5.4), RUST, 1, -.2))


def speed(out, spec):
    """Two exhausts leaning back from the deck's rear edge, behind the dish."""
    out.body("body", "spd", wedge((-4.6, 8.6, 8.8), (4.6, 12.8, 12.6), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .4, .4, .8, .8))
    for s in SIDES:
        p, q = np.array([s * 3.4, 11, 11]), np.array([s * 6.2, 22, 16.6])
        at = lambda n: p + (q - p) * n
        out.body("body", "spd", tube(p, at(.6), 1.6, 1.7, GUN) + tube(at(.78), q, 1.85, 2.15, GUN, 8, HEAT))
        out.band("body", "spd", lambda t: tube(at(.6), at(.78), 2.1, 2.1, t))
    out.broken("leg2", "spd", box((8.4, 2.6, .6), (10.2, 9, 3.4), RUST, 1, .1) + box((6, 5, .2), (10.4, 7, 5.6), RUST, 1, -.18))


def repair(out, spec):
    """A nano tank across the top of the nose, ahead of the dish."""
    y, z, l = 21.2, -6.7, 5
    out.body("body", "rep", wedge((-1.8, 17, z - .9), (1.8, y - .8, z + 1.9), GUN, .3, .3) + tube((-l, y, z), (-l * .54, y, z), 1.8, 2.5, TEAM)
             + tube((l, y, z), (l * .54, y, z), 1.8, 2.5, TEAM) + tube((-l * .54, y, z), (l * .54, y, z), 2.35, 2.35, NANO))
    out.band("body", "rep", lambda t: sum((tube((s * l * .42, y, z), (s * l * .6, y, z), 2.75, 2.75, t) for s in SIDES), []))


def crest(out, spec):
    """Legendary's fins, on the arm boxes."""
    for s, piece in ((1, "arm2"), (-1, "arm1")):
        a, b = sorted((s * 6, s * 7.4))
        out.legendary(piece, wedge((a, 13, -9), (b, 20.4, -5.2), stripe(LEGENDARY), .3, .3, 1.6, .5, 1.2))


SPEC = dict(
    guns=[], pads=[], mat=PLATE, makers=dict(arm=armour, spd=speed, rep=repair), crest=crest,
    moves=[{"dish1": (0, 90, 0)}, {"dish1": (0, 90, 0), "thigh1": -27.7, "thigh2": 20.3, "foot1": 22.9, "body": (0, 0, -8.7)},
           {"dish1": (0, 45, 0), "thigh1": 21.4, "thigh2": -58, "leg1": 16.6, "leg2": 21.1, "foot2": 36.7, "body": (0, 0, 12.7)},
           {"dish1": (0, 200, 0), "thigh1": -53, "thigh2": 22.7, "leg1": 17.4, "foot1": 35.6, "body": (0, 0, -8.7)}],
)

HORIZON = 21                                      # the original's rows above its grass
CROP = (8.1, 11.6, 79.4)                          # the game's button is this part of the picture: its left, its top and its width
SHADOW = [(47, 82), (57, 81), (70, 72), (82, 62), (97, 53), (97, 38), (88, 40), (76, 46), (62, 60), (48, 68), (38, 71), (38, 75)]


def scene(unit, size):
    """The original's mountains, and its grass sown again from the columns left of the unit, with the shadow on it."""
    from gui import pcx
    p, r = np.array(pcx(f"unitpics/{unit.name}.pcx").convert("RGB")), np.random.default_rng(4)
    x0, y0, wide = CROP if size == 64 else (0, 0, 96)
    k = size / wide
    edge = round((HORIZON - y0) * k)
    o = np.zeros((size, size, 3), np.uint8)
    o[:edge] = np.array(Image.fromarray(p).resize((size, edge), Image.LANCZOS, box=(x0, y0, x0 + wide, HORIZON)))
    for y in range(edge, size):
        x = 0
        while x < size:
            w = min(int(r.integers(3, 7)), size - x)
            row = min(94, max(HORIZON, round(y0 + y / k) + int(r.integers(-1, 2))))
            at = int(r.integers(1, 13 - w))
            o[y, x:x + w] = p[row, at:at + w]
            x += w
    if size == 64:  # the button is a darker, greener copy of the picture
        o[edge:] = o[edge:] * np.array([.68, .83, .74])
    ground, dark = Image.fromarray(o), Image.new("L", (size, size))
    ImageDraw.Draw(dark).polygon([((x - x0) * k, (y - y0) * k) for x, y in SHADOW], fill=255)
    return Image.composite(ground.point(lambda c: round(c * .42)), ground, dark.filter(ImageFilter.GaussianBlur(.5 * k)))


PICTURE = dict(
    yaw=2.274, el=.32, far=200,
    scale=2.012, foot=(30.8, 53.1), large=dict(scale=1.664, foot=(30.9, 51.7)),
    stance={"dish1": (0, -57, 0)},
    scene=scene, shadow=False, light=(80, 1.3, 78),
    paint={"armpanel3": "corsea6b", "armv3a": "armv3b", "32xlogos": "graynoise3", "metal3c": "graynoise1", "corv09a": "corv09b"},
)


def adjust(mods, tier):
    """Smaller with parts that stand over it or behind it."""
    if not tier or not mods:
        return {}
    if "spd" in mods:
        return dict(scale=1.8, foot=(29.4, 53.4), large=dict(scale=1.664, foot=(30, 51.8)))
    return dict(scale=1.92, foot=(31, 53.4))
