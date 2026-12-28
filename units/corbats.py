"""Warlord: a battleship. The rear turret's guns sweep over the whole ship at 32 and higher, 48 from its middle (55 with the longer barrels), and
the turret itself over the tower at 25 and higher, 25 from its middle. The front turret's lasers sweep at 17 and higher, 29 from its middle.
What stands on the hull stays under them or out of their reach, and what's on the front turret stays under the rear guns."""
import functools

import numpy as np
from PIL import Image, ImageDraw

import parts
from parts import BORE, GUN, HEAT, LEGENDARY, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

PLATE = ("graynoise2", "graynoise3", "graynoise3", "noise6d")
DECK = 11.1
# the hull's flank to the left, one straight run a plate: its waterline and its edge at the deck, front and rear
RUNS = [(((5.6, -60.7), (20.6, -42.2)), ((3, -47), (13.6, -33.5))), (((23.2, -36.6), (27.1, -13.6)), ((15.6, -28.8), (18.1, -10.8))),
        (((27.6, -10), (27.6, 5.4)), ((18.5, -7.6), (18.5, 5.4))), (((27.6, 7.4), (27.6, 21.8)), ((18.5, 7.4), (18.5, 21.8))),
        (((27.4, 24), (23.9, 50)), ((18.3, 24), (15.1, 47.6)))]
BARRELS = [("barrelb1", -6), ("barrelb2", 0), ("barrelb3", 6)]
LASERS = [(0, 27.7), (4.5, 20.2), (-4.5, 20.2)]

SPEC = dict(guns=[], pads=[], leg=dict(at=(0, 5, 0), piece="base"), back=dict(half=6, low=0, high=11, z=62, piece="base"),
            mat=("metal3b", "metal3a", "metal3d", "noise6d"))


def flank(s, run, n0, n1, h0, h1, thick, tx, sunk=.6):
    """A plate lying on the hull's sloping flank, on side s: from n0 to n1 along a run and from h0 to h1 up it, `thick` off the hull."""
    (a, b), (c, d) = [[np.array(p, float) for p in q] for q in run]
    at = lambda n, h: np.append(a + (b - a) * n + (c + (d - c) * n - a - (b - a) * n) * h, DECK * h)  # x, z, y
    way = np.cross(at(1, 0) - at(0, 0), at(0, 1) - at(0, 0))
    way /= np.linalg.norm(way) * (1 if way[0] > 0 else -1)
    v = [at(n, h) + way * o for h in (h0, h1) for n, o in ((n0, -sunk), (n0, thick), (n1, thick), (n1, -sunk))]
    return solid([(s * x, y, z) for x, z, y in v], parts._BOX, tx)


def damage(out, spec):
    """A thick sleeve and a round muzzle brake on the three barrels, as wide as fits between them, and a heavy collar with a wide bore round
    each laser's point. Scrap: a bent, patched stub on the barrel that the picture shows best."""
    y, z = 34.3, -10
    for piece, x in BARRELS:
        out.body(piece, "dmg", tube((x, y, z + 14), (x, y, z + 3), 2.3, 2.6, spec["mat"]) + tube((x, y, z + 3), (x, y, z - 1), 2.1, 2.1, GUN)
                 + tube((x, y, z - 1), (x, y, z - 7), 2.7, 2.9, GUN, 8, BORE))
        out.band(piece, "dmg", lambda t: tube((x, y, z + 3.2), (x, y, z - .2), 2.8, 2.8, t))
    for x, h in LASERS:
        out.body("guna", "dmg", tube((x, h, -36.4), (x, h, -45), 2.3, 2.9, GUN, 8, BORE))
        out.band("guna", "dmg", lambda t: tube((x, h, -33.4), (x, h, -36.6), 2.7, 2.7, t))
    out.broken("barrelb1", "dmg", tube((-6, y, z + 11), (-6, y, z - .5), 2.8, 2.6, RUST, 6) + tube((-6, y, z), (-8, y - 4.5, z - 8), 2.2, 2, RUST, 6))


