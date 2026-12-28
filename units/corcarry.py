"""Hive: a light carrier. Aircraft land on its two decks, over (-11, 21, -20) and (11, 21, 33), so nothing stands on those. The dish on the
tower's roof is all that moves: it sweeps 9 round (-5.7, 8.6), above 36.8. Plates lie on the hull's own sloping sides, clear of the player's
colour, which is on the decks' other edges and the tower."""
import numpy as np
from PIL import Image, ImageDraw

import parts
from parts import GUN, HEAT, LEGENDARY, RUST, TEAM, box, solid, stripe, tube, wedge

NANO = ("nano1", "nano1", "nano1", "nano2")  # the tank's brighter green, as on the Warlord: the usual top is greyish
PLATE = ("graynoise1", "graynoise2", "graynoise2", "noise6d")
# the hull's sides on its left: the foot of each from its front to its rear, then its top; the right side is the same
BOW = ((2, 0, -65.5), (17.6, 0, -55), (.5, 11.1, -59.3), (13.1, 11.1, -50.4))
SHOULDER = ((17.6, 0, -55), (24.4, 0, -41.1), (13.1, 11.1, -50.4), (18.9, 11.1, -38.3))
FLANK = ((24.4, 0, -41.1), (24.4, 0, 53.4), (18.9, 11.1, -38.3), (18.9, 11.1, 51.7))
# the decks' overhanging edges: the rear one on the left, the front one on the right
EDGES = {1: ((34.2, 11.1, 15.1), (34.2, 11.1, 51.7), (29.3, 20.9, 15.1), (29.3, 20.9, 51.7)),
         -1: ((34.2, 11.1, -38.3), (34.2, 11.1, -1.7), (29.3, 20.9, -38.3), (29.3, 20.9, -1.7))}
# the plates, a side each: which slope, and from where to where along it
RUNS = {1: [(BOW, .1, .94), (SHOULDER, .06, .94), (FLANK, .02, .28), (FLANK, .31, .57), (EDGES[1], .03, .48), (EDGES[1], .52, .97)],
        -1: [(BOW, .1, .94), (SHOULDER, .06, .94), (FLANK, .43, .69), (FLANK, .72, .98), (EDGES[-1], .03, .48), (EDGES[-1], .52, .97)]}


def slab(s, slope, u0, u1, v0, v1, thick, tx, draw=.8):
    """A plate lying on a slope, on side s: from u0 to u1 along it and v0 to v1 up it, standing `thick` out, with its face drawn in by `draw`."""
    a, b, c, d = (np.array(p, float) for p in slope)
    at = lambda u, v: (a + (b - a) * u) * (1 - v) + (c + (d - c) * u) * v
    low = np.array([at(u0, v0), at(u1, v0), at(u1, v1), at(u0, v1)])
    n = np.cross(b - a, c - a)
    n *= (1 if n[0] > 0 else -1) / np.linalg.norm(n)
    mid = low.mean(0)
    top = low + n * thick
    for p, q in zip(top, low):
        p += (mid - q) / np.linalg.norm(mid - q) * draw
    return solid(np.concatenate([low - n * .6, top]) * (s, 1, 1), parts._BOX, tx)


def armour(out, spec):
    """Belts of thick plate round the bow, along the hull and on the decks' overhanging edges. Scrap: two loose, rusty sheets."""
    for s in (1, -1):
        for slope, u0, u1 in RUNS[s]:
            at = lambda n: u0 + (u1 - u0) * n
            out.body("base", "arm", slab(s, slope, u0, u1, .1, 1.08, 2.6, PLATE) + slab(s, slope, at(.12), at(.88), .7, .98, 3, TEAM, .4))
            out.band("base", "arm", lambda t: slab(s, slope, at(.38), at(.62), .06, 1.14, 3.6, t, .3))
    out.broken("base", "arm", slab(1, FLANK, .04, .26, .1, 1.2, 2.4, RUST) + slab(1, FLANK, .29, .42, .3, 1.45, 2.8, (TEAM[0],) + RUST[1:])
               + slab(1, BOW, .3, .85, .2, 1.1, 2.2, RUST))


def speed(out, spec):
    """A big raked funnel at each rear corner, and two jets at the stern. Scrap: one bent, rusty funnel."""
    for s in (-1, 1):
        p, q = np.array([s * 9.8, 11, 54]), np.array([s * 15, 38, 62])
        at = lambda n: p + (q - p) * n
        out.body("base", "spd", wedge((s * 9.4 - 4.6, 8.4, 51.8), (s * 9.4 + 4.6, 17.4, 58.8), TEAM, .8, .8, .2, 1.2) + tube(at(.1), at(.62), 5, 5, GUN)
                 + tube(at(.84), q, 5.3, 6, GUN, 8, HEAT) + tube((s * 6, 5.6, 60), (s * 6.4, 6, 71), 3.6, 4.2, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.6), at(.85), 6.1, 6.1, t) + tube((s * 6.1, 5.8, 65), (s * 6.2, 5.9, 67.6), 4.5, 4.5, t))
    out.broken("base", "spd", tube((-11.6, 10.6, 55.4), (-12.4, 25, 57), 4, 3.7, RUST, 6) + tube((-12.4, 24, 57), (-18, 32, 60), 3.5, 3.3, RUST, 6))


