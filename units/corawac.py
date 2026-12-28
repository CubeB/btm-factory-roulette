"""Vulture: an unarmed radar plane, a wide flat hull with a big dish on it.

The dish spins about (0, 6) and sweeps a circle of 11.2 round there above y 7.5, so parts stay lower than that or outside of it. The outer wings (lwing,
rwing) stand straight up on the ground and lie flat outside of x = 14 in flight: their plates are on the side that looks in at rest and up in the air.
"""
import numpy as np
import parts
from parts import GUN, HEAT, NANO, RUST, TEAM, tube, wedge

SKIN = ("corcam5b", "corcam5c", "corcam5c", "corcam5d")
FRONT = (SKIN[0], TEAM[1], SKIN[2], SKIN[3])  # a plate over the wing's front edge, which has the player's colour


def over(x):
    """How high the top of the hull's wing is."""
    return 5 - .227 * (abs(x) - 5.2)


def slab(s, plan, low, high, tx, inset=0.):
    """A plate that lies on the hull's wing of side s: `plan` is its four corners as (x, z), `low` and `high` give its height at an x."""
    c = np.mean(plan, 0)
    top = [c + (np.array(p) - c) * (1 - inset) for p in plan]
    return parts.solid([[s * x, low(x), z] for x, z in plan] + [[s * x, high(x), z] for x, z in top], parts._BOX, tx)


def outer(s, plan, low, high, tx, inset=0.):
    """A plate on the outer wing of side s, as it stands at rest: `plan` is its corners as (y, z), `low` and `high` how far it is off the wing."""
    c = np.mean(plan, 0)
    top = [c + (np.array(p) - c) * (1 - inset) for p in plan]
    at = lambda y, h: s * (14.1 + .125 * (y - 3) - h)
    faces = parts.solid([[at(y, low), y, z] for y, z in plan] + [[at(y, high), y, z] for y, z in top], parts._BOX, tx)
    return [(p, tx[0] if parts.ways[id(p)][0] * s < -.5 else t) for p, t in faces]  # what looks in at rest is the top in flight


def armour(out, spec):
    """Thick plates round the front of the hull's wings, and on the outer ones."""
    up = lambda h: lambda x: over(x) + h
    for s, wing in ((1, "lwing"), (-1, "rwing")):
        out.body("base", "arm", slab(s, [(5.4, -10.9), (13.8, -2.8), (13.8, 6), (5.4, 6)], lambda x: .9, up(1.9), FRONT, .09)
                 + slab(s, [(6.4, -5.4), (9.4, -2.6), (9.4, 4.6), (6.4, 4.6)], over, up(2.2), TEAM))
        out.band("base", "arm", lambda t: slab(s, [(10.2, -2.2), (12, -.5), (12, 5), (10.2, 5)], over, up(2.3), t))
        out.body(wing, "arm", outer(s, [(4.6, 2.2), (14, 2.2), (14, 8.2), (4.6, 12.4)], -.4, 1.8, SKIN, .13) + outer(s, [(5.8, 3.4), (8.8, 3.4), (8.8, 9.2), (5.8, 10.6)], 1.5, 2.05, TEAM))
        out.band(wing, "arm", lambda t: outer(s, [(9.7, 3), (11.5, 3), (11.5, 8.2), (9.7, 9)], 1.5, 2.15, t))
    out.broken("base", "arm", slab(1, [(6, -4.6), (13.4, 1), (12, 6.6), (6.8, 5)], up(-.4), up(1), (TEAM[0],) + RUST[1:], .05)
               + slab(1, [(7.4, -2.2), (11.8, 1.2), (10.8, 4), (7.6, 3)], up(.9), up(2), RUST))


def speed(out, spec):
    """A jet on the back of the hull's wing at each side of the dish."""
    for s in (1, -1):
        x, y = s * 11.8, 5.8
        out.body("base", "spd", tube((x, y, 10), (x, y, 11.8), 1.5, 2.4, GUN) + tube((x, y, 11.8), (x, y, 16.6), 2.4, 2.4, TEAM)
                 + tube((x, y, 18.2), (x, y, 21), 2.4, 2.1, GUN) + tube((x, y, 21), (x, y, 23), 1.8, 1.4, HEAT))
        out.band("base", "spd", lambda t: tube((x, y, 16.6), (x, y, 18.2), 2.75, 2.75, t))
    x, y = 11.5, 5.4
    out.broken("base", "spd", tube((x, y, 9), (x, y, 15.6), 2, 1.9, (TEAM[0], RUST[1], TEAM[2], RUST[3]), 6) + tube((x, y, 15.4), (x + 2, y + 2, 20), 1.6, 1.8, RUST, 6))


def repair(out, spec):
    """A nano tank across the hull, ahead of the dish."""
    y, z = 9.3, -8.6
    out.body("base", "rep", wedge((-3, 6, z - 2), (3, 8.2, z + 1.9), GUN, .3, .3, .3, .3) + tube((3, y, z), (5.4, y, z), 2.4, 1.6, TEAM)
             + tube((-3, y, z), (-5.4, y, z), 2.4, 1.6, TEAM) + tube((-3, y, z), (3, y, z), 2.15, 2.15, NANO))
    out.band("base", "rep", lambda t: tube((2.2, y, z), (3.5, y, z), 2.6, 2.6, t) + tube((-2.2, y, z), (-3.5, y, z), 2.6, 2.6, t))


