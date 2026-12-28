"""Spoiler, the mine layer. Its hold's roof is two doors that drop inside the flanks (x -11.5 to 11.5), and a nano gun comes up between them to
y 24 and turns, within 13.1 units of z 14. So nothing of ours stands on the roof, and what is higher than it keeps outside that circle. The
wheels spin: emitters go over them, on the hull. The cab's rear deck is all the player's colour that it has, so that stays clear."""
import numpy as np
from PIL import Image, ImageDraw

import make_files as m
import parts
from parts import GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

SIDES = (1, -1)
FOOT, HEAD = np.array([14.05, .9]), np.array([11.5, 16.9])  # the hold's flank: its lower and upper edges, x and y
UP = (HEAD - FOOT) / np.linalg.norm(HEAD - FOOT)
OUT = np.array([UP[1], -UP[0]])                             # the way it looks


def slab(s, lo, hi, z0, z1, under, over, tx, slope=0.):
    """A plate lying on the flank of side s: from `lo` to `hi` of the way up it, `under` to `over` off it, its outer face smaller by `slope`."""
    v = []
    for off, g in ((under, 0), (over, slope)):
        a, b = FOOT + (HEAD - FOOT) * lo + OUT * off + UP * g, FOOT + (HEAD - FOOT) * hi + OUT * off - UP * g
        v += [(s * a[0], a[1], z0 + g), (s * a[0], a[1], z1 - g), (s * b[0], b[1], z1 - g), (s * b[0], b[1], z0 + g)]
    return solid(v, parts._BOX, tx)


def armour(out, spec):
    """A thick sloped plate on each flank of the hold. Scrap: a loose sheet."""
    for s in SIDES:
        out.body("base", "arm", slab(s, .1, 1.08, 4.6, 22, -.4, 3.4, spec["mat"], 1.5) + slab(s, .3, .86, 12.5, 19, 3.3, 3.8, TEAM, .2))
        out.band("base", "arm", lambda t: slab(s, .2, .97, 7.4, 10.6, 3.3, 4, t, .2))
    out.broken("base", "arm", slab(1, .12, .95, 5.5, 18, -.3, 1, RUST, .3) + slab(1, .35, .75, 8, 21.5, .9, 2.4, RUST, .3))


def crest(out, spec):
    """Legendary's fins, at the front corners of the hold, outside the doors."""
    for s in SIDES:
        a, b = s * 13, s * 15.2
        out.legendary("base", solid([(a - 1, 13, 8), (a + 1, 13, 8), (a + 1, 13, 14.5), (a - 1, 13, 14.5),
                                     (b - .6, 29, 13), (b + .6, 29, 13), (b + .6, 29, 15.6), (b - .6, 29, 15.6)], parts._BOX, stripe(LEGENDARY)))


def repair(out, spec):
    """A nano tank on each shoulder, beside the cab's deck."""
    for s in SIDES:
        x, y = s * 9, 13
        at = lambda a, b, r, q, t: tube((x, y, a), (x, y, b), r, q, t)
        out.body("base", "rep", at(-1.6, 3.6, 2.7, 2.7, NANO) + at(-3, -5, 3, 2.2, TEAM) + at(5, 7.4, 3, 3, TEAM) + box((x - 1.8, 8, -2), (x + 1.8, 12, 4.5), GUN))
        out.band("base", "rep", lambda t: at(-3, -1.6, 3.25, 3.25, t) + at(3.6, 5, 3.25, 3.25, t))


def speed(out, spec):
    """Twin exhausts and a vent behind the tail, leaning out of the nano gun's way. Scrap: a skirt held together with planks."""
    faces, pipes = wedge((-4.6, 4, 21), (4.6, 14.5, 27), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .6, .6, 0, 3), []
    for s in SIDES:
        p, q = np.array([s * 8.2, 6, 25.4]), np.array([s * 10, 26, 28.4])
        at = lambda k: p + (q - p) * k
        faces += tube(at(0), at(.7), 2.6, 2.8, GUN) + tube(at(.82), q, 3, 3.4, GUN, 8, HEAT)
        pipes.append((at(.7), at(.82)))
    out.body("base", "spd", faces)
    out.band("base", "spd", lambda t: sum((tube(a, b, 3.4, 3.4, t) for a, b in pipes), []))
    out.broken("base", "spd", box((12.6, 1.6, -10.4), (15, 4.2, 5), RUST) + box((12, .9, -4.6), (15.6, 9.4, -1), RUST, 1, .12))


