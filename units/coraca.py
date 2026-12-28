"""Advanced Construction Aircraft: a flat hull with a grey roof, broad wing roots, and wings that stand up on the ground and swing out flat to fly.

Nothing of ours goes on the wings, and all of it keeps inside x 13.4, where they stand. Along the unit: emitters on the wing roots ahead, plates on
the front of the roof, the tank across its rear, and an engine on each wing root behind, clear of the tail. The nose, all there is of the player's
colour, stays clear. The roof's doors never open: its script doesn't move them.

The two pictures the game has are framed differently (the button is cut from the large one), so `scene` draws them whole, and the shared
drawing of the unit is put outside the frame.
"""
import numpy as np
from PIL import Image, ImageFilter

import parts
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, box, solid, stripe, tube, wedge

CAMO = ("corcam5d", "corcam5c", "corcam5c", "corve03b")  # as on its wings


def slab(s, near, far, z0, z1, lo, hi, chamfer, tx):
    """A roof plate on one side of the ridge: `near` and `far` its (distance from the middle, bottom, top)."""
    (a, ab, at), (b, bb, bt) = near, far
    v = [(s * a, ab, z0), (s * b, bb, z0), (s * b, bb, z1), (s * a, ab, z1), (s * (a + lo), at, z0 + chamfer),
         (s * (b - hi), bt, z0 + chamfer), (s * (b - hi), bt, z1 - chamfer), (s * (a + lo), at, z1 - chamfer)]
    return solid(v, parts._BOX, tx)


def armour(out, spec):
    """Two thick plates over the front of the roof, down over its edges to the wing roots."""
    for s in (-1, 1):
        out.body("base", "arm", slab(s, (.2, 8.6, 11.6), (7.8, 6.6, 10.4), -14.2, .4, .1, 2, 1.4, CAMO)
                 + slab(s, (3.5, 10.6, 11.3), (5.5, 10.2, 10.95), -12, -1.8, 0, 0, 0, TEAM))
        out.band("base", "arm", lambda t: slab(s, (.9, 11, 11.9), (2.9, 10.7, 11.6), -12.6, -1.2, 0, 0, 0, t))
        out.legendary("base", wedge((s * 4.5 - .9, 8.2, -8.5), (s * 4.5 + .9, 16, -3.5), stripe(LEGENDARY), .3, .3, 1.6, .6, 2.2))
    out.broken("base", "arm", box((.4, 8, -13), (8, 10, -1.5), RUST, .92, -.22) + box((2.2, 9.6, -9.5), (6.6, 11, -4), RUST, 1, -.3))


