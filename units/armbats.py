"""Millennium: a battleship. The rear turret's guns sweep over the whole ship at 37 and higher, 44 from its middle. The front turret's sweep
at 26 and higher, 45 from its middle. What stands on the hull stays under them or out of their reach."""
import numpy as np
from PIL import Image, ImageDraw

import parts
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

PLATE = ("graynoise1", "graynoise2", "graynoise2", "noise6d")
# the hull's edge at the deck, to the left: along the straight runs that a plate each covers, from its front to its rear
RUNS = [((6.5, -53.7), (21.3, -28.4)), ((25.6, -15.6), (25.6, .8)), ((25.6, 3.4), (25.6, 19.4)), ((25, 23), (22.8, 44.6))]
# each turret's barrels, and its middle, its half width and the height and front of its box
TURRETS = [("turret2", "barrel2", (-8.1, -1.1, 6.1), 29.5, -51, -1.2, 10.6, -13), ("turret1", "barrel1", (-7.2, .5, 8.5), 40.6, 10, .6, 11.6, 47)]

SPEC = dict(guns=[], pads=[], leg=dict(at=(0, 5, 0), piece="base"), back=dict(half=6, low=0, high=12, z=65, piece="base"),
            mat=("metal3b", "metal3a", "metal3d", "noise6d"))


def slab(s, a, b, y0, y1, inner, low, high, tx, end=.6):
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


def damage(out, spec):
    """A thick sleeve and a round muzzle brake on all six barrels, as wide as fits between them. The outer ones have the band.
    Scrap: a bent, patched stub on the front turret."""
    for turret, name, xs, y, z, *_ in TURRETS:
        for k, x in enumerate(xs):
            piece = name + "abc"[k]
            out.body(piece, "dmg", tube((x, y, z + 12), (x, y, z + 3), 2.6, 3, PLATE) + tube((x, y, z + 3), (x, y, z - 1), 2.6, 2.6, GUN)
                     + tube((x, y, z - 1), (x, y, z - 7), 3.1, 3.5, GUN, 8, BORE))
            if k != 1:
                out.band(piece, "dmg", lambda t: tube((x, y, z + 4), (x, y, z - .6), 3.5, 3.5, t))
    x, y, z = 6.1, 29.5, -51
    out.broken("barrel2c", "dmg", tube((x, y, z + 10), (x, y, z - .5), 3, 2.8, RUST, 6) + tube((x, y, z), (x + 2, y - 4.5, z - 8), 2.3, 2.1, RUST, 6))


def rate(out, spec):
    """A further barrel at each end of both turrets, with a big ammo box on the turret's side. Scrap: a loose, rusty box and feed."""
    for turret, name, xs, y, z, mid, half, back in TURRETS:
        for s in (-1, 1):
            x, X = mid + s * (half + 3), mid + s * (half + 3.4)
            out.body(turret, "rate", tube((x, y, back - 8), (x, y, z + 3), 2, 1.9, GUN, 8, BORE)
                     + wedge((X - 3.7, y - 2.2, back - 11), (X + 3.7, y + 8.4, back + 3), (TEAM[0], TEAM[0], TEAM[0], VENT[3]), .7, .7, 1.4, 1))
            out.band(turret, "rate", lambda t: wedge((X - 2.4, y + 8.3, back - 8), (X + 2.4, y + 9.2, back + 1), t) + tube((x, y, z + 8), (x, y, z + 5), 2.6, 2.6, t))
    out.broken("turret2", "rate", box((9.8, 27.4, -26), (15.8, 37, -14), (TEAM[0],) + RUST[1:], .85, .22) + tube((13, 30, -25), (15.5, 26.6, -38), 1.9, 1.7, RUST, 6))


def armour(out, spec):
    """Belts of plate along both sides, over the hull's edge and outside the strip of the player's colour."""
    for s in (-1, 1):
        for a, b in RUNS:
            a, b = np.array(a), np.array(b)
            at = lambda n: a + (b - a) * n
            out.body("base", "arm", slab(s, a, b, 1.2, 13.2, 3, 4, 1.8, PLATE) + slab(s, at(.08), at(.92), 13.1, 13.8, 2.4, 1.3, 1.1, TEAM))
            out.band("base", "arm", lambda t: slab(s, at(.39), at(.61), 1.8, 14.3, 2.8, 4.6, 2.4, t, 0))
    out.broken("base", "arm", box((24.6, 1.6, -14), (28.4, 13.4, 1), RUST, .9, .16) + box((24.8, 4, -1), (28.8, 15.4, 9), (TEAM[0],) + RUST[1:], .9, -.14))