def rate(out, spec):
    """A further barrel at each end of both turrets, with a big ammo box on the turret's side. Scrap: a loose, rusty box and feed."""
    for s in (-1, 1):
        x, X = s * 11.8, s * 16.2
        out.body("sleeveb", "rate", tube((x, 34.6, 24), (x, 34.6, -8), 2, 1.9, GUN, 8, BORE))
        out.body("turretb", "rate", wedge((X - 3.8, 27, 21), (X + 3.8, 39.4, 34), (TEAM[0], TEAM[0], TEAM[0], VENT[3]), .7, .7, 1.4, 1))
        out.band("turretb", "rate", lambda t: wedge((X - 2.4, 39.3, 24), (X + 2.4, 40.2, 31.6), t))
        out.band("sleeveb", "rate", lambda t: tube((x, 34.6, -2), (x, 34.6, -5), 2.6, 2.6, t))
        x = s * 13.6
        out.body("guna", "rate", tube((x, 21.4, -20), (x, 21.4, -38), 1.9, 1.8, GUN, 8, BORE)
                 + wedge((x - 3.2, 17.6, -23.6), (x + 3.2, 27.2, -11.8), (TEAM[0], TEAM[0], TEAM[0], VENT[3]), .6, .6, 1.2, .9))
        out.band("guna", "rate", lambda t: wedge((x - 2, 27.1, -20.8), (x + 2, 27.9, -14), t) + tube((x, 21.4, -32), (x, 21.4, -35), 2.5, 2.5, t))
    out.broken("turretb", "rate", box((-19.6, 26.8, 21), (-13, 37.4, 33), (TEAM[0],) + RUST[1:], .85, -.2) + tube((-15, 32, 24), (-17.6, 27.4, 9), 2, 1.8, RUST, 6))


def armour(out, spec):
    """Belts of plate on the hull's sloping flanks. Scrap: two that don't line up."""
    for s in (1, -1):
        for run in RUNS:
            out.body("base", "arm", flank(s, run, 0, 1, .12, .98, 2, PLATE) + flank(s, run, .07, .93, .6, .88, 2.6, TEAM))
            out.band("base", "arm", lambda t: flank(s, run, .39, .61, .08, 1.02, 3.2, t))
    out.broken("base", "arm", flank(-1, RUNS[2], .05, .8, .1, .9, 2, RUST) + flank(-1, RUNS[2], .7, 1.5, .34, 1.12, 2.8, (RUST[1], TEAM[0], RUST[1], RUST[3])))


def speed(out, spec):
    """Two raked funnels beside the tower, under the rear turret, and two jets at the stern. Scrap: one bent, rusty funnel."""
    for s in (-1, 1):
        p, q = np.array([s * 17.4, 11.4, 10.6]), np.array([s * 21.6, 28, 17.4])
        at = lambda n: p + (q - p) * n
        out.body("base", "spd", tube(p, at(.5), 4, 4, GUN) + tube(at(.76), q, 4.2, 4.7, GUN, 8, HEAT)
                 + wedge((s * 17.4 - 4.7, 8.6, 5.4), (s * 17.4 + 4.7, 15.6, 17), TEAM, .8, .8, 1.4, .9)
                 + tube((s * 6, 5.6, 58.5), (s * 6.4, 6, 69), 3.2, 3.8, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.47), at(.78), 4.8, 4.8, t))
    out.broken("base", "spd", tube((-17.4, 10.6, 11), (-18.6, 19, 12.6), 4, 3.7, RUST, 6) + tube((-18.6, 18.2, 12.4), (-24.6, 23.4, 16.6), 3.2, 3, RUST, 6))


