"""Deleter: a tracked radar jammer. Its fork rolls round the way ahead, in front of the turret, while it jams; the turret never turns.

The fork sweeps a drum of radius 4.8 about x 0, y 16.7, from the nose back to the turret, so nothing stands there: the plates and fins are on
the tracks, the nano tanks lie along the hull's shoulders outside the drum, and the exhausts are behind the hull. The player's colour is the
turret and the nose's top, which stay clear. The picture sees its right side, where x is less than 0.
"""
import numpy as np
from PIL import Image, ImageDraw

from parts import GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, stripe, tube, wedge

PLATE = ("cocam12b", "cocam11b", "cocam12c", "cocam12d")
SIDES = (-1, 1)  # the near one in the picture first


def across(s, a, b):
    """Two places across the unit on side s, the lesser first."""
    return sorted((s * a, s * b))


def armour(out, spec):
    """Two sloped plates over each track, front and rear, with a skirt outside them. Scrap: a loose rusty one."""
    for s in SIDES:
        (a, b), (c, d) = across(s, 6.6, 13.4), across(s, 12.6, 14.4)
        l, r = (.3, 3.1) if s > 0 else (3.1, .3)
        for z0, z1, f, e in ((-13, 2.4, 3, .8), (4.4, 21.4, .8, 3)):
            out.body("base", "arm", wedge((a, 5.2, z0), (b, 9.4, z1), PLATE, l, r, f, e)
                     + wedge((c, 1.8, z0 + 2.6 * (z0 < 0)), (d, 6.4, z1 - 2.8 * (z0 > 0)), PLATE, .8 * (s < 0), .8 * (s > 0), .4, .4))
            m = (z0 + z1) / 2 + (.9 if z0 < 0 else -.9)
            out.band("base", "arm", lambda t: wedge((a - .05, 5.3, m - 1.7), (b + .05, 9.8, m + 1.7), t, l, r))
    out.broken("base", "arm", box((-13.8, 6.4, -11), (-6.6, 8.1, 1), RUST, .92, .2) + box((-12.6, 7.8, -8), (-8.4, 9, -2.6), RUST, 1, .2))


def speed(out, spec):
    """Two exhausts leaning back and out from the tail. Scrap: a splint on the near track."""
    out.body("base", "spd", wedge((-5.8, 4.6, 23), (5.8, 11.2, 28), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .6, .6, 0, 1.5))
    for s in SIDES:
        p, q = np.array([s * 5, 8.4, 25.4]), np.array([s * 9.4, 23.6, 30])
        at = lambda n: p + (q - p) * n
        out.body("base", "spd", tube(p, at(.6), 2.2, 2.3, GUN) + tube(at(.76), q, 2.5, 2.9, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.6), at(.76), 2.9, 2.9, t))
    out.broken("base", "spd", box((-14.6, .8, 3), (-12.4, 8.8, 7), RUST, 1, -.08) + box((-15, 3, -3.4), (-12.5, 5.6, 13), RUST, 1, .06))


def repair(out, spec):
    """A nano tank along each shoulder of the hull, outside the fork's sweep."""
    for s in SIDES:
        c = lambda z: (s * 7.7, 12, z)
        a, b = across(s, 5, 8)
        out.body("base", "rep", wedge((a, 8.4, -6), (b, 11, 3.4), GUN, .2, .2, .3, .3) + tube(c(-6.8), c(-9.8), 2.6, 1.9, TEAM) + tube(c(4.2), c(7.2), 2.6, 1.9, TEAM)
                 + tube(c(-6), c(3.4), 2.4, 2.4, NANO))
        out.band("base", "rep", lambda t: tube(c(-7), c(-5.5), 2.85, 2.85, t) + tube(c(2.9), c(4.4), 2.85, 2.85, t))


def crest(out, spec):
    """Legendary's fins, on the rear of the tracks."""
    for s in SIDES:
        a, b = across(s, 9.6, 11.4)
        out.legendary("base", wedge((a, 6.4, 9.6), (b, 18.4, 16.8), stripe(LEGENDARY), .45, .45, 2.6, 1, 3))


SPEC = dict(
    guns=[], pads=[], mat=PLATE, makers=dict(arm=armour, spd=speed, rep=repair), crest=crest,
    moves=[{"fork": (0, 0, 45)}, {"fork": (0, 0, 90)}, {"fork": (0, 0, 135)}, {}],
)

CROP = (16.6, 16.8)  # where the left top corner of the game's button is in the picture, to a part of a pixel
# where the unit and its shadow are in the original picture
COVERED = [(17, 42), (23, 38), (22, 29), (25, 24), (42, 24), (44, 31), (56, 32), (76, 41), (86, 42), (87, 56), (72, 66), (64, 72), (56, 69), (46, 68), (34, 68)]


def scene(unit, size):
    """The original's place without the unit: what it and its shadow cover is patched with small pieces of the ground nearest to it."""
    from gui import pcx
    p, b = np.array(pcx(f"unitpics/{unit.name}.pcx").convert("RGB")), 5
    n = len(p)
    hole = Image.new("L", (n, n))
    ImageDraw.Draw(hole).polygon(COVERED, fill=1)
    got = np.array(hole) == 0
    r, o = np.random.default_rng(4), p.copy()
    spots = np.array([(y, x) for y in range(22, n - b) for x in range(n - b) if got[y:y + b, x:x + b].all()])
    holes = np.argwhere(~got)
    for y, x in holes[r.permutation(len(holes))]:
        if got[y, x]:
            continue
        w = np.exp(-(np.abs(spots[:, 0] - y) + .3 * np.abs(spots[:, 1] - x)) / 5)
        t, l = spots[r.choice(len(spots), p=w / w.sum())]
        y0, x0 = y - b // 2, x - b // 2
        free = ~got[y0:y0 + b, x0:x0 + b]
        o[y0:y0 + b, x0:x0 + b][free] = p[t:t + b, l:l + b][free]
        got[y0:y0 + b, x0:x0 + b] = True
    o = Image.fromarray(o)
    if size == 64:
        return o.crop((16, 17, 80, 81))
    return o.resize((size, size), Image.LANCZOS)


def framed(scale, x, y):
    """The unit's scale and foot in the original picture of 96 pixels, as both of ours want them."""
    return dict(scale=scale, foot=(x - CROP[0], y - CROP[1]), large=dict(scale=scale * 2 / 3, foot=(x * 2 / 3, y * 2 / 3)))


PICTURE = dict(
    yaw=-2.475, el=.674, far=55.9, **framed(1.095, 43.5, 53.3),
    paint={"corv08a": "graynoise4", "32xlogos": "juncam01", "32xgouraud": "graynoise3", "core32dk": "graynoise3", "cocam12c": "cocam12d",
           "graynoise2": "metal3a", "graynoise3": "metal3a", "graynoise4": "metal3b"},
    scene=scene, light=(82, 1.22, 78),
    shadow=((-8, 10), (2, 14), (20, 17), (30, 8), (40, 0), (36, -10), (16, -14), (0, -10)),
)


def adjust(mods, tier):
    """Smaller with the exhausts, which stand above and behind it, close to the frame's corner."""
    if tier and "spd" in mods:
        return framed(.99, 48, 56) | dict(large=dict(foot=(46 * 2 / 3, 55 * 2 / 3), scale=PICTURE["large"]["scale"]))
    return {}
