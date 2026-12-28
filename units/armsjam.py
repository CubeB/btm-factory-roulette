"""Escort: a radar jammer ship, low and long, with a tower aft and a two-pronged jammer lying ahead of it over the cargo deck.

The jammer spins about its own length all the time it is on: a drum of radius 4.2 round (0, 14.1), from the tower to z -25.3. What stands under it
stays below 9.8, and what is taller stands further out than 4.5. The player's colour is only on the two shelves beside the tower, so nothing
covers those. It has no weapon."""
import numpy as np

import parts
from parts import GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, box, solid, stripe, tube, wedge

PLATE = ("graynoise1", "graynoise2", "graynoise2", "noise6d")   # the other ships' plates too
SIDES = (1, -1)                                                  # its left first: the near one in the pictures
# the hull's edge at the deck, to the left, along the straight runs that a plate each covers, from its front to its rear
RUNS = [((4.8, -27.4), (7.8, -19.6)), ((8.2, -18.2), (9.9, -7.2)), ((10, -5.6), (10, 1.8))]


def slab(s, a, b, y0, y1, inner, low, high, tx, end=.4):
    """A plate along the hull's edge from a to b, on side s: `inner` how far in from the edge it reaches, `low` and `high` how far out it
    stands at its foot and its top."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    n = np.array([-d[1], d[0]]) if d[0] < 0 else np.array([d[1], -d[0]])
    v = []
    for y, out, e in ((y0, low, 0), (y1, high, end)):
        for p in (a + d * e - n * inner, a + d * e + n * out, b - d * e + n * out, b - d * e - n * inner):
            v.append((s * p[0], y, p[1]))
    return solid(v, parts._BOX, tx)


def armour(out, spec):
    """A belt of plates over the hull's edge, and one on each flank of the tower's block. Scrap: two loose sheets."""
    for s in SIDES:
        for a, b in RUNS:
            a, b = np.array(a), np.array(b)
            at = lambda n: a + (b - a) * n
            out.body("base", "arm", slab(s, a, b, .5, 6.6, 1.3, 2.2, 1.1, PLATE))
            out.band("base", "arm", lambda t: slab(s, at(.36), at(.64), .8, 7.1, 1.4, 2.6, 1.5, t, 0))
        a, b = np.array((8.8, 8.4)), np.array((8.8, 20.6))
        out.body("base", "arm", slab(s, a, b, 2.7, 10.9, .4, 2.9, 1.5, PLATE, .8))
        out.band("base", "arm", lambda t: slab(s, (8.8, 12.8), (8.8, 16.2), 2.9, 11.1, .4, 3.3, 1.9, t, 0))
    out.broken("base", "arm", box((9.4, 1, -13), (11.6, 7.4, -4), RUST, .9, -.2) + box((9.2, 4, 9), (11.4, 10.6, 17.6), RUST, .9, .16))


def speed(out, spec):
    """A raked funnel on each rear corner of the tower's block, and two jets at the stern. Scrap: one bent, rusty funnel."""
    for s in SIDES:
        p, q = np.array([s * 8.2, 6.4, 25]), np.array([s * 10, 17.4, 30.6])
        at = lambda n: p + (q - p) * n
        out.body("base", "spd", tube(p, at(.5), 2.3, 2.4, GUN) + tube(at(.74), q, 2.5, 2.9, GUN, 8, HEAT)
                 + wedge((s * 8 - 2.6, 4.8, 21.8), (s * 8 + 2.6, 8.6, 28.4), TEAM, .5, .5, 1.6, .6)
                 + tube((s * 3, 2.9, 31.4), (s * 3.3, 3.2, 36.4), 1.8, 2.2, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.48), at(.76), 2.9, 2.9, t))
    out.broken("base", "spd", tube((8.2, 5, 25), (8.8, 11, 27), 2.3, 2.1, RUST, 6) + tube((8.8, 10.6, 27), (13, 14, 29), 1.9, 2, RUST, 6))


