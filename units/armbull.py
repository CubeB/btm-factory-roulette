"""Bulldog: a wide, high-hulled tank with a flat turret at its back and two guns side by side.

The turret swings the guns round over the hull at 16, so what is on the tracks stays below 14 and all that is taller goes with the turret.
The model is off its middle: its hull goes from -14.4 to 11.9, and its tracks to -21.9 and 19.4."""
import numpy as np
from PIL import Image

from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, stripe, tube, wedge

MAT = ("juncam02", "juncam02", "juncam03", "juncam04")
GUNS = ((1, 5.5, "barrel1"), (-1, -5.5, "barrel2"))  # its left first: the near one in the picture
TRACKS = ((1, 12, 19.4), (-1, -14.5, -21.9))         # way out, the hull's side and the outside of the track


def damage(out, spec):
    """A thick sleeve over each thin barrel and a wide muzzle brake."""
    y = 17.4
    for s, x, piece in GUNS:
        at = lambda z: (x, y, z)
        out.body(piece, "dmg", tube(at(-4), at(-12), 1.9, 2.1, MAT) + tube(at(-13.8), at(-15.6), 1.7, 1.7, GUN) + tube(at(-15.6), at(-21), 2.5, 2.85, GUN, 8, BORE))
        out.band(piece, "dmg", lambda t: tube(at(-12), at(-13.8), 2.6, 2.6, t))
    x = GUNS[0][1]
    out.broken("barrel1", "dmg", tube((x, y, -8.6), (x, y, -14.4), 2.1, 1.95, RUST, 6) + tube((x, y, -14.2), (x + 1.8, 15.6, -20), 1.4, 1.3, RUST, 6))


def rate(out, spec):
    """A second, thinner gun outside each of the first, out of an ammo box on the turret's side."""
    y = 17.9
    for s, x, _ in GUNS:
        X = x + s * 5.6
        l, r = (.1, .9) if s > 0 else (.9, .1)
        out.body("sleeve", "rate", tube((X, y, 4.5), (X, y, -6), 1.4, 1.4, GUN) + tube((X, y, -6), (X, y, -11.5), 1.95, 1.95, GUN, 8, BORE)
                 + wedge((X - 2.3, 15.5, 3.4), (X + 2.3, 21.4, 11.4), (TEAM[0], VENT[1], TEAM[2], VENT[3]), l, r, 1, .7))
        out.band("sleeve", "rate", lambda t: wedge((X - 2.45, 15.45, 6), (X + 2.45, 21.7, 8.4), t, l, r))
    out.broken("sleeve", "rate", box((8.9, 15.4, 4), (12.9, 19.4, 10.4), (TEAM[0],) + RUST[1:], .85, -.2) + tube((10.8, 17, 4.6), (12.2, 15.9, -3), 1.25, 1.1, RUST, 6))


def armour(out, spec):
    """A sloped casing over each track, with a skirt outside it."""
    for s, inner, outer in TRACKS:
        l, r = (.2, 2.4) if s > 0 else (2.4, .2)
        lo, hi = sorted((inner, outer + s * .5))
        a, b = sorted((outer - s * .8, outer + s * 1.1))
        out.body("base", "arm", wedge((lo, 7.8, -15.2), (hi, 13, 20.6), MAT, l, r, 5.8, 4.4) + wedge((a, 2.6, -10), (b, 9.4, 14.6), MAT, 0 if s > 0 else .7, .7 if s > 0 else 0, 1.6, 1)
                 + wedge((lo + l + .7, 12.9, 0), (hi - r - .7, 13.3, 13.6), TEAM))
        out.band("base", "arm", lambda t: wedge((lo - (.6 if s < 0 else 0), 7.6, -6.6), (hi + (.6 if s > 0 else 0), 13.35, -2.8), t, l + (.5 if s < 0 else 0), r + (.5 if s > 0 else 0)))
    out.broken("base", "arm", box((12.6, 9.2, -12), (19.4, 10.8, 2), RUST, .92, -.16) + box((14, 10.6, -7.6), (18, 11.8, -1.6), RUST, 1, -.16))


