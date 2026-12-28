"""Fink: an unarmed scout plane, a slim body with a tall fin and flat wings of the player's colour.

On the ground its outer wings (winga, wingb) stand straight up, and in flight they lie flat outside of x = 12.5, so parts on the body's wings stay
inside of x = 10.2 above the plates, and the outer wings' own plates are on the side that looks in at rest and up in flight.
"""
import numpy as np
import parts
from parts import GUN, HEAT, NANO, RUST, TEAM, tube, wedge

SKIN = ("corcam5b", "corcam5c", "corcam5d", "corve02b")
FACES = [(4, 5, 6, 7), (0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
WING = 1.7  # how high the top of the body's wings is


def slab(s, plan, low, high, tx, inset=0.):
    """A plate lying on the wing of side s: `plan` is its four corners as (x, z)."""
    c = np.mean(plan, 0)
    top = [c + (np.array(p) - c) * (1 - inset) for p in plan]
    return parts.solid([[s * x, low, z] for x, z in plan] + [[s * x, high, z] for x, z in top], FACES, tx)


def outer(s, plan, thick, tx, inset=0., low=.1):
    """A plate on the outer wing of side s, as it stands at rest: `plan` is its corners as (y, z), and it faces the body."""
    c = np.mean(plan, 0)
    top = [c + (np.array(p) - c) * (1 - inset) for p in plan]
    faces = parts.solid([[s * (12.5 - low), y, z] for y, z in plan] + [[s * (12.5 - thick), y, z] for y, z in top], FACES, tx)
    return [(p, tx[0] if parts.ways[id(p)][0] * s < -.5 else t) for p, t in faces]  # what looks in at rest is the top in flight


def armour(out, spec):
    """Thick plates over the front of the wings, and on the outer ones."""
    for s, wing in ((1, "wingb"), (-1, "winga")):
        out.body("base", "arm", slab(s, [(3.9, -7.2), (11, -3.6), (11, 2.6), (3.9, 2.6)], .9, WING + 2, TEAM, .12))
        out.band("base", "arm", lambda t: slab(s, [(6.9, -4.3), (8, -3.75), (8, 1.4), (6.9, 1.4)], WING + 1, WING + 2.3, t))
        out.body(wing, "arm", outer(s, [(4, -1.4), (10, 1.6), (10.2, 7.6), (4, 8)], 2.3, SKIN, .14) + outer(s, [(4.7, .3), (7.1, 1.5), (7.1, 6.9), (4.7, 7)], 2.45, TEAM, 0, 1.5))
        out.band(wing, "arm", lambda t: outer(s, [(7.6, 1.7), (8.9, 2.2), (8.9, 6.7), (7.6, 6.8)], 2.6, t, 0, 1.5))
    out.broken("base", "arm", slab(-1, [(4.6, -6.6), (10.9, -3.2), (9.4, 2.2), (5, 1)], WING - .4, WING + .7, (TEAM[0],) + RUST[1:], .04)
               + slab(-1, [(6, -5.2), (9.6, -3.4), (8.8, -.4), (6.4, -1.4)], WING + .6, WING + 1.6, RUST))


def speed(out, spec):
    """A jet on the wing at each side of the fin."""
    for s in (1, -1):
        x, y = s * 7.2, WING + 1.8
        out.body("base", "spd", tube((x, y, 3.2), (x, y, 4.2), 1.6, 2.1, GUN) + tube((x, y, 4.2), (x, y, 10.2), 2.2, 2.2, TEAM)
                 + tube((x, y, 11.6), (x, y, 13.6), 2.1, 1.8, GUN) + tube((x, y, 13.6), (x, y, 15.6), 1.5, 1.2, HEAT))
        out.band("base", "spd", lambda t: tube((x, y, 10.2), (x, y, 11.6), 2.5, 2.5, t))
    x, y = -7.2, WING + 1.4
    out.broken("base", "spd", tube((x, y, 4), (x, y, 10.6), 1.9, 1.8, (TEAM[0], RUST[1], TEAM[2], RUST[3]), 6) + tube((x, y, 10.4), (x - 1.8, y + 2, 14.4), 1.4, 1.6, RUST, 6))


def repair(out, spec):
    """A nano tank along the top of the body, ahead of the fin."""
    y = 6.6
    out.body("base", "rep", wedge((-1.7, 4.4, -5), (1.7, 5.8, 2.6), GUN, .2, .2, .5, .5) + tube((0, y, -5), (0, y, -7.4), 2.3, 1.5, TEAM)
             + tube((0, y, -3.9), (0, y, 1.2), 2.05, 2.05, NANO) + tube((0, y, 2.3), (0, y, 4.2), 2.3, 1.5, TEAM))
    out.band("base", "rep", lambda t: tube((0, y, -5), (0, y, -3.9), 2.5, 2.5, t) + tube((0, y, 1.2), (0, y, 2.3), 2.5, 2.5, t))


def crest(out, spec):
    """Legendary: a gold blade on each wing."""
    for s in (1, -1):
        x = s * 9.4
        out.legendary("base", wedge((x - .7, WING - .1, -2.8), (x + .7, WING + 8, 1.4), parts.stripe(parts.LEGENDARY), .3, .3, 1.7, .3, 3))


SPEC = dict(guns=[], pads=[], mat=SKIN, makers=dict(arm=armour, spd=speed, rep=repair), crest=crest)

# the plane in the game's own pictures, with a little room round it: its outline in the 96 pixel one
PLANE = [(18, 60), (25, 55), (36, 49), (36, 41), (32, 32), (32, 29), (38, 29), (50, 40), (67, 32), (72, 35), (72, 38), (66, 50), (76, 59), (76, 62), (64, 61),
         (53, 58), (27, 65), (18, 63)]
_skies = {}


def sky(unit, size):
    """The original's sky without the plane: the hole is closed from its edge inwards with the patches of the same sky that fit best."""
    if size in _skies:
        return _skies[size]
    from PIL import Image, ImageDraw, ImageFilter
    from gui import pcx
    small = size <= 64
    p = np.array((unit.button() if small else pcx("unitpics/corfink.pcx")).convert("RGB")).astype(float)
    n = len(p)
    hole = Image.new("L", (n, n))
    ImageDraw.Draw(hole).polygon([((x - 12) * .857, (y - 11.2) * .857) if small else (x, y) for x, y in PLANE], fill=255)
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


YAW, EL, FAR, LIGHT = 3.968, .5, 176, (70, 1.2, 12)
BUTTON = (12, 11.2, 74.7)  # what the button shows of the large picture: its left, top and size
SCALE, FOOT = 1.443, (54.0, 52.3)
STANCE = {"base": (2.4, 0, -5.3), "winga": (0, 0, -89), "wingb": (0, 0, 89)}
PAINT = {"32xlogos": "corcam5b", "32xgouraud": "corcam5b"}  # the wings' player's colour is olive there
now = {"roll": ((), 1)}


def dressed(unit, mods, tier):
    """The unit's triangles, with its own hull (and none of the parts) in the paint that the game's picture has: PAINT, by texture."""
    plain = {t[0].tobytes() for t in unit.triangles((), 1, STANCE)}
    usual, grey = unit.triangles(mods, tier, STANCE), type(unit).triangles.__globals__["GREY"]
    kept = dict(grey)
    grey.update(PAINT)
    try:
        own = unit.triangles(mods, tier, STANCE)
    finally:
        grey.clear()
        grey.update(kept)
    return [b if b[0].tobytes() in plain else a for a, b in zip(usual, own)]


def scene(unit, size):
    """The whole picture. The game's button is a part of its large picture, so both are drawn from one place: SCALE and FOOT are in that one's 96
    pixels. The unit that make_files draws itself is put out of the frame."""
    import view
    from PIL import Image
    mods, tier = now["roll"]
    x, y, w = BUTTON if size <= 64 else (0, 0, 96)
    k = size / w
    smaller = 1
    i = view.raster(dressed(unit, mods, tier), YAW, SCALE * k * smaller, el=EL, far=FAR)
    fx, fy = i.info["foot"]
    a, (dark, gain, light) = np.array(i).astype(float), LIGHT
    a[..., :3] = np.clip((a[..., :3] - dark) * gain + light, 0, 255)
    i, b = Image.fromarray(a.astype(np.uint8), "RGBA"), sky(unit, size).copy()
    b.paste(i, (round((FOOT[0] - x) * k - fx), round((FOOT[1] - y) * k - fy)), i)
    return b


PICTURE = dict(yaw=YAW, el=EL, scale=.2, foot=(-500, -500), shadow=False, scene=scene)


def adjust(mods, tier):
    """Tells `scene` which roll it is drawing."""
    now["roll"] = (mods, tier)
    return {}
