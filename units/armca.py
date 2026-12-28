"""Construction Aircraft: a lopsided hull (its middle is at x -4.2) with a black cab along its left side, and wings that slide out from under it.

Nothing of ours goes on the wings: they fold in under the hull on the ground, and a plate on them would go into it. The parts keep out of
each other's way along the hull: emitters on both flanks ahead, plates on the roof between them, engines on both flanks behind, and the tank
across the rear of the roof. The top of the tail and of the nose, the player's colour, stay clear.

The picture is drawn here whole, by `scene`, and the shared drawing of the unit is put outside the frame: that one can lean pieces, but not
slide the wings out.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import parts
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, box, solid, stripe, tube, wedge

MID = -4.2                                         # the hull's middle
FLANKS = ((-14.6, 6.2), (5.2, 8.9))                # beside the hull's right, and on top of the cab
CAMO = ("camob1", "camob1", "camob2", "noise6d")   # as on its wings


def slab(s, near, far, lo, hi, z0, z1, chamfer, tx):
    """A roof plate on one side of the ridge: `near` and `far` its (distance from the middle, bottom, top)."""
    (a, ab, at), (b, bb, bt) = near, far
    v = [(MID + s * a, ab, z0), (MID + s * b, bb, z0), (MID + s * b, bb, z1), (MID + s * a, ab, z1),
         (MID + s * (a + lo), at, z0 + chamfer), (MID + s * (b - hi), bt, z0 + chamfer), (MID + s * (b - hi), bt, z1 - chamfer), (MID + s * (a + lo), at, z1 - chamfer)]
    return solid(v, parts._BOX, tx)


def armour(out, spec):
    """Two thick plates over the roof, hanging over the hull's shoulders."""
    for s in (-1, 1):
        out.body("base", "arm", slab(s, (.4, 10.5, 13.9), (8.8, 5.6, 12.4), .2, 2.6, -14, 3.4, 1.4, CAMO)
                 + slab(s, (1.5, 13, 14.2), (5, 12.2, 13.3), 0, 0, -10.8, -3.4, 0, TEAM))
        out.band("base", "arm", lambda t: slab(s, (.8, 13, 14.4), (6.1, 11.8, 13), 0, 0, -2.2, .6, 0, t))
        out.legendary("base", wedge((MID + s * 5.6 - .6, 9.2, -12), (MID + s * 5.6 + .6, 19, -5.5), stripe(LEGENDARY), .2, .2, 3.4, .4, 3.4))
    out.broken("base", "arm", box((MID - 7.6, 9.8, -9), (MID - .6, 11.4, 2), RUST, .92, .3) + box((MID - 6, 11, -5), (MID - 1.6, 12.2, -.5), RUST, 1, .3))


def speed(out, spec):
    """An engine on each flank. Scrap: the right one, rusty and hanging."""
    for x, y in FLANKS:
        faces = wedge((x - 1.7, y - 2.5, 4), (x + 1.7, y + 3.2, 14), TEAM, .5, .5, 1.5, 2)
        faces += tube((x, y + .5, 7), (x, y + .5, 1), 2.7, 3.1, GUN, 8, BORE) + tube((x, y + .5, 9), (x, y + .5, 14), 2.7, 2.7, GUN)
        faces += tube((x, y + .5, 14), (x, y + .5, 15.4), 2.2, 2.2, HEAT) + tube((x, y + .5, 15.4), (x, y + .5, 19), 2.9, 2.3, GUN, 8, HEAT)
        out.body("base", "spd", faces)
        out.band("base", "spd", lambda t: tube((x, y + .5, 7), (x, y + .5, 9), 3.2, 3.2, t))
    x, y = FLANKS[0]
    out.broken("base", "spd", tube((x, y + .6, 2), (x - .8, y - .8, 9), 2.7, 2.5, RUST, 6) + tube((x - .8, y - .6, 9), (x - 2.2, y - 2.4, 14.5), 1.9, 1.7, RUST, 6))


