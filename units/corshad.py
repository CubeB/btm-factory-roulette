"""Shadow: a bomber whose wings stand up beside it at rest, as in its picture, and fall flat to its sides in flight. What is their outer
side at rest is their underside in the air, so the bombs hang there; the plates and gold tips go round the wings and turn with them, and
the rest is on the hull and the fixed roots, inside of the wings and clear of the fins in the player's colour."""
import numpy as np

import parts
from parts import GUN, HEAT, NANO, RUST, TEAM, VENT, box, solid, tube, wedge

SKIN = ("corcam5b", "corcam6b", "corcam5c", "plain")
WINGS = {1: "wingb", -1: "winga"}
HX, HY, HZ = 13.98, 1.86, 12.83  # the wings' hinges
ROOT, HULL = 4.4, 9.0            # the tops of the fixed roots and the hull


def lead(y):
    """Where a wing's front edge is, so high above its hinge."""
    return HZ - 12.5 + .904 * y


def thick(y):
    return 2.5 * min(1, max(0, 1 - (y - 7.9) / 10))


def round_wing(s, y0, y1, d0, d1, tx, out=1., ahead=1.2):
    """A slab round the front of a wing, from y0 to y1 above its hinge, d0 deep at the bottom and d1 at the top."""
    v = []
    for y, d in ((y0, d0), (y1, d1)):
        a, i = lead(y) - ahead, thick(y) + out
        v += [[s * (HX - i), HY + y, a + i * 1.1], [s * (HX + out), HY + y, a], [s * (HX + out), HY + y, a + d], [s * (HX - i), HY + y, a + d]]
    return solid(v, parts._BOX, tx)


def damage(out, spec):
    """A heavy bomb under each wing, its nose out ahead. Scrap: one bent and rusty."""
    r, x, y, z = 3.1, HX + 5.3, HY + 8.2, -7.5
    for s, piece in WINGS.items():
        at = lambda k: (s * x, y, z + k)
        out.body(piece, "dmg", tube(at(12.5), at(3.5), r, r, GUN) + tube(at(3.5), at(0), r, r * .4, GUN) + tube(at(15.5), at(25), r, r * .5, GUN)
                 + wedge((s * x - .6, y - 4.4, z + 21), (s * x + .6, y + 4.4, z + 26.5), GUN) + box((min(s * HX, s * x), y - .8, z + 16), (max(s * HX, s * x), y + .8, z + 22), GUN))
        out.band(piece, "dmg", lambda t: tube(at(12.5), at(15.5), r * 1.13, r * 1.13, t))
    out.broken("wingb", "dmg", tube((x, y, 14), (x, y, 1), 2.4, 2.7, RUST, 6) + tube((x, y, 1.4), (x + 1.5, y - 2.4, -6), 2.4, 1.1, RUST, 6) + box((HX, y - .8, 8), (x, y + .8, 13), RUST))


def rate(out, spec):
    """A bomb rack on each wing's root: a box, and two small bombs ready ahead of it. Scrap: one torn open."""
    for s in (1, -1):
        x = s * 7.5
        out.body("base", "rate", wedge((x - 2.35, ROOT - .4, 1), (x + 2.35, ROOT + 5, 10), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .5, .5, .9, 1.4)
                 + sum((tube((x + d, ROOT + 2.2, 1.6), (x + d, ROOT + 2.2, -5), 1.15, 1.15, GUN, 6) + tube((x + d, ROOT + 2.2, -5), (x + d, ROOT + 2.2, -8), 1.15, .35, GUN, 6) for d in (-1.25, 1.25)), []))
        out.band("base", "rate", lambda t: wedge((x - 2.1, ROOT + 4.8, 3.2), (x + 2.1, ROOT + 5.5, 6.6), t, .3, .3))
    out.broken("base", "rate", box((5.9, ROOT - .2, 1.6), (10.6, ROOT + 4, 9.5), (TEAM[0],) + RUST[1:], .85, -.2) + tube((8.2, ROOT + 1.8, 2), (9.8, ROOT + .8, -6), 1.2, 1.1, RUST, 6))


def armour(out, spec):
    """Two sloped plates round the front of each wing, one above the other. Scrap: a loose sheet."""
    for s, piece in WINGS.items():
        out.body(piece, "arm", round_wing(s, 2.7, 8.1, 14.5, 13, SKIN, 1.5, 1.8) + round_wing(s, 9.5, 14.2, 12, 8.5, SKIN, 1.2, 1.5)
                 + round_wing(s, 3.7, 6.9, 9.6, 9, TEAM, 1.7, -1.2))
        out.band(piece, "arm", lambda t: round_wing(s, 7.7, 10, 13.2, 12, t, 1.9, 2.3))
    out.broken("wingb", "arm", box((HX - .3, HY + 2, 7), (HX + 1.1, HY + 10, 17), RUST, .9, .1) + box((HX + .9, HY + 4, 9), (HX + 2, HY + 8, 14), RUST, 1, .1))


