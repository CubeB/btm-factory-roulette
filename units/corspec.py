"""Spectre: a walking jammer, a narrow body between two leg covers. Its tongs lie along the body at rest. To jam they swing over the top until
they point ahead (a sweep 12.7 in radius about y 19.5, z 2.6, from x 2.4 to 6.4), then spin about the body's axis. So the plates stay on the
covers outside of x 6.6, the tank stays narrow along the body's top, and the stacks stand behind the sweep."""
import numpy as np
from PIL import Image, ImageDraw

import parts
import sprites
from parts import HEAT, LEGENDARY, NANO, RUST, TEAM, box, solid, stripe, tube, wedge

STEEL = ("metal3b", "noise6a", "metal3c", "noise6a")     # no graynoise3: the picture paints the toes, which have it, with another
GUN = ("graynoise2", "graynoise2", "graynoise4", "noise6d")


def cover(s, x0, x1, low, high, z0, z1, tx, f=0., b=0., end=0.):
    """A slab on the leg cover of side `s`, from x0 to x1 out and from `low` to `high` off its sloping top. Its top is drawn in at the front,
    the back and the outer end."""
    y = lambda z: 17.2 + (z - 1.8) * .11
    v = [(x0, y(z0) + low, z0), (x1, y(z0) + low, z0), (x1, y(z1) + low, z1), (x0, y(z1) + low, z1),
         (x0, y(z0 + f) + high, z0 + f), (x1 - end, y(z0 + f) + high, z0 + f), (x1 - end, y(z1 - b) + high, z1 - b), (x0, y(z1 - b) + high, z1 - b)]
    return solid([(s * x, h, z) for x, h, z in v], parts._BOX, tx)


def armour(out, spec):
    """A thick plate on each leg cover, with a skirt down its side and an apron down its front."""
    for s in (1, -1):
        faces = cover(s, 6.7, 13.5, -.6, 2.7, .4, 13.6, spec["mat"], 1.8, 1.2, 1.6) + cover(s, 7.6, 11, 2.65, 2.95, 8.2, 11.6, TEAM)
        lo, hi = sorted((s * 11.6, s * 13.3))
        faces += wedge((lo, 9.6, 1.6), (hi, 17.4, 12.6), spec["mat"], 0, 0, -.6, 0)
        lo, hi = sorted((s * 6.7, s * 12.6))
        faces += wedge((lo, 10.8, .8), (hi, 17, 2.4), spec["mat"], 0, 0, -.4, 0)
        out.body("legcover", "arm", faces)
        out.band("legcover", "arm", lambda t: cover(s, 6.65, 11.95, 2.5, 3.1, 4, 6.4, t))
    slab = lambda x0, x1, y0, y1, z0, z1, tx: box((x0, y0, z0), (x1, y1, z1), tx, .94, -.2)
    out.broken("legcover", "arm", slab(5.8, 13.6, 17.6, 19.2, .6, 10.8, RUST) + slab(7.6, 11.4, 18.9, 20, 3, 7.4, (TEAM[0],) + RUST[1:]))


def speed(out, spec):
    """Two stacks on a vent behind the body, that lean out over it."""
    at = lambda s, k: (s * (2.2 + 3.4 * k), 18.6 + 11.6 * k, 17.6 + 2.2 * k)
    faces = wedge((-2.9, 17.2, 13.4), (2.9, 23, 18.6), TEAM, .3, .3, 0, .6)
    for s in (1, -1):
        faces += tube(at(s, 0), at(s, .4), 2.2, 2.2, TEAM) + tube(at(s, .4), at(s, .68), 1.8, 1.9, GUN) + tube(at(s, .85), at(s, 1), 2.1, 2.6, GUN, 8, HEAT)
    out.body("torso", "spd", faces)
    out.band("torso", "spd", lambda t: sum((tube(at(s, .68), at(s, .85), 2.45, 2.45, t) for s in (1, -1)), []))
    # a splint across the left shin, and one down its outer side
    out.broken("lleg", "spd", box((4.4, 4.6, 6), (11.4, 6.8, 9.4), RUST, 1, -.16) + box((9.6, 1.4, 6.6), (11.8, 9.4, 9.6), RUST, 1, .14))


def repair(out, spec):
    """A nano tank along the top of the body, on a cradle."""
    at = lambda z: (0, 26.3 - (z - 5) * .12, z)
    out.body("torso", "rep", wedge((-3, 21.4, 5.4), (3, 25, 13.8), TEAM, .4, .4, .2, .2)
             + tube(at(2.8), at(4.8), 1.8, 2.7, TEAM) + tube(at(15.4), at(13), 1.8, 2.7, TEAM) + tube(at(5), at(13), 2.6, 2.6, NANO))
    out.band("torso", "rep", lambda t: tube(at(4.6), at(5.7), 2.95, 2.95, t) + tube(at(12.2), at(13.3), 2.95, 2.95, t))


def crest(out, spec):
    """Legendary: a gold fin on each leg cover."""
    for s in (1, -1):
        lo, hi = sorted((s * 8.6, s * 10.2))
        out.legendary("legcover", wedge((lo, 17.4, 6), (hi, 27, 11.4), stripe(LEGENDARY), .3, .3, 2, .8, 2.4))


