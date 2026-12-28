"""Reaper: a low, wide tank with a small turret at its back and two guns side by side.

The turret swings the guns round over the hull at 9.3, so what is on the tracks stays below 9.7 and all that is taller goes with the turret.
The picture sees it from ahead and its right, so what Scrap has only one of is on that side."""
import numpy as np
from PIL import Image, ImageDraw

from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, stripe, tube, wedge

MAT = ("corcam6c", "corcam6c", "corcam6c", "noise3d")
GUNS = ((-1, -3.45, "barrel1"), (1, 3.45, "barrel2"))  # its right first: the near one in the picture
SIDES = (-1, 1)


def damage(out, spec):
    """A thick sleeve over each thin barrel and a wide muzzle brake."""
    y = 12
    for s, x, piece in GUNS:
        at = lambda z: (x, y, z)
        out.body(piece, "dmg", tube(at(-8), at(-16.4), 1.9, 2.1, MAT) + tube(at(-18.2), at(-19.8), 1.7, 1.7, GUN) + tube(at(-19.8), at(-25), 2.35, 2.65, GUN, 8, BORE))
        out.band(piece, "dmg", lambda t: tube(at(-16.4), at(-18.2), 2.5, 2.5, t))
    x = GUNS[0][1]
    out.broken("barrel1", "dmg", tube((x, y, -13), (x, y, -19.4), 2.1, 1.95, RUST, 6) + tube((x, y, -19.2), (x - 1.8, 10.2, -25), 1.4, 1.3, RUST, 6))


def rate(out, spec):
    """A second, thinner gun outside each of the first, out of an ammo box on the housing's side."""
    y = 12.6
    for s in SIDES:
        X = s * 9.2
        l, r = (.1, .9) if s > 0 else (.9, .1)
        out.body("sleeves", "rate", tube((X, y, 0), (X, y, -9), 1.35, 1.35, GUN) + tube((X, y, -9), (X, y, -14.5), 1.9, 1.9, GUN, 8, BORE)
                 + wedge((X - 2.4, 9.9, -1.6), (X + 2.4, 15.8, 6), (TEAM[0], VENT[1], TEAM[2], VENT[3]), l, r, 1, .7) + box(tuple(np.minimum((s * 5, 10.6, 0), (s * 7, 10.6, 0))), (max(s * 5, s * 7), 12.4, 5), GUN))
        out.band("sleeves", "rate", lambda t: wedge((X - 2.55, 9.85, .8), (X + 2.55, 16.1, 3.2), t, l, r))
    out.broken("sleeves", "rate", box((-10.6, 9.9, -1), (-6.4, 13.9, 5.4), (TEAM[0],) + RUST[1:], .85, .2) + tube((-8.4, 11.6, -.4), (-9.8, 10.5, -8), 1.25, 1.1, RUST, 6))


def armour(out, spec):
    """A sloped casing over each track, with a skirt outside it."""
    for s in SIDES:
        l, r = (.2, 2.4) if s > 0 else (2.4, .2)
        lo, hi = sorted((s * 11.4, s * 18.8))
        a, b = sorted((s * 17.8, s * 19.6))
        out.body("base", "arm", wedge((lo, 4.9, -17), (hi, 9.3, 17.6), MAT, l, r, 5, 3) + wedge((a, 1.5, -13), (b, 6.6, 14), MAT, 0 if s > 0 else .7, .7 if s > 0 else 0, 1.6, 1)
                 + wedge((lo + l + .7, 9.2, -2), (hi - r - .7, 9.6, 12.6), TEAM))
        out.band("base", "arm", lambda t: wedge((lo + (.3 if s < 0 else 0), 6.3, -9.4), (hi - (.3 if s > 0 else 0), 9.7, -5.6), t, l * .75, r * .75))
    out.broken("base", "arm", box((-18.8, 6.4, -15), (-11.8, 8, -1), RUST, .92, .16) + box((-17.6, 7.8, -10.6), (-13.6, 9, -4.6), RUST, 1, .16))


