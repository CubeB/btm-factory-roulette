"""Shredder: an anti-aircraft ship. A missile box turns at each end of the deck, within 11 of its stand, and the gun house on the pillar amidships
turns and tilts as one piece, with its muzzles up to 28 from the pillar and all of it above 20. What stands on the hull keeps out of all three."""
import functools

import numpy as np
from PIL import Image, ImageDraw

import parts
import sprites
from parts import BORE, GUN, HEAT, LEGENDARY, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

NANO = ("nano1", "nano1", "nano1", "nano2")  # the tank's brighter green, as on the Warlord: the usual top is greyish
PLATE = ("graynoise1", "graynoise2", "graynoise2", "noise6d")
OWN = (TEAM[0],) * 3 + (VENT[3],)  # the player's colour
# the hull's edge at the deck, to the left: along the straight runs that a plate each covers, from its front to its rear, and the plate's top.
# Those by the missile boxes stay below the boxes' stands, which turn over them
RUNS = [((7.9, -23.6), (11, -9.6), 6.6), ((14.1, -4.2), (14.1, 11.6), 7.9), ((11, 18), (8.9, 32.6), 6.6)]
SIDES = ((1, "guns2"), (-1, "guns"))  # its left first: the near one in the picture

SPEC = dict(
    guns=[], pads=[], leg=dict(at=(16, 4, 0), piece="base"),
    back=dict(half=6, low=0, high=8, z=38, piece="base"),
    mat=PLATE,
    moves=[{"turret2": (0, 90, 0), "turreta": (0, -60, 0), "turretb": (0, 60, 0)},
           {"turret2": (0, 180, 0), "turreta": (0, 180, 0), "turretb": (0, 180, 0)},
           {"turret2": (-70, -50, 0), "boxa": -35, "boxb": -35},
           {"turret2": (-30, 25, 0), "turreta": (0, 90, 0), "turretb": (0, -90, 0)}],
)


def slab(s, a, b, y0, y1, inner, low, high, tx, end=.4):
    """A plate along the hull's edge from a to b, on side s: `inner` how far in from the edge it reaches, `low` and `high` how far out it
    stands at its foot and its top."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    n = np.array([d[1], -d[0]])
    v = []
    for y, out, e in ((y0, low, 0), (y1, high, end)):
        for p in (a + d * e - n * inner, a + d * e + n * out, b - d * e + n * out, b - d * e - n * inner):
            v.append((s * p[0], y, p[1]))
    return solid(v, parts._BOX, tx)


def damage(out, spec):
    """A thick sleeve over each thin barrel, with a wide muzzle brake. They slide back with the barrel as it fires."""
    y = 24.7
    for s, piece in SIDES:
        x = s * 7.1
        out.body(piece, "dmg", tube((x, y, -6.8), (x, y, -14.4), 2, 2.1, GUN) + tube((x, y, -16.2), (x, y, -23), 2.5, 2.9, GUN, 8, BORE))
        out.band(piece, "dmg", lambda t: tube((x, y, -14.4), (x, y, -16.2), 2.9, 2.9, t))
    out.broken("guns2", "dmg", tube((7, y, -8), (7, y, -15), 2.2, 2, RUST, 6) + tube((7, y, -14.6), (9, 22.4, -21), 1.6, 1.4, RUST, 6))


def rate(out, spec):
    """A second barrel outside each of the two, out of a big ammo box on the gun house's shoulder. Scrap: a loose, rusty box."""
    y = 24.7
    for s, piece in SIDES:
        x = s * 12.2
        lo, hi = sorted((s * 9.4, s * 15))
        out.body(piece, "rate", tube((x, y, -3), (x, y, -15.5), 1.5, 1.5, GUN, 8, BORE))
        out.body("turret2", "rate", wedge((lo, 21.6, -4.6), (hi, 28.6, 3.6), OWN, .5, .5, .8, .8))
        out.band(piece, "rate", lambda t: tube((x, y, -11), (x, y, -13), 2, 2, t))
        out.band("turret2", "rate", lambda t: wedge((lo + 1.1, 28.5, -2.8), (hi - 1.1, 29.2, 1.8), t))
    out.broken("turret2", "rate", box((9.6, 21.4, -4), (14.4, 27.8, 3), (TEAM[0],) + RUST[1:], .85, -.22) + tube((12.4, 24, -3), (14.4, 21.6, -11), 1.4, 1.3, RUST, 6))


def armour(out, spec):
    """Belts of plate along both sides, over the hull's edge."""
    for s, _ in SIDES:
        for a, b, top in RUNS:
            a, b = np.array(a), np.array(b)
            at = lambda n: a + (b - a) * n
            out.body("base", "arm", slab(s, a, b, .9, top, 1.4, 4.4, 1.2, PLATE) + slab(s, at(.1), at(.9), top - .1, top + .4, 1.1, .8, .7, OWN))
            out.band("base", "arm", lambda t: slab(s, at(.4), at(.6), 1.2, 8.5 if top > 7 else 7.05, 1.3, 4.7, 1.6, t, 0))
    out.broken("base", "arm", box((14.6, 1.2, -4), (18.6, 8.2, 3.4), RUST, .8, .2) + box((14.4, 2.6, 4), (18.4, 9, 10.6), (TEAM[0],) + RUST[1:], .8, -.1))


