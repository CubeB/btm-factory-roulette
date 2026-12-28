"""Hurricane: a bomber whose wings stand up beside it at rest and fold down flat in flight, as in its picture. Parts on a wing are drawn here as
they are in the air, and `up` stands them up with it, so the bombs hang under the wings and the plates and gold tips lie on them. The rest is on
the hull, low where its tail gun turns, with the player's colour on top where it covers some."""
import numpy as np

import parts
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

SKIN = ("corcam5b", "corcam5c", "corcam5c", "corve02c")
WINGS = {1: "wing2", -1: "wing1"}
HX, HY = 15.5, 5.5  # the wings' hinges, and the height of the hull's top


def up(s, faces):
    """Faces drawn on a wing in flight, stood up as the wing is at rest."""
    for p, _ in faces:
        x, y = s * p[:, 0] - HX, p[:, 1] - HY
        p[:, 0], p[:, 1] = s * (HX - y), HY + x
        n = parts.ways[id(p)]
        parts.ways[id(p)] = np.array([-s * n[1], s * n[0], n[2]])
    return faces


def lead(x):
    """Where a wing's front edge is in flight, so far from the middle."""
    return -5.3 + (x - HX) * .955


def top(x):
    """The height of a wing's upper side in flight."""
    return 5.5 - max(0, x - HX) * .088 - max(0, x - 28) * .26


def slab(s, x0, x1, z0, z1, tx, thick, under=0., bevel=1.2):
    """A sloped plate on a wing in flight, from x0 out to x1, and from z0 to z1 behind the wing's front edge."""
    low = lambda x: under if under else top(x) - .3
    v = [(s * x0, low(x0), lead(x0) + z0), (s * x1, low(x1), lead(x1) + z0), (s * x1, low(x1), lead(x1) + z1), (s * x0, low(x0), lead(x0) + z1)]
    a, b = x0 + bevel * .4, x1 - bevel * .4
    v += [(s * a, top(a) + thick, lead(a) + z0 + bevel), (s * b, top(b) + thick, lead(b) + z0 + bevel), (s * b, top(b) + thick, lead(b) + z1 - bevel * .5), (s * a, top(a) + thick, lead(a) + z1 - bevel * .5)]
    return up(s, solid(v, parts._BOX, tx))


def bombs(out, spec):
    """Damage: a heavy bomb under each wing, its nose out ahead. Scrap: one bent and rusty."""
    r, x, y, z = 3, 22, .7, -13.5
    for s, piece in WINGS.items():
        at = lambda k: (s * x, y, z + k)
        out.body(piece, "dmg", up(s, tube(at(8.5), at(3.2), r, r, TEAM) + tube(at(3.2), at(0), r, r * .35, GUN) + tube(at(11), at(24), r, r * .5, TEAM)
                 + box((s * x - .7, y, z + 16), (s * x + .7, 3.6, z + 22), GUN) + wedge((s * x - 4, y - .4, z + 21), (s * x + 4, y + .4, z + 25), GUN)))
        out.band(piece, "dmg", lambda t: up(s, tube(at(11), at(8.5), r * 1.14, r * 1.14, t)))
    out.broken("wing2", "dmg", up(1, tube((x, y, 9), (x, y, -4), 2.3, 2.7, RUST, 6) + tube((x, y, -3.8), (x + 2, y - 1.6, -10.5), 2.5, 1.2, RUST, 6) + box((x - .7, y, 3), (x + .7, 3.6, 8), RUST)))


def rack(out, spec):
    """Rate of fire: a rack on each side of the hull, two small bombs ready ahead of it. Scrap: one torn open."""
    for s in (1, -1):
        x = s * 9
        out.body("base", "rate", wedge((x - 3, HY - .3, -6), (x + 3, HY + 4.8, 3.2), TEAM, .3, .3, .9, .8)
                 + sum((tube((x + d, HY + 2.1, -5.4), (x + d, HY + 2.1, -11.5), 1.35, 1.35, TEAM, 6) + tube((x + d, HY + 2.1, -11.5), (x + d, HY + 2.1, -14.8), 1.35, .4, GUN, 6) for d in (-1.55, 1.55)), []))
        out.band("base", "rate", lambda t: wedge((x - 2.85, HY + 4.3, -4), (x + 2.85, HY + 5, -2.4), t, .2, .2))
    out.broken("base", "rate", box((6.2, HY - .3, -3.4), (11.8, HY + 3.6, 4.6), TEAM[:3] + RUST[3:], .9, -.12) + tube((9, HY + 1.8, -3), (10.4, HY + .9, -13), 1.4, 1.2, RUST, 6))


def plates(out, spec):
    """Armour: a thick plate over the front of each wing. Scrap: a loose sheet."""
    for s, piece in WINGS.items():
        out.body(piece, "arm", slab(s, 17.6, 27, -1.5, 14, SKIN, 1.6, 2.7) + slab(s, 22.5, 26.8, -.4, 13.6, TEAM, 1.95, 0, .5))
        out.band(piece, "arm", lambda t: slab(s, 19.8, 22.2, -2, 14.4, t, 2.1, 2.4))
    out.broken("wing2", "arm", slab(1, 19, 28, 1, 12, RUST, 1, 0, .3) + slab(1, 21, 27, 3.5, 10, TEAM[:1] + RUST[1:], 1.8, 0, .3))


