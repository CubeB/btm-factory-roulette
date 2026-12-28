"""Infiltrator: a low spy with no gun. Its back is three nested shells: the front one swings down over the head and the rear one over the tail
when it hides, and the outer one stays, so the plates and the tank ride on that. The exhausts are at the tail's end, past the rear shell's reach."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import parts
from parts import GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

CAMO = ("camoflage4", "camoflage4", "camoflage6", "camoflage6")
OUT = np.array([.83, .56, 0])  # which way the outer shell's left flank looks


def slab(s, v0, v1, front, rear, low, high, tx, inset=0.):
    """A plate on a flank of the outer shell (s: 1 its left, -1 its right). v goes from its ridge down to its edge, low and high are its
    height off it, and front and rear how far it goes past the shell's own ends."""
    def at(v, end, h, i=0.):
        z = -6 + 3 * v - front + i if end < 0 else 4.5 - 3 * v + rear - i
        return np.array([1.8 + 6 * v, 23.5 - 8.9 * v, z]) + OUT * h
    d = inset / 10.7
    v = [at(a, e, low) for a, e in ((v0, -1), (v1, -1), (v1, 1), (v0, 1))] + [at(a, e, high, inset) for a, e in ((v0 + d, -1), (v1 - d, -1), (v1 - d, 1), (v0 + d, 1))]
    return solid(np.array(v) * (s, 1, 1), parts._BOX, tx)


def armour(out, spec):
    """A thick plate along each flank of the outer shell, clear of the ridge with the player's colour and of the legs."""
    for s in (1, -1):
        out.body("backshield", "arm", slab(s, .06, .78, .9, .9, -.2, 2.3, CAMO, 1.1) + slab(s, .26, .6, -3.6, -1.6, 2.2, 2.7, TEAM))
        out.band("backshield", "arm", lambda t: slab(s, .17, .67, -1.3, -6.4, 2.2, 2.9, t))
        x = s * 5.4
        out.legendary("backshield", wedge((x - .8, 18.8, -4.6), (x + .8, 27, -.6), stripe(LEGENDARY), .3, .3, 1.5, .6, 1.6))
    out.broken("backshield", "arm", slab(1, .1, .72, .6, -1.2, -.1, 1.3, RUST) + slab(1, .3, .62, -3, -3.6, 1.2, 1.9, (TEAM[0],) + RUST[1:]))


def speed(out, spec):
    """Two exhausts that sweep up and out from the end of the tail. Scrap: the stock splint, on the left leg."""
    faces, pipes = wedge((-2.9, 12.2, 14.6), (2.9, 16.4, 20), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .6, .6, 1, .8), []
    for s in (1, -1):
        p, q = np.array([s * 2.5, 13.4, 16]), np.array([s * 5.6, 18.8, 22.4])
        at = lambda k: p + (q - p) * k
        faces += tube(p, at(.62), 1.6, 1.7, GUN) + tube(at(.8), q, 1.9, 2.2, GUN, 8, HEAT)
        pipes.append((at(.62), at(.8)))
    out.body("butt", "spd", faces)
    out.band("butt", "spd", lambda t: sum((tube(a, b, 2.15, 2.15, t) for a, b in pipes), []))
    out.broken("lleg", "spd", box((11.4, 1.6, -3.2), (13.4, 11, -.4), RUST, 1, .16) + box((7.2, 5.6, -3.4), (13.4, 7.6, 1.6), RUST, 1, -.16))


def repair(out, spec):
    """A nano tank across the rear of the ridge."""
    y, z, l = 26, 1.6, 5.2
    out.body("backshield", "rep", wedge((-1.7, 23.2, -.4), (1.7, 25, 3.6), GUN, .2, .2, .4, .4) + tube((-l, y, z), (-l * .52, y, z), 1.6, 2.2, TEAM) + tube((l, y, z), (l * .52, y, z), 1.6, 2.2, TEAM)
             + tube((-l * .52, y, z), (l * .52, y, z), 2, 2, NANO))
    out.band("backshield", "rep", lambda t: tube((l * .4, y, z), (l * .6, y, z), 2.45, 2.45, t) + tube((-l * .4, y, z), (-l * .6, y, z), 2.45, 2.45, t))


SPEC = dict(
    mat=CAMO,
    makers={"arm": armour, "spd": speed, "rep": repair},
    moves=[{"hood": 41, "buttguard": -41}, {"hood": 41, "buttguard": -41, "butt": -13}, {"butt": 7, "head": 13, "lthigh": 60, "lleg": -50, "rthigh": -40, "rleg": -20},
           {"butt": -13, "rthigh": 68, "rleg": -55, "lthigh": -40, "lleg": -15}],
)


def scene(unit, size):
    """The original's own ground, with the unit filled in from beside it, and its shadow drawn again."""
    import make_files as m
    p = np.array(m.pcx(f"unitpics/{unit.name}.pcx").convert("RGB") if size > m.SMALL else unit.button())
    n, r = len(p), np.random.default_rng(4)
    hole = Image.new("L", (n, n))
    ImageDraw.Draw(hole).polygon([(x * n / 96, y * n / 96) for x, y in ((17, 59), (20, 40), (18, 34), (24, 20), (34, 20), (52, 13), (73, 5), (84, 6), (85, 20), (96, 17), (96, 46), (90, 62),
                                                                        (78, 74), (68, 82), (56, 87), (48, 84), (30, 86), (18, 80))], fill=255)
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
    ImageDraw.Draw(dark).polygon([(x * n / 24, y * n / 24) for x, y in ((27, 77), (44, 58), (50, 40), (66, 32), (80, 26), (97, 19), (97, 33), (89, 40), (84, 49), (87, 56), (82, 65), (72, 70), (62, 79), (56, 78),
                                                                        (62, 66), (50, 63), (40, 71))], fill=255)
    dark = np.array(dark.filter(ImageFilter.GaussianBlur(n / 14)).resize((n, n), Image.BOX))[..., None] / 255
    whole = (whole * (1 - .85 * dark)).astype(np.uint8)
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
    yaw=2.52, el=.95, far=200,               # worked out from the corners of the original
    scale=1.477, foot=(33.5, 38.4), large_x=0,
    paint={"colorsmd": "camoflage4", "colorsdk": "camoflage6", "colordk2": "camoflage6"},
    light=(99, 1.52, 95), shadow=False, scene=scene,
)


def adjust(mods, tier):
    """Smaller with the exhausts, which reach past the tail."""
    if not tier or not mods:
        return {}
    if "spd" in mods:
        return dict(scale=1.28, foot=(31, 41.8))
    return {}