SPEC = dict(
    mat=STEEL,
    makers={"arm": armour, "spd": speed, "rep": repair},
    crest=crest,
    moves=[{"ltong": 180, "rtong": 180}, {"ltong": 180, "rtong": 180, "tongspivot": (0, 0, 60)},
           {"rthigh": 50, "lthigh": -37, "legcover": (0, 0, 6), "lleg": 43, "lfoot": -6, "rfoot": -19},
           {"ltong": 90, "rtong": 90, "rthigh": -41, "lthigh": 47, "legcover": (0, 0, -6), "lleg": 19, "lfoot": -41, "rleg": 37, "rfoot": 4}],
)

# what the unit covers in the original button, in its 64 columns and rows, and its shadow in the picture, in its 96
UNIT = [(5, 13), (10, 11), (20, 7), (28, 3), (47, 3), (48, 13), (60, 15), (60, 27), (56, 34), (53, 50), (41, 61), (23, 58), (15, 56), (0, 53), (9, 43), (19, 37), (14, 31), (9, 29), (5, 23)]
SHADOW = [(52, 72), (40, 66), (52, 56), (70, 44), (84, 42), (94.9, 48), (94.9, 58), (82, 66), (66, 74)]


_plain = []


def posed(on):
    """The original picture's leg covers are closed in front with a braced panel; the game's model has them open. `adjust` puts it on just before the unit is drawn, and `scene` takes it off after."""
    serve = sprites.serve
    if _plain:
        serve.model = _plain.pop()
    if not on:
        return
    _plain.append(serve.model)
    model = serve.model

    def pieces(blob):
        got = model(blob)
        for p in got:
            if p["name"] == "legcover":
                for s in (1, -1):
                    n = len(p["v"])
                    p["v"] = [*p["v"], *[tuple(a - b for a, b in zip(v, (0, 15, 5))) for v in ((s * 4, 17.2, 1.8), (s * 11.5, 17.2, 1.8), (s * 11.5, 11.3, 2.4), (s * 4, 11.3, 2.4))]]
                    p["f"] = [*p["f"], dict(t="spectre front", c=0, i=[n, n + 1, n + 2, n + 3])]
        return got
    serve.model = pieces


def scene(unit, size):
    """The original picture with the Spectre taken out: each row filled from what is left of it at both sides, the nearer the likelier. The
    button's own ground is the picture's, dot for dot, from column 17 and row 16."""
    import make_files as m
    posed(False)
    p = np.array(m.pcx(f"unitpics/{unit.name}.pcx").convert("RGB"))
    n, r = p.shape[0], np.random.default_rng(4)
    hole = Image.new("L", (n, n))
    D = ImageDraw.Draw(hole)
    D.polygon([(x * .9675 + 17.2, y * .98 + 16) for x, y in UNIT], fill=255)
    D.polygon(SHADOW, fill=255)
    hole, o = np.array(hole) > 0, p.copy()
    for y in range(n):
        xs = np.flatnonzero(hole[y])
        if not len(xs):
            continue
        x, end = xs[0], xs[-1] + 1
        first, last = x, end
        while x < end:
            w = min(int(r.integers(2, 6)), end - x)
            right = n - 2 - last > 6 and r.random() < (x - first) / (last - first)
            row = int(np.clip(y + r.integers(-1, 2), 2, n - 3))
            a, b = (last, n - 2) if right else (2, first)
            some = [c for c in range(a, b - w) if not hole[row, c:c + w].any()]
            if not some:
                row, some = y, list(range(a, max(a + 1, b - w)))
            c = int(r.choice(some))
            o[y, x:x + w] = p[row, c:c + w]
            x += w
    o = Image.fromarray(o)
    return o.crop((17, 16, 81, 80)) if size == m.SMALL else o.resize((size, size), Image.LANCZOS)


PICTURE = dict(
    yaw=2.55, el=.41, far=400,               # worked out from the corners of the original
    scale=1.874, foot=(26, 52.7),
    large=dict(scale=1.21, foot=(28.1, 45)),
    # the covers are braced with a cross in the original, the toes are lit and the tops of the feet dark
    paint={"spectre front": "noise2c", "armpanel4": "noise2b", "noise6c": "noise2c", "graynoise3": "noise5b", "armv3b": "noise5d", "colorslt": "graynoise2", "metal3c": "graynoise3"},
    light=(84, 1.3, 92),
    scene=scene,
    shadow=[(0, 2), (14, -6), (26, -22), (38, -22), (38, -8), (26, 2), (14, 7)],
)


def adjust(mods, tier):
    """The plain unit fills the button, so what stands on it needs a smaller one there. The large picture has the room."""
    posed(True)
    if not mods or not tier:
        return {}
    scale, foot = (1.42, (27, 55)) if "spd" in mods else (1.6, (27, 54)) if tier == 5 or "rep" in mods else (1.68, (26, 53.5))
    return dict(scale=scale, foot=foot, large=dict(scale=PICTURE["large"]["scale"] * PICTURE["scale"] / scale, foot=(28.1, 46.5)))
