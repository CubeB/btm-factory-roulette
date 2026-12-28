"""Core Advanced Construction Vehicle. Its roof is two doors that swing right over and come to lie out over the pods on its flanks, down to y 17.7
at x 16.9, and the nano gun rises between them and turns above. So nothing of ours stands on the roof or on the pods: plates on the outer faces of
the front pods, tanks on those of the rear ones, exhausts behind the tail, emitters on the front of the tracks, and fins beside the cab."""
import numpy as np
from PIL import Image, ImageDraw

import parts
from parts import GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

SIDES = (1, -1)
# the outer face of the front left pod: its lower edge from the narrow end to the wide one, and its upper edge. The rear pod is its mirror
LOW, HIGH = np.array([(12, 5, -11.2), (16, 5, 1.5)]), np.array([(10.6, 19, -11.2), (14.5, 19.5, 1.5)])
OFF = np.cross(LOW[1] - LOW[0], HIGH[0] - LOW[0])
OFF = OFF / np.linalg.norm(OFF) * np.sign(OFF[0])


def on_pod(s, w, u, off, rear=False):
    """A place on the pod of side s: `w` along its outer face from the narrow end, `u` up it, both 0 to 1, and `off` it."""
    a, b = LOW[0] + (LOW[1] - LOW[0]) * w, HIGH[0] + (HIGH[1] - HIGH[0]) * w
    x, y, z = a + (b - a) * u + OFF * off
    return np.array([s * x, y, 7 - z if rear else z])


def slab(s, w0, w1, u0, u1, under, over, tx, slope=0.):
    """A plate lying on that face, from `under` to `over` off it, its own outer face smaller by `slope` units."""
    v = []
    for off, g in ((under, 0), (over, slope)):
        i, j = g / 13.3, g / 14.3
        v += [on_pod(s, w, u, off) for w, u in ((w0 + i, u0 + j), (w1 - i, u0 + j), (w1 - i, u1 - j), (w0 + i, u1 - j))]
    return solid(v, parts._BOX, tx)


def armour(out, spec):
    """A thick sloped plate on each front pod, standing on the track. Scrap: two loose sheets."""
    for s in SIDES:
        out.body("base", "arm", slab(s, .02, 1.04, .02, .86, -.4, 3.5, spec["mat"], 1.5) + slab(s, .5, .87, .2, .7, 3.4, 3.9, TEAM, .2))
        out.band("base", "arm", lambda t: slab(s, .2, .42, .15, .75, 3.4, 4.1, t, .2))
    out.broken("base", "arm", slab(1, .05, .9, .1, .9, -.3, 1.2, RUST, .3) + slab(1, .4, 1.15, .28, .68, 1.1, 2.6, RUST, .3))


def crest(out, spec):
    """Legendary's fins, on the cab's shoulders, ahead of the doors."""
    for s in SIDES:
        a, b = s * 7.1, s * 9.8
        out.legendary("base", solid([(a - .9, 14, -17.4), (a + .9, 14, -17.4), (a + .9, 14, -12.3), (a - .9, 14, -12.3),
                                     (b - .6, 31, -14.8), (b + .6, 31, -14.8), (b + .6, 31, -12.6), (b - .6, 31, -12.6)], parts._BOX, stripe(LEGENDARY)))


def repair(out, spec):
    """A nano tank along the outer face of each rear pod, on a saddle that stands on the track. Its front end is
    all nano, as that is what the picture sees of it."""
    for s in SIDES:
        a, b = on_pod(s, 1.13, .43, 3.1, True), on_pod(s, -.12, .43, 3.1, True)
        b[1] = a[1]
        l = np.linalg.norm(b - a)
        at = lambda i, j, r, q, t: tube(a + (b - a) * i / l, a + (b - a) * j / l, r, q, t)
        out.body("base", "rep", at(2.6, l - 2.6, 3.6, 3.6, NANO) + at(1.4, 0, 3.6, 2.2, NANO) + at(l - 1.4, l, 3.9, 2.9, TEAM)
                 + box((min(s * 11, s * 16.4), 4.8, 9.6), (max(s * 11, s * 16.4), 9, 14.6), GUN))
        out.band("base", "rep", lambda t: at(1.4, 2.6, 4.2, 4.2, t) + at(l - 2.6, l - 1.4, 4.2, 4.2, t))


