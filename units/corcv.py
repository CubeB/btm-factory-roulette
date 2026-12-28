"""Core Construction Vehicle. Its roof is two doors that swing up and over, and come to lie out over the flanks, down to y 16.5 at x 15.5;
the nano gun rises between them and turns. So nothing of ours stands on the roof, and the parts on the flanks stay under the open doors:
plates on the front of the flanks, tanks on the rear of the tracks, exhausts behind the tail, emitters and fins on the hull's front, beside
the cab."""
import numpy as np
from PIL import Image, ImageDraw

import parts
from parts import GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

SIDES = (1, -1)
FOOT, HEAD = np.array([12.2, 8.0]), np.array([9.4, 17.6])  # a plate's lower and upper edges, x and y
UP = (HEAD - FOOT) / np.linalg.norm(HEAD - FOOT)
OUT = np.array([UP[1], -UP[0]])                            # the way it looks


def slab(s, lo, hi, z0, z1, under, over, tx, slope=0.):
    """A plate lying on the flank of side s: from `lo` to `hi` of the way up it, `under` to `over` off it, its outer face smaller by `slope`."""
    v = []
    for off, g in ((under, 0), (over, slope)):
        a, b = FOOT + (HEAD - FOOT) * lo + OUT * off + UP * g, FOOT + (HEAD - FOOT) * hi + OUT * off - UP * g
        v += [(s * a[0], a[1], z0 + g), (s * a[0], a[1], z1 - g), (s * b[0], b[1], z1 - g), (s * b[0], b[1], z0 + g)]
    return solid(v, parts._BOX, tx)


def armour(out, spec):
    """A thick sloped plate on the front of each flank, standing on the track. Scrap: a loose sheet."""
    for s in SIDES:
        out.body("base", "arm", slab(s, 0, 1, -12.2, 1.4, -2.2, 3, spec["mat"], 1.4) + slab(s, .2, .8, -6.2, -.4, 2.9, 3.4, TEAM, .2))
        out.band("base", "arm", lambda t: slab(s, .14, .86, -10, -7, 2.9, 3.6, t, .2))
    out.broken("base", "arm", slab(1, .06, .95, -11.5, 0, -2, .9, RUST, .3) + slab(1, .3, .72, -8, 3, .8, 2.6, RUST, .3))


def crest(out, spec):
    """Legendary's fins, on the front of the hull at each side of the cab, ahead of the doors."""
    for s in SIDES:
        a, b = s * 7.1, s * 9.6
        out.legendary("base", solid([(a - .9, 15, -17.4), (a + .9, 15, -17.4), (a + .9, 15, -12.3), (a - .9, 15, -12.3),
                                     (b - .6, 31, -14.6), (b + .6, 31, -14.6), (b + .6, 31, -12.6), (b - .6, 31, -12.6)], parts._BOX, stripe(LEGENDARY)))


def repair(out, spec):
    """A nano tank along the rear of each track, against the flank."""
    for s in SIDES:
        x, y = s * 13, 12.2
        at = lambda a, b, r, t, *more: tube((x, y, a), (x, y, b), r, r, t, *more)
        out.body("base", "rep", at(12.4, 18.8, 3.1, NANO) + tube((x, y, 11.2), (x, y, 9), 3.5, 2.6, TEAM) + tube((x, y, 20), (x, y, 22.2), 3.5, 2.6, TEAM)
                 + box((min(x - s * 4, x), 7.3, 13.4), (max(x - s * 4, x), 12, 17.8), GUN))
        out.band("base", "rep", lambda t: at(11.2, 12.4, 3.7, t) + at(18.8, 20, 3.7, t))


def speed(out, spec):
    """Twin tall exhausts and a vent behind the tail. Scrap: a track held together with planks."""
    faces, pipes = wedge((-4.4, 8, 22), (4.4, 18, 27), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .6, .6, 0, 3), []
    for s in SIDES:
        p, q = np.array([s * 7, 9, 25.6]), np.array([s * 7.8, 33, 28])
        at = lambda k: p + (q - p) * k
        faces += tube(at(0), at(.72), 2.6, 2.8, GUN) + tube(at(.83), q, 3, 3.4, GUN, 8, HEAT)
        pipes.append((at(.72), at(.83)))
    out.body("base", "spd", faces)
    out.band("base", "spd", lambda t: sum((tube(a, b, 3.4, 3.4, t) for a, b in pipes), []))
    out.broken("base", "spd", box((15.6, .8, -6), (17.2, 3.4, 9), RUST) + box((15, .4, -1.8), (17.7, 6.6, .2), RUST))