def speed(out, spec):
    """Two exhausts at the corners of the turret's back, on a manifold. The tank goes between them. Scrap: a split pipe on a track."""
    out.body("turret", "spd", wedge((-8, 9.8, 13), (8, 12.6, 18.8), (TEAM[0], TEAM[1], TEAM[1], VENT[3]), .6, .6, .5, 1))
    for s in SIDES:
        p, q = np.array([s * 6.8, 11.4, 15.8]), np.array([s * 9.8, 21, 20.4])
        at = lambda n: p + (q - p) * n
        out.body("turret", "spd", tube(p, at(.55), 1.9, 2.05, GUN) + tube(at(.75), q, 2.25, 2.65, GUN, 8, HEAT))
        out.band("turret", "spd", lambda t: tube(at(.55), at(.75), 2.6, 2.6, t))
    out.broken("base", "spd", tube((-15, 8.3, -2), (-15, 8.3, 8), 2, 2, RUST, 6) + tube((-15, 8.4, 7.6), (-16.4, 7, 14.4), 1.8, 1.7, RUST, 6))


def repair(out, spec):
    """A nano tank across the back of the turret."""
    y, z, l = 15.9, 15.2, 6.4
    out.body("turret", "rep", wedge((-3, 11, z - 2.6), (3, y - 1, z + 1.8), TEAM, .5, .5)
             + sum((tube((s * l, y, z), (s * l * .56, y, z), 2.1, 2.75, TEAM) for s in SIDES), []) + tube((-l * .56, y, z), (l * .56, y, z), 2.45, 2.45, NANO))
    out.band("turret", "rep", lambda t: sum((tube((s * l * .44, y, z), (s * l * .62, y, z), 2.95, 2.95, t) for s in SIDES), []))


def crest(out, spec):
    """Legendary's fins stand along the turret's middle, as the guns would knock them off the tracks."""
    for x in (1, -1):
        out.legendary("turret", wedge((x - .6, 14.3, 4), (x + .6, 20.2, 8), stripe(LEGENDARY), .2, .2, 2, .6, 2.4))


SPEC = dict(
    guns=[dict(at=(x, 11.9, -19.6), r=1, piece=p) for _, x, p in GUNS],
    mat=MAT,
    makers=dict(dmg=damage, rate=rate, arm=armour, spd=speed, rep=repair), crest=crest,
    moves=[{"turret": (0, 60, 0)}, {"turret": (0, 180, 0)}, {"turret": (0, -90, 0), "sleeves": -20}, {"sleeves": -25}],
)


def scene(unit, size):
    """The picture's own place, with ground laid over the tank and its shadow only: each bit of it from beside them, in about the same row.
    The button is a cut from the picture, 78 wide from (11, 18)."""
    from gui import pcx
    whole = pcx(f"unitpics/{unit.name}.pcx").convert("RGB")
    p, r = np.array(whole), np.random.default_rng(4)
    gone = Image.new("L", whole.size)
    ImageDraw.Draw(gone).polygon([(11, 50), (20, 42), (34, 36), (44, 36), (58, 41), (72, 45), (86, 50), (95, 57), (95, 70), (84, 82), (62, 90), (30, 94), (23, 90), (13, 63)], fill=255)
    gone, o = np.array(gone) > 0, p.copy()
    for y in range(34, 95):
        x = 0
        while x < 96:
            w = min(int(r.integers(3, 7)), 96 - x)
            row = min(94, max(34, y + int(r.integers(-1, 2))))
            at = int(r.integers(0, (18 if row < 42 else 10 if row < 64 else 12 if row < 78 else 20) - w + 1))
            on = gone[y, x:x + w]
            o[y, x:x + w][on] = p[row, at:at + w][on]
            x += w
    i = Image.fromarray(o)
    return (i.crop((11, 18, 89, 96)) if size == 64 else i).resize((size, size), Image.BICUBIC)


PICTURE = dict(
    yaw=3.601, el=.628, far=61.2,            # worked out from the corners of the original
    scale=1.144, foot=(29, 37.9),
    large=dict(scale=.93, foot=(30.5, 42.8)),
    scene=scene, light=(80, 1.2, 62),
    shadow=((-14, 8), (-4, 17), (12, 16), (30, 4), (33, -8), (18, -17), (0, -14)),
    # in the original its tracks are plain grey, its nose is dark to the front, and its deck paler
    paint={"32xlogos": "graynoise2", "corsea12b": "corve02b", "corsea2c": "corsea6c", "corsea12c": "corsea5d", "tredside1": "noise3d", "corve02b": "corve02c", "corve02c": "corve01d", "corbld2d": "corbld2c", "corv02c": "corbld2c",
           "corcam6c": "corcam6b", "corve01c": "corve01d"},
    hide=["flare1", "flare2"],
)


def adjust(mods, tier):
    """Nothing: even the exhausts and the long barrels stay inside the frame."""
    return {}
