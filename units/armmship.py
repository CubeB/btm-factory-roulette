"""Ranger: a missile ship. Its launcher swings right round on the tower, 28.7 above the water and up, so what stands on the hull stays lower.
The big rockets are in the hull behind the tower: the doors over them slide out across the deck at 10.5 above the water, and their launcher rises
and stands up between them, so nothing is put on the deck or the doors there."""
import numpy as np
from PIL import Image, ImageDraw

import parts
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

PLATE = ("graynoise1", "graynoise2", "graynoise2", "noise6d")
# the hull's edge to the left, a straight run a plate, front and rear, and how high the plate goes: the rear ones stay under the open doors
RUNS = [((13.6, -29.4), (19.1, -14.4), 11.9), ((21.8, -3.6), (21.8, 9.4), 11.9), ((21.8, 12.4), (21.8, 35.6), 10.3)]
MID = .5  # the launcher's middle

SPEC = dict(
    guns=[dict(at=(3.9, 31.2, -10), r=2.1, piece="launcher2", side=1), dict(at=(-2.9, 31.2, -10), r=2.1, piece="launcher2", side=-1)],
    pads=[], leg=dict(at=(21, 5, 0), piece="base"),
    back=dict(half=6, low=0, high=10, z=56, piece="base"),
    mat=("metal3b", "metal3a", "metal3d", "noise6d"),
    size_of_parts=1.25,
    moves=[{"launcher2": (0, 90, 0)}, {"launcher2": (-25, 200, 0)}, {"launcher2": (15, 0, 0)}, {"launcher2": (0, -60, 0), "launcher1": -90}],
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
    """Another missile tube at each end of the launcher, in a big box. Scrap: a loose, rusty one."""
    for s in (1, -1):
        x = MID + s * 11.2
        out.body("launcher2", "rate", wedge((x - 3.4, 28.6, -8.6), (x + 3.4, 35.4, 5), (TEAM[0], TEAM[0], TEAM[0], VENT[3]), .5, .5, .8, .8)
                 + tube((x, 31.4, -8), (x, 31.4, -14), 1.9, 1.9, GUN, 8, BORE))
        out.band("launcher2", "rate", lambda t: wedge((x - 2.3, 35.3, -6), (x + 2.3, 36, 2.6), t) + tube((x, 31.4, -10.4), (x, 31.4, -12.4), 2.4, 2.4, t))
    out.broken("launcher2", "rate", box((9, 27, -6), (14, 34, 3.4), (TEAM[0],) + RUST[1:], .85, -.26) + tube((11.4, 30.4, -5), (13.4, 27.4, -13), 1.5, 1.4, RUST, 6))


def armour(out, spec):
    """Belts of plate along the hull's sides. Scrap: two that don't line up."""
    for s in (1, -1):
        for a, b, top in RUNS:
            a, b = np.array(a), np.array(b)
            at = lambda n: a + (b - a) * n
            out.body("base", "arm", slab(s, a, b, 1.2, top - .4, 1.4, 2.6, 1.6, PLATE) + slab(s, at(.08), at(.92), top - .5, top, 1.2, 1.3, 1.2, TEAM))
            out.band("base", "arm", lambda t: slab(s, at(.4), at(.6), 1.6, top + .2, 1.5, 3, 2, t, 0))
    out.broken("base", "arm", slab(1, (21.8, -3), (21.8, 9), .8, 9.4, 1, 1.8, 2.2, RUST) + box((22, 3, 7), (24.6, 11.6, 18), (TEAM[0],) + RUST[1:], .9, -.16))


def speed(out, spec):
    """Two raked funnels beside the tower, under the launcher's sweep, and two jets at the stern. Scrap: one bent, rusty funnel."""
    for s in (1, -1):
        p, q = np.array([s * 11.4, 16.5, -5]), np.array([s * 14.2, 24.4, 1.2])
        at = lambda n: p + (q - p) * n
        out.body("base", "spd", tube(p, at(.5), 3, 3, GUN) + tube(at(.8), q, 3.1, 3.5, GUN, 8, HEAT)
                 + wedge((s * 11.4 - 2.8, 13.6, -8.6), (s * 11.4 + 2.8, 18, -.8), TEAM, .5, .5, .9, .5)
                 + tube((s * 4.8, 5, 55.6), (s * 5.2, 5.4, 62), 2.5, 3, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.45), at(.8), 3.6, 3.6, t))
    out.broken("base", "spd", tube((11.4, 14.6, -5.4), (11.6, 20.6, -4), 2.6, 2.4, RUST, 6) + tube((11.6, 20.2, -4.2), (16, 23, -.4), 2.1, 2, RUST, 6))


