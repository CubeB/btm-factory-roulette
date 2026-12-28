"""Enforcer: a destroyer. Its twin gun swings right round on the tower at the stern: the muzzles reach 33 from the tower's middle (40 with the
longer barrels) at 13 above the water, so whatever stands on the hull stays lower than that, or is out of their reach."""
import functools

import numpy as np
from PIL import Image, ImageDraw

import parts
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

PLATE = ("graynoise1", "graynoise2", "graynoise2", "noise6d")
# the hull's flank to the left, one straight run a plate: its waterline and its edge at the deck, front and rear
RUNS = [(((14.4, -24), (17.3, -8)), ((9.7, -19), (11.3, -6.5))), (((17.7, -5.6), (17.7, 13)), ((11.5, -4.4), (11.5, 13))), (((17.5, 15), (14.9, 31.6)), ((11.4, 15), (9.7, 30.2)))]

SPEC = dict(
    # the near one first: Scrap's stub goes there, where the picture shows it
    guns=[dict(at=(7.9, 15.7, -10.8), r=1.6, piece="barrel2"), dict(at=(-7.9, 15.7, -10.8), r=1.6, piece="barrel1")],
    pads=[], leg=dict(at=(16, 4, 0), piece="base"),
    back=dict(half=6, low=0, high=7, z=40.4, piece="base"),
    mat=("metal3b", "metal3c", "metal3d", "noise6d"),
    size_of_parts=1.2,
)


def flank(s, run, n0, n1, h0, h1, thick, tx, sunk=.6):
    """A plate lying on the hull's sloping flank, on side s: from n0 to n1 along a run and from h0 to h1 up it, `thick` off the hull."""
    (a, b), (c, d) = [[np.array(p, float) for p in q] for q in run]
    at = lambda n, h: np.append(a + (b - a) * n + (c + (d - c) * n - a - (b - a) * n) * h, 7 * h)  # x, z, y
    way = np.cross(at(1, 0) - at(0, 0), at(0, 1) - at(0, 0))
    way /= np.linalg.norm(way) * (1 if way[0] > 0 else -1)
    v = [at(n, h) + way * o for h in (h0, h1) for n, o in ((n0, -sunk), (n0, thick), (n1, thick), (n1, -sunk))]
    return solid([(s * x, y, z) for x, z, y in v], parts._BOX, tx)


def rate(out, spec):
    """A second barrel over the outside of each of the two, out of a big ammo box on the gun's housing. Scrap: a loose, rusty box."""
    for s in (1, -1):
        x = s * 10.4
        out.body("sleeves", "rate", tube((x, 21, 16), (x, 21, -4), 1.6, 1.5, GUN, 8, BORE)
                 + wedge((x - 3.2, 17.4, 13), (x + 3.2, 25, 24), (TEAM[0], TEAM[0], TEAM[0], VENT[3]), .5, .5, 1.4, .8))
        out.band("sleeves", "rate", lambda t: wedge((x - 2, 24.9, 16), (x + 2, 25.6, 21.6), t) + tube((x, 21, -.4), (x, 21, -2.6), 2.1, 2.1, t))
    out.broken("sleeves", "rate", box((7.4, 18.4, 14), (12.4, 24.6, 22), (TEAM[0],) + RUST[1:], .85, -.24) + tube((10.4, 20.6, 15), (12.4, 18.2, 5), 1.4, 1.3, RUST, 6))


def armour(out, spec):
    """Belts of plate on the hull's sloping flanks. Scrap: two that don't line up."""
    for s in (1, -1):
        for run in RUNS:
            out.body("base", "arm", flank(s, run, 0, 1, .16, .98, 1.5, PLATE) + flank(s, run, .07, .93, .34, .86, 2, TEAM))
            out.band("base", "arm", lambda t: flank(s, run, .41, .59, .12, 1.02, 2.5, t))
    out.broken("base", "arm", flank(1, RUNS[1], .05, .5, .1, .9, 1.6, RUST) + flank(1, RUNS[1], .44, .86, .34, 1.12, 2.3, (RUST[1], TEAM[0], RUST[1], RUST[3])))