def crest(out, spec):
    """Legendary: a gold blade on each wing, just outside of the dish's sweep."""
    for s in (1, -1):
        x = s * 11.2
        out.legendary("base", wedge((x - .8, 2, -3.8), (x + .8, 14, .4), parts.stripe(parts.LEGENDARY), .3, .3, 1.8, .4, 3))


def flying(turn):
    return {"lwing": (0, 0, 90), "rwing": (0, 0, -90), "radar": (0, turn, 0)}


SPEC = dict(guns=[], pads=[], mat=SKIN, makers=dict(arm=armour, spd=speed, rep=repair), crest=crest, moves=[flying(0), flying(30), flying(57), {"radar": (0, 90, 0)}])

YAW, EL, LIGHT = 2.623, .447, (40, 1.08, 30)
SCALE, FOOT = 1.745, (45.8, 53.5)  # in the 96 pixels of the large picture, of which the button is the whole, smaller
# the hull's paint in the game's own picture, where the light comes from its right: right wing, hull's right half, left half, left wing
PAINTS = ((-14, {"colorsdk": "corcam4d"}), (0, {"colorsmd": "corcam4d"}), (14, {"colordk2": "corcam5d"}), (99, {"colorsdk": "corcam5d", "corcam5b": "corcam5c"}))
now = {"roll": ((), 1)}
_skies = {}


def drawn(unit, mods, tier, k):
    """The unit in the air at k times the size of the 96 pixel picture. Its own hull has the paint of the game's picture, by where a face is."""
    import view
    kept = unit.pose.get("paint", {})

    def look(paint, *roll):
        unit.pose["paint"] = paint
        return unit.triangles(*roll, flying(0))
    try:
        plain = {t[0].tobytes() for t in look({}, (), 1)}
        tris, own = look({}, mods, tier), [(x, look(p, mods, tier)) for x, p in PAINTS]
    finally:
        unit.pose["paint"] = kept
    for i, t in enumerate(tris):
        if t[0].tobytes() in plain:
            tris[i] = next(q[i] for x, q in own if t[0][:, 0].mean() < x)
    glass = parts.skin("corv01a").astype(float)  # the canopy: a darker frame there, and its yellow is deeper
    amber = np.ptp(glass, axis=2, keepdims=True) > 50
    glass_there = np.where(amber, glass * (.98, .84, .7), glass * .74)
    tris = [(v, uv, glass_there if t is not None and np.array_equal(t, glass) else t, c) for v, uv, t, c in tris]
    return view.raster(tris, YAW, SCALE * k, el=EL)


def sky(unit, size):
    """The original's sky without the plane: the hole is closed from its edge inwards with the patches of the same sky that fit best."""
    if size in _skies:
        return _skies[size]
    from PIL import Image, ImageFilter
    from gui import pcx
    p = np.array((unit.button() if size <= 64 else pcx(f"unitpics/{unit.name}.pcx")).convert("RGB")).astype(float)
    n = len(p)
    k = n / 96
    i, hole = drawn(unit, (), 1, k), Image.new("L", (n, n))
    hole.paste(255, (round(FOOT[0] * k - i.info["foot"][0]), round(FOOT[1] * k - i.info["foot"][1])), i.getchannel("A"))
    todo = np.array(hole.filter(ImageFilter.MaxFilter(7))) > 0
    R, S = 3, 7
    view = np.lib.stride_tricks.sliding_window_view
    pad = np.ones((n, n), bool)
    pad[2:-2, 2:-2] = False
    todo |= pad  # the button's frame too
    clean = ~view(todo, (S, S)).any((2, 3))
    source = view(p, (S, S), (0, 1))[clean].transpose(0, 2, 3, 1).copy()  # every patch with only sky in it
    where = np.argwhere(clean) + R
    while todo.any():
        known = view(np.pad(~todo, R), (S, S)).sum((2, 3)) * todo
        y, x = np.unravel_index(known.argmax(), known.shape)
        y, x = np.clip([y, x], R, n - 1 - R)
        box = (slice(y - R, y + R + 1), slice(x - R, x + R + 1))
        have = ~todo[box]
        far = np.hypot(*(where - (y, x)).T)
        cost = (((source - p[box]) ** 2).sum(3) * have).sum((1, 2)) / max(have.sum(), 1) + far * 25
        p[box] = np.where(have[..., None], p[box], source[cost.argmin()])
        todo[box] = False
    _skies[size] = Image.fromarray(p.astype(np.uint8)).resize((size, size), Image.LANCZOS)
    return _skies[size]


def scene(unit, size):
    """The whole picture. The unit that make_files draws itself is put out of the frame."""
    from PIL import Image
    k = size / 96
    i, b = drawn(unit, *now["roll"], k), sky(unit, size).copy()
    fx, fy = i.info["foot"]
    a, (dark, gain, light) = np.array(i).astype(float), LIGHT
    a[..., :3] = np.clip((a[..., :3] - dark) * gain + light, 0, 255)
    i = Image.fromarray(a.astype(np.uint8), "RGBA")
    b.paste(i, (round(FOOT[0] * k - fx), round(FOOT[1] * k - fy)), i)
    return b


PICTURE = dict(yaw=YAW, el=EL, scale=.2, foot=(-500, -500), shadow=False, scene=scene)


def adjust(mods, tier):
    """Tells `scene` which roll it is drawing."""
    now["roll"] = (tuple(mods), tier)
    return {}
