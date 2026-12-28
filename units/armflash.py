"""Flash: a low, fast tank with twin guns either side of a small turret at its back.

Its barrels swing round just over the tracks, so what is on the hull stays below 6.9 and all that is taller goes with the turret."""
import numpy as np
from PIL import Image

import parts
from parts import BORE, GUN, HEAT, NANO, RUST, TEAM, VENT, box, solid, tube, wedge

CAMO = ("camoflage", "descamo3", "camoflage", "armcam2a")
GUNS = ((1, "barrel2"), (-1, "barrel1"))  # the left one first: it is the near one in the picture, and has Scrap's damage


def bar(s, section, z0, z1, tx, front=0., back=0.):
    """A bar along the hull on side `s`, from four corners (x outwards, y) of its section. The first two lean in at the front and back."""
    v = [(s * x, y, z0 + (front if i < 2 else 0)) for i, (x, y) in enumerate(section)]
    v += [(s * x, y, z1 - (back if i < 2 else 0)) for i, (x, y) in enumerate(section)]
    return solid(v, parts._BOX, tx)


def damage(out, spec):
    """A thick barrel over each thin one, with a long muzzle brake that just clears the tracks."""
    for s, piece in GUNS:
        at = lambda z: (s * 4.5, 8.2, z)
        out.body(piece, "dmg", tube(at(3.4), at(-4.6), 1.2, 1.1, GUN) + tube(at(-5.7), at(-6.6), 1., 1., GUN) + tube(at(-6.6), at(-9.8), 1.35, 1.4, GUN, 8, BORE))
        out.band(piece, "dmg", lambda t: tube(at(-4.5), at(-5.7), 1.4, 1.4, t))
    s, piece = GUNS[0]
    out.broken(piece, "dmg", tube((s * 4.5, 7.8, 1), (s * 4.5, 7.8, -4), 1.15, 1.1, RUST, 6) + tube((s * 4.5, 7.8, -3.8), (s * 5.1, 9.4, -7.6), .85, .8, RUST, 6))


def rate(out, spec):
    """A second barrel outside each one, fed from an ammo box on the side of the gun's housing."""
    for s, piece in GUNS:
        x = s * 6.75
        lo, hi = sorted((s * 5.4, s * 8.1))
        out.body(piece, "rate", tube((x, 7.75, 3), (x, 7.75, -5), .75, .7, GUN, 8, BORE))
        out.body("sleeves", "rate", wedge((lo, 6.95, 2.6), (hi, 9.9, 8.6), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .3, .3, .7, .7))
        out.band("sleeves", "rate", lambda t: wedge((lo + .2, 9.85, 4.6), (hi - .2, 10.2, 6.5), t))
    s = GUNS[0][0]
    out.broken("sleeves", "rate", box((s * 6.9 - 1.4, 6.8, 3), (s * 6.9 + 1.4, 9.8, 7.6), (TEAM[0],) + RUST[1:], .85, .25) + box((s * 7.4 - .8, 6.7, .2), (s * 7.4 + .8, 8, 3.2), RUST, 1, -.3))


TOP = ((7.6, 6.63), (10.6, 5.9), (10.6, 4.2), (7.6, 5.73))  # its inner edge is just clear of the turning guns' housings
SKIRT = ((10.2, 5.95), (11.1, 5.2), (11.3, 1.9), (10.2, 1.9))


def armour(out, spec):
    """Two sloped plates on each track with skirts over its side."""
    for s in (-1, 1):
        for z0, z1 in ((-9.6, .2), (.8, 10.6)):
            out.body("base", "arm", bar(s, TOP, z0, z1, CAMO, .5, .5) + bar(s, SKIRT, z0 + .3, z1 - .3, CAMO, .4, .4)
                     + bar(s, ((8.9, 6.5), (10.2, 6.18), (10.2, 5.9), (8.9, 6.2)), z0 + 1.6, z1 - 1.6, TEAM))
            out.band("base", "arm", lambda t: bar(s, ((7.75, 6.78), (8.75, 6.54), (8.75, 6.2), (7.75, 6.45)), z0 + .6, z1 - .6, t)
                     + bar(s, ((11.15, 4.9), (11.3, 3.9), (11., 3.9), (11., 4.9)), z0 + .8, z1 - .8, t))
    out.broken("base", "arm", box((7, 4.9, -8), (10.8, 5.7, 2), RUST, .92, -.4) + box((10, 1.6, -4), (11.1, 5, 5), RUST, .95, -.15))