def speed(out, spec):
    """Two raked funnels amidships, under the gun house's sweep, and two jets at the stern. Scrap: one bent, rusty funnel."""
    for s, _ in SIDES:
        p, q = np.array([s * 10.4, 9, 7.4]), np.array([s * 11.6, 16, 12])
        at = lambda n: p + (q - p) * n
        out.body("base", "spd", tube(p, at(.5), 2.6, 2.6, GUN) + tube(at(.8), q, 3, 3.3, GUN, 8, HEAT) + wedge((s * 10.4 - 2.8, 6.9, 4), (s * 10.4 + 2.8, 9.6, 12), OWN, .5, .5, .8, .5)
                 + tube((s * 3.6, 3.6, 37), (s * 4, 4, 43.6), 2.1, 2.5, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.42), at(.8), 3.5, 3.5, t))
    out.broken("base", "spd", box((7.8, 6.9, 4), (13, 9.4, 11.4), RUST, .85) + tube((10.4, 8.6, 7.4), (10.8, 12.8, 8.4), 2.3, 2.1, RUST, 6) + tube((10.8, 12.4, 8.2), (14, 14.4, 11), 1.8, 1.7, RUST, 6))


def repair(out, spec):
    """A nano tank along each side of the deck amidships, ahead of the funnels."""
    y, z, l = 10.6, -2.2, 5.8
    for s, _ in SIDES:
        x = s * 11.4
        at = lambda n: (x, y, z + l * n)
        out.body("base", "rep", wedge((x - 1.6, 6.9, z - 2.6), (x + 1.6, 9.2, z + 2.6), GUN, .3, .3) + tube(at(-1), at(-.76), 1.6, 2.3, GUN) + tube(at(1), at(.76), 1.6, 2.3, OWN) + tube(at(-.76), at(.76), 2.45, 2.45, NANO))
        out.band("base", "rep", lambda t: tube(at(-.62), at(-.8), 2.8, 2.8, t) + tube(at(.62), at(.8), 2.8, 2.8, t))


def crest(out, spec):
    """Legendary's fins, on the shelves at the back of the gun house."""
    for s, _ in SIDES:
        x = s * 8.6
        out.legendary("turret2", wedge((x - .9, 26.4, 5.4), (x + .9, 34.4, 10), stripe(LEGENDARY), .35, .35, 1.8, .4, 2.8))


SPEC["makers"] = {"dmg": damage, "rate": rate, "arm": armour, "spd": speed, "rep": repair}
SPEC["crest"] = crest

# the original picture was taken of a tan player's ship, and the game has that paint too
for t in ("32xlogos", "core32lt"):
    sprites.lib.tex["tan " + t] = sprites.lib.tex[t][0], sprites.lib.tex[t][1][9:]

# what the ship and its dark reflection cover in the original picture, in its 96 columns and rows, and our ship's own reflection. The button is the same view, two thirds as large
SHIP = [(9, 87), (9, 76), (17, 65), (20, 57), (11, 55), (11, 40), (25, 35), (44, 36), (44, 30), (24, 28), (24, 22), (40, 17), (45, 10), (64, 10), (71, 16), (75, 23), (78, 36), (78, 50), (73, 60), (50, 77), (20, 88)]
DEEP = [(12, 75), (11.5, 81), (16, 85.5), (24, 84), (36, 80), (47, 74.5), (62, 64.5), (72, 57), (75.5, 50), (75.5, 38), (60, 50)]


@functools.lru_cache(None)  # it is the same for every roll, and slow
def scene(unit, size):
    """The original's bay with the ship taken out: the hole is filled from what lies beside it, in short runs that keep the water's weave."""
    import make_files as m
    small = size == m.SMALL
    p = np.array((unit.button() if small else m.pcx(f"unitpics/{unit.name}.pcx")).convert("RGB"))
    n, r = p.shape[0], np.random.default_rng(4)
    hole = Image.new("L", (n, n))
    ImageDraw.Draw(hole).polygon([(x * n / 96, y * n / 96) for x, y in SHIP], fill=1, outline=1)
    hole = np.array(hole).astype(bool)
    o, e = p.copy(), 1 if small else 0
    for y in range(e, n - e):
        x = e
        while x < n - e:
            if not hole[y, x]:
                x += 1
                continue
            w = int(r.integers(2, 5))
            # short runs with only water in them, the nearer the likelier, an even way off so that the weave goes on
            starts = [(j, i) for j in range(max(e, y - 1), min(n - e, y + 2)) for i in range(e, n - e - w + 1) if (i - x + j - y) % 2 == 0 and not hole[j, i:i + w].any()]
            near = np.array([1 / (12 + abs(i - x) + 4 * abs(j - y)) for j, i in starts])
            j, i = starts[r.choice(len(starts), p=near / near.sum())]
            for q in range(w):
                if x + q < n - e and hole[y, x + q]:
                    o[y, x + q] = p[j, i + q]
            x += w
    deep = Image.new("L", (n, n))
    ImageDraw.Draw(deep).polygon([(x * n / 96, y * n / 96) for x, y in DEEP], fill=1)
    some = (np.array(deep) > 0) & (r.random((n, n)) > .1)
    o[some] = np.array([(18, 66, 110), (14, 56, 104), (28, 84, 124), (20, 60, 128)])[r.integers(4, size=some.sum())]
    i = Image.fromarray(o)
    return i if n == size else i.resize((size, size), Image.LANCZOS)


PICTURE = dict(
    yaw=2.603, el=.476, far=108,
    scale=.785, foot=(33.7, 33.4), large_x=0,
    scene=scene,
    shadow=False,  # DEEP does for it
    light=(95, 1.2, 94),
    paint={"32xlogos": "tan 32xlogos", "core32lt": "tan core32lt"},
    hide=["flarer", "flarel"],
)


def adjust(mods, tier):
    """Legendary's fins reach higher than the ship itself."""
    return dict(scale=.75, foot=(33.8, 34.8)) if tier == 5 else {}
