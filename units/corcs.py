"""Core Construction Ship. The two doors over its hold swing right over, out to 13 from its middle and up to 18 above the water, from z -11.5 to
16, and the nano arm comes up between them: nothing may stand there. Plates go on the hull's flanks, outside the doors, the tank and the
funnels behind them, emitters on the bow."""
import numpy as np
from PIL import Image, ImageDraw

import parts
from parts import GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, solid, stripe, tube, wedge

SIDES = (1, -1)
PLATE = ("graynoise2", "graynoise3", "graynoise3", "noise6d")


def hull(z):
    """How far out the hull's flank is at its foot, on the water, and at its top, 5.5 up."""
    return (float(np.interp(z, (-40.1, -29.2, -14.3, 33.2, 39.8), (5.7, 13.7, 16.6, 16.6, 10.2))),
            float(np.interp(z, (-30.2, -22.6, -11.5, 30, 35.1), (2.4, 8, 9.7, 9.7, 4.8))))


def flank(s, z0, z1, low, high, under, over, tx, cut=0.):
    """A plate lying on the hull's sloped flank on side s, between two heights, from `under` to `over` off it; its outer face is smaller by `cut`."""
    v = []
    for off, g in ((under, 0), (over, cut)):
        for y, ends in ((low + g, (z0 + g, z1 - g)), (high - g, (z1 - g, z0 + g))):
            for z in ends:
                foot, top = hull(z)
                v.append((s * (foot + (top - foot) * y / 5.5 + off * .62), y + off * .78, z))
    return solid(v, parts._BOX, tx)


def wall(s, z0, z1, off, tx, cut=0., low=.7, high=8.3):
    """A plate outside the striped pods amidships, its outer face `off` from their sides."""
    x = lambda y: 13.9 - .16 * y
    v = []
    for o, g in ((-.4, 0), (off, cut)):
        for y, ends in ((low + g, (z0 + g, z1 - g)), (high - g, (z1 - g, z0 + g))):
            v += [(s * (x(y) + o + (.9 if y < 4 and o > 0 else 0)), y, z) for z in ends]
    return solid(v, parts._BOX, tx)


def armour(out, spec):
    """Three thick plates along each flank. Scrap: loose, rusty sheets."""
    for s in SIDES:
        out.body("base", "arm", flank(s, -26.5, -12.2, .7, 5.2, -.4, 2.6, PLATE, .6) + wall(s, -10.6, 1.6, 3.4, PLATE, .8) + wall(s, 3, 15.4, 3.4, PLATE, .8)
                 + wall(s, 4.8, 13.6, 3.9, TEAM, 0, 2.4, 6.8) + flank(s, -24.4, -18.6, 1.8, 4.4, 2, 3.1, TEAM))
        out.band("base", "arm", lambda t: wall(s, -6.6, -2.4, 4.1, t, .3, .6, 8.8) + flank(s, -17.4, -14.6, .7, 5.5, 0, 3.2, t, .2))
    out.broken("base", "arm", wall(1, -9, 5.6, 1.6, RUST, .3, 1, 8.8) + wall(1, 1.8, 12.4, 2.6, RUST, .3, 3, 7.4))


def crest(out, spec):
    """Legendary's fins, on the bow's shoulders just ahead of the doors."""
    for s in SIDES:
        a, b = s * 11, s * 13
        out.legendary("base", solid([(a - 1, 2.4, -23), (a + 1, 2.4, -23), (a + 1, 2.4, -13), (a - 1, 2.4, -13), (b - .6, 18.4, -15.4), (b + .6, 18.4, -15.4),
                                     (b + .6, 18.4, -12), (b - .6, 18.4, -12)], parts._BOX, stripe(LEGENDARY)))


def repair(out, spec):
    """A nano tank across the engine house, behind its cabin."""
    y, z = 18.1, 29.1
    at = lambda s, a, b, r, q, t: tube((s * a, y, z), (s * b, y, z), r, q, t)
    out.body("base", "rep", wedge((-3.8, 13.6, z - 2.4), (3.8, 16.6, z + 2.4), GUN, .5, .5) + at(1, -5, 5, 3.1, 3.1, NANO) + at(1, 6.4, 8.8, 3.5, 2.4, TEAM) + at(-1, 6.4, 8.8, 3.5, 2.4, TEAM))
    out.band("base", "rep", lambda t: at(1, 5, 6.4, 3.8, 3.8, t) + at(-1, 5, 6.4, 3.8, 3.8, t))