def repair(out, spec):
    """A nano tank across the foredeck, under the jammer's sweep."""
    y, z, l = 7.1, -21.4, 5.7
    out.body("base", "rep", wedge((-3.2, 4.9, z - 1.8), (3.2, 6, z + 1.8), GUN, .3, .3) + sum((tube((s * l, y, z), (s * l * .55, y, z), 1.7, 2.3, TEAM) for s in SIDES), [])
             + tube((-l * .55, y, z), (l * .55, y, z), 2.15, 2.15, NANO))
    out.band("base", "rep", lambda t: sum((tube((s * l * .44, y, z), (s * l * .64, y, z), 2.6, 2.6, t) for s in SIDES), []))


def crest(out, spec):
    """Legendary's fins on the tower's roof."""
    for x in (2.2, -2.5):
        out.legendary("base", wedge((x - .8, 17.3, 8.4), (x + .8, 24.6, 13.6), stripe(LEGENDARY), .25, .25, 2, .5, 2.6))


SPEC = dict(guns=[], pads=[], mat=PLATE, makers=dict(arm=armour, spd=speed, rep=repair), crest=crest,
            moves=[{"fork": (0, 0, 90)}, {"fork": (0, 0, 45)}, {"fork": (0, 0, 135)}])

# the ship and its shadow in the game's picture, in its 96 columns and rows; the button is the whole of it, made smaller
SHIP = [(4, 77), (4, 60), (14, 46), (15, 34), (54, 14), (74, 13), (90, 29), (95, 38), (94, 52), (66, 66), (48, 80), (16, 82)]
_seas = {}


def sea(unit, size):
    """The original's sea without the ship: the hole is closed from its edge inwards with the patches of the same water that fit best."""
    if size in _seas:
        return _seas[size]
    from PIL import Image, ImageDraw
    from gui import pcx
    small = size <= 64
    p = np.array((unit.button() if small else pcx(f"unitpics/{unit.name}.pcx").crop((0, 0, 95, 95))).convert("RGB")).astype(float)
    n = len(p)
    hole = Image.new("L", (n, n))
    ImageDraw.Draw(hole).polygon([(x * .642 + 1.2, y * .635 + 1.3) if small else (x, y) for x, y in SHIP], fill=255)
    rim = np.ones((n, n), bool)
    rim[1:-1, 1:-1] = False
    if not small:
        rim[:] = False
    todo = (np.array(hole) > 0) & ~rim
    R, S = 3, 7
    view = np.lib.stride_tricks.sliding_window_view
    clean = ~view(todo | rim, (S, S)).any((2, 3))
    source = view(p, (S, S), (0, 1))[clean].transpose(0, 2, 3, 1).copy()  # every patch with only sea in it
    where = np.argwhere(clean) + R
    while todo.any():
        known = view(np.pad(~todo, R), (S, S)).sum((2, 3)) * todo
        y, x = np.unravel_index(known.argmax(), known.shape)
        y, x = np.clip([y, x], R, n - 1 - R)
        at = (slice(y - R, y + R + 1), slice(x - R, x + R + 1))
        have = ~todo[at] & ~rim[at]
        up, across = np.abs(where - (y, x)).T
        cost = (((source - p[at]) ** 2).sum(3) * have).sum((1, 2)) / max(have.sum(), 1) + up * 900 + across * 5  # the water darkens downwards
        p[at] = np.where(todo[at][..., None], source[cost.argmin()], p[at])
        todo[at] = False
    out = Image.fromarray(p.astype(np.uint8))
    _seas[size] = out if small else out.resize((size, size), Image.LANCZOS)
    return _seas[size]


PICTURE = dict(
    yaw=2.492, el=.507, far=73.4, scale=1.009, foot=(35.7, 32.1),
    large=dict(scale=1.048, foot=(36.2, 32.7)),      # the button is the large picture made a little smaller
    scene=sea, light=(88, 1.6, 104),
    paint={"arm6c": "graynoise2", "arm02c": "arm02b", "arm02d": "noise6d", "metal3d": "graynoise4", "32xlogos": "graynoise4", "metal3a": "graynoise3"},
    shadow=[(-24, 19), (-20, 22), (2, 16), (24, 2), (25, -4), (0, 4)],
)


def adjust(mods, tier):
    """The funnels stand out over the stern, near to the frame's right."""
    if "spd" in mods:
        return dict(scale=.96, foot=(34.4, 32.6), large=dict(scale=1.048, foot=(34.4, 33)))
    return {}
