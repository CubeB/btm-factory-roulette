"""Colossus: a light carrier. Aircraft land on its two decks, about (0, 27, -37.5) and (0, 27, 52.5), so those stay clear. The raised decks' sides are
the player's colour, so the plates hang on the hull below them. Only the radar on the tower's roof moves: it sweeps 12 round, above 52.5."""
import numpy as np
from PIL import Image, ImageDraw

import parts
from parts import GUN, HEAT, LEGENDARY, NANO, RUST, box, solid, stripe, tube, wedge

PLATE = ("graynoise1", "graynoise2", "graynoise2", "noise6d")
TEAM = ("solid2a", "solid3a", "solid3b", "solid3b")  # the player's colour in plain, so that PICTURE's girders don't come on the parts
MID = -.7  # the hull's middle: the model lies a little to the right
# the hull's edge at the waterline deck, out from its middle: the runs that a plate each covers, from its front to its rear
RUNS = [((14.2, -69.9), (25, -51.5)), ((29.1, -34), (29.6, -9)), ((29.7, -4), (29.6, 21)), ((29.4, 26), (29, 51))]


def slab(s, a, b, y0, y1, inner, low, high, tx, end=.8):
    """A plate along the hull's edge from a to b, on side s: `inner` how far in from the edge it reaches, `low` and `high` how far out it
    stands at its foot and its top."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    n = np.array([d[1], -d[0]])
    v = []
    for y, out, e in ((y0, low, 0), (y1, high, end)):
        for p in (a + d * e - n * inner, a + d * e + n * out, b - d * e + n * out, b - d * e - n * inner):
            v.append((MID + s * p[0], y, p[1]))
    return solid(v, parts._BOX, tx)


def armour(out, spec):
    """Belts of thick plate along both sides of the hull, below the player's colour."""
    for s in (-1, 1):
        for a, b in RUNS:
            a, b = np.array(a), np.array(b)
            at = lambda n: a + (b - a) * n
            out.body("base", "arm", slab(s, a, b, 1.4, 15.8, 2.2, 5, 2.6, PLATE) + slab(s, at(.08), at(.92), 15.7, 16.5, 1.8, 2, 1.8, TEAM))
            out.band("base", "arm", lambda t: slab(s, at(.4), at(.62), 1.9, 17.2, 2.1, 5.7, 3.3, t, 0))
    out.broken("base", "arm", box((-36, 2, -32), (-31, 16, -14), RUST, .9, -.16) + box((-36.4, 4.6, -12), (-31.4, 18, -1), (TEAM[0],) + RUST[1:], .9, .14))


def speed(out, spec):
    """Two raked funnels behind the tower, and two jets at the stern. Scrap: one bent, rusty funnel."""
    for s in (-1, 1):
        x = MID + s * 14.8
        p, q = np.array([x, 28, 24.5]), np.array([x + s * 4, 56, 33.5])
        at = lambda n: p + (q - p) * n
        out.body("base", "spd", wedge((x - 5.6, 26.8, 19.4), (x + 5.6, 34, 33), TEAM, 1, 1, 1, 1.4) + tube(p, at(.62), 5.2, 5.2, GUN)
                 + tube(at(.84), q, 5.5, 6.1, GUN, 8, HEAT) + tube((MID + s * 9, 7, 69), (MID + s * 9.6, 7.6, 79), 4.4, 5.2, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.6), at(.85), 6.3, 6.3, t) + tube((MID + s * 9.2, 7.2, 72.4), (MID + s * 9.3, 7.3, 75), 5.4, 5.4, t))
    out.broken("base", "spd", tube((-15, 26.8, 25), (-16, 40, 27), 4.4, 4, RUST, 6) + tube((-16, 39, 27), (-23, 47, 31), 3.8, 3.6, RUST, 6))


def repair(out, spec):
    """A nano tank across the front of the tower."""
    y, z, l = 34, -8.4, 14
    out.body("base", "rep", wedge((-8, 26.8, z - 4), (8, 31.4, z + 6), GUN, .6, .6) + tube((-l, y, z), (-l * .56, y, z), 3.8, 5.2, TEAM)
             + tube((l, y, z), (l * .56, y, z), 3.8, 5.2, TEAM) + tube((-l * .56, y, z), (l * .56, y, z), 4.9, 4.9, NANO))
    out.band("base", "rep", lambda t: tube((l * .46, y, z), (l * .66, y, z), 5.7, 5.7, t) + tube((-l * .46, y, z), (-l * .66, y, z), 5.7, 5.7, t))


def crest(out, spec):
    """Legendary's fins, on the hull's shoulders between the first two plates."""
    for s in (-1, 1):
        x = MID + s * 26.6
        out.legendary("base", wedge((x - 1.4, 13.8, -47.6), (x + 1.4, 34, -36.6), stripe(LEGENDARY), .5, .5, 4, .8, 4.4))


SPEC = dict(guns=[], pads=[], mat=PLATE, makers=dict(arm=armour, spd=speed, rep=repair), crest=crest, moves=[{"radar": (0, 90, 0)}, {"radar": (0, 215, 0)}])

# what the ship and its dark reflection cover in the original picture, in its 96 columns and rows, a shape each; and the button's place in it
SHIP = [[(33, 13), (42, 13), (49, 18), (50, 38), (33, 38), (26, 28), (26, 20)], [(20, 28), (55, 26), (55, 36), (20, 38)],
        [(11, 48), (11, 40), (16, 32), (30, 34), (50, 35), (64, 37), (75, 43), (81, 52), (85, 58), (85, 89), (70, 89), (64, 80), (40, 75), (20, 60)]]
CROP = (.85, 8.7, 6.4)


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
            w = int(r.integers(2, 6))
            # short runs with only water in them, the nearer the likelier, an even way off so that the weave goes on
            starts = [i for i in free if (i - x) % 2 == 0 and i + w <= n - e and not hole[y, i:i + w].any()]
            if not starts:
                w, starts = 1, free
            near = np.array([1 / (4 + abs(i - x)) ** 2 for i in starts])
            i = starts[r.choice(len(starts), p=near / near.sum())]
            for j in range(w):
                if x + j < n - e and hole[y, x + j]:
                    o[y, x + j] = p[y, i + j]
            x += w
    i = Image.fromarray(o)
    return i if n == size else i.resize((size, size), Image.LANCZOS)


PICTURE = dict(
    yaw=3.65, el=.332, far=184,              # worked out from fifteen corners of the original picture
    scale=.538, foot=(25.5, 39.7),
    large=dict(scale=.422, foot=(26.8, 36.1)),
    scene=scene,
    shadow=((-18, 0), (-4, 9), (10, 15), (20, 15), (21, 24), (32, 22), (32, 12), (10, 6)),
    light=(95, 1.45, 90),
    # the original has girders on the raised decks' sides, and its bow in the shade
    paint={"colorsmd": "noise2b", "colorsdk": "noise2c", "colordk2": "noise2d", "graynoise3": "graynoise2", "solid2a": "graynoise1", "solid3a": "graynoise2", "solid3b": "graynoise2",
           "arm6a": "arm6d"},
)


def adjust(mods, tier):
    """The ship fills the button to its edges, so what stands out of its sides needs it a little smaller."""
    return dict(scale=.505, foot=(26.5, 39.4)) if tier != 1 and "arm" in mods else {}
