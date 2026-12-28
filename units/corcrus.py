"""Executioner: a cruiser. Its twin gun swings right round on the turret near the stern: the muzzles reach 32 from the turret's middle (42 with the
longer barrels) at 13.5 above the water, so whatever stands on the hull stays lower than that, or is out of their reach."""
import functools

import numpy as np
from PIL import Image, ImageDraw

import parts
from parts import BORE, GUN, HEAT, LEGENDARY, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

NANO = ("nano1", "nano1", "nano1", "nano2")  # the tank's brighter green, as on the Warlord: the usual top is greyish
PLATE = ("graynoise1", "graynoise2", "graynoise2", "graynoise1")
# the hull's flank to the left, one straight run a plate: its waterline and its edge at the deck, front and rear
RUNS = [(((5, -51.6), (16.9, -39.4)), ((2.5, -37.3), (9.9, -30.1))), (((22, -25), (22, -11.6)), ((12.9, -21.4), (12.9, -7))),
        (((22, -10.4), (22, 2)), ((12.9, -5.8), (12.9, 7.8))), (((21.8, 5.4), (19.7, 40)), ((16.7, 10.6), (15, 38.4)))]
BARRELS = ((-1, "barrel1"), (1, "barrel2"))  # the near one in the picture first

SPEC = dict(
    guns=[dict(at=(-2.2, 16.1, -9.1), r=1.4, piece="barrel1"), dict(at=(2.2, 16.1, -9.1), r=1.4, piece="barrel2")],
    pads=[], leg=dict(at=(-22, 4, 0), piece="base"),
    back=dict(half=8, low=0, high=7, z=50, piece="base"),
    mat=("metal3b", "metal3c", "metal3d", "noise6d"),
    size_of_parts=1.6,
    moves=[{"turret": (0, 60, 0)}, {"turret": (0, 180, 0)}, {"turret": (0, -90, 0), "sleeves": -25}, {"turret": (0, 135, 0)}],
)


def flank(s, run, n0, n1, h0, h1, low, thick, tx, sunk=.6):
    """A plate lying on the hull's sloping flank, on side s: from n0 to n1 along a run and from h0 to h1 up it, `low` off the hull at its
    foot and `thick` at its top."""
    (a, b), (c, d) = [[np.array(p, float) for p in q] for q in run]
    at = lambda n, h: np.append(a + (b - a) * n + (c + (d - c) * n - a - (b - a) * n) * h, 7.3 * h)  # x, z, y
    way = np.cross(at(1, 0) - at(0, 0), at(0, 1) - at(0, 0))
    way /= np.linalg.norm(way) * (1 if way[0] > 0 else -1)
    v = [at(n, h) + way * o for h, t in ((h0, low), (h1, thick)) for n, o in ((n0, -sunk), (n0, t), (n1, t), (n1, -sunk))]
    return solid([(s * x, y, z) for x, z, y in v], parts._BOX, tx)


def damage(out, spec):
    """Thick barrels side by side over the two thin ones, their sleeves in the player's colour as they hide some of it, with round muzzle brakes. Scrap: a bent, patched stub on one."""
    for s, piece in BARRELS:
        x = s * 3.2
        bar = lambda a, b, r, q, tx, *end: tube((x, 16.8, a), (x, 16.8, b), r, q, tx, 8, *end)
        out.body(piece, "dmg", bar(3, -8, 2.2, 2.7, TEAM) + bar(-11, -12.6, 2.2, 2.2, GUN) + bar(-12.6, -19.6, 3, 3.2, GUN, BORE))
        out.band(piece, "dmg", lambda t: bar(-8, -11, 3.1, 3.1, t))
    out.broken("barrel1", "dmg", tube((-2.4, 16.2, -2.4), (-2.4, 16.2, -9.4), 2.3, 2.1, RUST, 6) + tube((-2.4, 16.2, -9), (-4.4, 14, -15.4), 1.5, 1.4, RUST, 6))


def rate(out, spec):
    """A thinner barrel at each side of the turret, out of a big ammo box on its cheek. Scrap: a loose, rusty box."""
    for s, piece in BARRELS:
        x = s * 10.4
        out.body(piece, "rate", tube((x, 18, 14), (x, 18, -5), 1.8, 1.6, GUN, 8, BORE))
        out.band(piece, "rate", lambda t: tube((x, 18, .4), (x, 18, -2.4), 2.3, 2.3, t))
        out.body("turret", "rate", wedge((x - 3.6, 13, 10.4), (x + 3.6, 23.8, 22.8), (TEAM[0], TEAM[0], TEAM[0], VENT[3]), .7, .7, 1.4, .8))
        out.band("turret", "rate", lambda t: wedge((x - 2.2, 23.7, 13.4), (x + 2.2, 24.5, 20.6), t))
    out.broken("turret", "rate", box((-13, 13, 11), (-7.4, 21.6, 21), (TEAM[0],) + RUST[1:], .85, -.24) + tube((-10.4, 17, 13), (-12.4, 14.6, 1), 1.7, 1.5, RUST, 6))


