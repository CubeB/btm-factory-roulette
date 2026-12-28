"""Skeeter: a small scout ship. Its hull is a long wedge with a band of the player's colour all round, and a small twin gun turns on the cabin aft.

The turret goes right round, 12.7 up about (0.25, 24.2), and its missiles leave from the middle of it. With the parts on, it sweeps a circle of
20 that is clear above 12. So the parts of the hull stay lower than that inside the circle, and the ones on the turret stay above the cabin's roof.
"""
import numpy as np
import parts
from parts import BORE, GUN, HEAT, NANO, RUST, TEAM, VENT, box, tube, wedge

HULL = ("metal3a", "metal3c", "metal3c", "noise6d")
PLATE = ("graynoise1", "graynoise2", "graynoise2", "noise6d")  # the Crusader's plates too
FACES = [(4, 5, 6, 7), (0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
GUNS = (("barrel2", 2.65), ("barrel1", -2.15))  # the one on the ship's left is the one that shows in the pictures


def plate(s, low, high, y0, y1, tx):
    """A slab on side s of the hull: `low` and `high` are the corners of its bottom and its top, as (x, z)."""
    return parts.solid([[s * x + .25, y0, z] for x, z in low] + [[s * x + .25, y1, z] for x, z in high], FACES, tx)


def damage(out, spec):
    """A thick sleeve and a round muzzle brake on both guns."""
    for piece, x in GUNS:
        y = 14.5
        out.body(piece, "dmg", tube((x, y, 19), (x, y, 11.6), 1.35, 1.6, HULL) + tube((x, y, 10.2), (x, y, 5.6), 1.8, 2.25, GUN, 8, BORE))
        out.band(piece, "dmg", lambda t: tube((x, y, 11.6), (x, y, 10.2), 2.2, 2.2, t))
    x = GUNS[0][1]
    out.broken("barrel2", "dmg", tube((x + .3, 14.4, 15.6), (x + .3, 14.6, 11), 1.5, 1.7, RUST, 6) + tube((x + .3, 14.6, 11.4), (x + 3.4, 13.4, 5.8), 1.3, 1.5, RUST, 6))


def rate(out, spec):
    """An ammo box on each side of the turret, with one more thin barrel out of it."""
    for s in (1, -1):
        x = .25 + s * 6
        out.body("turret", "rate", tube((x, 14.4, 20), (x, 14.4, 9.6), .95, .85, GUN, 8, BORE)
                 + wedge((x - 2.1, 12.9, 18.6), (x + 2.1, 16.8, 27.6), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .5, .5, 1, .8))
        out.band("turret", "rate", lambda t: wedge((x - 1.75, 16.7, 21.4), (x + 1.75, 17.2, 24), t))
    out.broken("turret", "rate", box((4.2, 12.9, 19.4), (7.4, 16.2, 26), (TEAM[0],) + RUST[1:], .85, .25) + box((5.4, 13.4, 13.6), (6.8, 14.8, 19.6), RUST, 1, .3))


def armour(out, spec):
    """Thick plates along the gunwales, outside the coloured band."""
    for s in (1, -1):
        out.body("base", "arm", plate(s, [(4.6, -18), (6.9, -18), (10.9, -6.2), (7.6, -6.2)], [(5, -16.4), (6.1, -16.4), (9.7, -6.2), (7.8, -6.2)], .5, 7.4, PLATE)
                 + plate(s, [(7.8, -5), (11.4, -5), (12, 10), (7.9, 10)], [(8, -5), (10.2, -5), (10.8, 8.8), (8.1, 8.8)], .5, 7.8, PLATE)
                 + plate(s, [(8.4, 4), (10.4, 4), (10.4, 8.4), (8.4, 8.4)], [(8.5, 4.2), (10.2, 4.2), (10.2, 8.2), (8.5, 8.2)], 7.7, 8.1, TEAM))
        out.band("base", "arm", lambda t: plate(s, [(7.7, -.8), (12, -.8), (12.1, 2), (7.7, 2)], [(7.8, -.8), (10.7, -.8), (10.8, 2), (7.8, 2)], .5, 8.2, t))
    out.broken("base", "arm", plate(1, [(8.6, -4), (11.4, -4.6), (12.2, 7.4), (8.8, 6)], [(8.8, -3.4), (10.8, -4), (11.4, 6), (9, 5)], 1.2, 6, RUST)
               + plate(1, [(6, -13), (8.2, -14), (10.6, -6.4), (8, -7.6)], [(6.2, -12.6), (7.6, -13), (9.8, -7), (8.2, -7.8)], 2, 5.4, RUST))


def speed(out, spec):
    """A turbine in the corner of the hull at each side of the stern, with its exhaust turned up."""
    for s in (1, -1):
        x = .25 + s * 9.7
        out.body("base", "spd", tube((x, 4, 15), (x, 4, 17.4), 1.5, 2.4, GUN) + tube((x, 4, 17.4), (x, 4, 24), 2.4, 2.4, TEAM)
                 + tube((x, 4.3, 25.6), (x, 6, 29.4), 2.2, 1.9, GUN) + tube((x, 6, 29.4), (x, 8.4, 32.6), 1.9, 2.4, GUN, 8, HEAT)
                 + box((min(x, x - s * 3), 2.6, 18.4), (max(x, x - s * 3), 4.4, 23), GUN))
        out.band("base", "spd", lambda t: tube((x, 4, 24), (x, 4.3, 25.6), 2.75, 2.75, t))
    out.broken("base", "spd", tube((9.6, 3.6, 16), (9.9, 4, 25), 2.3, 2, RUST, 6) + tube((9.9, 4, 24.6), (11.6, 7, 30), 1.5, 1.7, RUST, 6))


def repair(out, spec):
    """A nano tank along the foredeck."""
    x, y = .15, 9.5
    out.body("base", "rep", wedge((x - 1.3, 7.1, -17), (x + 1.3, 8.4, -8.6), GUN, .2, .2) + tube((x, y, -17), (x, y, -19.4), 2.1, 1.3, TEAM)
             + tube((x, y, -15.6), (x, y, -9.4), 1.95, 1.95, NANO) + tube((x, y, -8), (x, y, -6), 2.1, 1.3, TEAM))
    out.band("base", "rep", lambda t: tube((x, y, -17), (x, y, -15.6), 2.35, 2.35, t) + tube((x, y, -9.4), (x, y, -8), 2.35, 2.35, t))


def crest(out, spec):
    """Legendary: a gold fin on the deck at each side of the cabin."""
    for s in (1, -1):
        x = .25 + s * 4.9
        out.legendary("base", wedge((x - .7, 7, -4.4), (x + .7, 14, .6), parts.stripe(parts.LEGENDARY), .3, .3, 1.8, .4, 3.2))


SPEC = dict(guns=[], pads=[], mat=HULL, makers=dict(dmg=damage, rate=rate, arm=armour, spd=speed, rep=repair), crest=crest)

# the ship and its shadow in the game's own pictures, with a little room round them: the outline in the 96 pixel one
SHIP = [(19, 82), (19, 61), (26, 50), (34, 40), (44, 35), (46, 29), (52, 25), (53, 21), (69, 21), (70, 28), (73, 36), (73.5, 55), (66, 61), (46, 72), (30, 82)]
CROP = (6, 5, 90, 89)  # what the large picture shows of it
_seas = {}


def sea(unit, size):
    """The original's sea without the ship: the hole is closed from its edge inwards with the patches of the same water that fit best."""
    if size in _seas:
        return _seas[size]
    from PIL import Image, ImageDraw
    from gui import pcx
    small = size <= 64
    p = np.array((unit.button() if small else pcx("unitpics/armpt.pcx")).convert("RGB")).astype(float)
    n = len(p)
    hole = Image.new("L", (n, n))
    ImageDraw.Draw(hole).polygon([(x * .824 - 7.6, y * .824 - 8.1) if small else (x, y) for x, y in SHIP], fill=255)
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
    _seas[size] = out if small else out.crop(CROP).resize((size, size), Image.LANCZOS)
    return _seas[size]


PICTURE = dict(
    yaw=2.77, el=.41, far=77, scale=1.28, foot=(33.5, 35),
    hide=["flare1", "flare2"], scene=sea, large_x=0,
    shadow=[(-24, 21), (-18, 23), (0, 14), (18, 3), (18, -6), (-2, 2)],
    light=(80, 1.4, 108),
)


def adjust(mods, tier):
    return {}
