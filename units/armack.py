"""Advanced Construction Kbot: two pods with the nano guns in them. To build, their lids swing up and back about the rear edge, and the guns
come out forwards. So the plates ride on the lids, and all else is on the pods' lower halves, clear of where the lids and guns go."""
import numpy as np
from PIL import Image, ImageDraw

import parts
from parts import GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

HAZARD = ("arm4b", "arm4c", "arm3b", "arm4c")
SLATS = ("arm3b", "arm4c", "arm3b", "arm4c")
SIDES = (-1, 1)                                            # its right first: that is the side the build picture shows


def beam(s, profile, z0, z1, tx, front=0., back=0.):
    """A bar along the unit on side s, from four corners (x, y) of its section, the last two of them drawn in at the front and the back."""
    ends = [[(s * x, y, z + d * (i > 1)) for i, (x, y) in enumerate(profile)] for z, d in ((z0, front), (z1, -back))]
    return solid(ends[0] + ends[1], parts._BOX, tx)


def armour(out, spec):
    """A thick plate on each pod's lid, and one down its outer slope. Scrap: loose sheets."""
    for s in SIDES:
        out.body("guncase", "arm", beam(s, [(4.2, 28), (12.2, 28), (11.4, 31.2), (5.4, 31.2)], -8.6, 6.4, HAZARD, 1.6, 1.2)
                 + beam(s, [(11.6, 28.2), (14.2, 23.7), (16.3, 24.3), (13, 30.4)], -8, 6, SLATS, 1.2, 1.2)
                 + beam(s, [(5.9, 31.1), (10.9, 31.1), (10.7, 31.5), (6.1, 31.5)], -3, 4.4, TEAM))
        out.band("guncase", "arm", lambda t: beam(s, [(5.3, 30.4), (11.8, 30.4), (11.3, 31.8), (5.5, 31.8)], -6.2, -3.8, t))
        out.legendary("guncase", beam(s, [(11, 28), (12.6, 28), (13.6, 37.5), (13, 37.5)], -4, 5.5, stripe(LEGENDARY), 5.5, .4))
    out.broken("guncase", "arm", solid([(-12.6, 27.6, -8.4), (-4.6, 29.2, -8.4), (-4.6, 29.2, 1), (-12.6, 27.6, 1), (-12.6, 29, -8.4), (-4.6, 30.6, -8.4), (-4.6, 30.6, 1), (-12.6, 29, 1)], parts._BOX, RUST)
               + beam(-1, [(11.2, 29), (15.4, 22.4), (16.4, 23), (12.4, 29.8)], -5, 4, RUST))


def speed(out, spec):
    """An exhaust out of the back of each pod's lower half, leaning back so that the lid clears it. Scrap: a splint on a leg."""
    for s in SIDES:
        x, faces = s * 8.1, []
        at = lambda k: (x, 19.2 + 9.8 * k, 9.4 + 12.5 * k)
        faces += box((x - 3, 18.2, 6), (x + 3, 22.4, 10.6), VENT, .85)
        faces += tube(at(0), at(.66), 2.1, 2.2, GUN) + tube(at(.8), at(1), 2.4, 2.8, GUN, 8, HEAT)
        out.body("torso", "spd", faces)
        out.band("torso", "spd", lambda t: tube(at(.66), at(.8), 2.8, 2.8, t))
    out.broken("rleg", "spd", box((-12, 1.6, 7), (-10, 10, 10.4), RUST, 1, -.2) + box((-11.4, 4.4, 6), (-4.4, 6.6, 12), RUST, 1, .15))


def repair(out, spec):
    """A nano tank along the outer side of each pod, under the edge of its lid."""
    for s in SIDES:
        x, y = s * 15.2, 20.2
        at = lambda a, b, r, q, t, *more: tube((x, y, a), (x, y, b), r, q, t, *more)
        out.body("torso", "rep", at(-3.4, 3.4, 2.5, 2.5, NANO) + at(-4.8, -6.8, 2.8, 1.9, TEAM) + at(4.8, 6.8, 2.8, 1.9, TEAM)
                 + box((min(s * 11, s * 14), 18.8, -2), (max(s * 11, s * 14), 21.4, 2), GUN))
        out.band("torso", "rep", lambda t: at(-4.8, -3.4, 3, 3, t) + at(3.4, 4.8, 3, 3, t))


