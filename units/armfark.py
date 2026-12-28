"""FARK: a fan of camouflaged shields over its back, and two lathes hanging from its arms. Everything goes on the foremost shield, down the
fan's sides and on the lathes, all by makers of its own: it has no guns, and its back is all shield."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import parts
from parts import GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

PLATE = ("arctcam3", "arctcam2", "arctcam3", "arctcam4")
TOPPED = (TEAM[0],) + PLATE[1:]


def flank(s, a, b, z0, z1, low, high, tx, taper=1.):
    """A plate down side `s` of the foremost shield, between `a` and `b` of the way down it, from `low` to `high` off it."""
    def at(t, off):
        return s * (3.4 + 4.7 * t + .908 * off), 25.2 - 10.2 * t + .419 * off
    v = [(*at(t, off), z) for off in (low, high) for t, z in ((a, z0), (b, z0 + 1.2 * taper), (b, z1 - .6 * taper), (a, z1))]
    return solid(v, parts._BOX, tx)


def building(out, spec):
    """The lathes end in fat green emitters."""
    for s, piece in ((1, "llathe"), (-1, "rlathe")):
        x, z = s * 4.2, -5.8
        out.body(piece, "bld", tube((x, 12.6, z), (x, 10.8, z), 1.9, 2.2, TEAM) + tube((x, 9.4, z), (x, 4.6, z), 2.3, 1, NANO))
        out.band(piece, "bld", lambda t: tube((x, 10.8, z), (x, 9.4, z), 2.7, 2.7, t))
    out.broken("rlathe", "bld", tube((-4.2, 12.4, -5.8), (-4.4, 8, -5.8), 2, 1.9, RUST, 6) + tube((-4.4, 8.2, -5.8), (-7.2, 4.4, -7.2), 1.3, 1.1, RUST, 6))


def armour(out, spec):
    """A second skin over the foremost shield: its roof in the player's colour, and a slab down each side."""
    out.body("torso", "arm", wedge((-4.2, 24.6, -4), (4.2, 27.5, 3.2), TOPPED, .8, .8, .9, .5) + flank(1, -.02, .7, -3.8, 3.1, -.3, 2.2, PLATE) + flank(-1, -.02, .7, -3.8, 3.1, -.3, 2.2, PLATE))
    out.band("torso", "arm", lambda t: wedge((-3.7, 27.3, -1.4), (3.7, 27.9, .8), t) + flank(1, -.1, .72, -1.4, .8, 2, 2.6, t, 0) + flank(-1, -.1, .72, -1.4, .8, 2, 2.6, t, 0))
    for s in (1, -1):
        out.legendary("torso", solid([(s * x, y, z) for x, y, z in ((3.4, 25, -1.5), (4.8, 25, -1.5), (4.8, 25, 3), (3.4, 25, 3), (4.4, 31.4, 2.6), (5, 31.4, 2.6), (5, 31.4, 5), (4.4, 31.4, 5))], parts._BOX, stripe(LEGENDARY)))
    out.broken("torso", "arm", flank(-1, .02, .66, -3.6, 1.2, .1, 1.3, RUST) + flank(-1, .2, .46, -4.2, 2.4, 1.2, 2, (TEAM[0],) + RUST[1:]))


def speed(out, spec):
    """An exhaust up each side of the fan, from behind the shoulder pods."""
    faces, bands = [], []
    for s in (1, -1):
        x = s * 9.9
        lo, hi = sorted((s * 7.6, s * 11.8))
        faces += wedge((lo, 12, 1.6), (hi, 16.6, 6), (TEAM[0],) + VENT[1:], .4, .4, 0, .8)
        faces += tube((x, 15, 3.9), (x, 23, 6), 1.5, 1.5, GUN) + tube((x, 24.6, 6.4), (x, 28.8, 7.5), 1.7, 2.1, GUN, 8, HEAT)
        bands.append(((x, 23, 6), (x, 24.6, 6.4)))
    out.body("torso", "spd", faces)
    out.band("torso", "spd", lambda t: sum((tube(p, q, 2.1, 2.1, t) for p, q in bands), []))
    out.broken("rleg", "spd", box((-6, 3.6, -3), (-4.4, 11, .4), RUST, 1, .16) + box((-5.8, 6, -3.4), (-.8, 7.8, -1.4), RUST, .9, -.12))


