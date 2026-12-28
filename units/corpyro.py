"""Pyro: a flamethrower for a right arm, a bent shield on the left one, and two fuel tanks of the player's colour across its back."""
import copy

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import parts
from parts import GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

# the shield from above: along its flat front, round its bend and back along its side; then the same line further out
SHIELD = [(4.1, -1.9), (11.3, -.9), (14.9, 5.3)]
OUTER = [(4.5, -3.7), (12.2, -2.6), (16.5, 4.6)]


def layer(k, y0, y1, a, b, tx, edge=0.):
    """A slab along one of the shield's two faces (k), from y0 to y1, and from a to b of the way out from it. Its top is drawn in by `edge`."""
    at = lambda i, n: np.array(SHIELD[i]) + (np.array(OUTER[i]) - SHIELD[i]) * n
    flat = lambda n: [at(k, a), at(k, b - n), at(k + 1, b - n), at(k + 1, a)]
    return solid([(x, y, z) for y, e in ((y0, 0), (y1, edge)) for x, z in flat(e)], parts._BOX, tx)


def armour(out, spec):
    """The stock plate on the flamethrower's shoulder, and a thicker, taller front for the shield."""
    parts.armour(out, spec)
    for k in (0, 1):
        out.body("lloarm", "arm", layer(k, 17, 29.4, 0, 1, spec["mat"], .3))
        out.band("lloarm", "arm", lambda t: layer(k, 29.4, 31, -.5, .9, t))
    out.broken("lloarm", "arm", box((3.6, 21.5, -3.4), (12.2, 31.4, -1.9), RUST, .9, .2))
    x = 7.6
    out.legendary("lloarm", wedge((x - .8, 28, -3), (x + .8, 35, 1.4), stripe(LEGENDARY), .3, .3, 1.6, .6, 2))


def speed(out, spec):
    """An exhaust up each end of the fuel tanks. Scrap has the stock splint."""
    for s in (1, -1):
        at = lambda k: (s * (9.6 + .8 * k), 17.5 + 16 * k, 11.6 + 2.6 * k)
        lo, hi = sorted((s * 7.8, s * 11.6))
        out.body("torso", "spd", wedge((lo, 16, 9.4), (hi, 24.6, 14.4), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .3, .3, .6, .6)
                 + tube(at(.2), at(.76), 1.7, 1.8, GUN) + tube(at(.86), at(1), 1.95, 2.3, GUN, 8, HEAT))
        out.band("torso", "spd", lambda t: tube(at(.76), at(.86), 2.2, 2.2, t))
    small = parts.Parts()
    parts.speed(small, spec)
    out.broken("rleg", "spd", small.of["rleg", "spd", (parts.SCRAP,)])


def repair(out, spec):
    """The nano tank across the cockpit's back, in front of the fuel tanks, so that it leaves their colour to be seen."""
    y, z = 28.9, 4.2
    faces = wedge((-1.9, 26, z - 1.8), (1.9, 28.2, z + 1.8), GUN, .3, .3) + tube((-3.9, y, z), (3.9, y, z), 2.1, 2.1, NANO)
    for s in (1, -1):
        faces += tube((s * 7, y, z), (s * 3.9, y, z), 1.7, 2.3, TEAM)
    out.body("torso", "rep", faces)
    out.band("torso", "rep", lambda t: tube((3.2, y, z), (4.4, y, z), 2.5, 2.5, t) + tube((-3.2, y, z), (-4.4, y, z), 2.5, 2.5, t))


SPEC = dict(
    guns=[dict(at=(-7.5, 14.7, -13.7), r=1.9, piece="ruparm", way=(0, -.06, -1))],
    pads=[dict(at=(-7.6, 22.4, 3.4), size=(6.6, 6), piece="ruparm", drop=4)],
    back=dict(half=7, low=17, high=28, z=12, piece="torso"),
    leg=dict(at=(-4.9, 6, 5), piece="rleg"),
    mat=("metal3b", "graynoise3", "graynoise4", "noise6c"),
    makers={"arm": armour, "spd": speed, "rep": repair},
    moves=[{"torso": (0, 60, 0), "ruparm": -20}, {"ruparm": 25, "rthigh": 30, "lthigh": -30}, {"torso": (0, -60, 0), "rthigh": -30, "lthigh": 30}, {"ruparm": -40}],
)


def scene(unit, size):
    """The usual ground, with the original's deep shadow round the feet."""
    u = copy.copy(unit)
    u.pose = {k: v for k, v in unit.pose.items() if k != "scene"}
    b, k = u.scene(size).convert("RGB"), size / 64
    x, y = unit.pose["foot"] if size == 64 else unit.pose["large"]["foot"]
    j = k if size == 64 else k * .78
    sh = Image.new("L", b.size)
    ImageDraw.Draw(sh).ellipse((x * k - 13 * j, y * k - 7 * j, x * k + 19 * j, y * k + 10 * j), fill=205)
    return Image.composite(Image.new("RGB", b.size, (24, 24, 26)), b, sh.filter(ImageFilter.GaussianBlur(3 * j)))


PICTURE = dict(
    yaw=3.75, el=.63, far=95,
    scale=1.45, foot=(36.5, 52.3),
    large=dict(scale=1.15, foot=(33.4, 50)),
    stance={"lloarm": (0, -8, 0)},  # its shield turned a little our way
    clear=(1, 12), top=13, scene=scene,
    shadow=[(-10, -2), (-2, -8), (10, -11), (20, -8), (24, 4), (16, 9), (-4, 9), (-10, 5)],
    light=(84, 1.25, 94),
    # its tanks in the original's green, and the stripes of the shield's front on the back too
    paint={"32xlogos": "descamo1", "colorsdk": "descamo1", "colorsmd": "descamo1", "colordk2": "beacon5", "arm02d": "corse10a", "arm02c": "corse10a", "metal3c": "metal3d"},
    hide=["flame1", "flame2", "flame3"],
)


def shrunk(scale, **more):
    """A smaller scale for the button. The large picture has room to spare, so it keeps its own."""
    return dict(scale=scale, large=dict(PICTURE["large"], scale=1.15 * PICTURE["scale"] / scale), **more)


def adjust(mods, tier):
    """Smaller with the parts that stand up or out, so that they stay in the frame."""
    on = set(mods)
    if tier == 1 or not on:
        return {}
    if not tier:
        return shrunk(1.4)
    if tier == 5 or on & {"spd", "arm"}:
        return shrunk(1.25, foot=(35, 53))
    return shrunk(1.35, foot=(35.5, 53))