def speed(out, spec):
    """Two raked funnels beside the rear tower, under its guns, and two jets at the stern. Scrap: one bent, rusty funnel."""
    for s in (-1, 1):
        p, q = np.array([s * 16.4, 12.2, 38.8]), np.array([s * 20, 34, 47.5])
        at = lambda n: p + (q - p) * n
        out.body("base", "spd", tube(p, at(.55), 4.6, 4.7, PLATE) + tube(at(.78), q, 4.9, 5.5, PLATE, 8, HEAT)
                 + wedge((s * 16.2 - 5.4, 12.2, 33.4), (s * 16.2 + 5.4, 17, 45.4), TEAM, .8, .8, 1.4, .9)
                 + tube((s * 6, 6, 63.5), (s * 6.4, 6.4, 72), 3.4, 4, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.5), at(.8), 5.5, 5.5, t))
    out.broken("base", "spd", tube((15.6, 12.2, 38), (17, 21, 40), 3.8, 3.5, RUST, 6) + tube((17, 20.4, 39.6), (22.6, 26.6, 44), 3, 2.8, RUST, 6))


def repair(out, spec):
    """A nano tank across the roof of the rear turret, in front of its two masts."""
    c, y, z, l = .9, 55, 49.6, 12.5
    out.body("turret1", "rep", wedge((c - 6.5, 51.3, z - 2.8), (c + 6.5, 53.4, z + 2.8), GUN, .6, .6)
             + tube((c - l, y, z), (c - l * .56, y, z), 2.8, 3.9, TEAM) + tube((c + l, y, z), (c + l * .56, y, z), 2.8, 3.9, TEAM)
             + tube((c - l * .56, y, z), (c + l * .56, y, z), 3.6, 3.6, NANO))
    out.band("turret1", "rep", lambda t: tube((c + l * .46, y, z), (c + l * .66, y, z), 4.2, 4.2, t) + tube((c - l * .46, y, z), (c - l * .66, y, z), 4.2, 4.2, t))


def crest(out, spec):
    """Legendary's fins, on the hull's shoulders between the front guns' reach and the funnels."""
    for s in (-1, 1):
        x = s * 22.4
        out.legendary("base", wedge((x - 1.4, 11.6, 23), (x + 1.4, 32, 34), stripe(LEGENDARY), .5, .5, 4.4, 1, 4.4))


SPEC["makers"] = {"dmg": damage, "rate": rate, "arm": armour, "spd": speed, "rep": repair}
SPEC["crest"] = crest
# both turrets turn right round and pitch as they aim
SPEC["moves"] = [{"turret1": (-15, 60, 0), "turret2": (-15, 60, 0)}, {"turret1": (0, -90, 0), "turret2": (0, 180, 0)},
                 {"turret1": (-25, 180, 0), "turret2": (0, 150, 0)}, {"turret1": (0, 20, 0), "turret2": (0, -140, 0)}]

# what the ship and its dark reflection cover in the original picture, in its 96 columns and rows; and the button's place in it
SHIP = [[(20, 46), (33, 35), (38, 31), (52, 32), (52, 31), (46, 30), (46, 26), (55, 18), (68, 18), (69, 32), (72, 42), (72, 56), (62, 74), (46, 83), (26, 86),
         (20, 80), (20, 68), (25, 52), (20, 50)], [(56, 16), (59, 16), (60, 20), (56, 20)], [(66, 20), (73, 16), (76, 16), (76, 19), (68, 24)]]
CROP = (.925, 12, 13.9)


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
            near = np.array([1 / (4 + abs(i - x)) ** 2 for i in starts])
            i = starts[r.choice(len(starts), p=near / near.sum())]
            for j in range(w):
                if x + j < n - e and hole[y, x + j]:
                    o[y, x + j] = p[y, i + j]
            x += w
    i = Image.fromarray(o)
    return i if n == size else i.resize((size, size), Image.LANCZOS)


PICTURE = dict(
    yaw=2.72, el=.4, far=160,
    scale=.597, foot=(33.2, 39), large=dict(scale=.43, foot=(32.6, 38.1)),
    scene=scene,
    shadow=((-24, 18), (-14, 20), (3, 16), (14, 7), (18, -5), (14, -8), (-10, 8)),
    light=(80, 1.25, 84),
    # the original's deck, front roof and stem are pale, and its near side dark, with its planks
    paint={"arm6c": "graynoise2", "arm02c": "arm01b", "arm02d": "arm02c", "graynoise5": "arm6a", "noise6a": "graynoise1"},
    hide=["flare1a", "flare1b", "flare1c", "flare2a", "flare2b", "flare2c"],
)


def adjust(mods, tier):
    """The tank on the roof would touch the button's upper edge, and the longer barrels its left one. The large picture has room."""
    if tier and "rep" in mods:
        return dict(scale=.572, foot=(33.8, 40.2))
    if tier and "dmg" in mods:
        return dict(scale=.58, foot=(33.8, 39.2))
    return {}
