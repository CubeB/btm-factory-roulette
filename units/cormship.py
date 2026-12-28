"""Hydra: a missile ship. The launcher box on its foredeck swings right round, 18 out with the longer tubes and 12.5 above the water, so what
stands on the hull near it is lower than that. The big rockets come up out of the hold amidships: its doors slide away under the deck, and their
launcher rises to stand between 9.5 to each side, so the parts there keep to the edges of the deck."""
import functools

import numpy as np
from PIL import Image, ImageDraw

import parts
from parts import BORE, GUN, HEAT, LEGENDARY, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

NANO = ("nano1", "nano1", "nano1", "nano2")  # the tank's brighter green, as on the Warlord: the usual top is greyish
PLATE = ("graynoise1", "graynoise2", "graynoise2", "noise6d")
# the hull's flank to the left, one straight run a plate: its waterline and its edge at the deck, front and rear
RUNS = [(((9.4, -47.6), (17.1, -33.6)), ((7.2, -40.6), (13.2, -29.6))), (((17.8, -31.4), (21, -14.2)), ((13.9, -27.4), (16.3, -12))),
        (((21.2, -11.6), (21.2, 6.6)), ((16.5, -9.6), (16.5, 7.2))), (((21.2, 8.8), (21.2, 27)), ((16.5, 9), (16.5, 25.6)))]

SPEC = dict(
    # the near one first: Scrap's stub goes there, where the picture shows it
    guns=[dict(at=(-2.9, 15.4, -35.4), r=1.9, piece="gun"), dict(at=(2.9, 15.4, -35.4), r=1.9, piece="gun")],
    pads=[], leg=dict(at=(-19, 4, 0), piece="base"),
    back=dict(half=6, low=0, high=9, z=52, piece="base"),
    mat=("metal3b", "metal3a", "metal3d", "noise6d"),
    size_of_parts=1.2,
    moves=[{"turret": (0, 90, 0), "gun": (-30, 0, 0)}, {"turret": (0, 180, 0)}, {"turret": (0, -60, 0), "hamper": (-90, 0, 0)}, {"turret": (0, 140, 0), "gun": (-20, 0, 0)}],
)


def flank(s, run, n0, n1, h0, h1, thick, tx, sunk=.6):
    """A plate lying on the hull's sloping flank, on side s: from n0 to n1 along a run and from h0 to h1 up it, `thick` off the hull."""
    (a, b), (c, d) = [[np.array(p, float) for p in q] for q in run]
    at = lambda n, h: np.append(a + (b - a) * n + (c + (d - c) * n - a - (b - a) * n) * h, 9.7 * h)  # x, z, y
    way = np.cross(at(1, 0) - at(0, 0), at(0, 1) - at(0, 0))
    way /= np.linalg.norm(way) * (1 if way[0] > 0 else -1)
    v = [at(n, h) + way * o for h in (h0, h1) for n, o in ((n0, -sunk), (n0, thick), (n1, thick), (n1, -sunk))]
    return solid([(s * x, y, z) for x, z, y in v], parts._BOX, tx)


def rate(out, spec):
    """Another missile tube at each side of the launcher, out of a big box. Scrap: a loose, rusty one."""
    for s in (1, -1):
        x = s * 8.6
        out.body("gun", "rate", wedge((x - 3.3, 12.8, -33), (x + 3.3, 20.4, -21.4), (TEAM[0], TEAM[0], TEAM[0], VENT[3]), .5, .5, 1.6, .9)
                 + tube((x, 16.2, -31), (x, 16.2, -39), 2, 2, GUN, 8, BORE))
        out.band("gun", "rate", lambda t: wedge((x - 2.2, 20.3, -29.6), (x + 2.2, 21, -23.6), t) + tube((x, 16.2, -35), (x, 16.2, -37), 2.5, 2.5, t))
    out.broken("gun", "rate", box((-11.6, 12.8, -31), (-6.4, 19.6, -22), (TEAM[0],) + RUST[1:], .85, .24) + tube((-9, 16.2, -30), (-11, 13.6, -38.4), 1.7, 1.6, RUST, 6))


def armour(out, spec):
    """Belts of plate on the hull's sloping flanks. Scrap: two that don't line up."""
    for s in (1, -1):
        for run in RUNS:
            out.body("base", "arm", flank(s, run, 0, 1, .14, .98, 1.5, PLATE) + flank(s, run, .07, .93, .34, .86, 2, TEAM))
            out.band("base", "arm", lambda t: flank(s, run, .4, .6, .1, 1.02, 2.6, t))
    out.broken("base", "arm", flank(-1, RUNS[2], 0, .55, .1, .9, 1.6, RUST) + flank(-1, RUNS[2], .5, .95, .34, 1.12, 2.4, (RUST[1], TEAM[0], RUST[1], RUST[3])))


