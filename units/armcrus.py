"""Conqueror: a cruiser. Its twin gun swings right round on the tower amidships, 27 above the water, with the longer barrels reaching 45 from the
tower's middle. So whatever stands on the hull stays under 23, below the muzzles' sweep."""
import numpy as np
from PIL import Image, ImageDraw

import parts
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

PLATE = ("graynoise1", "graynoise2", "graynoise2", "noise6d")
# the hull's edge at the lower deck, to the left: the straight runs that a plate each covers, front to rear, and how far in the plate reaches.
# The last run has the strip of the player's colour right at its edge, so its plate stays outside that.
RUNS = [((11.9, -28), (17.6, -13.2), 1.8), ((20, -3.6), (20, 15), 1.8), ((15.7, 25), (15.7, 42), -.05)]

SPEC = dict(
    # the near one first: Scrap's stub goes there, where the picture shows it
    guns=[dict(at=(3.5, 27.4, -25.2), r=2.2, piece="barrel2"), dict(at=(-3.5, 27.4, -25.2), r=2.2, piece="barrel1")],
    pads=[], leg=dict(at=(16, 4, 0), piece="base"),
    back=dict(half=6, low=0, high=8, z=51, piece="base"),
    mat=("metal3b", "metal3a", "metal3d", "noise6d"),
    size_of_parts=1.6,
    moves=[{"turret": (0, 60, 0)}, {"turret": (0, 180, 0)}, {"turret": (0, -90, 0), "barrel1": -25, "barrel2": -25}, {"turret": (0, 135, 0)}],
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


def rate(out, spec):
    """A thinner barrel at each side of the turret, out of a big ammo box ahead of its radar arm. The box turns with the turret and the
    barrel kicks back into it. Scrap: a loose, rusty box."""
    for s, piece in ((1, "barrel2"), (-1, "barrel1")):
        x = s * 11.4
        out.body(piece, "rate", tube((x, 27.8, 3), (x, 27.8, -19), 1.9, 1.7, GUN, 8, BORE))
        out.band(piece, "rate", lambda t: tube((x, 27.8, -13.4), (x, 27.8, -16.4), 2.3, 2.3, t))
        out.body("turret", "rate", wedge((x - 3.6, 24.6, -3.6), (x + 3.6, 33, 8.4), (TEAM[0], TEAM[0], TEAM[0], VENT[3]), .7, .7, 1.2, 1))
        out.band("turret", "rate", lambda t: wedge((x - 2.3, 32.9, -.8), (x + 2.3, 33.7, 6), t))
    out.broken("turret", "rate", box((8, 24, -2.6), (13.6, 32, 7.6), (TEAM[0],) + RUST[1:], .85, .24) + tube((10.8, 27.4, 0), (12.6, 24.6, -10), 1.7, 1.5, RUST, 6))


def armour(out, spec):
    """Belts of plate along both sides, over the hull's edge and outside the strip of the player's colour."""
    for s in (-1, 1):
        for a, b, inner in RUNS:
            a, b = np.array(a), np.array(b)
            at = lambda n: a + (b - a) * n
            top = 10.4 if inner > 0 else 9.4
            out.body("base", "arm", slab(s, a, b, 1, top, inner, 3.4, 1.7, PLATE, .6) + slab(s, at(.1), at(.9), top - .1, top + .4, inner - .4, 1.3, 1.1, TEAM))
            out.band("base", "arm", lambda t: slab(s, at(.4), at(.6), 1.4, top + .8, inner - .1, 3.9, 2.2, t, 0))
    out.broken("base", "arm", box((19.6, 1.2, -4), (22.4, 10, 6), RUST, .9, .16) + box((19.8, 2.6, 4.6), (22.6, 11.4, 12), (TEAM[0],) + RUST[1:], .9, -.14))


def speed(out, spec):
    """Two pairs of raked funnels behind the tower, before and behind its lower radar arms and under the guns' sweep, and two jets at the
    stern. Scrap: one bent, rusty funnel."""
    for s in (-1, 1):
        out.body("base", "spd", tube((s * 4.6, 5, 50.6), (s * 5, 5.4, 57), 2.7, 3.2, GUN, 8, HEAT))
        for p, q, r in (((9.4, 13.6, 18), (11.6, 21.8, 24), 3.5), ((11.4, 13.6, 37.8), (13.4, 22, 43), 2.8)):
            p, q = np.array(p) * (s, 1, 1), np.array(q) * (s, 1, 1)
            at = lambda n: p + (q - p) * n
            foot = wedge((p[0] - r * 1.12, 13.6, p[2] - r - 1), (p[0] + r * 1.12, 15.8, p[2] + r + 1.6), TEAM, .5, .5, .9, .5)
            out.body("base", "spd", foot + tube(p, at(.42), r, r, GUN) + tube(at(.8), q, r * 1.05, r * 1.16, GUN, 8, HEAT))
            out.band("base", "spd", lambda t: tube(at(.38), at(.82), r * 1.22, r * 1.22, t))
    out.broken("base", "spd", tube((9.6, 13.6, 18), (10.2, 19, 19), 3.5, 3.3, RUST, 6) + tube((10, 18.4, 18.8), (15.6, 22, 21.6), 2.9, 2.6, RUST, 6))


def repair(out, spec):
    """A nano tank across the foredeck."""
    y, z, l = 17.4, -24, 8.2
    out.body("base", "rep", wedge((-4, 13.6, z - 2.6), (4, 15.8, z + 2.6), GUN, .4, .4) + tube((-l, y, z), (-l * .55, y, z), 2.3, 3.2, TEAM)
             + tube((l, y, z), (l * .55, y, z), 2.3, 3.2, TEAM) + tube((-l * .55, y, z), (l * .55, y, z), 3, 3, NANO))
    out.band("base", "rep", lambda t: tube((l * .44, y, z), (l * .64, y, z), 3.5, 3.5, t) + tube((-l * .44, y, z), (-l * .64, y, z), 3.5, 3.5, t))


def crest(out, spec):
    """Legendary's fins, on the lower deck's shoulders and under the guns' sweep."""
    for s in (-1, 1):
        x = s * 17.6
        out.legendary("base", wedge((x - 1.1, 9.5, -8), (x + 1.1, 21.6, 0), stripe(LEGENDARY), .35, .35, 2.8, .6, 3))


SPEC["makers"] = {"rate": rate, "arm": armour, "spd": speed, "rep": repair}
SPEC["crest"] = crest

# what the ship and its dark reflection cover in the original picture, in its 96 columns and rows; and the button's place in it
SHIP = [[(18, 84), (18, 67), (24, 53), (33, 43), (30, 41), (30, 36), (43, 29), (34, 27), (34, 24), (43, 25), (43, 20), (64, 21), (66, 27), (79, 28),
         (79, 31), (68, 31), (68, 33), (77, 34), (77, 37), (76, 38), (77, 60), (77, 69), (68, 76), (46, 89), (34, 95), (18, 95)]]
CROP = (.88, 11, 17)


def scene(unit, size):
    """The original's bay with the ship taken out: each row of the hole is filled from what lies beside it, in short runs that keep the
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
            free = [i for i in range(e, n - e) if not hole[y, i]]
            w = int(r.integers(2, 6 if len(free) > 20 else 3))
            # short runs with only water in them, the nearer the likelier, an even way off so that the weave goes on
            starts = [i for i in free if (i - x) % 2 == 0 and i + w <= n - e and not hole[y, i:i + w].any()]
            near = np.array([1 / (4 + abs(i - x)) ** 2 for i in starts])
            i = starts[r.choice(len(starts), p=near / near.sum())]
            for j in range(w):
                if x + j < n - e and hole[y, x + j]:
                    o[y, x + j] = p[y, i + j]
            x += w
    i = Image.fromarray(o)
    return i if n == size else i.resize((size, size), Image.LANCZOS)


PICTURE = dict(
    yaw=2.67, el=.44, far=120,
    scale=.8, foot=(32.1, 34.8), large_x=0,
    large=dict(scale=.606, foot=(32.4, 39.3)),
    scene=scene,
    paint={"arm6c": "metal3b", "colordk2": "graynoise5"},
    shadow=((-26, 20), (-8, 21), (10, 12), (18, 5), (20, -6), (14, -8), (-10, 4)),
    light=(92, 1.25, 100),
    hide=["flare1", "flare2", "flare3"],
)


def adjust(mods, tier):
    return {}