def building(out, spec):
    """A nano emitter on the front of each pod's lower half. Scrap: one bent."""
    for s in SIDES:
        x, y = s * 8.1, 20.2
        at = lambda a, b, r, q, t, *more: tube((x, y, a), (x, y, b), r, q, t, *more)
        out.body("torso", "bld", wedge((x - 2.9, y - 2.6, -9.6), (x + 2.9, y + 2.8, -6.8), TEAM, .4, .4, .7, 0) + at(-9.4, -11, 1.9, 1.9, GUN) + at(-12.4, -17.4, 2.5, 1.3, NANO))
        out.band("torso", "bld", lambda t: at(-11, -12.4, 2.9, 2.9, t))
    x, y = -8.1, 20.2
    out.broken("torso", "bld", tube((x, y, -6.8), (x, y - .5, -11.4), 2.6, 2.3, RUST, 6) + tube((x, y - .5, -10.8), (x - 2, y - 4.4, -15.6), 1.7, 1.5, RUST, 6))


OPEN = {"guncase": -68.1, "nanoarm": -87.5, "nanojoint": 157.5}   # as its script has them when it builds

SPEC = dict(
    mat=HAZARD,
    makers={"arm": armour, "spd": speed, "rep": repair, "bld": building},
    moves=[OPEN, {**OPEN, "torso": (0, 60, 0)}, {"torso": (0, 0, 8.1), "rthigh": 49.9, "lthigh": -36.6, "lleg": 43.2, "lfoot": -6.3, "rfoot": -18.6}, {"guncase": -35}],
)

# where the unit and its shadow are in the game's own pictures, in their pixels
COVERED = {64: [(8, 44), (9, 40), (11, 20), (16, 10), (30, 8), (32, 3), (53, 6), (56, 12), (57, 22), (63, 26), (63, 38), (53, 41), (52, 49), (42, 53), (40, 59), (32, 61), (16, 54)],
           96: [(25, 62), (26, 44), (28, 33), (31, 29), (48, 31), (48, 24), (52, 22), (72, 28), (73, 36), (84, 41), (84, 53), (71, 57), (69, 67), (61, 72), (58, 79), (46, 83), (32, 76)]}
HORIZON = 13                                               # rows of the large original above the ground


def scene(unit, size):
    """The game's picture without the unit: where it stood, the lumpy ground is laid again in patches from beside it."""
    from make_files import pcx
    p = (unit.button() if size == 64 else pcx("unitpics/armack.pcx")).convert("RGB")
    k = size / p.width
    m = Image.new("L", (size, size))
    ImageDraw.Draw(m).polygon([(x * k, y * k) for x, y in COVERED[p.width]], fill=1, outline=1)
    o = np.array(p.resize((size, size), Image.BICUBIC))
    todo, r = np.array(m) > 0, np.random.default_rng(7)
    bad = todo.copy()                                      # what no patch may come from: the unit, the hills and the rim
    bad[:, :2] = bad[:, -2:] = bad[-4:] = bad[:3 if size == 64 else round(HORIZON * k) + 2] = True
    w, h = 9, 6
    middle = np.hypot(*np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, h)))
    free = [(y, x) for y in range(size - h) for x in range(size - w) if not bad[y:y + h, x:x + w].any()]
    while todo.any():
        ys, xs = np.nonzero(todo)
        i = int(r.integers(len(ys)))
        y0, x0 = ys[i] - h // 2, xs[i] - w // 2
        near = [q for q in free if abs(q[0] - y0) < 6] or free
        fy, fx = near[int(r.integers(len(near)))]
        blob = middle + r.random((h, w)) * .3 < 1.15
        for y in range(h):
            for x in range(w):
                Y, X = y0 + y, x0 + x
                if blob[y, x] and 0 <= Y < size and 0 <= X < size and todo[Y, X]:
                    o[Y, X], todo[Y, X] = o[fy + y, fx + x], False
    return Image.fromarray(o)


PICTURE = dict(
    yaw=4.064, el=.56, far=135,              # worked out from the corners of the original
    scale=1.433, foot=(33.2, 50.6),
    large=dict(scale=1.01, foot=(35.3, 47)),
    light=(80, 1.2, 64),                    # its sides are grey in the original, not white
    shadow=((-14, -8), (-4, -14), (6, -22), (25, -24), (27, -18), (14, -10), (8, 0), (-4, 2)),
    paint={"arm3a": "armv3a", "arm3b": "armv3a", "noise6c": "armv3a", "noise6d": "armv3a",  # their slits, and the lids drawn twice over
           "armpanel4": "arm4b", "arm4c": "arm4b", "camoe02": "arctcam3", "metal3b": "graynoise4", "metal3c": "graynoise4"},
    scene=scene,
)


def adjust(mods, tier):
    """Room for the plates and fins above, the exhausts behind and the emitters ahead."""
    if not tier:
        return {}
    if tier == 5:
        return dict(scale=1.14, foot=(32.5 if "bld" in mods else 35, 53.5))
    if "spd" in mods:
        return dict(scale=1.18, foot=(33 if "bld" in mods else 36, 53))
    if "arm" in mods or "bld" in mods:
        return dict(scale=1.28, foot=(31.5 if "bld" in mods else 34.5, 52.5))
    return {}