def repair(out, spec):
    """A nano tank across the roof of the rear turret."""
    y, z, l = 52.6, 43.6, 14.5
    out.body("turretb", "rep", wedge((-10, 45, z - 5), (10, 50, z + 5), TEAM, .8, .8, 1, 1)
             + tube((-l, y, z), (-l * .52, y, z), 3.4, 4.8, TEAM) + tube((l, y, z), (l * .52, y, z), 3.4, 4.8, TEAM)
             + tube((-l * .52, y, z), (l * .52, y, z), 4.6, 4.6, ("nano1", "nano1", "nano1", "nano2")))
    out.band("turretb", "rep", lambda t: tube((l * .44, y, z), (l * .6, y, z), 5.2, 5.2, t) + tube((-l * .44, y, z), (-l * .6, y, z), 5.2, 5.2, t))


def crest(out, spec):
    """Legendary's fins, on the rear turret's hind corners."""
    for s in (-1, 1):
        x = s * 13.4
        out.legendary("turretb", wedge((x - 1.3, 31, 37.4), (x + 1.3, 54, 47.6), stripe(LEGENDARY), .4, .4, 5, .6, 4))


SPEC["makers"] = {"dmg": damage, "rate": rate, "arm": armour, "spd": speed, "rep": repair}
SPEC["crest"] = crest
# both turrets turn right round, and their guns pitch as they aim
SPEC["moves"] = [{"turretb": (0, 60, 0), "sleeveb": -20, "turreta": (0, 60, 0), "guna": -15}, {"turretb": (0, -90, 0), "turreta": (0, 180, 0)},
                 {"turretb": (0, 180, 0), "sleeveb": -25, "turreta": (0, 130, 0)}, {"turretb": (0, 8, 0), "turreta": (0, -90, 0), "guna": 6}]

# what the ship and its reflection cover in the original picture, in its 96 columns and rows; and the button's place in it
SHIP = [[(16, 19), (38, 19), (42, 30), (57, 33), (57, 40), (62, 40), (63, 46), (74, 51), (74, 57), (89, 79), (89, 85), (57, 89), (40, 86), (13, 62), (12, 49), (15, 42)]]
CROP = (.78125, 7, 11)


@functools.lru_cache(None)  # it is the same for every roll, and slow
def scene(unit, size):
    """The original's bay with the ship taken out: the hole is filled from what lies beside it, in short runs that keep the
    water's weave."""
    import make_files as m
    small = size == m.SMALL
    p = np.array((unit.button() if small else m.pcx(f"unitpics/{unit.name}.pcx")).convert("RGB"))
    n, r = p.shape[0], np.random.default_rng(4)
    hole = Image.new("L", (n, n))
    for shape in SHIP:
        ImageDraw.Draw(hole).polygon([(x * CROP[0] - CROP[1], y * CROP[0] - CROP[2]) if small else (x, y) for x, y in shape], fill=1, outline=1)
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
            starts = [(j, i) for j in range(max(e, y - 4), min(n - e, y + 5)) for i in range(e, n - e - w + 1) if (i - x + j - y) % 2 == 0 and not hole[j, i:i + w].any()]
            near = np.array([1 / (6 + abs(i - x) + 4 * abs(j - y)) ** 2 for j, i in starts])
            j, i = starts[r.choice(len(starts), p=near / near.sum())]
            for q in range(w):
                if x + q < n - e and hole[y, x + q]:
                    o[y, x + q] = p[j, i + q]
            x += w
    i = Image.fromarray(o)
    return i if n == size else i.resize((size, size), Image.LANCZOS)


PICTURE = dict(
    yaw=3.88, el=.56, far=160,
    scale=.546, foot=(28.6, 35.2), large=dict(scale=.466, foot=(31.2, 39.7)),
    scene=scene,
    shadow=((-26, -5), (-25, 3), (4, 23), (30, 20), (28, 14), (6, 13), (-20, -5)),
    light=(115, 1.3, 114),
    paint={"corelogogouraud": "graynoise3"},  # the original's light leaves the tower's front dark
    hide=["flarea", "flareb1", "flareb2", "flareb3"],
)


def adjust(mods, tier):
    """The tank and Legendary's fins stand higher than the roof, which is near the frame's top."""
    return dict(scale=.505, foot=(29.2, 38.8)) if tier == 5 or tier > 1 and "rep" in mods else {}
