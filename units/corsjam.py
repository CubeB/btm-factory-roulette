"""Phantom: a radar jammer ship, low and flat, with a tower aft and a two-pronged jammer lying ahead of it over the deck's left half.

The jammer spins about its own length all the time it is on: a drum of radius 4 round (4.5, 8), from the tower to z -23.3. What stands within
its reach stays below 4, so the deck's left half is kept clear. The player's colour is on the two pods beside the tower and on the slope behind
it, so nothing covers those. It has no weapon."""
import numpy as np

import parts
from parts import GUN, HEAT, LEGENDARY, RUST, TEAM, box, solid, stripe, tube, wedge

NANO = ("nano1", "nano1", "nano1", "nano2")  # the tank's brighter green, as on the Warlord: the usual top is greyish
PLATE = ("graynoise1", "graynoise2", "graynoise2", "noise6d")   # the other ships' plates too
SIDES = (1, -1)                                                  # its left first: the near one in the pictures
# the hull's edge at the deck, to the left, along the straight runs that a plate each covers, from its front to its rear, and how far out its foot is
RUNS = [((5.3, -28), (11.2, -21), 5.3), ((11.7, -19), (11.7, -6.4), 4), ((11.7, -4.6), (11.7, 3), 2.2)]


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
    """A belt of plates over the hull's edge, and one on each flank of the tower. Scrap: two loose sheets."""
    for s in SIDES:
        for a, b, foot in RUNS:
            a, b = np.array(a), np.array(b)
            at = lambda n: a + (b - a) * n
            out.body("base", "arm", slab(s, a, b, .4, 6, 1.2, foot, 1, PLATE))
            out.band("base", "arm", lambda t: slab(s, at(.36), at(.64), .7, 6.5, 1.3, foot + .3, 1.4, t, 0))
        front = 15.2 if s > 0 else 18.4
        lo, hi = sorted((s * 8, s * 12.2))
        l, r = (.3, 1.8) if s > 0 else (1.8, .3)
        out.body("base", "arm", wedge((lo, 3.4, front), (hi, 10.4, 26.2), PLATE, l, r, .9, .9))
        c = (front + 26.2) / 2
        out.band("base", "arm", lambda t: wedge((lo - (.4 if s < 0 else 0), 3.4, c - 1.7), (hi + (.4 if s > 0 else 0), 10.8, c + 1.7), t, l, r))
    out.broken("base", "arm", box((11.4, .9, -17), (14, 6.8, -7.4), RUST, .9, .35) + box((9.6, 3.6, 16), (11.8, 10, 24), RUST, .9, .16))


def speed(out, spec):
    """A raked funnel on each rear corner of the deck, and two jets at the stern. Scrap: one bent, rusty funnel."""
    for s in SIDES:
        p, q = np.array([s * 8.6, 5, 28.6]), np.array([s * 10.4, 16.6, 33.4])
        at = lambda n: p + (q - p) * n
        out.body("base", "spd", tube(p, at(.5), 2.3, 2.4, GUN) + tube(at(.74), q, 2.5, 2.9, GUN, 8, HEAT)
                 + wedge((s * 8.6 - 2.8, 3.3, 26.7), (s * 8.6 + 2.8, 7.2, 31.6), TEAM, .5, .5, .3, .6)
                 + tube((s * 3.6, 2, 34), (s * 3.9, 2.3, 39.4), 1.7, 2.1, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.48), at(.76), 2.9, 2.9, t))
    out.broken("base", "spd", tube((8.6, 3.4, 29), (9, 10, 30.4), 2.3, 2.1, RUST, 6) + tube((9, 9.6, 30.4), (13, 13, 32), 1.9, 2, RUST, 6))


def repair(out, spec):
    """A nano tank along the deck's right half, over the long hatch there and out of the jammer's reach."""
    x, y, z, l = -7, 9.2, -6.5, 10
    out.body("base", "rep", sum((wedge((x - 2, 5.6, z + s * 3.4 - 1), (x + 2, 7.4, z + s * 3.4 + 1), GUN, .3, .3) for s in SIDES), [])
             + sum((tube((x, y, z + s * l), (x, y, z + s * l * .6), 2.1, 3, TEAM) for s in SIDES), []) + tube((x, y, z - l * .6), (x, y, z + l * .6), 2.85, 2.85, NANO))
    out.band("base", "rep", lambda t: sum((tube((x, y, z + s * l * .5), (x, y, z + s * l * .68), 3.35, 3.35, t) for s in SIDES), []))


def crest(out, spec):
    """Legendary's fins on the tower's roof."""
    for x in (5.4, .8):
        out.legendary("base", wedge((x - .8, 9.3, 15.4), (x + .8, 16.8, 20.6), stripe(LEGENDARY), .25, .25, 2, .5, 2.6))


SPEC = dict(guns=[], pads=[], mat=PLATE, makers=dict(arm=armour, spd=speed, rep=repair), crest=crest,
            moves=[{"fork": (0, 0, 90)}, {"fork": (0, 0, 45)}, {"fork": (0, 0, 135)}])

# the ship and its shadow in the game's picture, in its 96 columns and rows; the button is the whole of it, made smaller
SHIP = [(10, 75), (9, 57), (18, 49), (55, 25), (62, 20), (72, 21), (81, 22), (91, 38), (89, 50), (76, 58), (66, 76), (40, 85), (27, 85)]
_seas = {}


def sea(unit, size):
    """The original's sea without the ship: the hole is closed from its edge inwards with the patches of the same water that fit best."""
    if size in _seas:
        return _seas[size]
    from PIL import Image, ImageDraw
    from gui import pcx
    small = size <= 64
    p = np.array((unit.button() if small else pcx(f"unitpics/{unit.name}.pcx")).convert("RGB")).astype(float)
    n = len(p)
    hole = Image.new("L", (n, n))
    ImageDraw.Draw(hole).polygon([(x * .673 - 1, y * .67 - 1) if small else (x, y) for x, y in SHIP], fill=255)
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
    yaw=2.665, el=.487, far=108, scale=.995, foot=(34.9, 30.2),
    large=dict(scale=.99, foot=(35.7, 31.4)),
    scene=sea, light=(80, 1.5, 94),
    paint={"32xgouraud": "noise6d", "32xlogos": "noise6c", "corsea6b": "corsea6c", "corsea6a": "corsea6b", "metal3a": "metal3b", "noise3a": "noise3c"},
    shadow=[(-20, 22), (-12, 26), (8, 20), (24, 4), (25, -2), (0, 4)],
)
