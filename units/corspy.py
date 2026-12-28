"""Parasite: a low spy with no gun, a long wedge of a hull between two legs. The hull is one piece that only nods a little, so all the parts ride
on it: plates that lie along its flanks, a tank across its ridge and exhausts at its tail."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import parts
import sprites
from parts import GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

_tex = sprites.tex


def tex(name, team):
    """The game's textures, and for this unit's pictures "corspy R G B": plain noise in that colour, as the original's thighs."""
    if name[:7] != "corspy ":
        return _tex(name, team)
    return np.clip(_tex("graynoise1", team) / 183. * [int(c) for c in name.split()[1:]], 0, 255)


sprites.tex = tex

CAMO = ("corcam2a", "corcom3b", "corcam2b", "corcam2c")
# the hull's left flank: its corners at the ridge and at its edge, at the front, the widest place and the tail
FRONT = np.array([[(.4, 21.6, .5), (1.4, 15.5, -12.5)], [(2.1, 21.6, 6), (6.9, 15.5, 6)]])
REAR = np.array([[(2.1, 21.6, 6), (6.9, 15.5, 6)], [(1, 21.5, 15.5), (3.5, 18.5, 15.5)]])


def slab(s, flank, u0, u1, v0, v1, low, high, tx, inset=0.):
    """A plate on a flank (s: 1 the left, -1 the right). u goes from the flank's front to its rear, v from the ridge down to the edge, and low
    and high are its height off it. Its top is drawn in by `inset`."""
    a, b = flank[1, 0] - flank[0, 1], flank[1, 1] - flank[0, 0]
    out = np.cross(a, b)
    out /= np.linalg.norm(out) * (1 if out[1] > 0 else -1)
    at = lambda u, v, h: (flank[0, 0] * (1 - v) + flank[0, 1] * v) * (1 - u) + (flank[1, 0] * (1 - v) + flank[1, 1] * v) * u + out * h
    i, j = inset / 9, inset / 8
    v = [at(u, w, low) for u, w in ((u0, v0), (u0, v1), (u1, v1), (u1, v0))] + [at(u, w, high) for u, w in ((u0 + i, v0 + j), (u0 + i, v1 - j), (u1 - i, v1 - j), (u1 - i, v0 + j))]
    return solid(np.array(v) * (s, 1, 1), parts._BOX, tx)


def armour(out, spec):
    """Two thick plates along each flank, before and behind the hull's widest place."""
    for s in (1, -1):
        out.body("head", "arm", slab(s, FRONT, .3, .97, .2, 1.04, -.3, 2.4, CAMO, .9) + slab(s, REAR, .05, .86, .2, 1.04, -.3, 2.4, CAMO, .9)
                 + slab(s, REAR, .24, .68, .4, .84, 2.3, 2.8, TEAM))
        out.band("head", "arm", lambda t: slab(s, FRONT, .62, .78, .3, .94, 2.3, 2.9, t))
        x = s * 5
        out.legendary("head", wedge((x - .8, 17, 1.2), (x + .8, 26.5, 5.2), stripe(LEGENDARY), .3, .3, 1.5, .6, 2))
    out.broken("head", "arm", slab(-1, FRONT, .36, 1.1, .1, .86, -.1, 1.2, RUST) + slab(-1, FRONT, .74, 1, .3, .66, 1.1, 1.8, (TEAM[0],) + RUST[1:]))


def speed(out, spec):
    """Two exhausts that sweep up and out from the tail. Scrap: a splint on the right leg."""
    faces, pipes = wedge((-2.8, 17.2, 13), (2.8, 21, 18), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .8, .8, 0, .8), []
    for s in (1, -1):
        p, q = np.array([s * 2.6, 18.8, 14.6]), np.array([s * 5.2, 23.6, 20.4])
        at = lambda k: p + (q - p) * k
        faces += tube(p, at(.6), 1.6, 1.7, GUN) + tube(at(.8), q, 1.9, 2.2, GUN, 8, HEAT)
        pipes.append((at(.6), at(.8)))
    out.body("head", "spd", faces)
    out.band("head", "spd", lambda t: sum((tube(a, b, 2.15, 2.15, t) for a, b in pipes), []))
    out.broken("rleg", "spd", box((-12.4, 2.4, 3), (-10.4, 11.4, 5.8), RUST, 1, .14) + box((-12.6, 5.6, .8), (-6.6, 7.8, 5.4), RUST, 1, .12))


def repair(out, spec):
    """A nano tank across the ridge, behind the hull's highest place."""
    y, z, l = 23.9, 10.4, 5.2
    out.body("head", "rep", wedge((-1.7, 21, 8.2), (1.7, 23, 12.6), GUN, .2, .2, .4, .4) + tube((-l, y, z), (-l * .52, y, z), 1.6, 2.2, TEAM) + tube((l, y, z), (l * .52, y, z), 1.6, 2.2, TEAM)
             + tube((-l * .52, y, z), (l * .52, y, z), 2, 2, NANO))
    out.band("head", "rep", lambda t: tube((l * .4, y, z), (l * .6, y, z), 2.45, 2.45, t) + tube((-l * .4, y, z), (-l * .6, y, z), 2.45, 2.45, t))