def engines(out, spec):
    """Speed: a rocket at each side of the tail, clear of where the gun turns. Scrap: one, crushed."""
    for s in (1, -1):
        x, y = s * 12.3, 7.2
        out.body("base", "spd", tube((x, y, 26.4), (x, y, 16.6), 2.35, 2.1, TEAM, 8, BORE) + tube((x, y, 27.9), (x, y, 32.4), 2.3, 2.75, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube((x, y, 26.4), (x, y, 27.9), 2.75, 2.75, t))
    x = 12.3
    out.broken("base", "spd", tube((x, 7, 17), (x, 7, 24.8), 2, 2.3, TEAM, 6, BORE) + tube((x, 7, 24.8), (x + 1.4, 5.4, 31.5), 2.4, 1.5, RUST, 6))


def tank(out, spec):
    """Repair: a nano tank across the hull, behind the cockpit."""
    y, z, r = 10.2, -4.2, 2.6
    out.body("base", "rep", wedge((-2.6, 7.4, z - 2), (2.6, 8.8, z + 2), GUN, .3, .3) + tube((-3.7, y, z), (3.7, y, z), r, r, NANO)
             + tube((-6, y, z), (-3.7, y, z), r * .7, r * 1.1, TEAM) + tube((6, y, z), (3.7, y, z), r * .7, r * 1.1, TEAM))
    out.band("base", "rep", lambda t: tube((3, y, z), (4.1, y, z), r * 1.18, r * 1.18, t) + tube((-3, y, z), (-4.1, y, z), r * 1.18, r * 1.18, t))


def crest(out, spec):
    """Legendary: gold wing tips."""
    for s, piece in WINGS.items():
        out.legendary(piece, slab(s, 28, 32, -1.2, 26.5 - lead(30), stripe(LEGENDARY), 1.2, 2.4, 1))


FLIGHT = {"wing1": (0, 0, -90), "wing2": (0, 0, 90), "tail1": (0, 0, -30), "tail2": (0, 0, 30)}
SPEC = dict(mat=SKIN, makers=dict(dmg=bombs, rate=rack, arm=plates, spd=engines, rep=tank), crest=crest,
            moves=[FLIGHT, {**FLIGHT, "turret": (0, 90, 0)}, {**FLIGHT, "turret": (0, 180, 0)}, {}])

# ---- the picture

# the plane in the game's own 96 pixel picture
PLANE = [(10, 39), (24, 32), (34, 32), (56, 35), (59, 33), (64, 35), (64, 39), (94, 51), (94, 53), (83, 60), (50, 60), (30, 65), (13, 69), (12, 66), (16, 59), (12, 56), (12, 52), (15, 50)]
_skies = {}


def sky(unit, size):
    """The original's sky without the plane: the hole is closed from its edge inwards with the patches of the same sky that fit best."""
    if size in _skies:
        return _skies[size]
    from PIL import Image, ImageDraw, ImageFilter
    from gui import pcx
    small = size <= 64
    p = np.array((unit.button() if small else pcx("unitpics/corhurc.pcx")).convert("RGB")).astype(float)
    n = len(p)
    hole = Image.new("L", (n, n))
    ImageDraw.Draw(hole).polygon([((x - BUTTON[0]) * 64 / BUTTON[2], (y - BUTTON[1]) * 64 / BUTTON[2]) if small else (x, y) for x, y in PLANE], fill=255)
    hole = hole.filter(ImageFilter.MaxFilter(3))
    if small:  # the button is a part of the large picture, and so is what goes in its hole
        x, y, w = BUTTON
        _skies[size] = Image.fromarray(p.astype(np.uint8))
        _skies[size].paste(sky(unit, 96).resize((n, n), Image.BOX, (x, y, x + w, y + w)), (0, 0), hole)
        return _skies[size]
    todo = np.array(hole) > 0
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


YAW, EL, FAR, LIGHT = 2.497, .405, 560, (62, 1.2, 48)
BUTTON = (8, 7, 88)  # what the button shows of the large picture: its left, top and size
SCALE, FOOT = 1.397, (37.4, 57.7)
now = {"roll": ((), 1)}


def scene(unit, size):
    """The whole picture. The game's button is a part of its large picture, so both are drawn from one place: SCALE and FOOT are in that one's 96
    pixels. The unit that make_files draws itself is put out of the frame. What would come out of the frame is drawn smaller, and moved in."""
    import view
    from PIL import Image
    mods, tier = now["roll"]
    x, y, w = BUTTON if size <= 64 else (0, 0, 96)
    k = size / w
    tris = unit.triangles(mods, tier, {**FLIGHT, "turret": (0, TURNED, 0)})
    cast = lambda s: view.raster(tris, YAW, SCALE * k * s, el=EL, far=FAR)
    i, edge = cast(1), round(2 * size / 64)
    if tier != 1 and i.width > size - 2 * edge:
        i = cast((size - 2 * edge) / i.width)
    fx, fy = i.info["foot"]
    left, top = round((FOOT[0] - x) * k - fx), round((FOOT[1] - y) * k - fy)
    if tier != 1:
        left, top = (max(edge, min(size - edge - m, at)) for at, m in ((left, i.width), (top, i.height)))
    a, (dark, gain, light) = np.array(i).astype(float), LIGHT
    a[..., :3] = np.clip((a[..., :3] - dark) * gain + light, 0, 255)
    i, b = Image.fromarray(a.astype(np.uint8), "RGBA"), sky(unit, size).copy()
    b.paste(i, (left, top), i)
    return b


TURNED = 180  # the tail gun points back in the original
# the original has the hull's player's colour in khaki
PICTURE = dict(yaw=YAW, el=EL, scale=.2, foot=(-500, -500), shadow=False, scene=scene, paint={"32xlogos": "armcam3a", "32xgouraud": "corve02c", "metal3b": "corcam4b", "metal3c": "corcam5c", "metal3d": "corcam5c"})


def adjust(mods, tier):
    """Tells `scene` which roll it is drawing."""
    now["roll"] = (mods, tier)
    return {}
