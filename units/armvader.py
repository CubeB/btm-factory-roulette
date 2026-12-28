"""Invader: a very small crawling bomb, a low pod on four thin legs. It has no weapon. All its parts are on the pod, clear of the legs'
swing, and as chunky as it can carry: it is only some fifteen pixels long in a match."""
import numpy as np
from PIL import Image, ImageDraw

import parts
from parts import GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, box, stripe, tube, wedge

CAMO = ("armcam3a", "armcam3b", "armcam3b", "armcam3d")
# the slope of a plate on its left: inner front, inner rear, outer rear, outer front
FLANK = np.array([(1.5, 7.0, -3.1), (1.5, 7.0, 3.1), (5.4, 4.6, 2.5), (5.4, 4.6, -2.5)])
OUT = np.array([.52, .85, 0])


def slab(s, u0, u1, v0, v1, low, high, tx, inset=0.):
    """A plate on a flank (s: 1 its left, -1 its right). u goes from the front to the rear, v from the top out, low and high are its height
    off the slope."""
    a, b, c, d = FLANK
    at = lambda u, v, h: (a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v + OUT * h
    i = inset
    v = [at(u, w, low) for u, w in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))] + [at(u, w, high) for u, w in ((u0 + i, v0 + i), (u1 - i, v0 + i), (u1 - i, v1 - i), (u0 + i, v1 - i))]
    return parts.solid(np.array(v) * (s, 1, 1), parts._BOX, tx)


def armour(out, spec):
    """A thick sloped plate over each flank, between the legs, in the player's colour that it covers."""
    for s in (1, -1):
        out.body("base", "arm", slab(s, 0, 1, 0, 1, -.9, 1.1, TEAM, .07))
        out.band("base", "arm", lambda t: slab(s, .36, .64, .04, 1.03, -.7, 1.5, t))
    out.broken("base", "arm", slab(-1, .05, .8, .15, .85, -.8, .6, RUST) + slab(-1, .4, 1, .3, 1.02, .3, 1.1, TEAM))


def speed(out, spec):
    """Two exhausts out of the tail, over the rear legs. Scrap: a splint on a front leg."""
    out.body("base", "spd", wedge((-1.9, 4.2, 5), (1.9, 7.1, 7.7), TEAM, .4, .4, .5, .4))
    for s in (1, -1):
        p, q = np.array([s * 1.2, 5.9, 6.6]), np.array([s * 2.5, 7.3, 11.3])
        at = lambda k: p + (q - p) * k
        out.body("base", "spd", tube(p, at(.5), 1.05, 1.1, GUN) + tube(at(.72), q, 1.2, 1.5, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.5), at(.72), 1.45, 1.45, t))
    out.broken("leg3", "spd", box((-8.2, .7, -5.1), (-6.9, 5.6, -3.5), RUST, .9, .06) + box((-8.5, 2.2, -5.4), (-6.6, 3.7, -3.1), RUST, 1, -.12))


def repair(out, spec):
    """A nano tank across the pod's back."""
    y, z = 8.2, 2.2
    out.body("base", "rep", wedge((-1.3, 6.3, z - 1.1), (1.3, 7.4, z + 1.1), GUN, .2, .2))
    out.body("base", "rep", tube((-1.7, y, z), (1.7, y, z), 1.55, 1.55, NANO))
    for s in (1, -1):
        out.body("base", "rep", tube((s * 3.3, y, z), (s * 2.1, y, z), 1.2, 1.7, TEAM))
        out.band("base", "rep", lambda t: tube((s * 1.4, y, z), (s * 2.1, y, z), 1.85, 1.85, t))


def crest(out, spec):
    """Legendary's fins, a pair on the pod's front."""
    for s in (1, -1):
        x = s * 1
        out.legendary("base", wedge((x - .4, 5.1, -5), (x + .4, 9.9, -2.4), stripe(LEGENDARY), .1, .1, 1, .3, .9))


SPEC = dict(
    mat=CAMO,
    leg=dict(at=(-7.5, 3, -4.3), piece="leg3"),
    back=dict(half=3, low=4, high=6.6, z=6.5, piece="base"),
    makers=dict(arm=armour, spd=speed, rep=repair),
    crest=crest,
    moves=[{"leg1": (0, 25, 12), "leg3": (0, -25, 0), "leg2": (0, 25, 0), "leg4": (0, -25, -12)}, {"leg1": (0, -25, 0), "leg3": (0, 25, -12), "leg2": (0, -25, -12), "leg4": (0, 25, 0)}],
)

# where the unit and its shadow are in the original button and picture, in their own pixels
HOLE = {64: ((1, 42), (1, 34), (4, 22), (14, 22), (22, 15), (32, 15), (40, 10), (44, 11), (44, 20), (54, 18), (59, 20), (61, 41), (52, 46), (46, 47), (26, 52), (18, 51), (17, 43)),
        96: ((30, 53), (32, 42), (40, 40), (48, 39), (52, 36), (56, 37), (56, 42), (63, 41), (66, 52), (52, 57), (43, 60), (39, 58), (39, 53))}


def scene(unit, size):
    """The original's place with the unit taken out. Its ground is a fine chequer of two colours a row, so what fills the hole comes from as
    good as the same row and an even number of pixels away."""
    import make_files as m
    p = np.array(m.pcx(f"unitpics/{unit.name}.pcx").convert("RGB") if size > m.SMALL else unit.button())
    n, r = len(p), np.random.default_rng(4)
    hole = Image.new("L", (n, n))
    ImageDraw.Draw(hole).polygon(HOLE[n], fill=255)
    hole, whole = np.array(hole) > 0, p.copy()
    for y, x in np.argwhere(hole):
        for reach in range(400):
            row = int(np.clip(y + r.integers(-3 - reach // 40, 4 + reach // 40), 1, n - 3))
            at = int(r.integers(1, n - 3))
            if not hole[row, at] and (row + at + y + x) % 2 == 0:
                whole[y, x] = p[row, at]
                break
    if size == n:
        return Image.fromarray(whole)
    edge, top = 19, 14  # the sky and the hills are drawn larger, and the ground is sown with its grain as fine as it was
    big = np.zeros((size, size, 3), np.uint8)
    big[:edge] = np.array(Image.fromarray(whole[:top]).resize((size, edge), Image.LANCZOS))
    for y in range(edge, size):
        row = min(n - 2, max(top, round(y * n / size)))
        row += (row + y) % 2 if row < n - 2 else 0
        for x in range(0, size, 4):
            at = 2 * int(r.integers(0, (n - 4) // 2))
            big[y, x:x + 4] = whole[row, at:at + 4]
    return Image.fromarray(big)


SHADE = ((-14, -3), (0, -6), (25, -6), (26, 1), (12, 7), (-4, 7))

PICTURE = dict(
    yaw=3.77, el=.455, scale=3, foot=(31.4, 38.7),
    shadow=SHADE, light=(80, 1.3, 80), paint={"32xlogos": "armcam3a", "armcam3b": "armcam2b", "armcam3a": "armcam2b"},
    large=dict(scale=1.123, foot=(32, 35.1), shadow=tuple((x * .374, y * .374) for x, y in SHADE)),
    scene=scene,
)


def adjust(mods, tier):
    """The exhausts rise at the top left, so the unit stands a little smaller and lower in the button. The large picture has the room, and
    its thin legs would be lost if it were any smaller there."""
    if tier and "spd" in mods:
        return dict(scale=2.8, foot=(32.6, 41), large={**PICTURE["large"], "scale": PICTURE["large"]["scale"] * PICTURE["scale"] / 2.8})
    return {}
