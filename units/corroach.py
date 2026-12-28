"""Roach: a very small crawling bomb, a low humped shell between two boxes of short legs. It has no weapon. All its parts are on the shell,
clear of the legs, and as chunky as it can carry: it is only some fifteen pixels long in a match."""
import numpy as np
from PIL import Image, ImageDraw

import parts
from parts import GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, box, stripe, tube, wedge

# the slope of a plate on its left, from the edge of its back to the box of its legs: inner front, inner rear, outer rear, outer front
FLANK = np.array([(2.5, 5.3, -1.0), (2.5, 5.3, 4.7), (5.5, 2.9, 4.0), (5.5, 2.9, -2.2)])
OUT = np.array([.62, .78, 0])


def slab(s, u0, u1, v0, v1, low, high, tx, inset=0.):
    """A plate on a flank (s: 1 its left, -1 its right). u goes from the front to the rear, v from the top out, low and high are its height
    off the slope."""
    a, b, c, d = FLANK
    at = lambda u, v, h: (a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v + OUT * h
    i = inset
    v = [at(u, w, low) for u, w in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))] + [at(u, w, high) for u, w in ((u0 + i, v0 + i), (u1 - i, v0 + i), (u1 - i, v1 - i), (u0 + i, v1 - i))]
    return parts.solid(np.array(v) * (s, 1, 1), parts._BOX, tx)


def armour(out, spec):
    """A thick sloped plate over each flank, down to the legs' box, in the player's colour that it covers."""
    for s in (1, -1):
        out.body("base", "arm", slab(s, 0, 1, 0, 1, -.7, 1.1, TEAM, .07))
        out.band("base", "arm", lambda t: slab(s, .36, .64, .04, 1.03, -.5, 1.5, t))
    out.broken("base", "arm", slab(-1, .05, .8, .15, .85, -.8, .6, RUST) + slab(-1, .4, 1, .3, 1.02, .3, 1.1, TEAM))


def speed(out, spec):
    """Two exhausts out of the tail, up over its back. Scrap: a splint on a leg."""
    out.body("base", "spd", wedge((-2, 3.4, 5.2), (2, 7, 7.8), TEAM, .3, .3, .5, .7))
    for s in (1, -1):
        p, q = np.array([s * 1.15, 5.6, 6.6]), np.array([s * 2.4, 8.9, 10.6])
        at = lambda k: p + (q - p) * k
        out.body("base", "spd", tube(p, at(.45), 1.05, 1.1, GUN) + tube(at(.7), q, 1.2, 1.5, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.45), at(.7), 1.45, 1.45, t))
    out.broken("lega2", "spd", box((-7.6, 1.9, -.3), (-5.8, 4.3, 1.7), RUST, .9, .06) + box((-7.9, 2.7, -.6), (-5.6, 3.6, 2), RUST, 1, -.12))


def repair(out, spec):
    """A nano tank across its back."""
    y, z = 7.3, 1.9
    out.body("base", "rep", wedge((-1.4, 5.4, z - 1.1), (1.4, 6.5, z + 1.1), GUN, .2, .2))
    out.body("base", "rep", tube((-1.7, y, z), (1.7, y, z), 1.5, 1.5, NANO))
    for s in (1, -1):
        out.body("base", "rep", tube((s * 3.3, y, z), (s * 2.1, y, z), 1.2, 1.65, TEAM))
        out.band("base", "rep", lambda t: tube((s * 1.4, y, z), (s * 2.1, y, z), 1.8, 1.8, t))


def crest(out, spec):
    """Legendary's fins, a pair on its brow."""
    for s in (1, -1):
        x = s * 2.2
        out.legendary("base", wedge((x - .4, 3.8, -4.6), (x + .4, 8.6, -1.8), stripe(LEGENDARY), .1, .1, 1, .3, .9))


def walk(turn):
    """Its legs in a step: every other one ahead, the rest back."""
    return {f"leg{side}{i}": (0, turn * (-1) ** i * (1 if side == "a" else -1), 0) for side in "ab" for i in range(1, 7)}


SPEC = dict(
    mat=("metal3c", "metal3c", "metal3d", "noise6c"),
    leg=dict(at=(-6.7, 3, .7), piece="lega2"),
    back=dict(half=2.2, low=2.5, high=5.6, z=6.5, piece="base"),
    makers=dict(arm=armour, spd=speed, rep=repair),
    crest=crest,
    moves=[walk(20), walk(-20)],
)

# where the unit is in the original button and picture, in their own pixels
HOLE = {64: ((0, 31), (8, 28), (13, 21), (19, 14), (38, 14), (46, 20), (53, 16), (62, 26), (62, 32), (50, 41), (48, 47), (36, 46), (20, 43), (12, 47), (4, 44), (0, 38)),
        96: ((23, 50), (31, 46), (35, 40), (45, 37), (53, 39), (58, 42), (64, 39), (69, 47), (65, 53), (59, 61), (50, 60), (40, 59), (30, 61), (26, 57))}


def scene(unit, size):
    """The original's place with the unit taken out. The ground is laid in small patches, each from clear ground of the same rows or near
    them, so it keeps its grain and its blotches: over the hole in the button, over all of it in the large picture."""
    import make_files as m
    p = np.array(m.pcx(f"unitpics/{unit.name}.pcx").convert("RGB") if size > m.SMALL else unit.button())
    n, r = len(p), np.random.default_rng(4)
    hole = Image.new("L", (n, n))
    ImageDraw.Draw(hole).polygon(HOLE[n], fill=255)
    hole = np.array(hole) > 0
    out, least, top = p.copy(), 1, 0
    if size != n:  # the sky is drawn larger
        out, least, top = np.zeros((size, size, 3), np.uint8), 7, round(7 * size / n)
        out[:top] = np.array(Image.fromarray(p[:7]).resize((size, top), Image.LANCZOS))
    todo = hole.copy() if size == n else np.arange(size)[:, None].repeat(size, 1) >= top
    for y, x in np.argwhere(todo):
        if not todo[y, x]:
            continue
        for reach in range(2000):
            h, w = (int(r.integers(3, 7)), int(r.integers(5, 12))) if reach < 1500 else (1, 2)
            far = 1 + reach // 40
            row = int(np.clip(round(y * n / size) + r.integers(-far, far + 1), least, n - 1 - h))
            at = int(r.integers(1, n - 1 - w))
            if not hole[row:row + h, at:at + w].any():
                break
        here = todo[y:y + h, x:x + w]
        h, w = here.shape
        out[y:y + h, x:x + w][here] = p[row:row + h, at:at + w][here]
        todo[y:y + h, x:x + w] = False
    return Image.fromarray(out)


SHADE = ((-14, 2), (10, 0), (18, -3), (14, 4), (2, 5), (-12, 4))

PICTURE = dict(
    yaw=3.56, el=.46, far=200, scale=3.58, foot=(33.1, 40.2),
    shadow=SHADE, light=(80, 1.12, 78), paint={"32xlogos": "juncam01", "32xgouraud": "juncam01", "solgradb": "juncam01", "corelogogouraud": "corut1b"},
    large=dict(scale=1.72, foot=(31.4, 37.3), shadow=tuple((x * .48, y * .48) for x, y in SHADE)),
    scene=scene,
)


def adjust(mods, tier):
    """The exhausts and the tank rise over its back, so the unit stands a little smaller and lower."""
    if tier and "spd" in mods:
        return dict(scale=3.1, foot=(33.5, 44.5))
    return dict(scale=3.4, foot=(33, 42)) if tier else {}
