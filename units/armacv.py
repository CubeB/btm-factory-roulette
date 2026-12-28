"""Arm Advanced Construction Vehicle. Its roof is two doors that fold down into the walls, and the nano arm comes up between them and swings
round above: nothing may stand on the roof. All of its parts are on the hull: emitters on the front of the tracks, plates on the flanks, tanks
on the rear of the tracks, exhausts behind."""
import struct

import numpy as np
from PIL import Image, ImageDraw

import parts
from parts import GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

SIDES = (-1, 1)   # its right first: the near one in the picture
MID = -.27        # the hull is a little off the model's middle
MAT = ("camod01", "camod02", "camod01", "camod02")
FOOT, HEAD = np.array([16.65, 11.5]), np.array([6.85, 19.0])  # a flank's lower and upper edges, x and y
OUT = np.array([7.5, 9.8]) / 12.34                            # the way it looks


def slab(s, lo, hi, low, high, under, over, tx, slope=0.):
    """A plate lying on the flank of side s, from `lo` to `hi` of the way up it. `low` and `high` are the z of the ends of its lower and upper
    edges, as the flank is wider at the top. It goes from `under` to `over` off the flank, its outer face smaller by `slope`."""
    v = []
    up = (HEAD - FOOT) / 12.34
    for off, g in ((under, 0), (over, slope)):
        a, b = FOOT + (HEAD - FOOT) * lo + OUT * off + up * g, FOOT + (HEAD - FOOT) * hi + OUT * off - up * g
        v += [(MID + s * a[0], a[1], low[0] + g), (MID + s * a[0], a[1], low[1] - g), (MID + s * b[0], b[1], high[1] - g), (MID + s * b[0], b[1], high[0] + g)]
    return solid(v, parts._BOX, tx)


def armour(out, spec):
    """A thick sloped plate on each flank, and a skirt from it down over the track. Scrap: two loose sheets."""
    for s in SIDES:
        skirt = lambda y0, y1, z0, z1, a, b, tx, l=0., f=0.: wedge((min(MID + s * a, MID + s * b), y0, z0), (max(MID + s * a, MID + s * b), y1, z1), tx, l if s < 0 else 0, l if s > 0 else 0, f, f)
        out.body("base", "arm", slab(s, -.04, .96, (-6, 2.2), (-11.4, 2.2), -.4, 2.7, MAT, 1.2) + skirt(4, 11.6, -7.6, 3, 16.3, 18.9, MAT, .7, .9)
                 + slab(s, .2, .8, (-2.4, .9), (-4.6, .9), 2.6, 3.1, TEAM, .2))
        out.band("base", "arm", lambda t: slab(s, .06, .87, (-5.4, -3), (-7.8, -5.4), 2.6, 3.4, t, .2) + skirt(3.7, 11.7, -5.4, -3, 16.3, 19.4, t, .7))
        x = MID + s * 9.2
        out.legendary("base", solid([(x - .9, 15.6, -9.5), (x + .9, 15.6, -9.5), (x + .9, 15.6, -1), (x - .9, 15.6, -1), (x + s * 3.4 - .6, 31, -1.5),
                                     (x + s * 3.4 + .6, 31, -1.5), (x + s * 3.4 + .6, 31, 2), (x + s * 3.4 - .6, 31, 2)], parts._BOX, stripe(LEGENDARY)))
    out.broken("base", "arm", slab(-1, .1, .9, (-5, 5), (-9, 1), -.3, 1.2, RUST, .3) + slab(-1, .3, .75, (-2, 9), (-2, 9), 1.1, 2.1, RUST, .3))


def repair(out, spec):
    """A nano tank along the rear of each flank, on a saddle that stands on the track."""
    for s in SIDES:
        x, y = MID + s * 13.4, 16.2
        at = lambda a, b, r, q, t: tube((x, y, a), (x, y, b), r, q, t)
        out.body("base", "rep", at(7.2, 15, 3.4, 3.4, NANO) + at(5.8, 3.8, 3.8, 2.8, TEAM) + at(16.4, 18.4, 3.8, 2.8, TEAM) + box((x - 2.2, 8.8, 9), (x + 2.2, 14, 15), GUN))
        out.band("base", "rep", lambda t: at(5.8, 7.2, 4, 4, t) + at(15, 16.4, 4, 4, t))


def speed(out, spec):
    """Two tall exhausts behind, on either side of the hull's tail. Scrap: planks over a track."""
    faces, pipes = [], []
    for s in SIDES:
        p, q = np.array([MID + s * 6, 11, 22.2]), np.array([MID + s * 7.6, 35, 25.4])
        at = lambda k: p + (q - p) * k
        faces += tube(at(0), at(.7), 2.5, 2.7, GUN) + tube(at(.81), q, 2.9, 3.3, GUN, 8, HEAT)
        pipes.append((at(.7), at(.81)))
    out.body("base", "spd", faces)
    out.band("base", "spd", lambda t: sum((tube(a, b, 3.3, 3.3, t) for a, b in pipes), []))
    x = MID - 17.6
    out.broken("base", "spd", box((x - 1, 4, -9), (x + 1, 7, 8), RUST) + box((x - 1.6, 1, -4.6), (x + 1, 10.6, -.8), RUST))