def building(out, spec):
    """A nano emitter on each shoulder, over the wheel. Scrap: one bent."""
    for s in SIDES:
        x, y = s * 9, 14.4
        at = lambda a, b, r, q, t: tube((x, y, a), (x, y, b), r, q, t)
        out.body("base", "bld", wedge((x - 2.8, 7.5, -10.6), (x + 2.8, y + 2.2, -4.6), TEAM, .7, .7, .9, 0) + at(-10, -12.2, 2.2, 2.2, GUN) + at(-13.8, -20.5, 2.8, 1.4, NANO))
        out.band("base", "bld", lambda t: at(-12.2, -13.8, 3.2, 3.2, t))
    out.broken("base", "bld", tube((9, 11, -4), (9, 13.6, -11.4), 2.9, 2.5, RUST, 6) + tube((9, 13.6, -11), (12, 14, -18.5), 1.9, 1.7, RUST, 6))


SPEC = dict(mat=("noise3a", "noise3b", "noise3b", "noise3d"), makers=dict(arm=armour, rep=repair, spd=speed, bld=building), crest=crest)

# where the unit and its shadow are in the game's own pictures, in 64ths of them
COVERED = {64: [(2, 31), (9, 28), (17, 27), (24, 23), (30, 18), (44, 17), (60, 18), (63, 24), (63, 47), (56, 60), (34, 60), (25, 57), (2, 41)],
           96: [(2, 33), (9, 30), (17, 28), (23, 25), (28, 20), (44, 19), (57, 21), (63, 26), (63, 47), (56, 60), (34, 62), (25, 58), (2, 42)]}


# the hold's roof has two faces in one place, and the original picture shows the pale one. Its tyres are darker
PAINT = {"noise3c": "noise3a", "armv3b": "armv3c"}
usual = {}


def paint(on):
    """Puts the original picture's paint on the unit. `adjust` does it just before the unit is drawn, and `scene` takes it off after."""
    import sprites
    from make_files import GREY
    if on and not usual:
        for t in PAINT.values():
            if t[:4] == "tan ":
                data, frames = sprites.lib.tex[t[4:]]
                sprites.lib.tex[t] = data, frames[9:]
        usual.update({t: GREY.get(t) for t in PAINT})
        GREY.update(PAINT)
    elif not on and usual:
        for t, was in usual.items():
            GREY.pop(t) if was is None else GREY.update({t: was})
        usual.clear()


def scene(unit, size):
    """The original's place without the unit: what it and its shadow cover is patched with small pieces of the ground nearest to it."""
    paint(False)
    p = np.array(unit.button() if size == m.SMALL else m.pcx("unitpics/cormlv.pcx").convert("RGB"))
    n, b = len(p), 5
    hole = Image.new("L", (n, n))
    ImageDraw.Draw(hole).polygon([(x * n / 64, y * n / 64) for x, y in COVERED[n]], fill=1)
    got = np.array(hole) == 0
    got[:, [0, 1, -2, -1]] = got[[0, 1, -2, -1]] = False  # the button's rim
    r, o = np.random.default_rng(4), p.copy()
    low = round(n * .3)  # no rocks from the hills
    spots = np.array([(y, x) for y in range(n - b) for x in range(n - b) if got[y:y + b, x:x + b].all()])
    ground = spots[spots[:, 0] >= low]
    holes = np.argwhere(~got)
    for y, x in holes[r.permutation(len(holes))]:
        if got[y, x]:
            continue
        some = ground if y >= low else spots
        w = np.exp(-(np.abs(some[:, 0] - y) + .3 * np.abs(some[:, 1] - x)) / (n / 20))
        t, l = some[r.choice(len(some), p=w / w.sum())]
        y0, x0 = min(max(0, y - b // 2), n - b), min(max(0, x - b // 2), n - b)
        free = ~got[y0:y0 + b, x0:x0 + b]
        o[y0:y0 + b, x0:x0 + b][free] = p[t:t + b, l:l + b][free]
        got[y0:y0 + b, x0:x0 + b] = True
    return Image.fromarray(o).resize((size, size), Image.LANCZOS)


PICTURE = dict(
    yaw=2.362, el=.466, far=75.3,
    scale=1.05, foot=(34.2, 40.9), large_x=-1.5,
    scene=scene, light=(72, 1.12, 68),
    shadow=((-8, 14), (6, -6), (27, -18), (36, -12), (32, 6), (18, 15), (4, 19)),
)


def adjust(mods, tier):
    """Room for the exhausts and fins above."""
    paint(True)
    if tier == 5 or tier and "spd" in mods:
        return dict(scale=.92, foot=(32, 43))
    return {}