def building(out, spec):
    """A nano emitter on each side of the cab. Scrap: one bent."""
    for s in SIDES:
        x, y = s * 9.4, 11.6
        at = lambda a, b, r, q, t, *more: tube((x, y, a), (x, y, b), r, q, t, *more)
        out.body("base", "bld", wedge((x - 2.9, y - 3.4, -18), (x + 2.9, y + 3.4, -12.2), TEAM, .7, .7, .8, 0) + at(-17.4, -19.6, 2.2, 2.2, GUN) + at(-21.2, -27.5, 2.9, 1.5, NANO))
        out.band("base", "bld", lambda t: at(-19.6, -21.2, 3.3, 3.3, t))
    x, y = 10.2, 11.6
    out.broken("base", "bld", tube((x, y, -12), (x, y - .6, -19), 2.9, 2.6, RUST, 6) + tube((x, y - .6, -18.4), (x + 2.6, y - 5.2, -23.4), 1.8, 1.6, RUST, 6))


SPEC = dict(
    mat=("noise3a", "noise3b", "noise3b", "noise3d"),
    makers=dict(arm=armour, rep=repair, spd=speed, bld=building),
    crest=crest,
)


# where the unit and its shadow are in the game's own pictures, in their pixels
COVERED = {64: [(2, 45), (9, 34), (11, 18), (47, 8), (53, 13), (58, 14), (63, 24), (63, 38), (56, 45), (43, 54), (29, 55), (17, 58), (11, 57)],
           96: [(9, 71), (21, 55), (21, 37), (66, 23), (74, 28), (82, 32), (90, 46), (90, 62), (80, 72), (60, 82), (46, 82), (30, 88), (22, 85)]}


PAINT = {"noise3b": "noise3a", "noise3c": "noise3a", "arm01b": "corve03a", "corve03d": "corve03a",   # a pale roof and front,
         "corelogogouraud": "armv01b", "32xgouraud": "noise3d", "32xlogos": "graynoise1"}             # instruments, and dark tracks
usual = {}


def paint(on):
    """The original picture has other paint on the unit. `adjust` puts it on just before the unit is drawn, and `scene` takes it off after."""
    from make_files import GREY
    if on and not usual:
        usual.update({t: GREY.get(t) for t in PAINT})
        GREY.update(PAINT)
    elif not on and usual:
        for t, was in usual.items():
            GREY.pop(t) if was is None else GREY.update({t: was})
        usual.clear()


def scene(unit, size):
    """The place without the unit: its hills kept, and the ground taken from where it is, or from beside the unit where the unit stood."""
    from make_files import pcx
    paint(False)
    p = np.array((unit.button() if size == 64 else pcx("unitpics/corcv.pcx")).convert("RGB"))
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
                    row = min(n - 2, max(round(edge * k) + 1, row + int(r.integers(-1 - reach // 40, 2 + reach // 40))))
                at = int(x * k) + int(r.integers(-min(reach, n), min(reach, n) + 1)) if reach > 4 or edge else x
                if 0 <= at <= n - w and not m[row, at:at + w].any():
                    break
            else:
                at = 1
            o[y, x:x + w] = p[row, at:at + w]
            x += w
    return Image.fromarray(o)


PICTURE = dict(
    yaw=2.32, el=.59, far=80,
    scale=1.085, foot=(31.5, 40.4), large_x=0,
    light=(60, 1.15, 62),
    shadow=((-20, 8), (0, -4), (24, -24), (30, -16), (30, -2), (18, 8), (2, 14), (-10, 16)),
    scene=scene,
)


def adjust(mods, tier):
    """Room for the exhausts and fins above and the emitters ahead."""
    paint(True)
    if not tier:
        return {}
    if "spd" in mods or tier == 5:
        return dict(scale=.92, foot=(35 if "bld" in mods else 32, 43))
    if "bld" in mods:
        return dict(scale=.96, foot=(35.5, 40))
    return {}
