"""Weasel: a low six-wheeled scout with a thin laser on the ridge of its rear deck. Its wheels are part of the body, and the laser swings right
round over the deck, so what stands on the body within its reach stays below 7.8, and its thicker barrel runs a little higher than the plain one."""
import numpy as np
from PIL import Image

import parts
from parts import BORE, GUN, HEAT, NANO, RUST, TEAM, VENT, box, tube, wedge

BUFF = ("cocam10a", "cocam10b", "cocam12c", "cocam12d")


def flank(s, lo, hi, tx, inner=0., outer=0., f=0., b=0., shift=0.):
    """A wedge on side `s` of the car, given as the left one's corners; its top is drawn in by `inner` and `outer`."""
    x0, x1 = sorted((s * lo[0], s * hi[0]))
    l, r = (inner, outer) if s > 0 else (outer, inner)
    return wedge((x0, lo[1], lo[2]), (x1, hi[1], hi[2]), tx, l, r, f, b, shift)


def damage(out, spec):
    """A thick barrel over the thin one, with a round muzzle brake. Scrap: a patched stub, bent up."""
    at = lambda z: (0, 9.75, z)
    out.body("turret", "dmg", tube(at(4.6), at(-1.6), 1.3, 1.25, GUN) + tube(at(-2.9), at(-3.6), 1.15, 1.15, GUN) + tube(at(-3.6), at(-6.8), 1.65, 1.85, GUN, 8, BORE))
    out.band("turret", "dmg", lambda t: tube(at(-1.6), at(-2.9), 1.6, 1.6, t))
    out.broken("turret", "dmg", tube((0, 9.5, 4.4), (0, 9.5, 1.2), 1.3, 1.25, TEAM, 6) + tube((0, 9.5, 1.2), (0, 9.5, -1.2), 1.3, 1.2, RUST, 6)
               + tube((0, 9.5, -1), (1.6, 11.8, -4.6), .9, .85, RUST, 6))


def rate(out, spec):
    """A slim barrel and an ammo box on both sides of the laser. Scrap: one box hanging loose, with its feed bent."""
    for s in (1, -1):
        X = s * 2.95
        out.body("turret", "rate", tube((X, 9.7, 5), (X, 9.7, -3.4), .95, .85, GUN, 8, BORE)
                 + flank(s, (.7, 8.4, 4), (4.4, 11.7, 9.8), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .3, .6, .6, .6))
        out.band("turret", "rate", lambda t: flank(s, (1.3, 11.65, 5.6), (3.6, 12.1, 8), t) + tube((X, 9.7, -.2), (X, 9.7, -1.5), 1.2, 1.2, t))
    out.broken("turret", "rate", box((.9, 8.5, 4), (4, 11.8, 9), (TEAM[0],) + RUST[1:], .85, -.25) + tube((2.6, 9.6, 4.6), (4.2, 8.6, -1.2), .85, .8, RUST, 6))


def armour(out, spec):
    """Fenders: a long one over each pair of front wheels, and one over each rear wheel, all clear of the painted flanks."""
    for s in (1, -1):
        out.body("base", "arm", flank(s, (5.9, .25, -12.6), (11, 1.9, -.6), BUFF, .3, 1.7, 1.2, .9) + flank(s, (10.2, -2.2, -11.8), (11.1, .7, -1.2), BUFF, 0, .4, .4, .4)
                 + flank(s, (6.4, 1.85, -10), (7.7, 2.1, -2.6), TEAM)
                 + flank(s, (9.8, 2.3, 3.9), (14.5, 4.2, 11.8), BUFF, .3, 1.8, 1.2, .9) + flank(s, (13.75, -1.2, 4.5), (14.65, 2.7, 11.2), BUFF, 0, .4, .4, .4)
                 + flank(s, (10.3, 4.15, 5.8), (11.4, 4.4, 10.2), TEAM))
        out.band("base", "arm", lambda t: flank(s, (7.9, 1.85, -11.2), (9.1, 2.2, -1.7), t) + flank(s, (11.5, 4.15, 5.3), (12.6, 4.5, 10.8), t))
    out.broken("base", "arm", box((6.4, .5, -11.6), (11.2, 1.7, -3), RUST, .92, -.2) + box((7.6, 1.5, -9), (10.4, 2.4, -5.4), RUST, 1, -.2))


def crest(out, spec):
    """Legendary's fins on the rear flanks, outside the laser's sweep."""
    for s in (1, -1):
        out.legendary("base", flank(s, (11.3, 1.6, 6.2), (12.9, 9.2, 11), parts.stripe(parts.LEGENDARY), .3, .3, 1.6, .6, 2.8))