def repair(out, spec):
    """A nano tank across the top of the fan."""
    y, z, l = 27.4, 6.3, 5.4
    out.body("torso", "rep", wedge((-2, 21.6, 5), (2, 26.4, 7.6), GUN, .3, .3) + tube((-l, y, z), (-l * .6, y, z), 1.7, 2.3, TEAM) + tube((l, y, z), (l * .6, y, z), 1.7, 2.3, TEAM)
             + tube((-l * .6, y, z), (l * .6, y, z), 2.1, 2.1, NANO))
    out.band("torso", "rep", lambda t: tube((l * .46, y, z), (l * .64, y, z), 2.5, 2.5, t) + tube((-l * .46, y, z), (-l * .64, y, z), 2.5, 2.5, t))


SPEC = dict(
    mat=PLATE,
    makers={"bld": building, "arm": armour, "spd": speed, "rep": repair},
    moves=[
        {"torso": 28, "lshoulder": -22, "rshoulder": -21, "larm": (-44, 0, -20), "rarm": (-44, 0, 20), "llathe": (0, 0, 63), "rlathe": (0, 0, -64)},   # building
        {"torso": (0, 9.7, 0), "lshoulder": -32, "rshoulder": -27, "rarm": -35, "rlathe": 37, "llathe": 47, "lleg": 25, "rleg": -25},                    # walking
        {"torso": (0, 1.2, 0), "lshoulder": -27, "rshoulder": -10, "rarm": -24, "larm": -33, "llathe": 95, "lleg": -20, "rleg": 20},
    ],
)

UNIT = ((9, 24), (12, 7), (26, 0), (40, 0), (42, 12), (47, 13), (48, 41), (53, 50), (33, 60), (15, 55))   # what the original has of it, but for its shadow


def moon(unit, size):
    """The original's own ground, with patches of its clear left edge where the unit was. Its shadow stays."""
    import make_files as m
    p = (m.pcx(f"unitpics/{unit.name}.pcx") if size > 64 else unit.button()).convert("RGB")
    n, k = p.width, p.width / 64
    a, r = np.array(p).astype(float), np.random.default_rng(4)
    gone = Image.new("L", (n, n))
    ImageDraw.Draw(gone).polygon([(x * k, y * k) for x, y in UNIT], fill=255)
    w = round(8 * k)
    new, soft = a.copy(), np.minimum.outer(*[np.minimum(np.arange(1, w + 1), np.arange(w, 0, -1)) / 2] * 2).clip(0, 1)[..., None]
    for _ in range(2):
        for y in range(0, n, w // 2):
            for x in range(0, n, w // 2):
                h, b = min(w, n - y), min(w, n - x)
                v, u = int(r.integers(2, n - w - 2)), int(r.integers(1, max(2, round(10 * k) - w)))
                new[y:y + h, x:x + b] += (a[v:v + h, u:u + b] - new[y:y + h, x:x + b]) * soft[:h, :b]
    out = Image.composite(Image.fromarray(new.astype(np.uint8)), p, gone.filter(ImageFilter.GaussianBlur(k * .5)))
    return out if n == size else out.resize((size, size), Image.LANCZOS)


PICTURE = dict(
    yaw=4.03, el=.4, far=300,                # worked out from the corners of the original
    scale=1.88, foot=(31.6, 50.4), large=dict(scale=1.98, foot=(31.3, 50.8)),
    light=(100, 1.3, 92), scene=moon,
    paint={"32xgouraud": "graynoise4", "solgradb": "graynoise3"},     # its brow is in the dark
    shadow=((0, 0), (16, -8), (24, -13), (27, -28), (18, -35), (4, -34)),
)


def adjust(mods, tier):
    """Whatever stands on the fan goes over the top of the frame, which the plain unit fills."""
    if not tier or not {"arm", "spd", "rep"} & set(mods) and tier < 5:
        return {}
    k, y = (1.57, 53.5) if {"spd", "rep"} & set(mods) or tier == 5 else (1.76, 52)
    return dict(scale=k, foot=(34 if k < 1.7 else 32, y), large=dict(scale=1.92, foot=(34 if k < 1.7 else 32, y)))