def repair(out, spec):
    """A nano tank across the bridge's roof, before the front deck."""
    y, z, l = 18.6, -43, 11.6
    out.body("base", "rep", wedge((-6.4, 14, z - 3), (6.4, 17, z + 3.4), GUN, .5, .5) + tube((-l, y, z), (-l * .56, y, z), 2.8, 4, TEAM)
             + tube((l, y, z), (l * .56, y, z), 2.8, 4, TEAM) + tube((-l * .56, y, z), (l * .56, y, z), 3.8, 3.8, NANO))
    out.band("base", "rep", lambda t: tube((l * .46, y, z), (l * .68, y, z), 4.5, 4.5, t) + tube((-l * .46, y, z), (-l * .68, y, z), 4.5, 4.5, t))


def crest(out, spec):
    """Legendary's fins, on the foredeck's shoulders."""
    for s in (-1, 1):
        x = s * 15
        out.legendary("base", wedge((x - 1.2, 10.6, -46.6), (x + 1.2, 27, -39.4), stripe(LEGENDARY), .45, .45, 3, .6, 3.4))


SPEC = dict(guns=[], pads=[], mat=PLATE, makers=dict(arm=armour, spd=speed, rep=repair), crest=crest, moves=[{"dish": (0, 90, 0)}, {"dish": (0, 215, 0)}])

# what the ship and its dark reflection cover in the original picture, in its 96 columns and rows, a shape each
SHIP = [[(43, 15), (55, 15), (55, 22), (57, 28), (60, 25), (82, 28), (85, 34), (85, 42), (74, 60), (62, 75), (48, 83), (30, 88), (20, 86), (14, 78), (12, 67), (16, 56),
         (20, 52), (11, 50), (11, 42), (20, 36), (32, 32), (41, 34), (42, 29), (45, 27), (45, 23), (43, 22)]]
VIEW = (9, 14, 78)  # the part of the picture that the button shows: left, top, size


def scene(unit, size):
    """The original's bay with the ship taken out: each row of the hole is filled from what lies beside it, in short runs that keep the
    water's weave. The ship leaves the button hardly any water, so its hole is filled from the larger picture."""
    import make_files as m
    p = np.array(m.pcx(f"unitpics/{unit.name}.pcx").convert("RGB"))
    n, r = p.shape[0], np.random.default_rng(4)
    hole = Image.new("L", (n, n))
    for shape in SHIP:
        ImageDraw.Draw(hole).polygon(shape, fill=255, outline=255)
    gone, o = np.array(hole) > 0, p.copy()
    for y in range(n):
        free, x = np.flatnonzero(~gone[y]), 0
        while x < n:
            if not gone[y, x]:
                x += 1
                continue
            w = int(r.integers(2, 6))
            # short runs with only water in them, the nearer the likelier, an even way off so that the weave goes on
            starts = [i for i in free if (i - x) % 2 == 0 and i + w <= n and not gone[y, i:i + w].any()]
            near = np.array([1 / (4 + abs(i - x)) ** 2 for i in starts])
            i = starts[r.choice(len(starts), p=near / near.sum())]
            for j in range(min(w, n - x)):
                if gone[y, x + j]:
                    o[y, x + j] = p[y, i + j]
            x += w
    o = Image.fromarray(o)
    if size != m.SMALL:
        return o if n == size else o.resize((size, size), Image.LANCZOS)
    x, y, w = VIEW
    part = dict(size=(size, size), resample=Image.NEAREST, box=(x, y, x + w, y + w))
    return Image.composite(o.resize(**part), unit.button(), hole.resize(**part))


PICTURE = dict(
    yaw=2.67, el=.485, far=143.7,            # worked out from seventeen corners of the original picture
    scale=.57, foot=(34.8, 29.5),
    large=dict(scale=.4634, foot=(34.25, 33.3)),
    scene=scene,
    shadow=((-25, 22), (-23, 29.5), (-7, 29), (8, 22), (18, 10), (25, -2), (20, -8), (0, 6)),
    light=(0, 1, 2),                         # the original has the model's own light and shade
    paint={"core32dk": "coresolar02c", "32xgouraud": "corve10b", "core32lt": "graynoise3"},
)


def adjust(mods, tier):
    """What stands out of the ship needs it a little smaller."""
    return dict(scale=.535, foot=(34.6, 30)) if tier != 1 and {"arm", "spd"} & set(mods) else {}
