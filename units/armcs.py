"""Arm Construction Ship. The roof of its deckhouse is two doors that slide down inside the walls, and the nano arm comes up between them
and turns: nothing may stand on the roof. Plates go on the hull's sides, tanks along the deckhouse, funnels by the stern, emitters on the bow."""
import numpy as np
from PIL import Image, ImageDraw

import parts
from parts import GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, box, solid, stripe, tube, wedge

SIDES = (1, -1)
MID = .35  # the hull's middle is a little to its left


def half(z):
    """Half the hull's width."""
    return float(np.interp(z, (-23, -9.6, -4, 12.2, 28.3, 39.6), (8.5, 13.75, 15.35, 15.35, 13.75, 6.45)))


def belt(s, z0, z1, low, high, under, over, tx, slope=0., inset=0.):
    """A plate on the hull's side s, from `under` to `over` off it, its top leaning in by `slope` and its outer face smaller by `inset`."""
    v = []
    for off, g in ((under, 0), (over, inset)):
        for y, lean in ((low + g, 0), (high - g, slope if off > 0 else 0)):
            a, b = (z0 + g, z1 - g) if y < (low + high) / 2 else (z1 - g, z0 + g)
            v += [(MID + s * (half(a) + off - lean), y, a), (MID + s * (half(b) + off - lean), y, b)]
    return solid(v, parts._BOX, tx)


def armour(out, spec):
    """Two thick plates on each side of the hull. Scrap: a loose sheet."""
    for s in SIDES:
        faces = []
        for z0, z1 in ((-9, 8.6), (10, 27.6)):
            faces += belt(s, z0, z1, .9, 9.6, -.9, 3.4, spec["mat"], 1.2, .7)
        out.body("base", "arm", faces + belt(s, 1.4, 7.2, 2.6, 8, 2.4, 3.9, TEAM, 1) + belt(s, 11.6, 25.6, 2.6, 8, 2.4, 3.9, TEAM, 1))
        out.band("base", "arm", lambda t: belt(s, -5.6, -1.6, 1.4, 9.9, -.8, 4, t, 1.1))
        x = MID + s * 14.3  # on the deck's edge: it stands there without the plates too
        out.legendary("base", solid([(x - .9, 7, -7), (x + .9, 7, -7), (x + .9, 7, 1), (x - .9, 7, 1), (x + s * 3 - .5, 21, .5),
                                     (x + s * 3 + .5, 21, .5), (x + s * 3 + .5, 21, 4), (x + s * 3 - .5, 21, 4)], parts._BOX, stripe(LEGENDARY)))
    out.broken("base", "arm", belt(1, -9, 6, 1, 9.8, -.5, 1.6, RUST, .4, .3) + belt(1, 1, 13, 3.4, 8.2, 1.2, 2.8, RUST, .4, .3))


def repair(out, spec):
    """A nano tank along each side of the deckhouse."""
    for s in SIDES:
        x, y = MID + s * 12.9, 13.2
        at = lambda a, b, r, q, t: tube((x, y, a), (x, y, b), r, q, t)
        out.body("base", "rep", at(6, 20, 3.1, 3.1, NANO) + at(4.4, 1.6, 3.5, 2.5, TEAM) + at(21.6, 24.4, 3.5, 2.5, TEAM))
        out.band("base", "rep", lambda t: at(4.4, 6, 3.8, 3.8, t) + at(20, 21.6, 3.8, 3.8, t))


def speed(out, spec):
    """Two tall funnels by the engine house. Scrap: planks over a hole in the hull."""
    faces, pipes = [], []
    for s in SIDES:
        x = MID + s * 8.2
        p, q = np.array([x, 7, 30.6]), np.array([x + s * .6, 29, 34.4])
        at = lambda k: p + (q - p) * k
        faces += wedge((x - 2.7, 7.2, 28.4), (x + 2.7, 11.4, 32.8), GUN, .3, .3, .3, .3) + tube(at(.1), at(.68), 2.6, 2.9, GUN) + tube(at(.82), q, 3.2, 3.9, GUN, 8, HEAT)
        pipes.append((at(.68), at(.82)))
    out.body("base", "spd", faces)
    out.band("base", "spd", lambda t: sum((tube(a, b, 3.7, 3.7, t) for a, b in pipes), []))
    out.broken("base", "spd", belt(1, 15, 27.5, 1.6, 4.4, -.4, 1.4, RUST) + belt(1, 18, 21.4, .8, 9.4, -.4, 2.2, RUST))


