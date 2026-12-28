"""Jammer: a tracked radar jammer. Its fork rolls round the way ahead, in front of the cab, while it jams.

The fork sweeps a drum of radius 3.7 about x -0.5, y 13.5, from the nose back to the cab, so nothing stands there: the plates and fins are on
the tracks, the nano tanks lie along the hull's shoulders outside the drum, and the exhausts are behind the cab. The player's colour is
the cab's roof, which stays clear.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from parts import GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, stripe, tube, wedge

PLATE = ("arctcam1", "arctcam2", "arctcam3", "arctcam4")
SIDES = (1, -1)


def across(s, a, b):
    """Two places across the unit on side s, the lesser first. The hull's middle is a quarter left of the model's."""
    return sorted((s * a - .25, s * b - .25))


def armour(out, spec):
    """Two sloped plates over each track, front and rear, with a skirt outside them. Scrap: a loose rusty one."""
    for s in SIDES:
        (a, b), (c, d) = across(s, 7.4, 12.3), across(s, 11.5, 13)
        l, r = (.3, 1.9) if s > 0 else (1.9, .3)
        for z0, z1, f, e in ((-11.4, -1.2, 2.2, .7), (.4, 12.4, .7, 2.4)):
            out.body("base", "arm", wedge((a, 5.7, z0), (b, 9.2, z1), PLATE, l, r, f, e)
                     + wedge((c, 3.1, z0 + 2.2 * (z0 < -5)), (d, 6.6, z1 - 2.4 * (z0 > -5)), PLATE, .7 * (s < 0), .7 * (s > 0), .3, .3))
            m = (z0 + z1) / 2 + (.7 if z0 < -5 else -.8)
            out.band("base", "arm", lambda t: wedge((a - .05, 5.8, m - 1.2), (b + .15, 9.6, m + 1.2), t, l, r))
    out.broken("base", "arm", box((7, 6.4, -10.6), (12.4, 7.9, -2.6), RUST, .92, -.2) + box((8.4, 7.6, -8.6), (11.6, 8.6, -5.2), RUST, 1, -.2))


def speed(out, spec):
    """Two exhausts leaning back and out from the tail. Scrap: a splint on the near track."""
    out.body("base", "spd", wedge((-5, 5.6, 12.6), (4.5, 11.4, 16.6), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .5, .5, .4, 1.2))
    for s in SIDES:
        p, q = np.array([s * 3.6 - .25, 9, 14.4]), np.array([s * 6.6 - .25, 20, 19.4])
        at = lambda n: p + (q - p) * n
        out.body("base", "spd", tube(p, at(.6), 1.7, 1.8, GUN) + tube(at(.78), q, 1.95, 2.3, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.6), at(.78), 2.25, 2.25, t))
    out.broken("base", "spd", box((10.8, .8, -1), (12.4, 7.6, 2.2), RUST, 1, .08) + box((10.7, 2.8, -5.4), (12.8, 5, 6), RUST, 1, -.06))


def repair(out, spec):
    """A nano tank along each shoulder of the hull, outside the fork's sweep."""
    for s in SIDES:
        c = lambda z: (s * 6.9 - .25, 11.7, z)
        a, b = across(s, 5.2, 7.2)
        out.body("base", "rep", wedge((a, 9, -9), (b, 11, -5.6), GUN, .2, .2, .3, .3) + tube(c(-11.4), c(-8.9), 1.6, 2.2, TEAM) + tube(c(.8), c(-1.7), 1.6, 2.2, TEAM)
                 + tube(c(-8.9), c(-1.7), 2.05, 2.05, NANO))
        out.band("base", "rep", lambda t: tube(c(-9.4), c(-8.3), 2.4, 2.4, t) + tube(c(-1.2), c(-2.3), 2.4, 2.4, t))


def crest(out, spec):
    """Legendary's fins, on the rear of the tracks."""
    for s in SIDES:
        a, b = across(s, 8.6, 10.2)
        out.legendary("base", wedge((a, 5.8, 3.4), (b, 15.4, 9.4), stripe(LEGENDARY), .4, .4, 2.2, .8, 2.6))


SPEC = dict(
    guns=[], pads=[], mat=PLATE, makers=dict(arm=armour, spd=speed, rep=repair), crest=crest,
    moves=[{"fork": (0, 0, 45)}, {"fork": (0, 0, 90)}, {"fork": (0, 0, 135)}, {}],
)

HORIZON = 17                                      # the original's rows above its grass
CROP = (17.2, 23.5, 60.6)                         # the game's button is this part of the picture: its left, its top and its width
SHADOW = [(22, 62), (31, 68), (48, 71), (62, 70), (70, 65), (76, 55), (76, 48), (70, 45), (50, 50)]


def scene(unit, size):
    """The original's mountains, and its grass sown again from the columns left of the unit, with the shadow on it."""
    from gui import pcx
    p, r = np.array(pcx(f"unitpics/{unit.name}.pcx").convert("RGB")), np.random.default_rng(4)
    x0, y0, wide = CROP if size == 64 else (0, 0, 96)
    k = size / wide
    edge = max(0, round((HORIZON - y0) * k))
    o = np.zeros((size, size, 3), np.uint8)
    if edge:
        o[:edge] = np.array(Image.fromarray(p).resize((size, edge), Image.LANCZOS, box=(x0, y0, x0 + wide, HORIZON)))
    for y in range(edge, size):
        x = 0
        while x < size:
            w = min(int(r.integers(3, 7)), size - x)
            row = min(94, max(HORIZON, round(y0 + y / k) + int(r.integers(-1, 2))))
            at = int(r.integers(1, 18 - w))
            o[y, x:x + w] = p[row, at:at + w]
            x += w
    ground, dark = Image.fromarray(o), Image.new("L", (size, size))
    ImageDraw.Draw(dark).polygon([((x - x0) * k, (y - y0) * k) for x, y in SHADOW], fill=255)
    return Image.composite(ground.point(lambda c: round(c * .3)), ground, dark.filter(ImageFilter.GaussianBlur(1.6 * k)))


WHOLE = 1.6                                       # the plain unit's scale in the original picture


def framed(scale, x, y):
    """The unit's scale and foot in the original picture of 96 pixels, as both of ours want them. The large one follows the button's scale by itself."""
    k = 64 / CROP[2]
    return dict(scale=scale * k, foot=((x - CROP[0]) * k, (y - CROP[1]) * k), large=dict(scale=WHOLE * 2 / 3, foot=(x * 2 / 3, y * 2 / 3)))


PICTURE = dict(
    yaw=2.37, el=.54, far=60, **framed(WHOLE, 46, 62.2),
    stance={"fork": (0, 0, 100)},
    scene=scene, shadow=False, light=(84, 1.15, 60),
    paint={"arctcam4": "arctcam3", "armcam2c": "armcam2b", "metal3a": "metal3b", "tredside2": "tredside1", "bluenoise2": "graynoise4", "bluenoise1": "graynoise4", "corelogogouraud": "graynoise1", "colordk2": "graynoise2",
           "corv04c": "noise6d", "corv04d": "noise6d"},
)


def adjust(mods, tier):
    """Smaller with the exhausts, which stand over it and behind it, and a little with the plates."""
    if not tier or not mods:
        return {}
    if "spd" in mods:
        return framed(1.42, 44.8, 64.4)
    return framed(1.54, 46.2, 62.4)
