"""Eraser: a walking jammer under a wide six-sided hood. Its tongs drop out from under the hood and swing ahead when it jams, so the parts
stand on top of the hood and behind the back plate, and the room in front of its chest stays free."""
import numpy as np
from PIL import Image, ImageDraw

import parts
from parts import GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, solid, stripe, tube, wedge


def shell(s, x0, x1, tx, lift=1.6, end=0., z0=None, z1=None):
    """A slab over the hood on side `s`, from x0 to x1 out, `lift` above its top and its two slopes. Its outer end leans in by `end`."""
    top, low = 32.3 + lift, 27.6
    a, b, c, d = 2.3 - 1.25 * lift, 4.5 - .55 * lift, 9.5 + .55 * lift, 11.7 + 1.25 * lift
    if z0 is not None:  # only a strip of the top
        a = b = z0
        c = d = z1
        low = 32
    v = [(x0, low, a), (x1, low, a), (x1, low, d), (x0, low, d), (x0, top, b), (x1 - end, top, b), (x1 - end, top, c), (x0, top, c)]
    return solid([(s * x, y, z) for x, y, z in v], parts._BOX, tx)


def armour(out, spec):
    """A thick shell round each end of the hood."""
    for s in (1, -1):
        out.body("torso", "arm", shell(s, 5.4, 15.2, spec["mat"], 1.7, 1.6) + shell(s, 9.8, 12.6, TEAM, 2, 0, 4.6, 9.4))
        out.band("torso", "arm", lambda t: shell(s, 6.6, 8.6, t, 2.15))
    tip = lambda x, y, z: (x, y + (x - 9) * .16, z)
    slab = lambda x0, x1, y0, y1, z0, z1, tx: solid([tip(x, y, z) for y in (y0, y1) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))], parts._BOX, tx)
    out.broken("torso", "arm", slab(4, 15.6, 31.6, 33.4, 1.6, 10.4, RUST) + slab(6.6, 11.4, 33.2, 34.4, 3, 7.4, (TEAM[0],) + RUST[1:]))


def speed(out, spec):
    """Two tall stacks on the back plate, seen over the hood, with a vent between them."""
    faces, bands = wedge((-4.4, 17.4, 13.6), (4.4, 24, 17), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .4, .4, 0, 1), []
    faces += tube((-8.4, 20.4, 15.4), (8.4, 20.4, 15.4), 1.3, 1.3, GUN, 6)
    for s in (1, -1):
        at = lambda y: (s * (8.4 + (y - 18) * .06), y, 15.6 + (y - 18) * .06)
        faces += tube(at(18), at(33.4), 2.1, 2.1, GUN) + tube(at(35.6), at(39.4), 2.3, 2.8, GUN, 8, HEAT)
        bands.append((at(33.4), at(35.6)))
    out.body("torso", "spd", faces)
    out.band("torso", "spd", lambda t: sum((tube(p, q, 2.7, 2.7, t) for p, q in bands), []))
    small = parts.Parts()
    parts.speed(small, spec)
    out.broken("lleg", "spd", small.of["lleg", "spd", (parts.SCRAP,)])


def repair(out, spec):
    """A nano tank along the middle of the hood's top, between the plates."""
    y, z, l = 35, 6.6, 5
    out.body("torso", "rep", wedge((-2.6, 32, 4.4), (2.6, 34, 8.8), GUN, .3, .3, .3, .3) + tube((-l, y, z), (-l * .6, y, z), 1.8, 2.5, TEAM) + tube((l, y, z), (l * .6, y, z), 1.8, 2.5, TEAM)
             + tube((-l * .6, y, z), (l * .6, y, z), 2.3, 2.3, NANO))
    out.band("torso", "rep", lambda t: tube((l * .46, y, z), (l * .64, y, z), 2.7, 2.7, t) + tube((-l * .46, y, z), (-l * .64, y, z), 2.7, 2.7, t))


def crest(out, spec):
    """Legendary's fins, on the hood's ends."""
    for s in (1, -1):
        lo, hi = sorted((s * 12.9, s * 14.3))
        out.legendary("torso", wedge((lo, 31.5, 3.6), (hi, 39.5, 9), stripe(LEGENDARY), .3, .3, 1.8, .8, 2.6))