def speed(out, spec):
    """Two raked funnels on the deck's edges beside the bridge, and two jets at the stern. Scrap: one bent, rusty funnel."""
    for s in (1, -1):
        p, q = np.array([s * 13.4, 11, 26.4]), np.array([s * 17.4, 24, 32.6])
        at = lambda n: p + (q - p) * n
        out.body("base", "spd", wedge((s * 13.2 - 3, 9.4, 22.8), (s * 13.2 + 3, 12.8, 30.4), TEAM, .5, .5, .9, .5) + tube(p, at(.5), 3.1, 3.1, GUN) + tube(at(.78), q, 3.2, 3.6, GUN, 8, HEAT)
                 + tube((s * 4.4, 5, 49), (s * 4.8, 5.4, 58), 2.4, 2.9, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.45), at(.78), 3.8, 3.8, t))
    out.broken("base", "spd", tube((-13.4, 9.4, 25.4), (-13.8, 16.4, 26.6), 2.7, 2.5, RUST, 6) + tube((-13.8, 16, 26.4), (-18, 19.4, 29.4), 2.1, 2, RUST, 6))


def repair(out, spec):
    """A nano tank across the front of the bridge."""
    y, z, l = 19, 25.6, 9
    out.body("base", "rep", wedge((-4.4, y - 1.8, z), (4.4, y + 1.8, 30.6), GUN) + tube((-l, y, z), (-l * .55, y, z), 2.8, 3.9, TEAM)
             + tube((l, y, z), (l * .55, y, z), 2.8, 3.9, TEAM) + tube((-l * .55, y, z), (l * .55, y, z), 3.7, 3.7, NANO))
    out.band("base", "rep", lambda t: tube((l * .44, y, z), (l * .64, y, z), 4.2, 4.2, t) + tube((-l * .44, y, z), (-l * .64, y, z), 4.2, 4.2, t))


def crest(out, spec):
    """Legendary's fins, on the edges of the deck beside the hold."""
    for s in (1, -1):
        x = s * 14.6
        out.legendary("base", wedge((x - 1.1, 9.4, -5.4), (x + 1.1, 22.6, 2.6), stripe(LEGENDARY), .35, .35, 2.8, .6, 3))


SPEC["makers"] = {"rate": rate, "arm": armour, "spd": speed, "rep": repair}
SPEC["crest"] = crest

# what the ship and its dark reflection cover in the original picture, in its 96 columns and rows; and the button's place in it
SHIP = [(8, 47), (11, 40), (13, 33), (15, 26), (19, 27), (19, 22), (22, 21), (22, 16), (25, 16), (25, 21), (30, 23), (32, 29), (32, 39), (44, 41), (52, 40), (65, 41),
        (68, 47), (78, 54), (87, 68), (87, 74), (78, 82), (60, 79), (44, 75), (28, 69), (10, 57), (8, 52)]
CROP = (.79, 5.75, 9.75)


@functools.lru_cache(None)  # it is the same for every roll, and slow
def scene(unit, size):
    """The original's bay with the ship taken out: the hole is filled from what lies beside it, in short runs that keep the
    water's weave."""
    import make_files as m
    small = size == m.SMALL
    p = np.array((unit.button() if small else m.pcx(f"unitpics/{unit.name}.pcx")).convert("RGB"))
    n, r = p.shape[0], np.random.default_rng(4)
    hole = Image.new("L", (n, n))
    ImageDraw.Draw(hole).polygon([(x * CROP[0] - CROP[1], y * CROP[0] - CROP[2]) if small else (x, y) for x, y in SHIP], fill=1, outline=1)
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
            starts = [(j, i) for j in range(max(e, y - 2), min(n - e, y + 3)) for i in range(e, n - e - w + 1) if (i - x + j - y) % 2 == 0 and not hole[j, i:i + w].any()]
            near = np.array([1 / (6 + abs(i - x) + 6 * abs(j - y)) ** 2 for j, i in starts])
            j, i = starts[r.choice(len(starts), p=near / near.sum())]
            for q in range(w):
                if x + q < n - e and hole[y, x + q]:
                    o[y, x + q] = p[j, i + q]
            x += w
    i = Image.fromarray(o)
    return i if n == size else i.resize((size, size), Image.LANCZOS)


PICTURE = dict(
    yaw=3.79, el=.33, far=115,               # close by: the bow is much nearer than the stern
    scale=.667, foot=(25, 32.1), large=dict(scale=.5625, foot=(25.9, 35.3)),
    scene=scene,
    shadow=((-22, 0), (-10, 9), (6, 15), (28, 20), (32, 16), (10, 6), (-10, -2)),
    light=(100, 1.1, 104),
    # its foredeck and radar are pale in the originals, and the launcher's stand is a dark brown
    paint={"armcam1a": "graynoise3", "corve01b": "graynoise1", "corve01c": "graynoise1", "armbui2a": "armbui1b", "armbui1a": "armbui1b"},
)


def adjust(mods, tier):
    """Nothing reaches further out of the frame than the ship itself does."""
    return {}
