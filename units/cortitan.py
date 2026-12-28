"""Titan: a torpedo bomber whose wingtips stand up beside it at rest, as in its picture, and fall flat to its sides in flight. Their outer sides
are in the player's colour and are their undersides in the air, so the torpedoes hang there with their after halves in that colour. The armour
goes round the wingtips and turns with them; the rest is on the hull and on the fixed roots, clear of the coloured strips along the hull."""
import numpy as np

import parts
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

SKIN = ("corcam6b", "corcam6b", "corcam6b", "corcam5d")
WINGS = {1: "wing2", -1: "wing1"}
HX, HY, HZ = 14.74, 1.36, 18.4  # the wingtips' hinges
HULL = 9.5                      # the top of the hull


def round_wing(s, y0, y1, back0, back1, tx, inner, outer, ahead):
    """A slab round the front of a wingtip from y0 to y1 above its hinge, back to back0 at the bottom and back1 at the top (from the hinge).
    `inner` and `outer` are how far it stands off the wing's two skins; one below zero ends inside the wing."""
    v = []
    for y, back in ((y0, back0), (y1, back1)):
        i, o, front = -inner, 1.32 + outer, -11.3 + .637 * y - ahead
        v += [[s * (HX + i), HY + y, HZ + front + 2.4], [s * (HX + o), HY + y, HZ + front], [s * (HX + o), HY + y, HZ + back], [s * (HX + i), HY + y, HZ + back]]
    return solid(v, parts._BOX, tx)


def torpedoes(out, spec):
    """Damage: a heavy torpedo on the outside of each wingtip, held by the lamp that is there. Scrap: one bent and rusty."""
    r, x, y, z = 2.7, HX + 5, HY + 5.9, -5.5
    for s, piece in WINGS.items():
        at = lambda k: (s * x, y, z + k)
        out.body(piece, "dmg", tube(at(2.4), at(0), r * .97, r * .5, GUN) + tube(at(13), at(2.4), r, r, GUN) + tube(at(15.4), at(23.5), r, r, TEAM)
                 + tube(at(23.5), at(29), r, r * .4, TEAM) + wedge((s * x - .4, y - 4, z + 25), (s * x + .4, y + 4, z + 30), TEAM)
                 + box((min(s * (HX + 1), s * x), y - .8, z + 16), (max(s * (HX + 1), s * x), y + .8, z + 23), GUN))
        out.band(piece, "dmg", lambda t: tube(at(15.4), at(13), r * 1.14, r * 1.14, t))
    out.broken("wing2", "dmg", tube((x, y, 18), (x, y, 5), 2.1, 2.3, RUST, 6) + tube((x, y, 5.4), (x + 1.4, y - 2, -1), 2.1, 1., RUST, 6) + box((HX + 1, y - .8, 11), (x, y + .8, 16), RUST))


def rack(out, spec):
    """Rate of fire: a box on each wing's root with two small torpedoes ready ahead of it. Scrap: one torn open."""
    for s in WINGS:
        x = s * 9.4
        out.body("base", "rate", wedge((x - 2.7, 3.2, 1), (x + 2.7, 9.2, 10), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .5, .5, .9, 1.2)
                 + sum((tube((x + d, 7, 1.8), (x + d, 7, -6), 1.25, 1.25, GUN, 6) + tube((x + d, 7, -6), (x + d, 7, -9), 1.25, .4, GUN, 6) for d in (-1.4, 1.4)), []))
        out.band("base", "rate", lambda t: wedge((x - 2.4, 9, 3), (x + 2.4, 9.8, 6.6), t, .3, .3))
    out.broken("base", "rate", box((6.8, 3.6, 1.6), (12, 8.2, 9.5), (TEAM[0],) + RUST[1:], .85, -.25) + tube((9.4, 6.4, 2), (11, 5, -7), 1.3, 1.2, RUST, 6))


