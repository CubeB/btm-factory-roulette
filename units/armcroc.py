"""Triton: a wide amphibious tank with its tracks standing clear of the hull, and a flat turret at its back with one gun along its middle.

The gun swings round just above the hull, so the parts on the tracks stay below 12.6 and those on the gun above it. The hull's slopes between
the tracks and the deck have the player's colour, and nothing stands on them. Its build picture was taken under water."""
import numpy as np

import parts
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

MAT = ("armcam3a", "armcam3c", "armcam3d", "armcam3b")
SIDES = (1, -1)  # its left first: the near one in the picture


def damage(out, spec):
    """A thick sleeve over the thin barrel and a wide muzzle brake, a little higher than the barrel to clear the deck."""
    at = lambda z: (0, 16.1, z)
    out.body("barrel", "dmg", tube(at(-6.5), at(-15), 2.7, 3, MAT) + tube(at(-17), at(-18.6), 2.3, 2.3, GUN) + tube(at(-18.6), at(-25), 3.35, 3.6, GUN, 8, BORE))
    out.band("barrel", "dmg", lambda t: tube(at(-15), at(-17), 3.4, 3.4, t))
    out.broken("barrel", "dmg", tube((0, 14.9, -10), (0, 14.9, -17), 2.3, 2.1, RUST, 6) + tube((0, 14.9, -16.6), (2, 13, -23.4), 1.6, 1.4, RUST, 6))


def rate(out, spec):
    """A second, thinner gun on the turret's left, out of an ammo box."""
    x, y = 6.3, 15.6
    out.body("barrel", "rate", tube((x, y, 1), (x, y, -9.6), 1.45, 1.45, GUN) + tube((x, y, -9.6), (x, y, -14.2), 2, 2, GUN, 8, BORE))
    out.body("turret", "rate", wedge((3.1, 12.9, -1.4), (9.6, 19, 7.6), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .4, 1, 1, .7))
    out.band("turret", "rate", lambda t: wedge((2.9, 12.9, 1.6), (9.8, 19.3, 4.2), t, .4, 1))
    out.broken("turret", "rate", box((3.6, 13, -.6), (8.4, 17.6, 6.6), (TEAM[0],) + RUST[1:], .85, -.2))
    out.broken("barrel", "rate", tube((6, 15, 0), (8, 13.8, -9), 1.4, 1.3, RUST, 6))


def casing(s, x0, x1, y0, y1, front, back, tx, inner=0., outer=0., f=0., b=0.):
    """A slab along a track, from x0 out to x1, with its front cut back towards the outside as the track's is: `front` is its z at x0 and
    at x1. Its top is drawn in by `inner`, `outer`, `f` and `b`."""
    corner = front[0] + f + (front[1] - front[0]) / (x1 - x0) * (x1 - outer - x0 - inner)  # keeps the front face flat
    v = [[s * x0, y0, front[0]], [s * x1, y0, front[1]], [s * x1, y0, back], [s * x0, y0, back],
         [s * (x0 + inner), y1, front[0] + f], [s * (x1 - outer), y1, corner], [s * (x1 - outer), y1, back - b], [s * (x0 + inner), y1, back - b]]
    return solid(v, parts._BOX, tx)


def armour(out, spec):
    """A sloped casing over the front of each track, with a skirt outside it."""
    for s in SIDES:
        out.body("base", "arm", casing(s, 15.1, 23.4, 6.4, 11.2, (-17.2, -9.6), 11, MAT, .6, 2.6, 4, 1.4) + casing(s, 22.2, 24.2, 1.8, 7.6, (-4.8, -4.4), 10, MAT, 0, .6, -3, .6)
                 + casing(s, 16.2, 20.3, 11.1, 11.5, (.4, .4), 8.9, TEAM))
        out.band("base", "arm", lambda t: casing(s, 15, 23.7, 6.4, 11.6, (-6.2, -6.2), -2.4, t, .6, 2.6))
    out.broken("base", "arm", box((15, 8, -11), (22.6, 9.8, 4), RUST, .92, -.16) + box((16.4, 9.6, -6), (21, 11, 1), RUST, 1, -.16))


def speed(out, spec):
    """An exhaust along the back of each track, out of a housing."""
    for s in SIDES:
        x = s * 18.7
        p, q = np.array([x, 9.3, 15]), np.array([x + s * .8, 9.3, 29])
        at = lambda n: p + (q - p) * n
        out.body("base", "spd", wedge((x - 3.2, 7.4, 11.6), (x + 3.2, 12.4, 17.6), (TEAM[0], TEAM[1], TEAM[0], VENT[3]), .6, .6, 1, .8)
                 + tube(at(.1), at(.42), 2.5, 2.5, GUN) + tube(at(.66), q, 2.6, 3.1, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.42), at(.66), 3.1, 3.1, t))
    out.broken("base", "spd", tube((18.7, 9.4, 8), (18.7, 9.4, 18), 2.1, 2.1, RUST, 6) + tube((18.7, 9.6, 17.4), (23, 6.4, 25.4), 1.9, 1.7, RUST, 6))