def speed(out, spec):
    """An engine on each wing root, behind. Scrap: one, rusty and hanging off."""
    y = 9.8
    for s in (-1, 1):
        x = s * 9.9
        out.body("base", "spd", wedge((x - 1.8, y - 4, 9), (x + 1.8, y + 3.8, 14.8), TEAM, .4, .4, .8, 1.4)
                 + tube((x, y, 8), (x, y, 3.6), 2.9, 3.3, GUN, 8, BORE) + tube((x, y, 10), (x, y, 14.6), 2.9, 2.9, GUN)
                 + tube((x, y, 14.6), (x, y, 15.8), 2.4, 2.4, HEAT) + tube((x, y, 15.8), (x, y, 19.8), 3.2, 2.5, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube((x, y, 6.6), (x, y, 9), 3.5, 3.5, t))
    out.broken("base", "spd", tube((9.4, 9.6, 3.6), (9.8, 9.2, 11.5), 3, 2.8, RUST, 6) + tube((9.8, 9.2, 11.5), (11, 7.4, 18), 2.1, 1.9, RUST, 6))


def repair(out, spec):
    """The nano tank, across the rear of the roof."""
    y, z, l = 11.9, 4.6, 5.9
    at = lambda a, b, r, q, tx: tube((a, y, z), (b, y, z), r, q, tx)
    out.body("base", "rep", wedge((-4.2, 8, z - 1.9), (4.2, 10.8, z + 1.9), GUN, .4, .4)
             + at(-l * .66, -l, 2.7, 2.1, TEAM) + at(l * .66, l, 2.7, 2.1, TEAM) + at(-l * .66, l * .66, 2.4, 2.4, NANO))
    out.band("base", "rep", lambda t: at(l * .56, l * .74, 2.9, 2.9, t) + at(-l * .56, -l * .74, 2.9, 2.9, t))


FLYING = {"wing1": (0, 0, -90), "wing2": (0, 0, 90)}  # its script swings them out so

SPEC = dict(
    guns=[], pads=[],
    emitters=[dict(at=(10, 8.6, -9.5), piece="base"), dict(at=(-10, 8.6, -9.5), piece="base")],
    leg=dict(at=(-10, 4, 10), piece="base"),
    mat=CAMO,
    size_of_parts=1.1,
    makers={"arm": armour, "spd": speed, "rep": repair},
    moves=[FLYING, {"wing1": (0, 0, -45), "wing2": (0, 0, 45)}],
)

# ---- the picture

SAME_SKY = ("corca", "armca", "corveng", "corshad", "armatlas", "armpnix", "armlance", "coraca", "armbrawl", "corape")
BUTTON = (9, 12, 78)   # the piece of the large picture that the button is: its left, top and size, of 96
YAW, EL, FAR = 2.572, .515, 3000
SCALE, FOOT = 1.663, (40.8, 58.7)       # in the 96 pixel picture
PAINT = {"32xlogos": "descamo1", "32xgouraud": "descamo1", "colorsdk": "descamo1", "corve02b": "descamo1"}  # the nose and tail are khaki there
TINT = {"noise3a": .8, "noise3b": .8, "arm4b": (.86, .76, .5), "descamo1": .72}  # the roof darker, the stripes more orange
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
    if size not in kept:  # the original's own pixels, but for where the unit is
        shared, small = type(unit).triangles.__globals__, size == 64
        o = (unit.button() if small else shared["pcx"](f"unitpics/{unit.name}.pcx")).convert("RGB")
        x, y, w = BUTTON if small else (0, 0, 96)
        k = o.width / w
        i = shared["view"].raster(unit.triangles((), 1, FLYING), YAW, SCALE * k, el=EL, far=FAR)
        there = Image.new("L", o.size)
        there.paste(255, (round((FOOT[0] - x) * k - i.info["foot"][0]), round((FOOT[1] - y) * k - i.info["foot"][1])), i.getchannel("A"))
        o.paste(kept["sky"].resize(o.size, Image.BILINEAR, box=(x, y, x + w, y + w)), (0, 0), there.filter(ImageFilter.MaxFilter(9)))
        kept[size] = o.resize((size, size), Image.BICUBIC)
    return kept[size].copy()


def scene(unit, size):
    mods, tier = now["roll"]
    shared = type(unit).triangles.__globals__
    view = shared["view"]
    x, y, w = BUTTON if size == 64 else (0, 0, 96)
    k = size / w
    scale, fx, fy = SCALE * k, (FOOT[0] - x) * k, (FOOT[1] - y) * k
    if tier != 1 and mods:
        scale, fy = scale * .93, fy + size * .01
    tex = shared["sprites"].tex
    shared["sprites"].tex = lambda name, team: tex(name, team) * np.array(TINT[name]) if name in TINT else tex(name, team)
    try:
        tris, own = unit.triangles(mods, tier, FLYING), {t[0].tobytes() for t in unit.triangles((), 1, FLYING)}
        khaki = PAINT.pop("colorsdk")  # the tail's only: our parts have the pictures' usual grey for the player's colour
        tris = [t if t[0].tobytes() in own else g for t, g in zip(tris, unit.triangles(mods, tier, FLYING))]
        PAINT["colorsdk"] = khaki
    finally:
        shared["sprites"].tex = tex
    i = view.raster(tris, YAW, scale, el=EL, far=FAR)
    a = np.array(i).astype(float)
    a[..., :3] = np.clip((a[..., :3] - 80) * 1.35 + 80, 0, 255)
    b, u = sky(unit, size), Image.fromarray(a.astype(np.uint8), "RGBA")
    b.paste(u, (round(fx - i.info["foot"][0]), round(fy - i.info["foot"][1])), u)
    return b


PICTURE = dict(yaw=YAW, el=EL, scale=.2, foot=(-500, -500), shadow=False, scene=scene, paint=PAINT)


def adjust(mods, tier):
    """Tells `scene` which roll it is drawing."""
    now["roll"] = (mods, tier)
    return {}
