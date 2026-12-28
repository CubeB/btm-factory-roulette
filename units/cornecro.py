"""Necro, the Resurrection Kbot: its right forearm ends in the nano lathe, its left in a claw. To work it swings both arms ahead and leans its
head back until the tip comes down behind its neck, so the middle of its back stays empty and all else stands to either side."""
import functools

import numpy as np
from PIL import Image, ImageDraw

import parts
from parts import GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

STEEL = ("graynoise1", "graynoise2", "graynoise3", "noise6d")
FED = (TEAM[0], VENT[1], TEAM[2], VENT[3])


def on_arm(s, u0, u1, z0, z1, low, high, tx, inset=0., narrow=0.):
    """A plate on the slope of an upper arm on side `s`: from u0 to u1 of the way down it, from `low` to `high` above it, drawn in by `inset` at
    its top and by `narrow` at the outer end."""
    def at(u, z, h):
        return s * (7.2 + 6.4 * u + .75 * h), 29.5 - 7.3 * u + .66 * h, z
    i, n, d = inset, narrow, inset * .1
    return solid([at(u0, z0, low), at(u1, z0 + n, low), at(u1, z1 - n * .5, low), at(u0, z1, low),
                  at(u0 + d, z0 + i, high), at(u1 - d, z0 + i + n, high), at(u1 - d, z1 - i - n * .5, high), at(u0 + d, z1 - i, high)], parts._BOX, tx)


def armour(out, spec):
    """A thick plate over each upper arm, in the player's colour as the arm is, and a guard on the front of each foot."""
    for s, piece, foot in ((1, "luparm", "lfoot"), (-1, "ruparm", "rfoot")):
        out.body(piece, "arm", on_arm(s, -.02, .98, -1.8, 8.6, -.4, 2.7, TEAM, 1.1, 1.2))
        out.band(piece, "arm", lambda t: on_arm(s, .36, .6, -1.7, 8.9, .2, 3.1, t, .7, .6))
        fin = [(s * x, y, z) for x, y, z in ((8.2, 29.6, 1), (10, 28, 1), (10, 28, 6), (8.2, 29.6, 6), (9, 39, 5.6), (9.8, 39, 5.6), (9.8, 39, 8.4), (9, 39, 8.4))]
        out.legendary(piece, solid(fin, parts._BOX, stripe(LEGENDARY)))
        v = [(1.6, 1.2, -7.4), (8.9, 1.2, -7.4), (8.9, 1.2, -9.6), (1.6, 1.2, -9.6), (2.4, 8.6, -4.2), (7.9, 8.6, -4.2), (7.9, 8, -6.2), (2.4, 8, -6.2)]
        out.body(foot, "arm", solid([(s * x, y, z) for x, y, z in v], parts._BOX, STEEL))
    out.broken("ruparm", "arm", on_arm(-1, .05, .8, -1.2, 4, .1, 1.5, RUST) + on_arm(-1, .3, 1, 2, 7.6, .8, 2.2, (TEAM[0],) + RUST[1:]))


def building(out, spec):
    """A big emitter on the front of the lathe's arm, and one on the outside of the claw's. They look ahead when the arms are up."""
    d = np.array((0, -.82, -.57))
    for k, (x, y, z, piece) in enumerate(((-14.8, 16.4, -1, "rarm"), (19.6, 17.4, 2.6, "larm"))):
        c = np.array((x, y, z))
        at = lambda n: c + d * n
        out.body(piece, "bld", wedge((x - 2.4, y - 1.6, z - 1.2), (x + 2.4, y + 4, z + 4.4), FED, .4, .4, 1.4, .4) + tube(at(-1), at(2.6), 1.8, 1.8, GUN) + tube(at(4), at(9), 2.5, 1.2, NANO))
        out.band(piece, "bld", lambda t: tube(at(2.6), at(4), 2.8, 2.8, t))
        if not k:
            out.broken(piece, "bld", tube(at(-2.4), at(3), 2.2, 2, RUST, 6) + tube(at(2.6), at(6.6) + (2.4, -1, 0), 1.4, 1.2, RUST, 6))


def speed(out, spec):
    """Two tall exhausts behind the shoulders, each on a block of its own."""
    faces, bands = [], []
    for s in (1, -1):
        lo, hi = sorted((s * 2.6, s * 6.8))
        faces += wedge((lo, 20.4, 4.6), (hi, 27.6, 10.2), VENT, .4, .4, 0, 1)
        p, q = np.array((s * 4.8, 23, 8.6)), np.array((s * 6, 37, 10.6))
        at = lambda k: p + (q - p) * k
        faces += tube(at(0), at(.68), 1.8, 1.9, GUN) + tube(at(.79), at(1), 2.1, 2.5, GUN, 8, HEAT)
        bands.append((at(.68), at(.79)))
    out.body("torso", "spd", faces)
    out.band("torso", "spd", lambda t: sum((tube(a, b, 2.5, 2.5, t) for a, b in bands), []))
    out.broken("rfoot", "spd", box((-10.8, 1, -6), (-9, 10.4, -3), RUST, 1, -.14) + box((-10.2, 4, -8.4), (-3.4, 6, -3.4), RUST, 1, .12))