def speed(out, spec):
    """Two rockets along the back of the hull. Scrap: a bent splint there."""
    faces, bands = wedge((-2.9, HULL - 1, 6.5), (2.9, HULL + 3, 13.5), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .5, .5, 2, .5), []
    for s in (1, -1):
        p, q = np.array([s * 2.2, HULL + 1.9, 9]), np.array([s * 3, HULL + 4.2, 26])
        at = lambda k: p + (q - p) * k
        faces = faces + tube(p, at(.6), 1.9, 2.1, GUN) + tube(at(.76), q, 2.2, 2.6, GUN, 8, HEAT)
        bands.append((at(.6), at(.76)))
    out.body("base", "spd", faces)
    out.band("base", "spd", lambda t: sum((tube(a, b, 2.55, 2.55, t) for a, b in bands), []))
    out.broken("base", "spd", box((1.2, HULL - 2.6, 5), (5.4, HULL - .4, 18), RUST, 1, -1.05) + box((-2.4, HULL - .4, 9), (3, HULL + .9, 12.5), RUST, 1, -.12))


def repair(out, spec):
    """A nano tank along the front of the hull's top."""
    y, a, b, r = HULL + 2.5, -9.5, 5.2, 2.8
    out.body("base", "rep", wedge((-1.6, HULL - .2, -7), (1.6, HULL + .8, 3), GUN) + tube((0, y, a + 3), (0, y, a), r * 1.08, r * .7, TEAM)
             + tube((0, y, b - 3), (0, y, b), r * 1.08, r * .7, TEAM) + tube((0, y, a + 3), (0, y, b - 3), r, r, NANO))
    out.band("base", "rep", lambda t: tube((0, y, a + 2.4), (0, y, a + 3.7), r * 1.16, r * 1.16, t) + tube((0, y, b - 3.7), (0, y, b - 2.4), r * 1.16, r * 1.16, t))


def crest(out, spec):
    """Legendary's gold wing tips."""
    for s, piece in WINGS.items():
        out.legendary(piece, round_wing(s, 14.6, 20.8, 12.5, 8.5, parts.stripe(parts.LEGENDARY), .7, 1.))


SPEC = dict(mat=SKIN, makers={"dmg": damage, "rate": rate, "arm": armour, "spd": speed, "rep": repair}, crest=crest)

# the plane in the game's own 96 pixel picture, with a little room round it
PLANE = [(7, 74), (12, 64), (20, 59), (32, 49), (45, 27), (49, 23), (57, 21), (57, 31), (60, 31), (60, 42), (63, 42), (67, 48), (69, 48), (78, 31), (89, 26), (84, 55), (65, 66), (48, 66), (22, 75)]
_skies = {}


def sky(unit, size):
    """The original's sky without the plane: the hole is closed from its edge inwards with the patches of the same sky that fit best."""
    if size in _skies:
        return _skies[size]
    from PIL import Image, ImageDraw, ImageFilter
    from gui import pcx
    small = size <= 64
    p = np.array((unit.button() if small else pcx("unitpics/corshad.pcx")).convert("RGB")).astype(float)
    n = len(p)
    hole = Image.new("L", (n, n))
    ImageDraw.Draw(hole).polygon([(x * .74 - 3.2, y * .74 - 3.6) if small else (x, y) for x, y in PLANE], fill=255)
    todo = np.array(hole.filter(ImageFilter.MaxFilter(3))) > 0
    R, S = 3, 7
    view = np.lib.stride_tricks.sliding_window_view
    pad = np.zeros((n, n), bool)
    pad[:1] = pad[-2:] = True
    pad[:, :1] = pad[:, -1:] = True
    todo &= ~pad
    clean = ~view(todo | pad, (S, S)).any((2, 3))
    source = view(p, (S, S), (0, 1))[clean].transpose(0, 2, 3, 1).copy()  # every patch with only sky in it
    where = np.argwhere(clean) + R
    while todo.any():
        known = view(np.pad(~todo, R), (S, S)).sum((2, 3)) * todo
        y, x = np.unravel_index(known.argmax(), known.shape)
        y, x = np.clip([y, x], R, n - 1 - R)
        at = (slice(y - R, y + R + 1), slice(x - R, x + R + 1))
        have = ~todo[at]
        far = np.hypot(*(where - (y, x)).T)
        cost = (((source - p[at]) ** 2).sum(3) * have).sum((1, 2)) / max(have.sum(), 1) + far * 25
        best = source[cost.argmin()]
        p[at] = np.where(have[..., None], p[at], best)
        todo[at] = False
    _skies[size] = Image.fromarray(p.astype(np.uint8)).resize((size, size), Image.LANCZOS)
    return _skies[size]


YAW, EL, FAR, LIGHT = 2.353, .449, 75, (62, 1.2, 48)
BUTTON = (4.3, 4.9, 86.5)  # what the button shows of the large picture: its left, top and size
SCALE, FOOT = 1.459, (45.4, 59.7)
STANCE = {}
PAINT = {"32xgouraud": "corve02c"}  # the sides of the nose, which have the player's colour, are as dark as the hull there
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
    smaller = .945 if tier == 5 or tier and {"dmg", "arm"} & set(mods) else 1  # bombs, plates and gold tips stand out past the wings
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