def repair(out, spec):
    """A nano tank across the back of the turret."""
    y, z, l = 18.9, 13.8, 6.4
    out.body("turret", "rep", wedge((-3, 14, z - 2), (3, y - 1, z + 2), TEAM, .4, .4)
             + sum((tube((s * l, y, z), (s * l * .55, y, z), 2, 2.7, TEAM) for s in SIDES), []) + tube((-l * .55, y, z), (l * .55, y, z), 2.4, 2.4, NANO))
    out.band("turret", "rep", lambda t: sum((tube((s * l * .43, y, z), (s * l * .63, y, z), 2.9, 2.9, t) for s in SIDES), []))


def crest(out, spec):
    """Legendary's fin stands on the turret, ahead of the tank, as the gun would knock it off the tracks."""
    out.legendary("turret", wedge((-1.9, 15.6, 2), (.1, 24, 8), stripe(LEGENDARY), .5, .5, 2.6, .6, 2))


SPEC = dict(
    guns=[dict(at=(0, 14.4, -20), r=1.2, piece="barrel")],
    mat=MAT,
    makers=dict(dmg=damage, rate=rate, arm=armour, spd=speed, rep=repair),
    crest=crest,
    moves=[{"turret": (0, 90, 0)}, {"turret": (0, -130, 0), "barrel": -25}, {"turret": (0, 180, 0)}, {"turret": (0, 15, 0), "barrel": -15}],
)

# the tank's outline in the game's 96 pixel picture, and how the 64 pixel button is cut from that
SHAPE = [(6, 76), (9, 57), (16, 53), (37, 48), (43, 44), (61, 44), (62, 49), (60, 55), (72, 63), (80, 62), (90, 69), (85, 76), (53, 93), (48, 92), (28, 83), (27, 78)]
LEFT, TOP, STEP = 4.7, 12, 85 / 64


def sea(unit, size):
    """The original's sea floor with the tank cleaned out: the water beside it runs in, with its own grain. Its shadow stays."""
    from gui import pcx
    from PIL import Image, ImageDraw, ImageFilter
    small = size <= 64
    p = np.array((unit.button() if small else pcx(f"unitpics/{unit.name}.pcx")).convert("RGB")).astype(float)
    n = len(p)
    gone = Image.new("L", (n, n))
    ImageDraw.Draw(gone).polygon([((x - LEFT) / STEP, (y - TOP) / STEP) if small else (x, y) for x, y in SHAPE], fill=255)
    gone = np.array(gone.filter(ImageFilter.MaxFilter(3))) > 0
    if small:
        p = np.pad(p[1:63, 1:63], ((1, 1), (1, 1), (0, 0)), "edge")
    # the water's own colour, without what the tank would bleed into it
    bell = np.exp(-np.subtract.outer(np.arange(n), np.arange(n)) ** 2 / 8.)
    blur = lambda a: bell @ a @ bell
    free = blur(~gone * 1.) + 1e-6
    soft = np.stack([blur(p[..., c] * ~gone) / free for c in range(3)], -1)
    o = np.where(gone[..., None], p[~gone].mean(0), soft)
    for _ in range(2500):
        q = np.pad(o, ((1, 1), (1, 1), (0, 0)), "edge")
        o[gone] = ((q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 4)[gone]
    grain, r = p - soft, np.random.default_rng(4)
    open_rows = np.flatnonzero((~gone).sum(1) >= n // 8)
    for y in range(n):                                      # the grain of the same row, or of the nearest with enough open water
        row = open_rows[abs(open_rows - y).argmin()]
        water = np.flatnonzero(~gone[row])
        for x in np.flatnonzero(gone[y]):
            p[y, x] = o[y, x] + grain[row, r.choice(water[np.argsort(abs(water - x))[:n // 8]])]
    return Image.fromarray(np.clip(p, 0, 255).astype(np.uint8)).resize((size, size), Image.LANCZOS)


PICTURE = dict(
    yaw=2.031, el=.637, far=66,
    scale=.936, foot=(26.5, 43.1),
    large=dict(scale=.83, foot=(26.6, 46.6)),
    shadow=False, scene=sea, light=(74, np.array([1.17, 1.17, 1.22]), np.array([56, 59, 108.])),
    paint={"32xlogos": "graynoise4"},
    hide=["flare1", "flare2"],
)


def adjust(mods, tier):
    """The longer barrel would go out of the frame on the left, and the exhausts on the right."""
    some = {"dmg", "spd"} & set(mods)
    if len(some) == 2:
        return dict(scale=.8, foot=(27.8, 42.5))
    if "dmg" in some:
        return dict(scale=.85, foot=(29, 42.5))
    if "spd" in some:
        return dict(scale=.85, foot=(25.2, 42.8))
    return dict(scale=.91, foot=(26.5, 43)) if tier and "arm" in mods else {}