def plates(out, spec):
    """Armour: one thick sloped plate round the front of each wingtip, with the wing's lamp and the torpedo's arm coming through it. Scrap: a
    loose sheet."""
    for s, piece in WINGS.items():
        y0, y1, b0, b1 = .6, 12.6, 8, 5
        out.body(piece, "arm", round_wing(s, y0, y1, b0, b1, SKIN, 1.7, -.5, 1.9) + round_wing(s, y0, y1, b0, b1, TEAM, -.6, 1.1, 1.9)
                 + round_wing(s, 2, 6.4, 6, 5, TEAM, 2, -.5, .2))
        out.band(piece, "arm", lambda t: round_wing(s, 8, 10.6, 4.8, 4.1, t, 2.1, -.5, 2.4))
    out.broken("wing1", "arm", box((-HX - .5, HY + 3, 6), (-HX + 1.2, HY + 11, 20), RUST, .85) + box((-HX + 1, HY + 1.6, 10), (-HX + 2.1, HY + 6.4, 23), RUST, .9))


def engines(out, spec):
    """Speed: a rocket on each wing's root, out past its back edge. Scrap: one, crushed."""
    for s in WINGS:
        x, y = s * 8.7, 8.8
        at = lambda k: (x, y + k * .06, 12 + k)
        out.body("base", "spd", tube(at(2.4), at(-1), 2.7, 1.9, TEAM, 8, BORE) + tube(at(2.4), at(10.5), 2.7, 2.7, GUN) + tube(at(13.6), at(19), 2.6, 3.3, GUN, 8, HEAT)
                 + wedge((x - 1.1, 3.4, 14), (x + 1.1, 7.6, 22), GUN))
        out.band("base", "spd", lambda t: tube(at(10.5), at(13.6), 3.1, 3.1, t))
    out.broken("base", "spd", tube((8.6, 7, 12), (8.6, 7.4, 21), 2, 2.2, RUST, 6) + tube((8.6, 7.4, 21), (10, 6.2, 27), 2.1, 1.4, RUST, 6))


def tank(out, spec):
    """Repair: a nano tank along the top of the hull, behind the cockpit."""
    y, a, b, r = HULL + 2, -13, 6.5, 2.6
    out.body("base", "rep", wedge((-1.6, HULL - .3, -10), (1.6, HULL + .8, 4), GUN) + tube((0, y, a + 3.4), (0, y, a), r * 1.08, r * .7, TEAM)
             + tube((0, y, b - 3.4), (0, y, b), r * 1.08, r * .7, TEAM) + tube((0, y, a + 3.4), (0, y, b - 3.4), r, r, NANO))
    out.band("base", "rep", lambda t: tube((0, y, a + 2.8), (0, y, a + 4.4), r * 1.17, r * 1.17, t) + tube((0, y, b - 4.4), (0, y, b - 2.8), r * 1.17, r * 1.17, t))


def crest(out, spec):
    """Legendary's gold ends on the wingtips."""
    for s, piece in WINGS.items():
        out.legendary(piece, round_wing(s, 14, 18.6, 9.4, 7.6, stripe(LEGENDARY), .5, .5, .6))


SPEC = dict(mat=SKIN, makers=dict(dmg=torpedoes, rate=rack, arm=plates, spd=engines, rep=tank), crest=crest,
            moves=[{"wing2": (0, 0, 90), "wing1": (0, 0, -90)}, {"wing2": (0, 0, 45), "wing1": (0, 0, -45)}, {}])

# ---- the picture. The game's button is a part of its large one, so both are drawn from one place: SCALE, FOOT and PLANE are in that one's 96 pixels.

