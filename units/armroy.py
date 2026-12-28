"""Crusader: a destroyer. Its twin gun swings right round on the tower at the stern, with the muzzles 24 (31 with the longer barrels) from the
tower's middle and 19 above the water, so whatever stands on the hull stays lower than that or out of their reach."""
import numpy as np
from PIL import Image, ImageDraw

import parts
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

PLATE = ("graynoise1", "graynoise2", "graynoise2", "noise6d")
# the hull's edge at the deck, to the left: along the straight runs that a plate each covers, from its front to its rear
RUNS = [((9.3, -21.6), (13, -12)), ((16, -2.6), (16, 11.6)), ((15.9, 14), (14.2, 27.6))]

SPEC = dict(
    # the near one first: Scrap's stub goes there, where the picture shows it
    guns=[dict(at=(-4.9, 22.6, 1.4), r=2.1, piece="barrel1", side=-1), dict(at=(5.2, 22.6, 1.4), r=2.1, piece="barrel2", side=1)],
    pads=[], leg=dict(at=(-16, 4, 0), piece="base"),
    back=dict(half=6, low=0, high=8, z=40.8, piece="base"),
    mat=("metal3b", "metal3a", "metal3d", "noise6d"),
    size_of_parts=1.2,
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
    """A second barrel outside each of the two, with a big ammo box. Scrap: a loose, rusty box."""
    for s, piece in ((-1, "barrel1"), (1, "barrel2")):
        x = s * 8.8
        out.body(piece, "rate", tube((x, 22.4, 8), (x, 22.4, -1.4), 1.5, 1.4, GUN, 8, BORE)
                 + wedge((x - 2.8, 19.7, 5.6), (x + 2.8, 27, 14.4), (TEAM[0], TEAM[0], TEAM[0], VENT[3]), .5, .5, .8, .8))
        out.band(piece, "rate", lambda t: wedge((x - 1.8, 26.9, 7.4), (x + 1.8, 27.5, 12.6), t) + tube((x, 22.4, 1.6), (x, 22.4, -.2), 1.8, 1.8, t))
    out.broken("barrel1", "rate", box((-10.6, 19.6, 5.6), (-6.4, 26, 12), (TEAM[0],) + RUST[1:], .85, -.22) + tube((-8.4, 22.4, 6), (-10, 20.4, -.6), 1.3, 1.2, RUST, 6))


def armour(out, spec):
    """Belts of plate along both sides, over the hull's edge and outside the strip of the player's colour."""
    for s in (-1, 1):
        for a, b in RUNS:
            a, b = np.array(a), np.array(b)
            at = lambda n: a + (b - a) * n
            out.body("base", "arm", slab(s, a, b, 1.2, 8.9, 1.6, 2.6, 1.1, PLATE) + slab(s, at(.1), at(.9), 8.8, 9.3, 1.3, .8, .7, TEAM))
            out.band("base", "arm", lambda t: slab(s, at(.4), at(.6), 1.6, 9.7, 1.5, 3, 1.5, t, 0))
    out.broken("base", "arm", box((-18.4, 1.6, -3), (-16, 9, 6), RUST, .9, -.16) + box((-18.6, 3.4, 4), (-16.2, 10.4, 10.5), (TEAM[0],) + RUST[1:], .9, .14))


def speed(out, spec):
    """Two raked funnels amidships, under the guns' sweep, and two jets at the stern. Scrap: one bent, rusty funnel."""
    for s in (-1, 1):
        p, q = np.array([s * 8.6, 10.6, -1]), np.array([s * 9.5, 17, 4.4])
        at = lambda n: p + (q - p) * n
        out.body("base", "spd", tube(p, at(.5), 2.8, 2.8, GUN) + tube(at(.8), q, 2.9, 3.1, GUN, 8, HEAT)
                 + wedge((s * 8.6 - 2.9, 10.6, -4.4), (s * 8.6 + 2.9, 13, 3.8), TEAM, .5, .5, .9, .5)
                 + tube((s * 4, 4.6, 40), (s * 4.4, 5, 45.5), 2.2, 2.6, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.45), at(.8), 3.3, 3.3, t))
    out.broken("base", "spd", tube((-8.8, 10.6, -4), (-9.2, 14.8, -2.8), 2.4, 2.2, RUST, 6) + tube((-9.2, 14.4, -3), (-12.4, 16.6, .4), 1.9, 1.8, RUST, 6))


def repair(out, spec):
    """A nano tank across the foredeck."""
    y, z, l = 14, -21, 6.4
    out.body("base", "rep", wedge((-3.6, 10.6, z - 2.2), (3.6, 12.8, z + 2.2), GUN, .4, .4) + tube((-l, y, z), (-l * .55, y, z), 2, 2.8, TEAM)
             + tube((l, y, z), (l * .55, y, z), 2, 2.8, TEAM) + tube((-l * .55, y, z), (l * .55, y, z), 2.6, 2.6, NANO))
    out.band("base", "rep", lambda t: tube((l * .44, y, z), (l * .64, y, z), 3.1, 3.1, t) + tube((-l * .44, y, z), (-l * .64, y, z), 3.1, 3.1, t))


def crest(out, spec):
    """Legendary's fins, on the hull's shoulders between two plates and just out of the guns' reach."""
    for s in (-1, 1):
        x = s * 14.1
        out.legendary("base", wedge((x - 1, 7.4, -11), (x + 1, 17.4, -4.4), stripe(LEGENDARY), .35, .35, 2.4, .6, 2.6))


SPEC["makers"] = {"rate": rate, "arm": armour, "spd": speed, "rep": repair}
SPEC["crest"] = crest

# what the ship and its dark reflection cover in the original picture, in its 96 columns and rows, a shape each; and the button's place in it
SHIP = [[(18, 40), (22, 30), (22, 18), (39, 18), (52, 28), (48, 32), (64, 32), (64, 42), (74, 52), (81, 62), (82, 84), (62, 80), (30, 68), (18, 55)],
        [(20, 9), (23, 9), (26, 30), (22, 30)], [(35, 9), (38, 9), (42, 30), (37, 30)]]
CROP = (.866, 10.1, 6.1)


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
    yaw=3.76, el=.36, far=185,
    scale=1.005, foot=(31.2, 45.8), large_x=1,
    scene=scene,
    shadow=((-24, -8), (-10, 4), (8, 11), (28, 14), (28, 18), (6, 16), (-12, 9), (-24, -2)),
    light=(110, 1.05, 104),                  # soft enough that the strip of the player's colour isn't burnt out
    hide=["flare1", "flare2", "flare3"],
)


def adjust(mods, tier):
    """Nothing reaches further out of the frame than the ship itself does."""
    return {}
