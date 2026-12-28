"""Podger, the mine layer. Its roof doors (x -4 to 4, z -3 to 14) open inwards and a crane comes up 7 units and turns at y 24 and over, within 11
units of z 8, so nothing stands on the roof and what is beside it stays under 24. Its wheels spin, so everything goes on the hull."""
import numpy as np
from PIL import Image, ImageDraw

import make_files as m
import parts


def hold(out):
    """The hold's painted sides once more, a hair further out, on every rarity. The model has plain faces in the very same place, and our pictures
    would show those instead of its hazard stripes."""
    faces = []
    for tex, way, v in (("arm4b", (-.83, .55, 0), [(-4, 20.2, 14), (-4, 20.2, -3.4), (-9, 12.7, -2.4), (-9, 12.7, 17.5)]),
                        ("arm4d", (.83, .55, 0), [(9, 12.7, -2.4), (4, 20.2, -3.4), (4, 20.2, 14), (9, 12.7, 17.5)]),
                        ("juncam02", (0, .42, .9), [(4, 20.2, 14), (-4, 20.2, 14), (-9, 12.7, 17.5), (9, 12.7, 17.5)])):
        q = np.array(v, float) + np.array(way) * .06
        parts.ways[id(q)] = np.array(way)
        parts._keep.append(q)
        faces.append((q, tex))
    out._add("base", None, tuple(range(6)), faces)


def armour(out, spec):
    """The stock plates as mudguards over the front wheels, on brackets from the prow, at the Peewee's thickness."""
    hold(out)
    parts.armour(out, spec)
    out.broken("base", "arm", parts.box((8, 12.6, -20), (11.6, 16, -16), parts.RUST))
    for s in (1, -1):
        out.body("base", "arm", parts.box((min(s * 8, s * 11), 12.6, -21), (max(s * 8, s * 11), 15.6, -15), parts.GUN))


def tanks(out, spec):
    """A nano tank along each flank of the hold: one across the back would be hidden behind it."""
    for s in (1, -1):
        x, y, z0, z1 = s * 9.2, 17.4, 6.2, 17.6
        out.body("base", "rep", parts.box((min(s * 5.5, s * 10), 13, 7), (max(s * 5.5, s * 10), 16, 13), parts.GUN)
                 + parts.tube((x, y, z0), (x, y, z0 + 1.6), 2.2, 2.8, parts.NANO) + parts.tube((x, y, z1), (x, y, z1 - 1.6), 2, 3, parts.TEAM)
                 + parts.tube((x, y, z0 + 1.6), (x, y, z1 - 1.6), 2.8, 2.8, parts.NANO))
        out.band("base", "rep", lambda t: parts.tube((x, y, z0 + 1.5), (x, y, z0 + 3), 3.25, 3.25, t) + parts.tube((x, y, z1 - 3), (x, y, z1 - 1.5), 3.25, 3.25, t))


SPEC = dict(
    emitters=[dict(at=(8, 18, -6), r=2, piece="base"), dict(at=(-8, 18, -6), r=2, piece="base")],
    pads=[dict(at=(13.1, 16.1, -19.6), size=(5.6, 12.5), piece="base", drop=4.6), dict(at=(-13.1, 16.1, -19.6), size=(5.6, 12.5), piece="base", drop=4.6)],
    back=dict(half=8, low=12.7, high=21, z=16, piece="base"),
    leg=dict(at=(5, 11, -17), piece="base"),
    mat=("juncam02", "juncam04", "juncam04", "juncam04"),
    size_of_parts=1.3,
    makers={"arm": armour, "rep": tanks},
)

def ground(unit, size):
    """The original's ground without the unit. It fills the picture from side to side, so there are no clear columns: what it and its shadow
    cover is patched with small pieces of the ground above, below and beside it, and the rest stays as it was."""
    p = np.array(m.pcx("unitpics/armmlv.pcx") if size > m.SMALL else unit.button()).astype(float)
    n = p.shape[0]
    # what the unit and its shadow cover, in 64ths of each picture
    cover = ((2, 24), (25, 16), (43, 10), (64, 11), (64, 33), (56, 43), (50, 52), (39, 58), (26, 53), (9, 43), (2, 31)) if size <= m.SMALL else (
        (4, 24), (25, 16), (45, 12), (64, 14), (64, 35), (57, 42), (53, 50), (41, 57), (31, 54), (9, 42), (3, 32))
    mask = Image.new("L", (n, n))
    ImageDraw.Draw(mask).polygon([(x * n / 64, y * n / 64) for x, y in cover], fill=1)
    clear = np.array(mask) == 0
    clear[:, [0, 1, -2, -1]] = clear[[0, 1, -2, -1]] = False
    r, b = np.random.default_rng(4), 6
    spots = np.array([(y, x) for y in range(n - b) for x in range(n - b) if clear[y:y + b, x:x + b].all()])
    o, got = p.copy(), clear.copy()
    holes = np.argwhere(~got)
    for y, x in holes[r.permutation(len(holes))]:
        if got[y, x]:
            continue
        off = np.abs(spots[:, 0] - y) + .15 * np.abs(spots[:, 1] - x)
        t, l = spots[r.choice(len(spots), p=(w := np.exp(-off / 5)) / w.sum())]
        y0, x0 = min(max(0, y - b // 2), n - b), min(max(0, x - b // 2), n - b)
        free = ~got[y0:y0 + b, x0:x0 + b]
        o[y0:y0 + b, x0:x0 + b][free] = p[t:t + b, l:l + b][free]
        got[y0:y0 + b, x0:x0 + b] = True
    return Image.fromarray(o.astype(np.uint8)).resize((size, size), Image.LANCZOS)


PICTURE = dict(
    yaw=2.6, el=.58, far=60,
    scale=.94, foot=(37, 34), large_x=0,
    scene=ground, light=(40, .95, 40),
    shadow=((-14, 14), (4, -14), (22, -16), (24, -4), (14, 6), (6, 16)),
)


def adjust(mods, tier):
    return dict(scale=.8, foot=(38, 34.5)) if tier and "arm" in mods else {}
