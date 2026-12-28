"""Searcher: a scout ship. A flat hull, with a cabin on a turret aft that carries a long gun on each side.

The turret goes right round, about (0, 17.5). The guns hang low: they sweep a circle of 36 (41 with the longer barrels) that is clear only
below 4, so the parts of the hull stay lower than that, and the tank and the crest ride on the turret.
"""
import numpy as np
import parts
from parts import BORE, GUN, HEAT, NANO, RUST, TEAM, VENT, box, tube, wedge

PLATE = ("graynoise1", "graynoise2", "graynoise2", "noise6d")
FACES = [(4, 5, 6, 7), (0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
GUNS = (("1", -1), ("2", 1))  # the ship's right one first: it is the near one in the pictures
Y = 6.2                       # how high the barrels are


def edge(z):
    """Half the width of the hull at the water."""
    return float(np.interp(z, (-32, -11.2, 7.5, 25), (3.2, 9.5, 11.5, 11.5)))


def plate(s, z0, z1, inner, low, high, y0, y1, tx, end=.8):
    """A slab along side s of the hull from z0 to z1: it reaches `inner` in from the hull's edge, and `low` and `high` out of it at its
    foot and at its top."""
    foot = [(edge(z0) - inner, z0), (edge(z0) + low, z0), (edge(z1) + low, z1), (edge(z1) - inner, z1)]
    z0, z1 = z0 + end, z1 - end
    top = [(edge(z0) - inner, z0), (edge(z0) + high, z0), (edge(z1) + high, z1), (edge(z1) - inner, z1)]
    return parts.solid([[s * x, y0, z] for x, z in foot] + [[s * x, y1, z] for x, z in top], FACES, tx)


def damage(out, spec):
    """A thick sleeve and a round muzzle brake on both guns."""
    for n, s in GUNS:
        x = s * 6.88
        out.body("barrel" + n, "dmg", tube((x, Y, -7), (x, Y, -15.6), 1.75, 1.95, PLATE) + tube((x, Y, -17.4), (x, Y, -22.6), 1.95, 2.2, GUN, 8, BORE))
        out.band("barrel" + n, "dmg", lambda t: tube((x, Y, -15.6), (x, Y, -17.4), 2.35, 2.35, t))
    out.broken("barrel1", "dmg", tube((-6.88, Y, -8), (-6.88, Y, -15), 1.9, 1.8, RUST, 6) + tube((-6.88, Y, -14.6), (-9.2, Y - 1, -21.6), 1.5, 1.4, RUST, 6))


def rate(out, spec):
    """An ammo box on top of each gun, with one more barrel out of it."""
    for n, s in GUNS:
        x = s * 7.2
        out.body("sleeve" + n, "rate", wedge((x - 2.4, 8, -4), (x + 2.4, 12.4, 5.6), (TEAM[0], TEAM[0], TEAM[0], VENT[3]), .5, .5, .9, .7)
                 + tube((x, 10, -3.6), (x, 10, -13.6), 1.15, 1, GUN, 8, BORE))
        out.band("sleeve" + n, "rate", lambda t: wedge((x - 1.95, 12.3, -1.2), (x + 1.95, 12.9, 2), t) + tube((x, 10, -8.6), (x, 10, -10.4), 1.5, 1.5, t))
    out.broken("sleeve1", "rate", box((-9.4, 8, -3), (-5, 11.8, 5), (TEAM[0], RUST[1], TEAM[0], RUST[3]), .85, -.2) + tube((-7.4, 9.8, -2.6), (-9.6, 8.4, -10.4), 1.1, 1, RUST, 6))


def armour(out, spec):
    """Belts of plate along both sides of the hull, low enough for the guns to pass over."""
    for s in (1, -1):
        for z0, z1 in ((-28, -14.6), (-13.4, 1)):
            m, w = (z0 + z1) / 2, 2.2
            out.body("base", "arm", plate(s, z0, z1, 2.8, 2.2, 1, .1, 3.6, PLATE) + plate(s, m - 5.2, m + 5.2, 1.9, .5, .3, 3.5, 3.8, TEAM, .3))
            out.band("base", "arm", lambda t: plate(s, m - w, m + w, 2.7, 2.7, 1.5, .1, 4, t, 0))
    out.broken("base", "arm", plate(-1, -12.6, 0, 2.6, 2.6, 1, .1, 3.4, RUST) + plate(-1, -24, -13.6, 2, 3, 2, .1, 3, RUST))


def speed(out, spec):
    """A long turbine outside each quarter of the hull, with a hot nozzle that is turned outwards."""
    for s in (1, -1):
        x, y = s * 13.3, 2.05
        out.body("base", "spd", wedge((x - 2.7, .1, 3), (x + 2.7, 3.9, 8), (TEAM[0], BORE[0], TEAM[0], VENT[3]), .3, .3, 1, 0)
                 + wedge((x - 2.6, .1, 10.4), (x + 2.6, 3.8, 24), (TEAM[0], TEAM[1], TEAM[0], VENT[3]), .7, .7, 0, 1) + tube((x, y, 23), (x + s * 3.6, y + .05, 30), 1.6, 2.05, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: wedge((x - 2.9, .1, 8), (x + 2.9, 4.05, 10.4), t, .4, .4))
    out.broken("base", "spd", tube((-12.8, 2, 4), (-12.8, 2, 17), 1.9, 1.7, RUST, 6) + tube((-12.8, 2, 16.6), (-15.6, 2.4, 26), 1.4, 1.6, RUST, 6))


def repair(out, spec):
    """A nano tank across the front of the turret, between the guns."""
    y, z, l = 9.2, 5.4, 4.6
    out.body("turret", "rep", wedge((-2, 6.9, 3.8), (2, 8.2, 9.6), GUN, .2, .2) + tube((-l, y, z), (-l * .66, y, z), 1.5, 2.2, TEAM)
             + tube((l, y, z), (l * .66, y, z), 1.5, 2.2, TEAM) + tube((-l * .5, y, z), (l * .5, y, z), 2.05, 2.05, NANO))
    out.band("turret", "rep", lambda t: tube((l * .5, y, z), (l * .68, y, z), 2.45, 2.45, t) + tube((-l * .5, y, z), (-l * .68, y, z), 2.45, 2.45, t))


def crest(out, spec):
    """Legendary: a gold fin on the turret at each side of the cabin."""
    for s in (1, -1):
        x = s * 6
        out.legendary("turret", wedge((x - .7, 10.1, 16.2), (x + .7, 16, 20.4), parts.stripe(parts.LEGENDARY), .3, .3, 1.6, .4, 2.6))


SPEC = dict(guns=[], pads=[], mat=PLATE, makers=dict(dmg=damage, rate=rate, arm=armour, spd=speed, rep=repair), crest=crest)

# the ship and its reflection in the game's own picture, with a little room round them: the outline in its 96 columns and rows
SHIP = [(14, 40), (16, 34), (23, 30), (20.5, 23.5), (26, 18), (40, 18), (45, 23), (43, 29), (53, 29), (63, 39), (60, 43), (66, 49), (75, 61), (82, 73), (79, 81),
        (70, 87), (58, 84), (43, 79), (29, 63), (19, 49)]
ZOOM, LEFT, TOP = .89, 11, 13.5  # the button's place in the picture
_seas = {}


def sea(unit, size):
    """The original's sea without the ship: the hole is closed from its edge inwards with the patches of the same water that fit best."""
    if size in _seas:
        return _seas[size]
    from PIL import Image, ImageDraw
    from gui import pcx
    small = size <= 64
    p = np.array((unit.button() if small else pcx("unitpics/corpt.pcx")).convert("RGB")).astype(float)
    n = len(p)
    hole = Image.new("L", (n, n))
    ImageDraw.Draw(hole).polygon([(x * ZOOM - LEFT, y * ZOOM - TOP) if small else (x, y) for x, y in SHIP], fill=255)
    todo = np.array(hole) > 0
    R, S = 3, 7
    view = np.lib.stride_tricks.sliding_window_view
    rim = np.ones((n, n), bool)
    rim[1:-1, 1:-1] = False
    clean = ~view(todo | rim, (S, S)).any((2, 3))
    source = view(p, (S, S), (0, 1))[clean].transpose(0, 2, 3, 1).copy()  # every patch with only sea in it
    where = np.argwhere(clean) + R
    while todo.any():
        known = view(np.pad(~todo, R), (S, S)).sum((2, 3)) * todo
        y, x = np.unravel_index(known.argmax(), known.shape)
        y, x = np.clip([y, x], R, n - 1 - R)
        at = (slice(y - R, y + R + 1), slice(x - R, x + R + 1))
        have = ~todo[at]
        up, across = np.abs(where - (y, x)).T
        cost = (((source - p[at]) ** 2).sum(3) * have).sum((1, 2)) / max(have.sum(), 1) + up * 900 + across * 5  # the water darkens downwards
        p[at] = np.where(have[..., None], p[at], source[cost.argmin()])
        todo[at] = False
    out = Image.fromarray(p.astype(np.uint8))
    crop = (LEFT / ZOOM, TOP / ZOOM, (LEFT + 64) / ZOOM, (TOP + 64) / ZOOM)
    _seas[size] = out if small else out.resize((size, size), Image.BICUBIC, crop)
    return _seas[size]


PICTURE = dict(
    yaw=3.469, el=.34, far=65.5, scale=1.489, foot=(25.5, 27.3),
    hide=["flare1", "flare2"], scene=sea, large_x=0,
    shadow=[(-21, -4), (-16, 8), (-5, 22), (8, 30), (20, 33), (31, 30), (33, 24), (10, 0)],
    light=(60, .8, 45),
)


def adjust(mods, tier):
    """The turbines and the fins would reach out of the frame at the stern."""
    if "spd" in mods:
        return dict(scale=1.34, foot=(29.6, 29.5))
    return dict(scale=1.4, foot=(27, 30)) if tier == 5 else {}