SPEC = dict(
    back=dict(half=5, low=17, high=26, z=14, piece="torso"),
    leg=dict(at=(5, 6.6, 12), piece="lleg"),
    mat=("arctcam1", "arctcam2", "arctcam3", "arctcam4"),
    makers={"arm": armour, "spd": speed, "rep": repair},
    crest=crest,
    moves=[{"ltong": (0, -119, 0), "rtong": (0, 117, 0)}, {"lthigh": -67, "rthigh": 3, "lleg": 68, "rleg": 69, "rfoot": -37},
           {"lthigh": -7, "rthigh": -82, "lleg": 70, "rleg": 46, "lfoot": -38}],
)

# what the unit and its shadow cover in the original button, in its 64 columns and rows, and in the picture, in its 96
IN_BUTTON = [(8, 3), (14, 1.5), (24, 1.5), (46, 8), (54, 10), (54, 23), (47, 28), (47, 32), (62.9, 37), (62.9, 53), (50, 62), (38, 62.9), (27, 61), (12, 56), (14, 48), (19, 48), (13, 41), (6, 35), (6, 27), (17, 24), (9, 13)]
IN_PICTURE = [(23, 28), (34, 26), (61, 36), (68, 36), (68, 51), (63, 54), (64, 59), (86, 62), (94, 71), (84, 83), (68, 91), (55, 92), (45, 88), (29, 84), (33, 75), (32, 70), (22, 62), (22, 53), (32, 49), (24, 40)]


def scene(unit, size):
    """The original's mountainside with the Eraser taken out: each row filled from what is left of it at both sides, the nearer the likelier."""
    import make_files as m
    p = np.array((m.pcx(f"unitpics/{unit.name}.pcx") if size > m.SMALL else unit.button()).convert("RGB"))
    n, r = p.shape[0], np.random.default_rng(4)
    k, shape = (n / 96, IN_PICTURE) if size > m.SMALL else (n / 64, IN_BUTTON)
    hole = Image.new("L", (n, n))
    ImageDraw.Draw(hole).polygon([(x * k, y * k) for x, y in shape], fill=255)
    hole, o = np.array(hole) > 0, p.copy()
    for y in range(n):
        xs = np.flatnonzero(hole[y])
        if not len(xs):
            continue
        x, end = xs[0], xs[-1] + 1
        first, last = x, end
        while x < end:
            w = min(int(r.integers(2, 6)), end - x)
            right = n - 2 - last > 5 * k and r.random() < (x - first) / (last - first)
            row = int(np.clip(y + r.integers(-1, 2), 2, n - 3))
            a, b = (last, n - 2) if right else (2, first)
            some = [c for c in range(a, b - w) if not hole[row, c:c + w].any()]
            if not some:
                row, some = y, list(range(a, max(a + 1, b - w)))
            c = int(r.choice(some))
            o[y, x:x + w] = p[row, c:c + w]
            x += w
    return Image.fromarray(o).resize((size, size), Image.LANCZOS)


PICTURE = dict(
    yaw=2.32, el=.36, far=200,               # worked out from the corners of the original
    scale=1.55, foot=(24, 59.2),
    large=dict(scale=1.085, foot=(26.1, 58.2)),
    stance={"ltong": (0, -119, 12), "rtong": (0, 117, -20)},  # open, and drooping as the original's do
    paint={"32xlogos": "armcam4a", "colorsdk": "graynoise4", "descamo4": "armcam4a"},  # the back plate is dark in the original, and the shins are lit
    light=(84, 1.3, 94),
    scene=scene,
    shadow=[(0, 0), (16, -14), (24, -22), (38, -21), (38, -8), (26, 1), (12, 3)],
)


def adjust(mods, tier):
    """The hood fills the button already, so all that stands on it needs a smaller unit there. The large picture has the room."""
    if not mods or not tier:
        return {}
    scale, foot = (1.27, (25.5, 58.6)) if "spd" in mods or tier == 5 else (1.4, (25, 59)) if "rep" in mods else (1.43, (25, 59))
    return dict(scale=scale, foot=foot, large=dict(PICTURE["large"], scale=PICTURE["large"]["scale"] * PICTURE["scale"] / scale))