def building(out, spec):
    """Two nano emitters on the foredeck. Scrap: one bent."""
    y = 11.6
    for s in SIDES:
        x = MID + s * 5.2
        at = lambda a, b, r, q, t: tube((x, y, a), (x, y, b), r, q, t)
        out.body("base", "bld", wedge((x - 3, 7.2, -25.6), (x + 3, 14.6, -18.4), TEAM, .7, .7, .9, 0) + at(-25, -27.6, 2.3, 2.3, GUN) + at(-29.2, -36.4, 3, 1.5, NANO))
        out.band("base", "bld", lambda t: at(-27.6, -29.2, 3.5, 3.5, t))
    x = MID + 5.2
    out.broken("base", "bld", tube((x, 10, -18.6), (x, 10, -26.4), 2.9, 2.6, RUST, 6) + tube((x, 10, -25.8), (x + 3.6, 8.4, -32.4), 1.9, 1.7, RUST, 6))


SPEC = dict(
    mat=("arm01b", "arm02c", "arm02b", "arm02d"),
    makers=dict(arm=armour, rep=repair, spd=speed, bld=building),
)


# where the ship and its shade are in the game's own pictures, in their pixels
COVERED = {64: [(0, 47), (4, 37), (17, 32), (21, 26), (28, 24), (32, 21), (50, 17), (56, 18), (60, 23), (62, 28), (62, 42), (57, 54), (34, 58), (18, 54), (0, 54)],
           96: [(9, 66), (12, 53), (29, 45), (34, 37), (42, 36), (48, 32), (75, 27), (81, 28), (84, 37), (87, 40), (87, 56), (80, 70), (66, 78), (40, 78), (9, 72)]}


def scene(unit, size):
    """The sea without the ship: hills and water where they are, and the water of the same rows from beside the ship where it was."""
    from make_files import pcx
    p = np.array((unit.button() if size == 64 else pcx("unitpics/armcs.pcx")).convert("RGB"))
    n = p.shape[0]
    m = Image.new("L", (n, n))
    ImageDraw.Draw(m).polygon(COVERED[n], fill=1, outline=1)
    m, r = np.array(m) > 0, np.random.default_rng(4)
    m[:, [0, -1]] = m[[0, -1]] = True  # the button's rim
    if n == 64:
        m[62:] = True
    good = [y for y in range(n) if (~m[y]).sum() > 7]
    for y in range(n):
        above, below = max([q for q in good if q <= y], default=good[0]), min([q for q in good if q >= y], default=good[-1])
        for x in np.flatnonzero(m[y]):  # from the nearest rows with enough clear water in them, the nearer one the more
            row = below if r.random() * max(1, below - above) < y - above else above
            clear = np.flatnonzero(~m[row])
            p[y, x] = p[row, clear[int(r.integers(len(clear)))]]
    if size == n:
        return Image.fromarray(p)
    o, edge, k = np.array(Image.fromarray(p).resize((size, size), Image.LANCZOS)), round(size * 17 / 96), n / size
    for y in range(edge, size):
        x = 0
        while x < size:  # the water in runs of whole pixels, so that its grain stays
            w = min(int(r.integers(3, 7)), size - x)
            at = min(n - w - 1, max(1, round(x * k) + int(r.integers(-2, 3))))
            o[y, x:x + w] = p[min(n - 2, int(y * k)), at:at + w]
            x += w
    return Image.fromarray(o)


SHADE = ((-31, 6), (-10, 2), (24, -8), (26, 1), (22, 10), (6, 15), (-12, 15), (-32, 12))

PICTURE = dict(
    yaw=2.165, el=.425, far=85,              # worked out from the corners of the original
    scale=.79, foot=(35.4, 39), large_x=0,
    light=(40, 1.55, 82),                    # the original's is softer than most
    shadow=SHADE, scene=scene,
)


def adjust(mods, tier):
    """Room for the funnels behind, the plates beside and the emitters ahead."""
    if not tier or not mods:
        return {}
    k = .7 if tier == 5 or "spd" in mods else .74
    return dict(scale=k, foot=(35.4 if mods == ("bld",) else 34, 40), shadow=tuple((x * k / .79, y * k / .79) for x, y in SHADE))