def building(out, spec):
    """A nano emitter on the front of each track. Scrap: one bent."""
    for s in SIDES:
        x, y = MID + s * 13.2, 12.6
        at = lambda a, b, r, q, t: tube((x, y, a), (x, y, b), r, q, t)
        out.body("base", "bld", wedge((x - 3, 8.8, -15), (x + 3, 16, -7), TEAM, .7, .7, .9, 0) + at(-14, -16.8, 2.2, 2.2, GUN) + at(-18.4, -24, 3, 1.6, NANO))
        out.band("base", "bld", lambda t: at(-16.8, -18.4, 3.4, 3.4, t))
    x, y = MID - 13.2, 12
    out.broken("base", "bld", tube((x, y, -7), (x, y - .4, -16), 2.9, 2.6, RUST, 6) + tube((x, y - .4, -15.4), (x - 2.4, y - 5, -22), 1.9, 1.7, RUST, 6))


OPEN = {"door1": (0, 0, 65.7), "door2": (0, 0, -65.2), "arm": 85.9, "nano": -69.7}
SPEC = dict(
    mat=MAT,
    makers=dict(arm=armour, rep=repair, spd=speed, bld=building),
    moves=[OPEN, {**OPEN, "turret": (0, 90, 0)}, {**OPEN, "turret": (0, 180, 0)}],
)


def turned(name, new, flip):
    """Puts a quarter-turned copy of one of the game's textures beside the others, for the pictures only: the original picture shows the
    insides of the roof and walls, whose joints run across the hull."""
    import serve
    import sprites
    data, frames = sprites.lib.tex[name]
    w, h, px = serve.pixels(data, frames[0])
    px = np.frombuffer(px, np.uint8).reshape(h, w).T
    px = px[::-1] if flip else px
    sprites.lib.tex[new] = struct.pack("<HHhhBBHII", h, w, 0, 0, 9, 0, 0, 0, 24).ljust(24, b"\0") + px.tobytes(), [0]


turned("noise3a", "armacv roof", True)
turned("noise3b", "armacv wall", True)

# where the unit is in the game's own pictures, in their pixels
COVERED = {64: [(0, 38), (0, 28), (7, 26), (8, 18), (7, 12), (13, 5), (20, 5), (56, 15), (57, 22), (63, 38), (63, 45), (55, 48), (42, 51), (32, 53), (21, 56), (4, 38)],
           96: [(11, 57), (11, 48), (18, 47), (19, 37), (18, 29), (27, 22), (34, 23), (76, 35), (76, 42), (82, 61), (82, 65), (74, 71), (60, 74), (48, 76), (34, 80), (14, 58)]}


def scene(unit, size):
    """The place without the unit: its hills kept, and the ground taken from beside the unit where the unit stood."""
    from make_files import pcx
    p = np.array((unit.button() if size == 64 else pcx("unitpics/armacv.pcx")).convert("RGB"))
    n = p.shape[0]
    m = Image.new("L", (n, n))
    ImageDraw.Draw(m).polygon(COVERED[n], fill=1)
    m, r = np.array(m) > 0, np.random.default_rng(4)
    m[:, [0, -1]] = m[[0, -1]] = True  # the button's rim
    k, edge = n / size, 0 if size == 64 else 28
    o = np.zeros((size, size, 3), np.uint8)
    if edge:
        o[:edge] = np.array(Image.fromarray(p[:round(edge * k)]).resize((size, edge), Image.LANCZOS))
    for y in range(edge, size):
        x = 0
        while x < size:
            w = min(int(r.integers(3, 7)), size - x)
            for reach in range(2, 400):  # the nearest clear ground
                row = min(n - 2, max(1, int(y * k)))
                if reach > 4:
                    row = min(n - 2, max(round(edge * k) + 1, row + int(r.integers(-1 - reach // 10, 2 + reach // 10))))
                at = int(x * k) + int(r.integers(-reach, reach + 1)) if reach > 4 or edge else x
                if 0 <= at <= n - w and not m[row, at:at + w].any():
                    break
            else:
                at = 1
            o[y, x:x + w] = p[row, at:at + w]
            x += w
    return Image.fromarray(o)


PICTURE = dict(
    yaw=-2.363, el=.6145, far=64.7,          # worked out from the corners of the original
    scale=1.117, foot=(31.3, 40.8), large_x=0,
    large=dict(scale=.857, foot=(31.1, 42)),
    light=(60, 1.1, 58),
    shadow=((-20, 0), (0, 9), (16, 6), (27, 3), (28, -5), (18, -9)),
    paint={"bluenoise2": "armacv roof", "bluenoise1": "armacv wall", "camoc01": "camoc02", "graynoise3": "graynoise2"},
    scene=scene,
)


def adjust(mods, tier):
    """Room for the exhausts above and the emitters ahead."""
    if not tier:
        return {}
    if "spd" in mods or tier == 5:
        return dict(scale=.92, foot=(30.3 if "bld" in mods else 32, 43.6))
    if "bld" in mods:
        return dict(scale=.94, foot=(28.6, 41.5))
    return dict(scale=1.04, foot=(32.4, 41)) if mods else {}
