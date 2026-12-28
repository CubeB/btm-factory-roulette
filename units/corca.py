"""Construction Aircraft: a flat hull with a pale roof between two engine boxes, and wings that stand up on the ground and swing out flat to fly.

Nothing of ours goes on the wings, and all of it keeps inside x 12.6, where they stand. Along the unit: emitters on the wing roots ahead,
plates on the front of the roof, the tank across its rear, and an engine on each side of the tail. The nose and the tail, the player's
colour, stay clear. The roof's doors never open: its script doesn't move them.

The two pictures the game has are framed differently (the button is cut from the large one), so `scene` draws them whole, and the shared
drawing of the unit is put outside the frame.
"""
import numpy as np
from PIL import Image, ImageFilter

import parts
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, box, solid, stripe, tube, wedge

CAMO = ("corcam6b", "corcam5c", "corcam5c", "corve03b")  # as on its wings


def slab(s, near, far, z0, z1, lo, hi, chamfer, tx):
    """A roof plate on one side of the ridge: `near` and `far` its (distance from the middle, bottom, top)."""
    (a, ab, at), (b, bb, bt) = near, far
    v = [(s * a, ab, z0), (s * b, bb, z0), (s * b, bb, z1), (s * a, ab, z1), (s * (a + lo), at, z0 + chamfer),
         (s * (b - hi), bt, z0 + chamfer), (s * (b - hi), bt, z1 - chamfer), (s * (a + lo), at, z1 - chamfer)]
    return solid(v, parts._BOX, tx)


def armour(out, spec):
    """Two thick plates over the front of the roof, down over its shoulders to the engine boxes."""
    for s in (-1, 1):
        out.body("base", "arm", slab(s, (.3, 9.4, 12.3), (7.5, 5.8, 10.8), -11.6, 1.2, .1, 2, 1.3, CAMO)
                 + slab(s, (3.3, 11.4, 11.95), (5.2, 10.8, 11.55), -9.6, -.8, 0, 0, 0, TEAM))
        out.band("base", "arm", lambda t: slab(s, (1, 11.8, 12.5), (2.7, 11.4, 12.15), -10.2, -.2, 0, 0, 0, t))
        out.legendary("base", wedge((s * 3.8 - .8, 8.8, -7.4), (s * 3.8 + .8, 16.6, -2.8), stripe(LEGENDARY), .3, .3, 1.6, .6, 2.2))
    out.broken("base", "arm", box((-7.6, 8.8, -9.8), (-.6, 10.6, -.6), RUST, .92, .2) + box((-5.6, 10.2, -7.4), (-1.6, 11.6, -3), RUST, 1, .2))


