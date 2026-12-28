"""Archer: an anti-aircraft ship. Its twin gun swings right round on the tower at the stern, with the muzzles 24 (31 with the longer barrels)
from the tower's middle and 20 above the water, and each missile box turns within 9 of its stand. What stands on the hull keeps out of all three."""
import numpy as np
from PIL import Image, ImageDraw

import parts
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

PLATE = ("graynoise1", "graynoise2", "graynoise2", "noise6d")
OWN = (TEAM[0],) * 3 + (VENT[3],)  # the player's colour, in the shade that isn't olive in the pictures
# the hull's edge at the deck, to the left: along the straight runs that a plate each covers, from its front to its rear
RUNS = [((11.4, -19.6), (14.7, -9)), ((15, -6), (15, 5)), ((15, 7.6), (15, 20.6)), ((14.6, 24), (12.2, 35.4))]
GUNS = (("gunbarrel2", 1, 3.4), ("gunbarrel1", -1, -2.5))  # the near one first: Scrap's stub goes there, where the picture shows it

SPEC = dict(
    guns=[], pads=[], leg=dict(at=(16, 4, 0), piece="base"),
    back=dict(half=6, low=0, high=8, z=40.6, piece="base"),
    mat=("metal3b", "metal3a", "metal3d", "noise6d"),
    moves=[{"turretgun1": (0, 90, 0), "turretgun2": -35, "turretmis1": (0, -60, 0), "turretmis2": (0, 60, 0)},
           {"turretgun1": (0, 180, 0), "turretmis1": (0, 180, 0), "turretmis2": (0, 180, 0)},
           {"turretgun1": (0, -50, 0), "turretgun2": -70, "missilebox1": -30, "missilebox2": -30},
           {"turretgun1": (0, 25, 0), "turretmis1": (0, 90, 0), "turretmis2": (0, -90, 0)}],
)


def slab(s, a, b, y0, y1, inner, low, high, tx, end=.4):
    """A plate along the hull's edge from a to b, on side s: `inner` how far in from the edge it reaches, `low` and `high` how far out it
    stands at its foot and its top."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    n = np.array([-d[1], d[0]]) * (-1 if d[1] > 0 else 1)
    v = []
    for y, out, e in ((y0, low, 0), (y1, high, end)):
        for p in (a + d * e - n * inner, a + d * e + n * out, b - d * e + n * out, b - d * e - n * inner):
            v.append((s * p[0], y, p[1]))
    return solid(v, parts._BOX, tx)


def damage(out, spec):
    """Both barrels thicker and longer, set a little apart and up so that they clear each other and the missile box ahead of them."""
    y = 21.9
    for piece, s, x in GUNS:
        out.body(piece, "dmg", tube((x, y - .7, 12.6), (x, y, 4.4), 2, 2.3, OWN) + tube((x, y, 2), (x, y, -5.8), 2.4, 2.75, PLATE, 8, BORE))
        out.band(piece, "dmg", lambda t: tube((x, y, 4.4), (x, y, 1.6), 2.85, 2.85, t))
    out.broken("gunbarrel2", "dmg", tube((2.6, 20.6, 11), (2.6, 20.6, 4), 2, 1.8, RUST, 6) + tube((2.6, 20.8, 4.4), (4.4, 23, -.8), 1.5, 1.3, RUST, 6))


def rate(out, spec):
    """A second barrel outside each of the two, with a big ammo box ahead of the tower's cheek. Scrap: a loose, rusty box."""
    for piece, s, _ in GUNS:
        x = s * 7.8 + .5
        lo, hi = sorted((x - s * 4, x + s * 2.4))
        out.body(piece, "rate", tube((x, 20.4, 11), (x, 20.4, -1), 1.5, 1.4, GUN, 8, BORE) + wedge((lo, 17.4, 9.4), (hi, 24.6, 17), OWN, .5, .5, .8, .8))
        out.band(piece, "rate", lambda t: wedge((lo + 1.2, 24.5, 11), (hi - 1.2, 25.2, 15.4), t) + tube((x, 20.4, 2), (x, 20.4, .2), 1.85, 1.85, t))
    out.broken("gunbarrel2", "rate", box((4.4, 17.4, 9.6), (9.4, 24, 16), (TEAM[0],) + RUST[1:], .85, -.22) + tube((8, 20, 10), (10, 17.8, 2.4), 1.3, 1.2, RUST, 6))


def armour(out, spec):
    """Belts of plate along both sides, over the hull's edge, with the strip of the player's colour left clear."""
    for s in (1, -1):
        for a, b in RUNS:
            a, b = np.array(a), np.array(b)
            at = lambda n: a + (b - a) * n
            out.body("base", "arm", slab(s, a, b, .9, 7.9, 1.6, 2.9, 1.1, PLATE) + slab(s, at(.1), at(.9), 7.8, 8.3, 1.3, .8, .7, OWN))
            out.band("base", "arm", lambda t: slab(s, at(.4), at(.6), 1.2, 8.7, 1.5, 3.3, 1.5, t, 0))
    out.broken("base", "arm", box((14.8, 1.4, -4), (17.4, 8.2, 5), RUST, .9, .16) + box((14.6, 3, 4), (17.2, 9.4, 10.5), (TEAM[0],) + RUST[1:], .9, -.14))