def repair(out, spec):
    """A nano tank across the roof ahead of the tower."""
    y, z, l = 18.9, -26, 7.6
    out.body("base", "rep", wedge((-4, 14.9, z - 2.4), (4, 17.4, z + 2.4), GUN, .4, .4) + tube((-l, y, z), (-l * .55, y, z), 2.2, 3.1, TEAM)
             + tube((l, y, z), (l * .55, y, z), 2.2, 3.1, TEAM) + tube((-l * .55, y, z), (l * .55, y, z), 2.9, 2.9, NANO))
    out.band("base", "rep", lambda t: tube((l * .44, y, z), (l * .64, y, z), 3.4, 3.4, t) + tube((-l * .44, y, z), (-l * .64, y, z), 3.4, 3.4, t))


def crest(out, spec):
    """Legendary's fins, on the deck beside the deck house, behind the funnels and ahead of the doors."""
    for s in (1, -1):
        x = s * 18
        out.legendary("base", wedge((x - 1, 10.2, 2.4), (x + 1, 22.4, 9.4), stripe(LEGENDARY), .35, .35, 2.6, .6, 2.6))


SPEC["makers"] = {"rate": rate, "arm": armour, "spd": speed, "rep": repair}
SPEC["crest"] = crest

# what the ship and its dark reflection cover in the original picture, in its 96 columns and rows; and the button's place in it
SHIP = [(12, 78), (13, 57), (28, 41), (36, 33), (36, 19), (62, 18), (62, 23), (57, 30), (76, 31), (84, 36), (84, 55), (70, 66), (50, 73), (24, 84), (15, 82)]
CROP = (.8525, 8.8, 7.04)


def scene(unit, size):
    """The original's bay with the ship taken out: each row of the hole is filled from what lies beside it, in short runs that keep the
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
            w = int(r.integers(2, 6))
            # short runs with only water in them, the nearer the likelier, an even way off so that the weave goes on; in the rows that the
            # ship nearly fills, from the next rows down too
            for more in range(0, 40, 2):
                rows = [k for k in (y - more, y + more) if e <= k < n - e]
                starts = [(k, i) for k in rows for i in range(e, n - e - w) if (i - x) % 2 == 0 and not hole[k, i:i + w].any()]
                if len(starts) >= 5:
                    break
            near = np.array([1 / (4 + abs(i - x)) ** 2 for k, i in starts])
            k, i = starts[r.choice(len(starts), p=near / near.sum())]
            for j in range(w):
                if x + j < n - e and hole[y, x + j]:
                    o[y, x + j] = p[k, i + j]
            x += w
    i = Image.fromarray(o)
    return i if n == size else i.resize((size, size), Image.LANCZOS)


PICTURE = dict(
    yaw=2.664, el=.3, far=135,               # close by: the bow is much nearer than the stern
    scale=.856, foot=(34.4, 39.4), large=dict(scale=.669, foot=(33.8, 36.3)),
    scene=scene,
    shadow=((-30, 17), (-24, 20), (8, 10), (28, -1), (28, -8), (0, 2)),
    light=(95, 1.45, 108),
    paint={"arm02c": "arm01b", "arm02d": "arm01b", "colordk2": "noise6d", "metal3c": "graynoise3", "armv02b": "graynoise3"},  # the originals' flank is a light grey, and the deck house's side black
    hide=["flare1", "flare2"],
)


def adjust(mods, tier):
    """The ship fills the button's width, so the plates on its sides need a little room."""
    return dict(scale=.83, foot=(33.8, 39.4)) if "arm" in mods else {}
