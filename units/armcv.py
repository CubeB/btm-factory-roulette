"""Arm Construction Vehicle. Its roof is two doors that slide down into the walls, and the nano arm comes up between them: nothing may
stand on the roof. All of its parts are on the hull: plates on the front of the flanks, tanks on the rear of them, exhausts behind."""
import numpy as np
from PIL import Image, ImageDraw

import parts
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

SIDES = (1, -1)
FOOT, HEAD = np.array([12.4, 9.5]), np.array([7.4, 20.4])  # a flank's lower and upper edges, x and y
OUT = np.array([10.9, 5.0]) / 12.0                         # the way it looks


def slab(s, lo, hi, z0, z1, under, over, tx, slope=0.):
    """A plate lying on the flank of side s: from `lo` to `hi` of the way up it, `under` to `over` off it, its outer face smaller by `slope`."""
    v = []
    for off, g in ((under, 0), (over, slope)):
        a, b = FOOT + (HEAD - FOOT) * lo + OUT * off, FOOT + (HEAD - FOOT) * hi + OUT * off
        up = (HEAD - FOOT) / 12.0 * g
        a, b = a + up, b - up
        v += [(s * a[0], a[1], z0 + g), (s * a[0], a[1], z1 - g), (s * b[0], b[1], z1 - g), (s * b[0], b[1], z0 + g)]
    return solid(v, parts._BOX, tx)


def armour(out, spec):
    """A thick sloped plate on the front of each flank, down over the top of the wheel. Scrap: a loose sheet."""
    for s in SIDES:
        out.body("base", "arm", slab(s, -.02, .97, -15.8, 4.6, -.4, 2.9, spec["mat"], 1.4) + slab(s, .2, .8, -7.2, 2, 2.8, 3.3, TEAM, .2))
        out.band("base", "arm", lambda t: slab(s, .1, .87, -12, -9, 2.8, 3.5, t, .2))
        x = s * 9.4
        out.legendary("base", solid([(x - .9, 15, -13), (x + .9, 15, -13), (x + .9, 15, -4), (x - .9, 15, -4), (x + s * 3 - .6, 31, -4.5),
                                     (x + s * 3 + .6, 31, -4.5), (x + s * 3 + .6, 31, -1), (x + s * 3 - .6, 31, -1)], parts._BOX, stripe(LEGENDARY)))
    out.broken("base", "arm", slab(1, .1, .95, -13, 0, -.3, 1.2, RUST, .3) + slab(1, .3, .72, -9, 6, 1.1, 2.1, RUST, .3))


def repair(out, spec):
    """A nano tank along the rear of each flank, over the rear wheel."""
    for s in SIDES:
        x, y = s * 13.4, 14.6
        at = lambda a, b, r, t, *more: tube((x, y, a), (x, y, b), r, r, t, *more)
        out.body("base", "rep", at(9, 16.4, 3.1, NANO) + tube((x, y, 7.8), (x, y, 5.6), 3.5, 2.6, TEAM) + tube((x, y, 17.6), (x, y, 19.8), 3.5, 2.6, TEAM)
                 + slab(s, .12, .62, 9.5, 16, -.3, 1.4, GUN))
        out.band("base", "rep", lambda t: at(7.8, 9, 3.7, t) + at(16.4, 17.6, 3.7, t))


def speed(out, spec):
    """Twin tall exhausts and a vent behind the roof. Scrap: a wheel held together with planks."""
    faces, pipes = wedge((-4.4, 13, 16.8), (4.4, 23, 22.4), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .6, .6, 0, 3), []
    for s in SIDES:
        p, q = np.array([s * 6.2, 14, 21]), np.array([s * 7.4, 34, 25])
        at = lambda k: p + (q - p) * k
        faces += tube(at(0), at(.7), 2.6, 2.8, GUN) + tube(at(.82), q, 3, 3.4, GUN, 8, HEAT)
        pipes.append((at(.7), at(.82)))
    out.body("base", "spd", faces)
    out.band("base", "spd", lambda t: sum((tube(a, b, 3.4, 3.4, t) for a, b in pipes), []))
    out.broken("base", "spd", box((17.2, 3.4, -15.5), (19.2, 6.4, 1.5), RUST) + box((17.2, .6, -9.4), (19.8, 10.4, -5.6), RUST))


def building(out, spec):
    """A nano emitter on each side of the cab. Scrap: one bent."""
    for s in SIDES:
        x, y = s * 10.6, 14.2
        at = lambda a, b, r, q, t, *more: tube((x, y, a), (x, y, b), r, q, t, *more)
        out.body("base", "bld", wedge((x - 3, y - 3.4, -19), (x + 3, y + 3.4, -13), TEAM, .7, .7, .8, 0) + at(-18.4, -20.6, 2.2, 2.2, GUN) + at(-22.2, -28.5, 2.9, 1.5, NANO))
        out.band("base", "bld", lambda t: at(-20.6, -22.2, 3.3, 3.3, t))
    x, y = 10.6, 14.2
    out.broken("base", "bld", tube((x, y, -13), (x, y - .6, -20), 2.9, 2.6, RUST, 6) + tube((x, y - .6, -19.4), (x + 2.4, y - 5.6, -25.5), 1.9, 1.7, RUST, 6))


SPEC = dict(
    mat=("camod01", "camod02", "camod01", "camod02"),
    makers=dict(arm=armour, rep=repair, spd=speed, bld=building),
)


# where the unit is in the game's own pictures, in their pixels
COVERED = {64: [(4, 36), (8, 26), (13, 21), (42, 9), (49, 14), (50, 20), (61, 32), (61, 45), (52, 48), (44, 47), (43, 53), (33, 56), (24, 51), (12, 50), (5, 46)],
           96: [(12, 60), (15, 44), (22, 36), (54, 23), (64, 27), (66, 36), (80, 51), (80, 63), (69, 69), (58, 69), (57, 75), (47, 78), (36, 71), (20, 70), (13, 65)]}


def scene(unit, size):
    """The place without the unit: its hills kept, and the ground taken from where it is, or from beside the unit where the unit stood."""
    from make_files import pcx
    p = np.array((unit.button() if size == 64 else pcx("unitpics/armcv.pcx")).convert("RGB"))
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
                    row = min(n - 2, max(round(edge * k) + 1, row + int(r.integers(-1, 2))))
                at = int(x * k) + int(r.integers(-reach, reach + 1)) if reach > 4 or edge else x
                if 0 <= at <= n - w and not m[row, at:at + w].any():
                    break
            else:
                at = 1
            o[y, x:x + w] = p[row, at:at + w]
            x += w
    return Image.fromarray(o)


PICTURE = dict(
    yaw=2.346, el=.458, far=259,
    scale=1.127, foot=(28.7, 43.9), large_x=0,
    light=(30, 1.05, 48),
    shadow=((-20, 4), (-8, -6), (30, -14), (33, 0), (16, 8), (4, 12), (-8, 8)),
    scene=scene,
)


def adjust(mods, tier):
    """Room for the exhausts above and the emitters ahead."""
    if not tier:
        return {}
    out = {}
    if tier == 5 or "bld" in mods:
        out = dict(scale=.98, foot=(32.4, 43.6))
    if "spd" in mods:
        out = dict(scale=.98, foot=(32.4 if "bld" in mods else 28.7, 45.5))
    return out