def armour(out, spec):
    """Belts of plate on the hull's sloping flanks. Scrap: two that don't line up."""
    for s in (-1, 1):
        for run in RUNS:
            out.body("base", "arm", flank(s, run, 0, 1, .05, .98, .2, 1.8, PLATE) + flank(s, run, .1, .9, .34, .86, 1.2, 2.1, TEAM))
            out.band("base", "arm", lambda t: flank(s, run, .38, .62, .04, 1.02, .8, 2.8, t))
    out.broken("base", "arm", flank(-1, RUNS[1], .1, .9, .1, .9, .8, 1.8, RUST) + flank(-1, RUNS[2], -.1, .7, .3, 1.14, 1.8, 2.6, (RUST[1], TEAM[0], RUST[1], RUST[3])))


def speed(out, spec):
    """Two raked funnels on the deck's shoulders, lower than the guns, and two jets at the stern. Scrap: one bent, rusty funnel."""
    def foot(s, high, tx):
        """What a funnel stands in: a housing over the edge of the deck."""
        a, b = sorted((s * 10, s * 17))
        return wedge((a, 3.6, -8.4), (b, high, .8), tx, .5 if s > 0 else 1.6, 1.6 if s > 0 else .5, 1.4, 1)
    for s in (-1, 1):
        p, q = np.array([s * 13.6, 7, -5.4]), np.array([s * 17.4, 11, 5])
        at = lambda n: p + (q - p) * n
        out.body("base", "spd", foot(s, 9.8, (TEAM[0], TEAM[0], TEAM[1], VENT[3])) + tube(p, at(.5), 3.4, 3.4, GUN) + tube(at(.78), q, 3.5, 3.8, GUN, 8, HEAT)
                 + tube((s * 5, 4.4, 47), (s * 5.4, 4.8, 57.6), 2.7, 3.2, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.42), at(.78), 4.1, 4.1, t))
    out.broken("base", "spd", foot(-1, 9, (TEAM[0],) + RUST[1:]) + tube((-13.4, 7, -4), (-14, 11.4, -2.4), 2.8, 2.6, RUST, 6) + tube((-14, 11, -2.6), (-18, 13, 1.6), 2.2, 2, RUST, 6))


def repair(out, spec):
    """A nano tank across the foredeck, ahead of the gun's reach."""
    y, z, l = 10.8, -33.4, 7.4
    out.body("base", "rep", wedge((-4, 7.1, z - 2.4), (4, 9.4, z + 2.4), GUN, .4, .4) + tube((-l, y, z), (-l * .55, y, z), 2.2, 3, TEAM)
             + tube((l, y, z), (l * .55, y, z), 2.2, 3, TEAM) + tube((-l * .55, y, z), (l * .55, y, z), 2.8, 2.8, NANO))
    out.band("base", "rep", lambda t: tube((l * .44, y, z), (l * .64, y, z), 3.4, 3.4, t) + tube((-l * .44, y, z), (-l * .64, y, z), 3.4, 3.4, t))


def crest(out, spec):
    """Legendary's fins, on the housing at the turret's back."""
    for s in (-1, 1):
        x = s * 8.4
        out.legendary("turret", wedge((x - 1.1, 20.4, 24.8), (x + 1.1, 32, 30.6), stripe(LEGENDARY), .35, .35, 2.2, .4, 3))


SPEC["makers"] = {"dmg": damage, "rate": rate, "arm": armour, "spd": speed, "rep": repair}
SPEC["crest"] = crest

# what the ship and its reflection cover in the original picture, in its 96 columns and rows, a shape each; and the button's place in it
SHIP = [[(20, 36), (20, 28), (24, 25), (38, 25), (42, 32), (52, 35), (52, 40), (68, 45), (80, 54), (88, 67), (89, 73), (80, 78), (58, 78), (40, 69), (22, 60), (9, 51), (9, 42), (14, 37)]]
CROP = (.802, 7, 5)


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
    yaw=3.75, el=.3, far=150,
    scale=.77, foot=(28.7, 37),
    large=dict(scale=.64, foot=(29.7, 34.9)),
    scene=scene,
    paint={"corelogogouraud": "corse10a"},   # the ramp's red stripes
    shadow=((-26, -4), (-10, 6), (4, 11), (32, 12), (33, 16), (6, 16), (-8, 11), (-26, 1)),
    light=(75, 1.1, 62),
    hide=["flare1", "flare2"],
)


def adjust(mods, tier):
    return {}