def speed(out, spec):
    """Two raked funnels on the deck's shoulders, lower than the guns, and two jets at the stern. Scrap: one bent, rusty funnel."""
    def foot(s, high, tx):
        """What a funnel stands in: a housing over the edge of the deck, down to the flank."""
        a, b = sorted((s * 8.9, s * 15))
        return wedge((a, 2.8, -12.8), (b, high, -5.6), tx, .5 if s > 0 else 1.4, 1.4 if s > 0 else .5, 1.2, .8)
    for s in (1, -1):
        p, q = np.array([s * 11.6, 6, -9.4]), np.array([s * 14.2, 10.8, -2.6])
        at = lambda n: p + (q - p) * n
        out.body("base", "spd", foot(s, 9, (TEAM[0], TEAM[0], TEAM[1], VENT[3])) + tube(p, at(.5), 2.5, 2.5, GUN) + tube(at(.78), q, 2.6, 2.8, GUN, 8, HEAT) + tube((s * 4, 4, 37), (s * 4.4, 4.4, 45), 2.2, 2.6, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.45), at(.78), 3, 3, t))
    out.broken("base", "spd", foot(1, 7.9, RUST) + tube((11.6, 6, -9), (12.2, 10.4, -7.4), 2.3, 2.1, RUST, 6) + tube((12.2, 10, -7.6), (15.4, 11.8, -3.4), 1.8, 1.7, RUST, 6))


def repair(out, spec):
    """A nano tank across the foredeck, ahead of the deck house."""
    y, z, l = 9.8, -24.6, 6.2
    out.body("base", "rep", wedge((-3.4, 6.8, z - 2), (3.4, 8.8, z + 2), GUN, .4, .4) + tube((-l, y, z), (-l * .55, y, z), 1.9, 2.6, TEAM)
             + tube((l, y, z), (l * .55, y, z), 1.9, 2.6, TEAM) + tube((-l * .55, y, z), (l * .55, y, z), 2.4, 2.4, NANO))
    out.band("base", "rep", lambda t: tube((l * .44, y, z), (l * .64, y, z), 2.9, 2.9, t) + tube((-l * .44, y, z), (-l * .64, y, z), 2.9, 2.9, t))


def crest(out, spec):
    """Legendary's fins, at the back of the gun's housings."""
    for s in (1, -1):
        x = s * 9.6
        out.legendary("sleeves", wedge((x - 1, 17.6, 23.4), (x + 1, 29, 28), stripe(LEGENDARY), .35, .35, 1.8, .4, 3))


SPEC["makers"] = {"rate": rate, "arm": armour, "spd": speed, "rep": repair}
SPEC["crest"] = crest

# what the ship and its reflection cover in the original picture, in its 96 columns and rows, a shape each; and the button's place in it
SHIP = [[(60, 17), (72, 17), (72, 27), (78, 28), (78, 38), (85, 47), (83, 62), (62, 82), (22, 88), (12, 82), (13, 72), (17, 59), (31, 47), (36, 38), (48, 38), (54, 37), (40, 37), (40, 32), (50, 28), (60, 26)]]
CROP = (.832, 9, 11.25)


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
    yaw=2.58, el=.38, far=150,
    scale=1.015, foot=(32.8, 37), large_x=.5,
    scene=scene,
    shadow=((-26, 16), (-10, 12), (14, 2), (26, -10), (28, -4), (16, 10), (-6, 19), (-24, 21)),
    light=(60, .95, 60),
    hide=["flarea1", "flarea2", "flareb"],
)


def adjust(mods, tier):
    """Only Legendary's fins reach higher than the ship itself."""
    return dict(scale=.97, foot=(32.6, 38.4)) if tier == 5 else {}
