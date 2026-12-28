"""Peeper: an unarmed scout plane, a thin delta wing with a narrow body on it and two fins of the player's colour.

In flight its wing tips (wingp1, wingp2) swing back about (6.9, 10.3), so parts stay on the wing inside of x + .81 z = 15.
"""
import numpy as np
import parts
from parts import GUN, HEAT, NANO, RUST, TEAM, tube, wedge

SKIN = ("camob4", "arctcam2", "arctcam3", "arctcam4")
FACES = [(4, 5, 6, 7), (0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def over(x):
    """How high the top of the wing is."""
    return 3.2 + .279 * (abs(x) - 2)


def under(x):
    return 1.3 + .383 * (abs(x) - 2)


def slab(s, plan, low, high, tx, inset=0.):
    """A plate that lies on the wing of side s: `plan` is its four corners as (x, z), `low` and `high` give its height at an x."""
    c = np.mean(plan, 0)
    top = [c + (np.array(p) - c) * (1 - inset) for p in plan]
    return parts.solid([[s * x, low(x), z] for x, z in plan] + [[s * x, high(x), z] for x, z in top], FACES, tx)


def armour(out, spec):
    """Thick plates round the front edges of the wings."""
    for s in (1, -1):
        out.body("base", "arm", slab(s, [(3.3, -10), (12.2, .8), (11.2, 4.2), (3.3, 2.6)], lambda x: under(x) - .8, lambda x: over(x) + 1.9, SKIN, .13)
                 + slab(s, [(4.3, -4.4), (7.2, -.9), (7.2, 2), (4.3, 1.4)], over, lambda x: over(x) + 2.15, TEAM))
        out.band("base", "arm", lambda t: slab(s, [(8, -2.4), (9.6, -.4), (9.6, 2.7), (8, 2.3)], over, lambda x: over(x) + 2.25, t))
    out.broken("base", "arm", slab(-1, [(4.2, -6.4), (11.4, -1), (9.4, 4), (4.6, 1)], over, lambda x: over(x) + .9 + .1 * (x - 4), RUST, .06)
               + slab(-1, [(5.6, -2.2), (9, -.4), (8, 2.4), (5.6, 1.6)], over, lambda x: over(x) + 1.9, RUST))


def speed(out, spec):
    """A jet on the wing at each side of the fins."""
    for s in (1, -1):
        x, y = s * 5.1, over(5) + 1.4
        out.body("base", "spd", tube((x, y, 3.4), (x, y, 5), 1.2, 1.95, GUN, 8, None) + tube((x, y, 5), (x, y, 9.2), 1.95, 1.95, TEAM)
                 + tube((x, y, 10.6), (x, y, 12.8), 1.9, 1.6, GUN) + tube((x, y, 12.8), (x, y, 14.6), 1.35, 1.1, HEAT))
        out.band("base", "spd", lambda t: tube((x, y, 9.2), (x, y, 10.6), 2.25, 2.25, t))
    x, y = -5, over(5) + .9
    out.broken("base", "spd", tube((x, y, 4.4), (x, y, 9.6), 1.7, 1.5, RUST, 6) + tube((x, y, 9.4), (x - 1.6, y + 1.8, 13), 1.2, 1.4, RUST, 6))


def repair(out, spec):
    """A nano tank along the top of the body."""
    y = 6
    out.body("base", "rep", wedge((-1.5, 4.6, -6), (1.5, 5.6, 1.6), GUN, .2, .2, .5, .5) + tube((0, y, -5.4), (0, y, -7.6), 2, 1.3, TEAM)
             + tube((0, y, -4.4), (0, y, .2), 1.8, 1.8, NANO) + tube((0, y, 1.2), (0, y, 3.2), 2, 1.3, TEAM))
    out.band("base", "rep", lambda t: tube((0, y, -5.4), (0, y, -4.4), 2.15, 2.15, t) + tube((0, y, .2), (0, y, 1.2), 2.15, 2.15, t))


def crest(out, spec):
    """Legendary: a gold blade on each wing."""
    for s in (1, -1):
        x, y = s * 11.2, over(11.2)
        out.legendary("base", wedge((x - .7, y - .2, -.2), (x + .7, y + 7.6, 4), parts.stripe(parts.LEGENDARY), .3, .3, 1.7, .3, 3))


SPEC = dict(guns=[], pads=[], mat=SKIN, makers=dict(arm=armour, spd=speed, rep=repair), crest=crest)

# the plane in the game's own pictures, with a little room round it: its outline in the 96 pixel one
PLANE = [(16, 41), (26, 45), (34, 46), (33, 38), (37, 38), (41, 43), (41, 36), (45, 36), (47, 34), (46, 27), (55, 26), (66, 31), (68, 54), (73, 61), (71, 68),
         (64, 66), (57, 62), (30, 57), (20, 52), (16, 46)]
_skies = {}


def sky(unit, size):
    """The original's sky without the plane: the hole is closed from its edge inwards with the patches of the same sky that fit best."""
    if size in _skies:
        return _skies[size]
    from PIL import Image, ImageDraw, ImageFilter
    from gui import pcx
    small = size <= 64
    p = np.array((unit.button() if small else pcx("unitpics/armpeep.pcx")).convert("RGB")).astype(float)
    n = len(p)
    hole = Image.new("L", (n, n))
    ImageDraw.Draw(hole).polygon([((x - 14.7) * 1.066, (y - 19.7) * 1.066) if small else (x, y) for x, y in PLANE], fill=255)
    todo = np.array(hole.filter(ImageFilter.MaxFilter(3))) > 0
    rim = 1
    R, S = 3, 7
    view = np.lib.stride_tricks.sliding_window_view
    pad = np.zeros((n, n), bool)
    pad[:rim] = pad[-rim:] = True
    pad[:, :rim] = pad[:, -rim:] = True
    clean = ~view(todo | pad, (S, S)).any((2, 3))
    source = view(p, (S, S), (0, 1))[clean].transpose(0, 2, 3, 1).copy()  # every patch with only sky in it
    where = np.argwhere(clean) + R
    while todo.any():
        known = view(np.pad(~todo, R), (S, S)).sum((2, 3)) * todo
        y, x = np.unravel_index(known.argmax(), known.shape)
        y, x = np.clip([y, x], R, n - 1 - R)
        box = (slice(y - R, y + R + 1), slice(x - R, x + R + 1))
        have = ~todo[box]
        if have.all():
            break
        far = np.hypot(*(where - (y, x)).T)
        cost = (((source - p[box]) ** 2).sum(3) * have).sum((1, 2)) / max(have.sum(), 1) + far * 25
        best = source[cost.argmin()]
        p[box] = np.where(have[..., None], p[box], best)
        todo[box] = False
    _skies[size] = Image.fromarray(p.astype(np.uint8)).resize((size, size), Image.LANCZOS)
    return _skies[size]


FOOT, LIGHT = (40.2, 37.2), (20, 1, 10)
STANCE = {"base": (10.8, 0, -8.4), "wingp1": (0, 51.6, 0), "wingp2": (0, -51.6, 0)}
PAINT = {"arm3b": "camob1", "arctcam1": "camob1", "metal3d": "metal3c"}

now = {}  # the roll that `picture` is drawing: it calls adjust just before scene


def scene(unit, size):
    """The sky with the unit on it. It is drawn here and not by `picture`, which has no way to use other textures: the original's
    wings are plain olive, and its nose is dark grey."""
    import view
    from PIL import Image
    shared = type(unit).triangles.__globals__["GREY"]
    usual, k = dict(shared), size / 64
    shared.update(PAINT)
    try:
        tris = unit.triangles(*now["roll"], STANCE)
    finally:
        shared.clear()
        shared.update(usual)
    i = view.raster(tris, PICTURE["yaw"], PICTURE["scale"] * k, el=PICTURE["el"], far=PICTURE["far"])
    a = np.array(i).astype(float)
    dark, gain, light = LIGHT
    a[..., :3] = np.clip((a[..., :3] - dark) * gain + light, 0, 255)
    u, b = Image.fromarray(a.astype(np.uint8), "RGBA"), sky(unit, size).convert("RGB")
    b.paste(u, (round(FOOT[0] * k - i.info["foot"][0]), round(FOOT[1] * k - i.info["foot"][1])), u)
    return b


# `foot` keeps the plane that `picture` draws out of the frame
PICTURE = dict(yaw=3.941, el=.5, far=76, scale=1.59, foot=(-900, -900), stance=STANCE, shadow=False, scene=scene)


def adjust(mods, tier):
    """Tells `scene` the roll. With every part on it, the plane stays inside the frame."""
    now["roll"] = (mods, tier)
    return {}
