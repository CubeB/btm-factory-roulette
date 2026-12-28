"""Advanced Construction Aircraft: a hull with a low roof and sloping flanks, and wings that slide 14 units out from under it to fly.

Nothing of ours goes on the wings: on the ground they are folded inside the hull, and in the air they pass out at its bottom edge, so
everything stays above y 2. Along the hull: emitters on both flanks ahead, plates on the roof between them, the tank across the rear of the
roof, and an engine on each flank behind. The top of the tail, all it has of the player's colour, stays clear.

The two pictures the game has are framed differently (the button is cut from the large one), so `scene` draws them whole with the wings out,
which a stance can't do, and the shared drawing of the unit is put outside the frame.
"""
import numpy as np
from PIL import Image, ImageFilter

import parts
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, box, solid, stripe, tube, wedge

CAMO = ("camob1", "camob1", "camob2", "noise6d")


def slab(s, near, far, z0, z1, lo, hi, chamfer, tx):
    """A roof plate on one side of the ridge: `near` and `far` its (distance from the middle, bottom, top)."""
    (a, ab, at), (b, bb, bt) = near, far
    v = [(s * a, ab, z0), (s * b, bb, z0), (s * b, bb, z1), (s * a, ab, z1), (s * (a + lo), at, z0 + chamfer),
         (s * (b - hi), bt, z0 + chamfer), (s * (b - hi), bt, z1 - chamfer), (s * (a + lo), at, z1 - chamfer)]
    return solid(v, parts._BOX, tx)


def armour(out, spec):
    """Two thick plates over the front of the roof, down over its shoulders."""
    for s in (-1, 1):
        out.body("base", "arm", slab(s, (.3, 8.9, 12.4), (7.4, 4.4, 10.2), -14.8, .4, .1, 2.1, 1.4, CAMO)
                 + slab(s, (3.2, 11, 11.75), (5, 10.2, 10.95), -12.4, -2, 0, 0, 0, TEAM))
        out.band("base", "arm", lambda t: slab(s, (.9, 11.8, 12.6), (2.6, 11.2, 12), -13, -1.4, 0, 0, 0, t))
        out.legendary("base", wedge((s * 3.9 - .8, 7.4, -9.6), (s * 3.9 + .8, 17.4, -4.4), stripe(LEGENDARY), .3, .3, 1.8, .6, 2.6))
    out.broken("base", "arm", slab(-1, (.4, 9, 10.6), (6.6, 5.4, 7.8), -12.6, -1.6, .2, .4, .5, RUST) + slab(-1, (1.8, 9, 11.4), (5.4, 7, 9.7), -9.4, -4.6, .2, .3, .3, RUST))