YAW, EL, FAR, LIGHT = 2.536, .576, 128, (62, 1.28, 58)
BUTTON = (8.5, 11, 81.7)  # what the button shows of the large picture: its left, top and size
SCALE, FOOT = 1.501, (42.2, 60.7)
PAINT = {"corve01d": "corcam5b", "corelogogouraud": "corcam5b", "32xlogos": "graynoise2"}  # the tail fin, the wingtips' outer sides and the strips
HULL_TOP = "corcam6c"  # darker than the roots there, which have the same texture on the model
LIGHTER = 1.45           # the far wingtip is in the light there
PLANE = [(8, 77), (17, 60), (25, 50), (31, 45), (30, 41), (35, 22), (45, 19), (46, 38), (55, 34), (57, 20), (62, 18), (63, 24), (68, 21), (72, 20), (72, 24), (64, 32), (75, 43),
         (77, 35), (86, 29), (83, 50), (70, 65), (42, 65), (34, 70), (12, 77)]
_skies = {}
now = {"roll": ((), 1)}


def sky(unit, size):
    """The original's sky without the plane: the hole is closed from its edge inwards with the patches of the same sky that fit best."""
    if size in _skies:
        return _skies[size]
    from PIL import Image, ImageDraw, ImageFilter
    from gui import pcx
    small = size <= 64
    p = np.array((unit.button() if small else pcx("unitpics/cortitan.pcx")).convert("RGB")).astype(float)
    n = len(p)
    hole, k = Image.new("L", (n, n)), 64 / BUTTON[2]
    ImageDraw.Draw(hole).polygon([((x - BUTTON[0]) * k, (y - BUTTON[1]) * k) if small else (x, y) for x, y in PLANE], fill=255)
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


def dressed(unit, mods, tier):
    """The unit's triangles, with its own hull (and none of the parts) in the paint that the game's picture has: PAINT, by texture."""
    plain = {t[0].tobytes() for t in unit.triangles((), 1)}
    usual, grey = unit.triangles(mods, tier), type(unit).triangles.__globals__["GREY"]
    kept = dict(grey)
    grey.update(PAINT)
    try:
        own = unit.triangles(mods, tier)
    finally:
        grey.clear()
        grey.update(kept)
    out = [b if b[0].tobytes() in plain else a for a, b in zip(usual, own)]
    top, lit = parts.skin(HULL_TOP), parts.skin("corcam6b")
    for i, (v, uv, tex, c) in enumerate(out):
        if tex is not None and v.tobytes() in plain and np.array_equal(tex, lit):
            if np.abs(v[:, 1] - HULL).max() < .1:
                out[i] = (v, uv, top, c)
            elif v[:, 0].max() < 1 - HX:
                out[i] = (v, uv, np.minimum(lit * LIGHTER, 255), c)
    return out


def scene(unit, size):
    """The whole picture. What would come out of the frame is drawn smaller, and moved in. The unit that make_files draws itself is put out of it."""
    import view
    from PIL import Image
    mods, tier = now["roll"]
    x, y, w = BUTTON if size <= 64 else (0, 0, 96)
    k, tris, edge = size / w, dressed(unit, mods, tier), round(size / 32)
    cast = lambda scale: view.raster(tris, YAW, scale * k, el=EL, far=FAR)
    i, room = cast(SCALE), size - 2 * edge
    if tier != 1 and max(i.size) > room:
        i = cast(SCALE * (room - 1) / max(i.size))
    fx, fy = i.info["foot"]
    left, top = round((FOOT[0] - x) * k - fx), round((FOOT[1] - y) * k - fy)
    if tier != 1:
        left, top = (max(edge, min(size - edge - q, at)) for at, q in ((left, i.width), (top, i.height)))
    a, (dark, gain, light) = np.array(i).astype(float), LIGHT
    a[..., :3] = np.clip((a[..., :3] - dark) * gain + light, 0, 255)
    i, b = Image.fromarray(a.astype(np.uint8), "RGBA"), sky(unit, size).copy()
    b.paste(i, (left, top), i)
    return b


PICTURE = dict(yaw=YAW, el=EL, scale=.2, foot=(-500, -500), shadow=False, scene=scene)


def adjust(mods, tier):
    """Tells `scene` which roll it is drawing."""
    now["roll"] = (tuple(mods), tier)
    return {}