def repair(out, spec):
    """A nano tank along the top of the torso on each side of the head."""
    faces, rings = [], []
    for s in (1, -1):
        at = lambda z: (s * 4.9, 30.2, z)
        faces += tube(at(-5), at(-2.9), 1.5, 2.1, TEAM) + tube(at(6), at(3.9), 1.5, 2.1, TEAM) + tube(at(-2.9), at(3.9), 1.95, 1.95, NANO)
        rings += [(at(-3.4), at(-2.2)), (at(3.2), at(4.4))]
    out.body("torso", "rep", faces)
    out.band("torso", "rep", lambda t: sum((tube(a, b, 2.3, 2.3, t) for a, b in rings), []))


WORK = {"luparm": -81.5, "ruparm": -74.2, "head": -36.5, "rarm": 7.3, "lathe": -24.9, "larm": 35.9}   # from its script, as are the others

SPEC = dict(
    mat=STEEL,
    makers={"bld": building, "arm": armour, "spd": speed, "rep": repair},
    moves=[WORK, {"luparm": 27.4, "ruparm": 27.4, "head": -31, "rarm": -56.6, "lathe": 14.6, "larm": -45},
           {"hip": 5.2, "luparm": -65, "ruparm": 63.8, "lleg": 70.8, "rleg": 6.7, "rfoot": -12, "lfoot": -25.5, "rarm": -102, "lathe": 19.4, "larm": 11.9},
           {"hip": 10.9, "luparm": -39, "ruparm": 7.3, "lleg": 16.4, "rleg": -30.4, "head": 9.7, "rfoot": -9.7, "lfoot": -26, "rarm": -30, "lathe": -18, "larm": 23}],
)

# the unit and its shadow in the original, of 96
HOLE = [(23, 11), (42, 1), (58, 4), (80, 14), (85, 22), (96, 22), (96, 48), (90, 57), (84, 70), (75, 77), (57, 83), (36, 89), (26, 80), (16, 87), (9, 84), (0, 60), (0, 54), (4, 30)]


@functools.cache
def scene(unit, size):
    """The game's own ground, with runs of it from about the same height laid over the unit and its shadow."""
    from make_files import pcx
    a = np.array(unit.button() if size == 64 else pcx(f"unitpics/{unit.name}.pcx").convert("RGB"))
    n = len(a)
    k = n / 96
    hole = Image.new("L", (n, n))
    ImageDraw.Draw(hole).polygon([(x * k, y * k) for x, y in HOLE], fill=255)
    hole, edge, r = np.array(hole) > 0, max(1, round(1.4 * k)), np.random.default_rng(5)
    good = ~hole
    good[:edge] = good[-edge:] = good[:, :edge] = good[:, -edge:] = False
    runs = {w: np.argwhere(np.all([good[:, j:n - 5 + j] for j in range(w)], 0)) for w in (1, 2, 3, 4)}
    out = a.copy()
    for y in range(n):
        x = 0
        while x < n:
            w = min(int(r.integers(2, 5)), n - x)
            if hole[y, x:x + w].any():
                run = runs[w]
                near = run[np.abs(run[:, 0] - y) <= max(3, np.sort(np.abs(run[:, 0] - y))[60])]
                v, u = near[r.integers(len(near))]
                out[y, x:x + w] = a[v, u:u + w]
            x += w
    return Image.fromarray(out).resize((size, size), 0)


PICTURE = dict(
    yaw=3.6, el=.68, far=200,                # worked out from the corners of the original
    scale=1.395, foot=(31.2, 47), large_x=0,
    scene=scene,
    shadow=[(-20, 7), (-6, 1), (6, 5), (19, 5), (25, 2), (29, -9), (46, -17), (46, -37), (22, -37), (0, -14), (-14, 0)],
    light=(80, 1.2, 82),
    paint={"noise2c": "graynoise4", "noise2a": "graynoise1", "32xgouraud": "graynoise4"},
)


def adjust(mods, tier):
    """The exhausts and fins stand up behind the head, which is near the top of the frame as it is."""
    if tier in (0, 1) or not mods:
        return {}
    if "spd" in mods or tier == 5:
        return dict(scale=1.19, foot=(30.8, 49.5))
    return dict(scale=1.33, foot=(31, 47.6))