def speed(out, spec):
    """Two fat exhausts out of the tail, rising behind the deck. Scrap: a wheel patched with rusty plate."""
    out.body("base", "spd", wedge((-6.6, .2, 13), (6.6, 4.6, 15), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .6, .6, 0, .9))
    for s in (1, -1):
        p, q = np.array([s * 5.6, 3.4, 13.2]), np.array([s * 8, 10.4, 19.6])
        at = lambda n: p + (q - p) * n
        out.body("base", "spd", tube(p, at(.55), 1.8, 1.9, GUN) + tube(at(.73), q, 2.1, 2.5, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.55), at(.73), 2.35, 2.35, t))
    out.broken("base", "spd", box((13.3, -3.6, 5.6), (14.5, 3, 8.4), RUST, 1, -.05) + box((13.4, -1.6, 3.6), (14.9, .6, 11.4), RUST, 1, .05))


def repair(out, spec):
    """A nano tank along each slope of the rear deck, under the laser's sweep."""
    for s in (1, -1):
        c = lambda z: (s * 8.1, 5.5, z)
        out.body("base", "rep", flank(s, (5.4, 3, 6.6), (9.4, 5.4, 11), GUN) + tube(c(4.2), c(5.4), 1.5, 2.1, TEAM) + tube(c(13.2), c(12), 1.5, 2.1, TEAM)
                 + tube(c(5.4), c(12), 2.1, 2.1, NANO))
        out.band("base", "rep", lambda t: tube(c(5.3), c(6), 2.35, 2.35, t) + tube(c(12.1), c(11.4), 2.35, 2.35, t))


SPEC = dict(mat=BUFF, makers=dict(dmg=damage, rate=rate, arm=armour, spd=speed, rep=repair), crest=crest)

# where the car and its shadow are in the original picture of 96 pixels: from this row, the columns from and to
CAR = {33: (41, 63), 40: (40, 68), 43: (35, 76), 49: (34, 86), 52: (32, 91), 56: (22, 92), 61: (11, 92), 66: (6, 92), 72: (9, 92), 76: (13, 91), 80: (20, 84), 84: (32, 66), 88: (35, 56), 91: (0, 0)}
CUT = {64: (6.5, 16.5, 79), 128: (5, 4, 88)}  # the square of the picture that each size shows: the first is the game's own cut for its button


# the original picture was taken of a tan player's car, and the game has that paint too
PAINT = {t: "tan " + t for t in ("32xlogos", "32xgouraud", "core32lt")}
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
    """The original's place with the car taken out: every row keeps its own ground, and the hole is sown from what lies beside it."""
    paint(False)
    from gui import pcx
    p, r = np.array(pcx("unitpics/corfav.pcx").convert("RGB")), np.random.default_rng(4)
    o = p.copy()
    for y in range(min(CAR), max(CAR)):
        a, b = CAR[max(k for k in CAR if k <= y)]
        x = a
        while x < b:
            w = min(int(r.integers(3, 6)), b - x)
            row = y if y < 48 else min(94, y + int(r.integers(-1, 2)))
            if y > 54 and r.random() < (y - 54) / 12:  # hardly any ground beside the car here: some from the rows below it
                row = int(r.integers(max(y, 82), 95))
            c, d = CAR[max(k for k in CAR if k <= row)]
            spans = [q for q in ((max(1, c - 24), c - w), (d, min(94, d + 24) - w)) if q[1] >= q[0]] if d else [(1, 94 - w)]
            if len(spans) == 2:
                spans = spans[:1] if r.random() > (x - a) / (b - a) else spans[1:]
            at = int(r.integers(spans[0][0], spans[0][1] + 1))
            o[y, x:x + w] = p[row, at:at + w]
            x += w
    x, y, w = CUT[size]
    return Image.fromarray(o).resize((size, size), Image.NEAREST, box=(x, y, x + w, y + w))


PICTURE = dict(
    yaw=2.363, el=.455, far=40,              # worked out from nineteen corners of the car in the game's picture
    scale=1.68, foot=(32.3, 35), large_x=0,
    scene=scene,
    shadow=((-22, 8), (-8, 21), (8, 20), (30, 9), (31, -6), (0, -6)),
    light=(80, 1.02, 70),
    hide=["flare"],
)


def adjust(mods, tier):
    """The exhausts and the rear fenders reach out at the right, so the car stands a little smaller."""
    paint(True)
    if not tier or not mods:
        return {}
    if "spd" in mods:
        return dict(scale=1.42, foot=(30, 36))
    return dict(scale=1.56, foot=(31.8, 36)) if tier else {}