SPEC = dict(
    mat=CAMO,
    makers={"arm": armour, "spd": speed, "rep": repair},
    # four moments of its walk, from its script
    moves=[{"head": -10.9, "rthigh": 41.5, "lthigh": -39.4, "lleg": 89.7, "lfoot": -70.3, "rleg": 54.8, "rfoot": -57.3, "rtoes": -27, "rheel": -42},
           {"rthigh": 45.3, "lthigh": -42.5, "ltoes": -13.4, "lheel": 17.2, "rleg": 37.6, "rfoot": -7.7, "rtoes": -74, "rheel": -96.7},
           {"head": 12.7, "rthigh": 55.5, "lthigh": -2.5, "lleg": 24.6, "lfoot": -33.8, "rleg": 78.8, "rfoot": -33.8, "rtoes": -40, "rheel": -113},
           {"head": 12.7, "lthigh": 55.5, "rthigh": -2.5, "rleg": 24.6, "rfoot": -33.8, "lleg": 78.8, "lfoot": -33.8, "ltoes": -40, "lheel": -113}],
)

# in the original's 96 pixels: where the unit and its shadow are, and the shadow alone
UNIT = ((23, 6), (28, 1), (37, 1), (52, 14), (62, 14), (74, 24), (85, 24), (96, 32), (96, 90), (92, 90), (87, 86), (72, 85), (62, 82), (58, 92), (49, 96), (26, 92), (18, 82), (22, 72),
        (12, 52), (11, 27), (23, 23))
SHADOWS = (((70, 34), (80, 25), (94, 33), (94, 44), (86, 54), (90, 64), (90, 78), (82, 80), (70, 60), (62, 50)), ((38, 58), (47, 49), (57, 53), (62, 68), (62, 76), (53, 88), (44, 72)),
           ((14, 46), (24, 48), (30, 62), (24, 66)))


def scene(unit, size):
    """The original's own ground, with the unit filled in from beside it, and its shadow drawn again."""
    import make_files as m
    p = np.array(m.pcx(f"unitpics/{unit.name}.pcx").convert("RGB") if size > m.SMALL else unit.button())
    n, r = len(p), np.random.default_rng(4)
    hole = Image.new("L", (n, n))
    ImageDraw.Draw(hole).polygon([(x * n / 96, y * n / 96) for x, y in UNIT], fill=255)
    hole, whole = np.array(hole) > 0, p.copy()
    if size == m.SMALL:  # its rim isn't ground
        hole[:, :1] = hole[:, 62:] = hole[:1] = hole[62:] = True
    for y in range(n):
        x = 0
        while x < n:  # short runs from the clear ground of the rows about it, mostly from the nearer side
            if not hole[y, x]:
                x += 1
                continue
            w, near = min(int(r.integers(2, 6)), n - x), 3
            for k in range(400):
                row = int(np.clip(y + r.integers(-near, near + 1), 1, n - 3))
                at = int(r.integers(1, n - w - 1))
                if not hole[row, at:at + w].any() and r.random() < np.exp(-abs(at - x) / (n / 4)) + .05:
                    break
                near = 3 + k // 40
            whole[y, x:x + w] = np.where(hole[y, x:x + w, None], p[row, at:at + w], whole[y, x:x + w])
            x += w
    dark = Image.new("L", (n * 4, n * 4))
    for shape in SHADOWS:
        ImageDraw.Draw(dark).polygon([(x * n / 24, y * n / 24) for x, y in shape], fill=255)
    dark = np.array(dark.filter(ImageFilter.GaussianBlur(n / 16)).resize((n, n), Image.BOX))[..., None] / 255
    whole = (whole * (1 - .5 * dark)).astype(np.uint8)
    if size == n:
        return Image.fromarray(whole)
    big = np.zeros((size, size, 3), np.uint8)  # larger, with the ground's grain as fine as it was
    for y in range(size):
        x = 0
        while x < size:
            w = min(int(r.integers(3, 7)), size - x)
            row, at = min(n - 1, round(y * n / size)), min(n - w, round(x * n / size))
            big[y, x:x + w] = whole[row, at:at + w]
            x += w
    return Image.fromarray(big)


PICTURE = dict(
    yaw=3.61, el=.616, far=2000,             # worked out from the corners of the original
    scale=1.64, foot=(33.2, 44.3), large_x=0,
    paint={"solgradb": "corspy 64 60 38", "32xlogos": "corspy 172 171 136", "32xgouraud": "corspy 84 80 52", "graynoise3": "graynoise2"},
    light=(108, 1.25, 85), shadow=False, scene=scene,
)


def adjust(mods, tier):
    """Smaller with what stands up at the tail."""
    if not tier or not mods:
        return {}
    if "spd" in mods or tier == 5:
        return dict(scale=1.38, foot=(33.5, 46.6))
    return dict(scale=1.55, foot=(33.2, 45)) if "rep" in mods else {}