def speed(out, spec):
    """An exhaust behind each gun's housing, both from a manifold on the turret's back. Scrap: patches on a track."""
    out.body("turret", "spd", wedge((-5.4, 6.95, 11.4), (5.4, 7.9, 13.2), VENT, .3, .3, 0, .4))
    for s in (1, -1):
        p, q = np.array([s * 4.6, 7.4, 12]), np.array([s * 5.4, 11.2, 17])
        at = lambda k: p + (q - p) * k
        out.body("turret", "spd", tube(at(0), at(.55), 1.25, 1.35, GUN) + tube(at(.75), at(1), 1.45, 1.65, GUN, 8, HEAT))
        out.band("turret", "spd", lambda t: tube(at(.53), at(.77), 1.65, 1.65, t))
    out.broken("base", "spd", box((9.8, 1, -6), (11.1, 5.4, -3.4), RUST, 1, -.1) + box((9.9, 2.4, -7.6), (11.3, 4.2, 3), RUST))


def repair(out, spec):
    """The nano tank across the turret's back, between the exhausts."""
    y, z, l = 9.6, 12.4, 3.6
    out.body("turret", "rep", wedge((-1.8, 6.95, 11.3), (1.8, 8.3, 13.4), GUN, .3, .3)
             + sum((tube((s * l, y, z), (s * l * .72, y, z), 1.3, 1.8, TEAM) for s in (1, -1)), []) + tube((-l * .72, y, z), (l * .72, y, z), 1.65, 1.65, NANO))
    out.band("turret", "rep", lambda t: sum((tube((s * l * .56, y, z), (s * l * .76, y, z), 1.95, 1.95, t) for s in (1, -1)), []))


def crest(out, spec):
    """Legendary's fins stand on the guns' housings, as the barrels would knock them off the tracks."""
    for s in (1, -1):
        x = s * 4.5
        out.legendary("sleeves", wedge((x - .6, 8.4, 6), (x + .6, 12.6, 10), parts.stripe(parts.LEGENDARY), .25, .25, 1.4, .5, 1.6))


SPEC = dict(
    mat=CAMO,
    makers=dict(dmg=damage, rate=rate, arm=armour, spd=speed, rep=repair),
    crest=crest,
)


def scene(unit, size):
    """The game's button is a cut from its picture, and has no column of plain ground: both are sown from the picture's left edge."""
    p = np.array(unit_picture()).astype(float)
    r = np.random.default_rng(4)
    x0, y0, wide = (9, 18, 78) if size == 64 else (3, 5, 90)
    edge = round((21 - y0) * size / wide)
    o = np.zeros((size, size, 3))
    o[:edge] = np.array(Image.fromarray(p[y0:21, x0:x0 + wide].astype(np.uint8)).resize((size, edge), Image.LANCZOS))
    for y in range(edge, size):
        x = 0
        while x < size:
            w = min(int(r.integers(3, 7)), size - x)
            row = min(94, max(21, y0 + round(y * wide / size) + int(r.integers(-1, 2))))
            at = int(r.integers(1, 11 - w))
            o[y, x:x + w] = p[row, at:at + w]
            x += w
    return Image.fromarray(o.astype(np.uint8))


def unit_picture():
    from gui import pcx
    return pcx("unitpics/armflash.pcx").convert("RGB")


PICTURE = dict(
    yaw=2.04, el=.64, far=40,            # worked out from eleven corners of the tank in the game's button
    scale=1.58, foot=(29.7, 33.4), large_x=1.5,
    light=(80, 1., 70),
    shadow=((-20, 6), (-6, 14), (4, 13), (33, 1), (34, -9), (24, -13)),
    scene=scene,
)


def adjust(mods, tier):
    """The exhausts reach out of the frame at the right, and the thick barrels, fins and tank stand higher."""
    if not tier or not mods:
        return {}
    if "spd" in mods:
        return dict(scale=1.42, foot=(28.6, 35))
    return dict(scale=1.5, foot=(29.7, 34.5))