def speed(out, spec):
    """Two raked funnels at the stern. Scrap: planks over a hole in the hull."""
    for s in SIDES:
        x = s * 6.8
        p, q = np.array([x, 6, 33]), np.array([x + s * .8, 27, 37.4])
        at = lambda k: p + (q - p) * k
        out.body("base", "spd", wedge((x - 2.9, 3.4, 30.4), (x + 2.9, 9.4, 36.2), TEAM, .3, .3, .3, .3) + tube(at(.1), at(.66), 2.5, 2.8, GUN) + tube(at(.82), q, 3.1, 3.8, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.66), at(.82), 3.6, 3.6, t))
    out.broken("base", "spd", flank(1, 17, 31, 1, 3.2, -.4, 1.5, RUST) + flank(1, 21, 24.6, .5, 5.6, -.4, 2.3, RUST))


def building(out, spec):
    """Two nano emitters on the bow, at each side of its striped fin. Scrap: one bent."""
    y = 10.6
    for s in SIDES:
        x = s * 5.4
        at = lambda a, b, r, q, t: tube((x, y, a), (x, y, b), r, q, t)
        out.body("base", "bld", wedge((x - 2.7, 5.3, -22.4), (x + 2.7, 13.4, -14), TEAM, .6, .6, .9, .3) + at(-21.8, -25, 2.2, 2.2, GUN) + at(-26.6, -34, 2.9, 1.5, NANO))
        out.band("base", "bld", lambda t: at(-25, -26.6, 3.4, 3.4, t))
    out.broken("base", "bld", tube((5.4, 9, -13.4), (5.4, 9, -22), 2.7, 2.5, RUST, 6) + tube((5.4, 9, -21.4), (8.6, 7.4, -28), 1.8, 1.6, RUST, 6))


SPEC = dict(
    mat=("corsea5a", "corsea5b", "corsea5b", "corsea5d"),
    makers=dict(arm=armour, rep=repair, spd=speed, bld=building),
    crest=crest,
)


# what the ship, its shade and its bow wave cover in the game's picture, in its 96 columns and rows, and where the button is in that picture
COVERED = [(11, 66), (14, 57), (20, 50), (28, 46), (33, 37), (56, 28), (58, 24), (72, 24), (77, 27), (77, 34), (86, 42), (84, 49), (76, 60), (58, 71), (34, 80), (24, 79), (11, 71)]
CROP = (.8148, 8.45, 11.6)


def scene(unit, size):
    """The sea without the ship: each row of the hole is filled with short runs of the water beside it, an even way off so its weave goes on."""
    from make_files import SMALL, pcx
    small = size == SMALL
    p = np.array((unit.button() if small else pcx("unitpics/corcs.pcx")).convert("RGB"))
    n, r, e = p.shape[0], np.random.default_rng(4), 1 if small else 0
    hole = Image.new("L", (n, n))
    ImageDraw.Draw(hole).polygon([(x * CROP[0] - CROP[1], y * CROP[0] - CROP[2]) if small else (x, y) for x, y in COVERED], fill=1, outline=1)
    hole, o = np.array(hole) > 0, p.copy()
    for y in range(e, n - e):
        x = e
        while x < n - e:
            if not hole[y, x]:
                x += 1
                continue
            w = int(r.integers(2, 6))
            starts = [(j, i) for j in (y - 2, y, y + 2) if e <= j < n - e for i in range(e, n - e - w) if (i - x) % 2 == 0 and not hole[j, i:i + w].any()]
            j, i = starts[int(r.integers(len(starts)))]
            for a in range(w):
                if x + a < n - e and hole[y, x + a]:
                    o[y, x + a] = p[j, i + a]
            x += w
    if size == n:
        return Image.fromarray(o)
    big, edge, k = np.array(Image.fromarray(o).resize((size, size), Image.LANCZOS)), round(size * 17 / 96), n / size
    for y in range(edge, size):
        x = 0
        while x < size:  # the water in runs of whole pixels, so that its grain stays
            w = min(int(r.integers(3, 7)), size - x)
            at = min(n - w, max(0, round(x * k) + int(r.integers(-2, 3))))
            big[y, x:x + w] = o[min(n - 1, int(y * k)), at:at + w]
            x += w
    return Image.fromarray(big)


SHADE = ((-22, 20), (-8, 14), (14, 0), (23, -5), (23, 2), (13, 13), (-4, 21), (-18, 25))

PICTURE = dict(
    yaw=2.671, el=.336, far=95,              # worked out from the corners of the original
    scale=.966, foot=(36.5, 27.4), large_x=0,
    light=(60, 1.15, 67),
    shadow=SHADE, scene=scene,
)


def adjust(mods, tier):
    """Room for the funnels behind, the plates beside and the emitters ahead."""
    if not tier or not mods:
        return {}
    k = .86 if tier == 5 or {"spd", "rep"} & set(mods) else .91
    return dict(scale=k, foot=(35.5, 32 if k < .9 else 30), shadow=tuple((x * k / .966, y * k / .966) for x, y in SHADE))