def speed(out, spec):
    """An engine on a pylon at each flank. Scrap: one, rusty and hanging off."""
    y = 7.4
    for s in (-1, 1):
        x = s * 9.8
        lo, hi = sorted((s * 5, s * 9.4))
        out.body("base", "spd", box((lo, 4.6, 4.6), (hi, 7, 11), GUN) + wedge((x - 1.7, y + 1.5, 4), (x + 1.7, y + 3.6, 12), TEAM, .4, .4, 1.4, 1.8)
                 + tube((x, y, 5.4), (x, y, 1.2), 2.8, 3.2, GUN, 8, BORE) + tube((x, y, 7.6), (x, y, 12.6), 2.8, 2.8, GUN)
                 + tube((x, y, 12.6), (x, y, 13.8), 2.3, 2.3, HEAT) + tube((x, y, 13.8), (x, y, 17.6), 3.1, 2.4, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube((x, y, 5.4), (x, y, 7.6), 3.3, 3.3, t))
    out.broken("base", "spd", tube((-8.4, 6.6, 1.6), (-9.2, 5.8, 8.4), 2.6, 2.4, RUST, 6) + tube((-9.2, 5.8, 8.4), (-11, 4.2, 13.4), 1.9, 1.7, RUST, 6))


def repair(out, spec):
    """The nano tank, across the rear of the roof."""
    y, z, l = 12.1, 6.6, 5.9
    at = lambda a, b, r, q, tx: tube((a, y, z), (b, y, z), r, q, tx)
    out.body("base", "rep", wedge((-3.8, 7.4, z - 2), (3.8, 11, z + 2), GUN, .4, .4)
             + at(-l * .62, -l, 2.7, 2, TEAM) + at(l * .62, l, 2.7, 2, TEAM) + at(-l * .62, l * .62, 2.4, 2.4, NANO))
    out.band("base", "rep", lambda t: at(l * .52, l * .72, 2.9, 2.9, t) + at(-l * .52, -l * .72, 2.9, 2.9, t))


SPEC = dict(
    guns=[], pads=[],
    emitters=[dict(at=(-8.6, 4.9, -16.4), piece="base"), dict(at=(8.6, 4.9, -16.4), piece="base")],
    leg=dict(at=(-7, 4, 10), piece="base"),
    mat=CAMO,
    size_of_parts=1.1,
    makers={"arm": armour, "spd": speed, "rep": repair},
)

# ---- the picture

SAME_SKY = ("corfink", "cortitan", "corvamp")
BUTTON = (12, 15, 74)   # the piece of the large picture that the button is: its left, top and size, of 96
YAW, EL, FAR = 3.03, .45, 900
SCALE, FOOT = 1.45, (48.4, 57.4)        # in the 96 pixel picture
OUT = {"wing1": -14., "wing2": 14.12}   # how far its script slides the wings
PAINT = {"32xlogos": "camob1", "metal3d": "graynoise4"}
TINT = {"noise3a": .63, "juncam01": .74, "juncam02": 2.3, "juncam03": 1.2, "juncam04": 2.3}  # its paint is duller there, and its nose and fins paler
now = {"roll": ((), 1)}
kept = {}


def drawn(unit, mods, tier, size):
    """The unit in the air on a clear picture of that size."""
    shared = type(unit).triangles.__globals__
    serve, grey, view = shared["sprites"].serve, shared["GREY"], shared["view"]
    x, y, w = BUTTON if size == 64 else (0, 0, 96)
    k = size / w
    scale, fx, fy = SCALE * k, (FOOT[0] - x) * k, (FOOT[1] - y) * k
    if tier != 1 and mods:
        scale *= .95
    model, usual, tex = serve.model, dict(grey), shared["sprites"].tex

    def flying(blob):
        pieces = model(blob)
        for p in pieces:
            p["f"] = [f for f in p["f"] if f["t"] != "bluenoise2"]  # the hull has a second skin in the same place, which would show through
            if p["name"] in OUT:
                p["at"] = [p["at"][0] + OUT[p["name"]], *p["at"][1:]]
        return pieces
    serve.model = flying
    shared["sprites"].tex = lambda name, team: tex(name, team) * TINT[name.lower()] if name.lower() in TINT else tex(name, team)
    grey.update(PAINT)
    try:
        tris = unit.triangles(mods, tier)
    finally:
        serve.model = model
        shared["sprites"].tex = tex
        grey.clear()
        grey.update(usual)
    i = view.raster(tris, YAW, scale, el=EL, far=FAR)
    a = np.array(i).astype(float)
    a[..., :3] = np.clip((a[..., :3] - 80) * 1.35 + 80, 0, 255)
    o = Image.new("RGBA", (size, size))
    o.paste(Image.fromarray(a.astype(np.uint8), "RGBA"), (round(fx - i.info["foot"][0]), round(fy - i.info["foot"][1])))
    return o


def sky(unit, size):
    """The original's sky without the unit. Three other pictures share it: where they agree on what is behind the unit that is used, and the
    clouds round the rest are drawn together."""
    if "sky" not in kept:
        pcx = type(unit).triangles.__globals__["pcx"]
        read = lambda n: np.array(pcx(f"unitpics/{n}.pcx").convert("RGB")).astype(int)
        p, s = read(unit.name), np.array([read(n) for n in SAME_SKY])
        behind = np.array(drawn(unit, (), 1, 96).getchannel("A").filter(ImageFilter.MaxFilter(5))) > 0
        near = np.array(Image.fromarray(behind).convert("L").filter(ImageFilter.MaxFilter(9))) > 0
        edge = Image.fromarray(near & (p.max(2) < 170)).convert("L").filter(ImageFilter.MaxFilter(3))  # what is left of its edges
        hole = behind | (np.array(edge) > 0)
        for a, b in ((0, 1), (0, 2), (1, 2)):
            same = (s[a] == s[b]).all(2) & hole & (s[a][..., 2] > 190) & (s[a][..., 2] >= s[a][..., 0])
            p[same] = s[a][same]
            hole = hole & ~same
        q = np.where(hole[..., None], p[~hole].mean(0), p)
        for _ in range(1500):
            e = np.pad(q, ((1, 1), (1, 1), (0, 0)), "edge")
            q = np.where(hole[..., None], (e[:-2, 1:-1] + e[2:, 1:-1] + e[1:-1, :-2] + e[1:-1, 2:]) / 4, p)
        soft = np.array(Image.fromarray(p.astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(float)
        grain = (p - soft)[1:21, 1:95]  # the dither of the open sky at the top
        grain = np.concatenate([grain, grain[::-1]] * 3)[:96][:, np.abs((np.arange(96) + 20) % 186 - 93)]
        q = np.where(hole[..., None], q + grain, p)
        kept["sky"] = Image.fromarray(np.clip(q, 0, 255).astype(np.uint8))
    if size == 64:
        x, y, w = BUTTON
        return kept["sky"].resize((64, 64), Image.NEAREST, box=(x, y, x + w, y + w))
    return kept["sky"].resize((size, size), Image.BICUBIC)


def scene(unit, size):
    b, u = sky(unit, size), drawn(unit, *now["roll"], size)
    b.paste(u, (0, 0), u)
    return b


PICTURE = dict(yaw=YAW, el=EL, scale=.2, foot=(-500, -500), shadow=False, scene=scene)


def adjust(mods, tier):
    """Tells `scene` which roll it is drawing."""
    now["roll"] = (mods, tier)
    return {}