def speed(out, spec):
    """An engine on each side of the tail. Scrap: one, rusty and hanging off."""
    y = 11.2
    for s in (-1, 1):
        x = s * 5.1
        out.body("base", "spd", wedge((x - 1.7, y - 3.2, 10), (x + 1.7, y + 3.5, 17.5), TEAM, .4, .4, 1.2, 1.6)
                 + tube((x, y, 12), (x, y, 7.8), 2.9, 3.3, GUN, 8, BORE) + tube((x, y, 14), (x, y, 18.4), 2.9, 2.9, GUN)
                 + tube((x, y, 18.4), (x, y, 19.6), 2.4, 2.4, HEAT) + tube((x, y, 19.6), (x, y, 23.4), 3.2, 2.5, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube((x, y, 12), (x, y, 14.2), 3.4, 3.4, t))
    out.broken("base", "spd", tube((-4.8, 10.2, 9), (-5.8, 9.4, 15.5), 2.6, 2.4, RUST, 6) + tube((-5.8, 9.4, 15.5), (-7.6, 7.6, 20.5), 1.9, 1.7, RUST, 6))


def repair(out, spec):
    """The nano tank, across the rear of the roof."""
    y, z, l = 12.1, 4.5, 6.2
    at = lambda a, b, r, q, tx: tube((a, y, z), (b, y, z), r, q, tx)
    out.body("base", "rep", wedge((-4.2, 8.8, z - 1.9), (4.2, 11, z + 1.9), GUN, .4, .4)
             + at(-l * .66, -l, 2.6, 2, TEAM) + at(l * .66, l, 2.6, 2, TEAM) + at(-l * .66, l * .66, 2.3, 2.3, NANO))
    out.band("base", "rep", lambda t: at(l * .56, l * .74, 2.8, 2.8, t) + at(-l * .56, -l * .74, 2.8, 2.8, t))


SPEC = dict(
    guns=[], pads=[],
    emitters=[dict(at=(-10.1, 6.5, -11), piece="base"), dict(at=(10.1, 6.5, -11), piece="base")],
    leg=dict(at=(-10, 4, 10), piece="base"),
    mat=CAMO,
    size_of_parts=1.1,
    makers={"arm": armour, "spd": speed, "rep": repair},
)

# ---- the picture

SAME_SKY = ("corca", "armca", "corveng", "corshad", "armatlas", "armpnix", "armlance", "coraca", "armbrawl", "corape")
BUTTON = (9, 9, 78)   # the piece of the large picture that the button is: its left, top and size, of 96
YAW, EL, FAR = 3.933, .66, 65
SCALE, FOOT = 1.351, (51.5, 57.4)       # in the 96 pixel picture
PAINT = {"32xlogos": "graynoise3", "32xgouraud": "graynoise3", "metal3c": "graynoise2"}  # its nose is darker there, and its engine boxes paler
TINT = {"noise3a": .77, "arm4b": (.93, .75, .5)}  # and its roof greyer, its stripes more orange
now = {"roll": ((), 1)}
kept = {}


def sky(unit, size):
    """The sky without a unit: ten of the game's pictures share it. Where fewer than three of them agree there is always an aircraft in the
    way, and the clouds round it are drawn together: that is behind this one's hull."""
    if "sky" not in kept:
        pcx = type(unit).triangles.__globals__["pcx"]
        s = np.array([np.array(pcx(f"unitpics/{n}.pcx").convert("RGB")) for n in SAME_SKY])
        key = s.astype(int) @ (65536, 256, 1)
        votes = (key[:, None] == key[None]).sum(1)
        p = np.take_along_axis(s, votes.argmax(0)[None, ..., None], 0)[0].astype(float)
        hole = Image.fromarray(((votes.max(0) < 3) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
        hole = (np.array(hole) > 0)[..., None]
        q = np.where(hole, p[~hole[..., 0]].mean(0), p)
        for _ in range(1500):
            e = np.pad(q, ((1, 1), (1, 1), (0, 0)), "edge")
            q = np.where(hole, (e[:-2, 1:-1] + e[2:, 1:-1] + e[1:-1, :-2] + e[1:-1, 2:]) / 4, p)
        kept["sky"] = Image.fromarray(q.astype(np.uint8))
    if size == 64:
        x, y, w = BUTTON
        return kept["sky"].resize((64, 64), Image.BILINEAR, box=(x, y, x + w, y + w))
    return kept["sky"].resize((size, size), Image.BICUBIC)


def scene(unit, size):
    mods, tier = now["roll"]
    shared = type(unit).triangles.__globals__
    grey, view = shared["GREY"], shared["view"]
    x, y, w = BUTTON if size == 64 else (0, 0, 96)
    k = size / w
    scale, fx, fy = SCALE * k, (FOOT[0] - x) * k, (FOOT[1] - y) * k
    if tier != 1 and mods:
        scale, fy = scale * .93, fy + size * .01
    usual, tex = dict(grey), shared["sprites"].tex
    grey.update(PAINT)
    shared["sprites"].tex = lambda name, team: tex(name, team) * np.array(TINT[name]) if name in TINT else tex(name, team)
    try:
        tris = unit.triangles(mods, tier)
    finally:
        shared["sprites"].tex = tex
        grey.clear()
        grey.update(usual)
    i = view.raster(tris, YAW, scale, el=EL, far=FAR)
    a = np.array(i).astype(float)
    a[..., :3] = np.clip((a[..., :3] - 80) * 1.35 + 80, 0, 255)
    b, u = sky(unit, size), Image.fromarray(a.astype(np.uint8), "RGBA")
    b.paste(u, (round(fx - i.info["foot"][0]), round(fy - i.info["foot"][1])), u)
    return b


PICTURE = dict(yaw=YAW, el=EL, scale=.2, foot=(-500, -500), shadow=False, scene=scene)


def adjust(mods, tier):
    """Tells `scene` which roll it is drawing."""
    now["roll"] = (mods, tier)
    return {}
