"""Scarab: a six-legged anti-missile crawler. Its shell parts down the middle, 4 to each side, and the launcher swings up out of it, rear
end first. So nothing lies across the middle: the guns go with the snout, and what is on the shell is in two halves that go with it."""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

PLATE = ("cl01a", "armcam4b", "armcam4c", "armcam4c")  # the prow's camouflage, to stand out from the grey shell
SIDES = ((1, "lbody"), (-1, "rbody"))
# the shell's left half: its roof from the ridge outwards and from the front back, and the steeper flank below it
ROOF = np.array([(2.9, 20.4, -5.6), (12.9, 14.5, -5.6), (8.6, 11.9, 11.7), (1.5, 13.8, 19.1)])
FLANK = np.array([(12.9, 14.5, -5.6), (16.7, 9.7, -5.6), (14.6, 9.3, 1), (8.6, 11.9, 11.7)])


def slab(quad, s, across, along, low, high, tx, bevel=0.):
    """A plate lying on one of the shell's faces: from and to in parts of its width and length, its height above it, its top drawn in."""
    n = np.cross(quad[3] - quad[0], quad[1] - quad[0])
    n /= np.linalg.norm(n)
    at = lambda u, v, h: ((quad[0] * (1 - u) + quad[1] * u) * (1 - v) + (quad[3] * (1 - u) + quad[2] * u) * v + n * h) * (s, 1, 1)
    (a, b), (c, d) = across, along
    k, m = bevel * (b - a), bevel * (d - c)
    return solid([at(a, c, low), at(b, c, low), at(b, d, low), at(a, d, low), at(a + k, c + m, high), at(b - k, c + m, high), at(b - k, d - m, high), at(a + k, d - m, high)],
                 [(4, 5, 6, 7), (0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], tx)


def damage(out, spec):
    """One big gun in the snout, over the prow, and a collar on the launcher that shows when the shell opens."""
    at = lambda z: (0, 13.3, z)
    out.body("base", "dmg", tube(at(-14), at(-20.4), 2.9, 3.1, ("graynoise1", "graynoise2", "graynoise3", "noise6d")) + tube(at(-22.4), at(-24), 2.4, 2.4, GUN) + tube(at(-24), at(-29.6), 3.5, 4, GUN, 8, BORE))
    out.band("base", "dmg", lambda t: tube(at(-20.4), at(-22.4), 3.7, 3.7, t))
    out.body("launcher", "dmg", wedge((-4.4, 7, 9.4), (4.4, 14.1, 11.8), GUN))
    out.band("launcher", "dmg", lambda t: wedge((-4.5, 6.9, 11.8), (4.5, 14.1, 13.4), t))
    out.broken("base", "dmg", tube(at(-14), at(-20), 3, 2.8, RUST, 6) + tube(at(-19.6), (2, 11.6, -26.4), 2, 1.8, RUST, 6))


def rate(out, spec):
    """A thinner gun at each side of the snout, out of an ammo box, ahead of the shell so that it opens behind them."""
    y = 13.5
    for s, _ in SIDES:
        x = s * 7.6
        lo, hi = sorted((s * 4.6, s * 10.6))
        out.body("base", "rate", tube((x, y, -15), (x, y, -20.6), 1.5, 1.5, GUN) + tube((x, y, -22), (x, y, -24.2), 1.9, 1.9, GUN, 8, BORE)
                 + wedge((lo, 10.6, -16.6), (hi, 17, -11.1), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .5, .5, .8, 0))
        out.band("base", "rate", lambda t: tube((x, y, -20.6), (x, y, -22), 2.1, 2.1, t) + wedge((x - 1.1, 10.8, -16.8), (x + 1.1, 17.3, -11.3), t, 0, 0, .8, 0))
    out.broken("base", "rate", box((-10.4, 10.8, -16.4), (-5, 16, -11.4), (TEAM[0],) + RUST[1:], .85, .28) + tube((-7.8, 12.8, -15), (-10, 9.8, -21.6), 1.5, 1.3, RUST, 6))


def armour(out, spec):
    """A sloped plate on the roof of each half of the shell, and one on the flank below it."""
    for s, piece in SIDES:
        out.body(piece, "arm", slab(ROOF, s, (.36, 1.06), (-.03, .66), -.3, 2.5, PLATE, .1) + slab(FLANK, s, (.06, 1.12), (-.03, .62), -.3, 2.1, PLATE, .1)
                 + slab(ROOF, s, (.47, .95), (.3, .56), 2.4, 2.75, TEAM))
        out.band(piece, "arm", lambda t: slab(ROOF, s, (.38, 1.04), (.07, .23), 1.4, 2.95, t, .05))
    out.broken("rbody", "arm", slab(ROOF, -1, (.34, 1.02), (.0, .5), .1, 1.4, RUST, .05) + slab(ROOF, -1, (.5, .86), (.1, .34), 1.3, 2.3, RUST))


def speed(out, spec):
    """An exhaust out of the back of each half of the shell. Scrap: a splint on the left foreleg."""
    for s, piece in SIDES:
        p, q = np.array([s * 8.4, 11.6, 9.6]), np.array([s * 13, 24.6, 14.6])
        at = lambda n: p + (q - p) * n
        lo, hi = sorted((s * 5.8, s * 11.4))
        out.body(piece, "spd", wedge((lo, 9.6, 7), (hi, 14.6, 12.6), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .6, .6, .6, .6)
                 + tube(at(.1), at(.62), 2, 2.1, GUN) + tube(at(.8), q, 2.3, 2.7, GUN, 8, HEAT))
        out.band(piece, "spd", lambda t: tube(at(.62), at(.8), 2.6, 2.6, t))
    out.broken("lleg1", "spd", tube((20.6, 9.4, -11), (25.6, 1.4, -12.6), 2.1, 1.7, RUST, 6) + box((20, 4, -14.4), (26.4, 6, -9.4), RUST, 1, .3))


def repair(out, spec):
    """A nano tank along each side of the ridge, apart, as the launcher comes up between them."""
    for s, piece in SIDES:
        p, q = np.array([s * 5, 22.7, -6.6]), np.array([s * 5, 22.2, 7.4])
        at = lambda n: p + (q - p) * n
        out.body(piece, "rep", tube(at(.17), p, 2.7, 2, TEAM) + tube(at(.83), q, 2.7, 2, TEAM) + tube(at(.17), at(.83), 2.55, 2.55, NANO)
                 + wedge((min(s * 3.2, s * 6.8), 15, 1.5), (max(s * 3.2, s * 6.8), 20.6, 6), VENT, .3, .3, .8, .3))
        out.band(piece, "rep", lambda t: tube(at(.13), at(.22), 2.95, 2.95, t) + tube(at(.78), at(.87), 2.95, 2.95, t))


def crest(out, spec):
    """Legendary's fins stand on the shell, between the tanks and the edge."""
    for s, piece in SIDES:
        x = s * 9.4
        out.legendary(piece, wedge((x - .7, 14, -3), (x + .7, 26.5, 3.6), stripe(LEGENDARY), .3, .3, 2.6, .5, 3))


SPEC = dict(
    guns=[dict(at=(0, 13.3, -19), r=3, piece="base")], mat=PLATE,
    makers=dict(dmg=damage, rate=rate, arm=armour, spd=speed, rep=repair), crest=crest,
    moves=[{"launcher": 98}, {"rupleg1": (0, -13, 39), "rleg1": (0, 0, -20), "rupleg2": (0, 11, 0), "rupleg3": (0, -3, 28), "lupleg2": (0, 20, -41), "lleg2": (0, 0, 33)},
           {"base": (12, 0, 12)}, {}],
)

# what the unit and its shadow cover in the original picture, in its 96 columns and rows
UNIT = [(48, 13), (56, 13), (63, 18), (72, 16), (81, 20), (83, 32), (92, 36), (97, 58), (91, 71), (84, 71), (62, 67), (60, 75), (41, 82), (36, 81), (23, 71), (21, 60),
        (8, 65), (2, 65), (4, 46), (10, 40), (13, 28), (24, 28), (36, 20)]


def seen(real):
    """The ridge's yellow lamps are drawn in the original, but make_files.py leaves out every texture with a flash in its name. `adjust`
    lets them in just before the unit is drawn, and `scene` shuts them out after."""
    import re
    for m in {id(m): m for m in map(sys.modules.get, ("__main__", "make_files")) if hasattr(m, "FLASH")}.values():
        m.FLASH = re.compile("flame|fire|flash|flare|blast" if real else "flame|fire|flare|blast", re.I)


def scene(unit, size):
    """The original's ground with the Scarab taken out: filled from the nearest ground above and below in the same columns."""
    seen(True)
    from gui import pcx
    big = size > 64
    p = np.array((pcx(f"unitpics/{unit.name}.pcx") if big else unit.button()).convert("RGB"))
    n, r = p.shape[0], np.random.default_rng(4)
    at = UNIT if big else [((x - 47.6) * .677 + 32, (y - 52.2) * .677 + 34.4) for x, y in UNIT]
    mask = Image.new("L", (n, n))
    ImageDraw.Draw(mask).polygon(at, fill=255)
    hole, o = np.array(mask) > 0, p.copy()
    for y in range(n):
        x = 0
        while x < n:
            w = min(int(r.integers(2, 6)), n - x)
            if hole[y, x:x + w].any():
                a = min(max(x + int(r.integers(-6, 7)), 2), n - 2 - w)
                free = [k for k in range(3, n - 3) if not hole[k, a:a + w].any()]
                up, down = [k for k in free if k < y][-6:], [k for k in free if k > y][:6]
                if up and down:
                    some = down if r.random() < (y - up[-1]) / (down[0] - up[-1]) else up
                else:
                    some = up or down
                new = p[int(r.choice(some)), a:a + w]
                o[y, x:x + w] = np.where(hole[y, x:x + w, None], new, o[y, x:x + w])
            x += w
    return Image.fromarray(o).resize((size, size), Image.NEAREST)


# the original picture was taken of a black player's unit, with its lamp a bright yellow: the game's team textures have those paints too
OLD = {"black band": ("32xlogos", ("32xlogos", 7)), "dark band": ("32xgouraud", ("32xgouraud", 7)), "lamp": ("flashing02", ("32xlogos", 6))}

PICTURE = dict(
    yaw=2.988, el=.708, far=600,
    scale=1.06, foot=(31, 34.4), large=dict(scale=1.049, foot=(31.7, 34.8)),
    scene=scene, light=(60, 1.3, 58),
    shadow=((-20, 4), (4, -10), (9, -25), (21, -27), (25, -12), (33, 0), (29, 11), (10, 14), (-6, 12)),
    paint={"noise3b": "armv02a", "noise3a": "armv02b", "rockcam2": "rockcam3", "armcam4c": "metal3d", "armcam2c": "metal3d", **{t: n for n, (t, _) in OLD.items()}},
)


def adjust(mods, tier):
    import sprites
    for name, (_, (tex, frame)) in OLD.items():
        data, frames = sprites.lib.tex[tex]
        sprites.lib.tex.setdefault(name, (data, frames[frame:frame + 1]))
    seen(False)
    return dict(foot=(31, 35)) if "spd" in mods else {}  # the exhausts come close to the top of the button