def speed(out, spec):
    """Two raked funnels amidships, under the guns' sweep, and two jets at the stern. Scrap: one bent, rusty funnel."""
    for s in (1, -1):
        p, q = np.array([s * 6.6, 9.5, 5.4]), np.array([s * 7.6, 15.6, 9.2])
        at = lambda n: p + (q - p) * n
        out.body("platform", "spd", tube(p, at(.46), 2.8, 2.8, GUN) + tube(at(.8), q, 3, 3.3, GUN, 8, HEAT) + wedge((s * 6.6 - 2.8, 9.5, 2), (s * 6.6 + 2.8, 11.8, 9.6), OWN, .5, .5, .8, .5))
        out.band("platform", "spd", lambda t: tube(at(.42), at(.8), 3.5, 3.5, t))
        out.body("base", "spd", tube((s * 4, 3.8, 40), (s * 4.4, 4.2, 45.5), 2.2, 2.6, GUN, 8, HEAT))
    out.broken("platform", "spd", tube((6.6, 9.4, 5), (7, 13.6, 6), 2.4, 2.2, RUST, 6) + tube((7, 13.2, 5.8), (10, 15.4, 8.6), 1.9, 1.8, RUST, 6))


def repair(out, spec):
    """A nano tank across the foredeck, ahead of the first missile box."""
    y, z, l = 9.6, -34.6, 5.6
    out.body("base", "rep", wedge((-3, 6.9, z - 2), (3, 8.4, z + 2), GUN, .4, .4) + tube((-l, y, z), (-l * .55, y, z), 1.8, 2.4, OWN)
             + tube((l, y, z), (l * .55, y, z), 1.8, 2.4, OWN) + tube((-l * .55, y, z), (l * .55, y, z), 2.3, 2.3, NANO))
    out.band("base", "rep", lambda t: tube((l * .44, y, z), (l * .64, y, z), 2.7, 2.7, t) + tube((-l * .44, y, z), (-l * .64, y, z), 2.7, 2.7, t))


def crest(out, spec):
    """Legendary's fins, on the hull's shoulders between the first two plates and just out of the guns' reach."""
    for s in (-1, 1):
        x = s * 13.6
        out.legendary("base", wedge((x - 1, 6.6, -11.6), (x + 1, 16.2, -5.4), stripe(LEGENDARY), .35, .35, 2.4, .6, 2.4))


SPEC["makers"] = {"dmg": damage, "rate": rate, "arm": armour, "spd": speed, "rep": repair}
SPEC["crest"] = crest

# what the ship and its dark reflection cover in the original picture, in its 96 columns and rows, and our ship's own reflection. The button is the same view, two thirds as large
SHIP = [(9, 78), (9, 60), (19, 49), (19, 36), (38, 33), (38, 28), (51, 28), (51, 24), (58, 17), (77, 17), (79, 30), (83, 32), (83, 44), (72, 57), (50, 69), (26, 77)]
DEEP = [(12, 71), (14, 76.5), (19, 75.5), (24, 75), (31, 73), (38, 71.5), (45, 71), (52, 68.5), (59, 65), (66, 61), (72, 57), (77, 51.5), (80, 46.5), (80, 42), (60, 50)]


def scene(unit, size):
    """The original's sea with the ship taken out: each row of the hole is filled from what lies beside it, in short runs that keep the
    water's weave."""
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
            w = int(r.integers(2, 6))
            # short runs with only water in them, an even way off so that the weave goes on
            starts = [i for i in range(e, n - e - w + 1) if (i - x) % 2 == 0 and not hole[y, i:i + w].any()]
            i = starts[r.integers(len(starts))]
            for j in range(w):
                if x + j < n - e and hole[y, x + j]:
                    o[y, x + j] = p[y, i + j]
            x += w
    deep = Image.new("L", (n, n))
    ImageDraw.Draw(deep).polygon([(x * n / 96, y * n / 96) for x, y in DEEP], fill=1)
    some = (np.array(deep) > 0) & (r.random((n, n)) > .12)
    o[some] = np.array([(8, 52, 96), (6, 36, 84), (14, 66, 104), (8, 28, 110)])[r.integers(4, size=some.sum())]
    if small:
        o[-1:], o[:, :1], o[:, -1:] = p[-1:], p[:, :1], p[:, -1:]
    i = Image.fromarray(o)
    return i if n == size else i.resize((size, size), Image.LANCZOS)


PICTURE = dict(
    yaw=2.47, el=.463, far=91.4,
    scale=.685, foot=(35, 33.2), large_x=0,
    scene=scene,
    shadow=False,  # DEEP does for it
    light=(95, 1.12, 96),
    paint={"colordk2": "noise5b"},  # its strip of the player's colour is olive in the original
    hide=["flare1", "flare2"],
)


def adjust(mods, tier):
    """Nothing reaches further out of the frame than the ship itself does."""
    return {}