def repair(out, spec):
    """The nano tank, across the rear of the roof."""
    y, z, l = 12.7, 6.7, 6.6
    at = lambda a, b, r, q, tx: tube((MID + a, y, z), (MID + b, y, z), r, q, tx)
    out.body("base", "rep", wedge((MID - 4.6, 9.2, z - 2), (MID + 4.6, 11.6, z + 2), GUN, .4, .4)
             + at(-l, -l * .55, 1.9, 2.6, TEAM) + at(l, l * .55, 1.9, 2.6, TEAM) + at(-l * .55, l * .55, 2.3, 2.3, NANO))
    out.band("base", "rep", lambda t: at(l * .45, l * .62, 2.8, 2.8, t) + at(-l * .45, -l * .62, 2.8, 2.8, t))


SPEC = dict(
    guns=[], pads=[],
    emitters=[dict(at=(*FLANKS[0], -16), piece="base"), dict(at=(*FLANKS[1], -16), piece="base")],
    leg=dict(at=(-4, 4, 12), piece="base"),
    mat=CAMO,
    size_of_parts=1.2,
    makers={"arm": armour, "spd": speed, "rep": repair},
)

# ---- the picture

OUTLINE = [(11, 32), (24, 36), (37, 21), (44, 22), (44, 40), (57, 44), (68, 42), (80, 47), (80, 58), (86, 68), (80, 76), (70, 74), (25, 74), (15, 67), (27, 57), (22, 43), (11, 37)]
OUT = {"wing1": (11.25, 0, 0), "wing2": (-14.6, 0, 0)}   # how far its script slides the wings
PAINT = {"32xlogos": "camob1", "noise6d": "noise3a"}      # in the original picture the player's colour is camouflage, and the roof is pale
now = {}


def sky(unit, size):
    """The original picture's sky: the unit is cut out and the clouds round it are drawn together, with their grain put back."""
    p = np.array(type(unit).triangles.__globals__["pcx"](f"unitpics/{unit.name}.pcx").convert("RGB")).astype(float)
    hole = Image.new("L", (96, 96))
    ImageDraw.Draw(hole).polygon(OUTLINE, fill=255)
    hole = np.array(hole.filter(ImageFilter.MaxFilter(3))) > 0
    q = np.where(hole[..., None], p[~hole].mean(0), p)
    for _ in range(1500):
        r = np.pad(q, ((1, 1), (1, 1), (0, 0)), "edge")
        q = np.where(hole[..., None], (r[:-2, 1:-1] + r[2:, 1:-1] + r[1:-1, :-2] + r[1:-1, 2:]) / 4, p)
    soft = np.array(Image.fromarray(p.astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.5))).astype(float)
    grain = (p - soft)[1:19, 1:95]
    grain = np.concatenate([grain, grain[::-1]] * 3)[:96][:, np.abs((np.arange(96) + 20) % 186 - 93)]
    q = np.where(hole[..., None], q + grain, p)
    i = Image.fromarray(np.clip(q, 0, 255).astype(np.uint8))
    return i.resize((size, size), Image.LANCZOS if size < 96 else Image.BICUBIC)


def scene(unit, size):
    mods, tier = now["roll"]
    shared = type(unit).triangles.__globals__
    serve, grey, view = shared["sprites"].serve, shared["GREY"], shared["view"]
    k, fx, fy = (1.2, 37.6, 41) if size == 64 else (1.4 * size / 96, 53 * size / 96, 59.9 * size / 96)
    if tier and mods:
        k, fx, fy = k * .95, fx - size * .004, fy + size * .012
    model, usual = serve.model, dict(grey)

    def flying(blob):
        pieces = model(blob)
        for p in pieces:
            if p["name"] in OUT:
                p["at"] = [a + b for a, b in zip(p["at"], OUT[p["name"]])]
        return pieces
    serve.model = flying
    grey.update(PAINT)
    try:
        tris = unit.triangles(mods, tier)
    finally:
        serve.model = model
        grey.clear()
        grey.update(usual)
    i = view.raster(tris, 3.85, k, el=.5)
    a = np.array(i).astype(float)
    a[..., :3] = np.clip((a[..., :3] - 80) * 1.3 + 84, 0, 255)
    b, u = sky(unit, size), Image.fromarray(a.astype(np.uint8), "RGBA")
    b.paste(u, (round(fx - i.info["foot"][0]), round(fy - i.info["foot"][1])), u)
    return b


PICTURE = dict(yaw=3.85, el=.5, scale=.2, foot=(-500, -500), shadow=False, scene=scene)


def adjust(mods, tier):
    """Tells `scene` which roll it is drawing."""
    now["roll"] = (mods, tier)
    return {}