def speed(out, spec):
    """Two exhausts at the corners of the turret's back, on a manifold. The tank goes between them. Scrap: a split pipe on a track."""
    out.body("turret", "spd", wedge((-8.4, 15.3, 17), (8.4, 18.4, 22.6), (TEAM[0], TEAM[1], TEAM[1], VENT[3]), .6, .6, .5, 1))
    for s in (1, -1):
        p, q = np.array([s * 7.2, 17, 19.6]), np.array([s * 10, 26.4, 24.6])
        at = lambda n: p + (q - p) * n
        out.body("turret", "spd", tube(p, at(.55), 1.9, 2.05, GUN) + tube(at(.75), q, 2.25, 2.65, GUN, 8, HEAT))
        out.band("turret", "spd", lambda t: tube(at(.55), at(.75), 2.6, 2.6, t))
    out.broken("base", "spd", tube((16, 10.3, 2), (16, 10.3, 12), 2, 2, RUST, 6) + tube((16, 10.4, 11.6), (19.2, 8.4, 19), 1.8, 1.7, RUST, 6))


def repair(out, spec):
    """A nano tank across the back of the turret, behind the guns' housings."""
    y, z, l = 20.9, 19.6, 6.6
    out.body("turret", "rep", wedge((-3.2, 17.3, z - 2), (3.2, y - 1, z + 2.2), TEAM, .5, .5) + wedge((-4.6, 15.3, 20), (4.6, 18.9, 25), TEAM, .8, .8, 0, 1)
             + sum((tube((s * l, y, z), (s * l * .56, y, z), 2.2, 2.85, TEAM) for s in (1, -1)), []) + tube((-l * .56, y, z), (l * .56, y, z), 2.55, 2.55, NANO))
    out.band("turret", "rep", lambda t: sum((tube((s * l * .44, y, z), (s * l * .62, y, z), 3.05, 3.05, t) for s in (1, -1)), []))


def crest(out, spec):
    """Legendary's fins stand in the gap between the guns' housings, as the guns would knock them off the tracks."""
    for x in (1.6, -1.6):
        out.legendary("turret", wedge((x - .7, 17.2, 7), (x + .7, 23.4, 11), stripe(LEGENDARY), .2, .2, 2, .6, 2.6))


SPEC = dict(
    guns=[dict(at=(x, 17.25, -13.8), r=1.2, piece=p) for _, x, p in GUNS],
    mat=MAT,
    makers=dict(dmg=damage, rate=rate, arm=armour, spd=speed, rep=repair), crest=crest,
    moves=[{"turret": (0, 60, 0)}, {"turret": (0, 180, 0)}, {"turret": (0, -90, 0), "sleeve": -20}, {"sleeve": -25}],
)


def scene(unit, size):
    """The picture's mountains, and its ground sown from the columns left of the tank. The button is a cut from the picture, 88 wide from (2.4, 6)."""
    from gui import pcx
    p, r = np.array(pcx(f"unitpics/{unit.name}.pcx").convert("RGB")).astype(float), np.random.default_rng(4)
    x0, y0, wide = (2, 6, 88) if size == 64 else (0, 0, 96)
    edge = round((14 - y0) * size / wide)
    o = np.zeros((size, size, 3))
    o[:edge] = np.array(Image.fromarray(p[y0:14, x0:x0 + wide].astype(np.uint8)).resize((size, edge), Image.LANCZOS))
    for y in range(edge, size):
        x = 0
        while x < size:
            w = min(int(r.integers(3, 7)), size - x)
            row = min(94, max(14, y0 + round(y * wide / size) + int(r.integers(-1, 2))))
            at = int(r.integers(1, (90 if row < 20 else 24 if row < 34 else 10 if row < 74 else 90 if row > 80 else 16) - w))
            o[y, x:x + w] = p[row, at:at + w]
            x += w
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))


PICTURE = dict(
    yaw=2.723, el=.587, far=80,              # worked out from the corners of the original
    scale=1.077, foot=(33.2, 38.2),
    large=dict(scale=.983, foot=(31.9, 38.7)),
    scene=scene, light=(80, 1.05, 66),
    shadow=((-22, -2), (-14, 9), (0, 13), (20, 12), (29, -6), (25, -17), (6, -16)),
    hide=["flare1", "flare2"],
)


def adjust(mods, tier):
    """The exhausts and the tank stand up to the button's top edge, and the casings reach out to its left."""
    if "spd" in mods and tier:
        return dict(scale=1, foot=(33, 39.8))
    if "arm" in mods and tier or "rep" in mods:
        return dict(scale=1.04, foot=(33.2, 38.8))
    return {}