def speed(out, spec):
    """Twin tall exhausts and a vent behind the tail. Scrap: a track held together with planks."""
    faces, pipes = wedge((-4.4, 7, 19), (4.4, 19, 25.4), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .6, .6, 0, 2.6), []
    for s in SIDES:
        p, q = np.array([s * 7, 7, 24]), np.array([s * 7.8, 35, 26.4])
        at = lambda k: p + (q - p) * k
        faces += tube(at(0), at(.74), 2.6, 2.8, GUN) + tube(at(.84), q, 3, 3.4, GUN, 8, HEAT)
        pipes.append((at(.74), at(.84)))
    out.body("base", "spd", faces)
    out.band("base", "spd", lambda t: sum((tube(a, b, 3.4, 3.4, t) for a, b in pipes), []))
    out.broken("base", "spd", box((16.8, 1.2, -17), (18.4, 3.8, 1), RUST) + box((16.4, .4, -9.6), (18.9, 6.8, -7), RUST))


def building(out, spec):
    """A nano emitter on the front of each track. Scrap: one bent."""
    for s in SIDES:
        x, y = s * 12.4, 9
        at = lambda a, b, r, q, t: tube((x, y, a), (x, y, b), r, q, t)
        out.body("base", "bld", wedge((x - 3, 4.8, -19.6), (x + 3, 12.6, -10.4), TEAM, .7, .7, .9, 0) + at(-19, -21.4, 2.2, 2.2, GUN) + at(-23, -30, 3, 1.5, NANO))
        out.band("base", "bld", lambda t: at(-21.4, -23, 3.4, 3.4, t))
    x, y = 12.4, 8.6
    out.broken("base", "bld", tube((x, y, -10.6), (x, y - .2, -20), 2.9, 2.6, RUST, 6) + tube((x, y - .2, -19.4), (x + 2.8, y - 4.4, -27), 1.9, 1.7, RUST, 6))


OPEN = {"door1": (0, 0, -206.5), "door2": (0, 0, 207.4)}  # the gun also rises by 12, which a stance can't show
SPEC = dict(
    mat=("noise3a", "noise3a", "noise3a", "noise3d"),
    makers=dict(arm=armour, rep=repair, spd=speed, bld=building),
    crest=crest,
    moves=[OPEN, {**OPEN, "turret": (0, 90, 0)}, {**OPEN, "turret": (0, 180, 0)}, {"door1": (0, 0, -103.9), "door2": (0, 0, 103.7)}],
)


# where the unit and its shadow are in the game's own pictures, in their pixels
COVERED = {64: [(0, 43), (0, 38), (8, 33), (13, 22), (14, 13), (40, 4), (48, 5), (55, 9), (56, 22), (63, 22), (63, 45), (52, 56), (38, 62), (30, 59)],
           96: [(10, 66), (10, 60), (23, 53), (25, 38), (26, 31), (60, 20), (74, 26), (75, 41), (95, 40), (95, 64), (72, 81), (52, 88), (42, 85)]}


def scene(unit, size):
    """The place without the unit: its hills kept, and the ground taken from where it is, or from beside the unit where the unit stood."""
    from make_files import pcx
    p = np.array((unit.button() if size == 64 else pcx("unitpics/coracv.pcx")).convert("RGB"))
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
    yaw=2.5005, el=.6237, far=74,            # worked out from the corners of the original
    scale=.975, foot=(33.5, 37.3), large_x=0,
    large=dict(scale=.772, foot=(32.6, 39.7)),
    light=(60, 1.2, 66),
    shadow=((-10, 14), (4, 23), (14, 21), (34, 3), (36, -13), (22, -16)),
    # its cab is mottled steel with dark sides there, its nose has a gold front, and its roof is paler
    paint={"32xlogos": "noise3b", "solid3b": "noise3b", "32xgouraud": "corv1d", "core32lt": "noise3a", "corv05a": "arm4c", "noise3c": "noise3b"},
    scene=scene,
)


def adjust(mods, tier):
    """Room for the exhausts and fins above and the emitters ahead."""
    if not tier:
        return {}
    if "spd" in mods or tier == 5:
        return dict(scale=.84, foot=(34, 40))
    if "bld" in mods:
        return dict(scale=.85, foot=(34, 38))
    return {}
