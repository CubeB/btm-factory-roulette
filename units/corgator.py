"""Instigator: a low, wide tank with a small turret at its back and one gun.

The gun swings round just over the deck (6.5 high), so what is on the hull stays below that, and all that is taller goes with the turret."""
import numpy as np
from PIL import Image

import parts
from parts import BORE, GUN, HEAT, NANO, RUST, TEAM, VENT, box, tube, wedge

CAMO = ("corcam6c", "corcam4b", "corcam4c", "corcam6d")
X, Y = -.12, 7.87  # the gun's middle


def damage(out, spec):
    """A thick barrel over the thin one, with a wide muzzle brake that stays outside of the hull's corners as it swings."""
    at = lambda z: (X, Y, z)
    out.body("barrel", "dmg", tube(at(-6.4), at(-12.8), 1.25, 1.3, TEAM) + tube(at(-14.3), at(-15.2), 1.35, 1.35, GUN) + tube(at(-15.2), at(-18.8), 1.7, 1.9, GUN, 8, BORE))
    out.band("barrel", "dmg", lambda t: tube(at(-12.8), at(-14.3), 1.7, 1.7, t))
    out.broken("barrel", "dmg", tube(at(-7.4), at(-11.4), 1.25, 1.25, TEAM) + tube(at(-11.2), at(-14.6), 1.35, 1.6, RUST, 6) + tube(at(-14.4), (X + .6, Y + 2, -19), 1.15, 1., RUST, 6))


def rate(out, spec):
    """A second, thinner gun on the turret's right, out of an ammo box in the player's colour."""
    x, y = -5, 8.7
    out.body("sleeve", "rate", tube((x, y, .4), (x, y, -7.6), .85, .85, GUN) + tube((x, y, -7.6), (x, y, -10.4), 1.2, 1.2, GUN, 8, BORE))
    out.body("turret", "rate", wedge((-7.6, 6.7, -.6), (-2.9, 11.3, 6.4), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .8, .3, .8, .6))
    out.band("turret", "rate", lambda t: wedge((-7.75, 6.75, 2), (-2.8, 11.55, 4), t, .8, .3))
    out.broken("turret", "rate", box((-7, 6.8, .4), (-3.4, 10.4, 5.8), (TEAM[0],) + RUST[1:], .85, .2))
    out.broken("sleeve", "rate", tube((-5, 8.3, 1), (-6, 7.6, -6), .95, .85, RUST, 6))


def armour(out, spec):
    """A sloped casing over each track, with a skirt down its side."""
    for s in (-1, 1):
        lo, hi = sorted((s * 6.7, s * 11.7))
        l, r = (.1, 2.2) if s > 0 else (2.2, .1)
        a, b = sorted((s * 10.75, s * 12.1))
        out.body("base", "arm", wedge((lo, 3.6, -14.2), (hi, 6.25, 11.4), CAMO, l, r, 4.2, 1.4) + wedge((a, 1.2, -11.6), (b, 4.4, 10.4), CAMO, 0 if s > 0 else .5, .5 if s > 0 else 0, 1, 1)
                 + wedge((lo + l + .5, 6.2, -2.4), (hi - r - .5, 6.4, 8.6), TEAM))
        out.band("base", "arm", lambda t: wedge((lo - (.12 if s < 0 else 0), 3.6, -7.6), (hi + (.12 if s > 0 else 0), 6.45, -4.4), t, l, r)
                 + wedge((a - (.12 if s < 0 else 0), 1.1, -7.6), (b + (.12 if s > 0 else 0), 4.4, -4.4), t, 0 if s > 0 else .5, .5 if s > 0 else 0))
    out.broken("base", "arm", box((-11.2, 4.5, -11), (-6.8, 5.6, 1), RUST, .92, .1) + box((-12, 1.2, -5), (-10.6, 4.8, 5), RUST, .95, .12))


def speed(out, spec):
    """An exhaust out of each side of the turret's back. Scrap: patches on a track."""
    out.body("turret", "spd", wedge((-5.6, 6.7, 8.2), (5.6, 8.8, 12.2), VENT, .5, .5, .5, .8))
    for s in (1, -1):
        p, q = np.array([s * 4.5, 7.9, 10]), np.array([s * 6.6, 13.4, 15.4])
        at = lambda k: p + (q - p) * k
        out.body("turret", "spd", tube(at(0), at(.55), 1.3, 1.45, GUN) + tube(at(.74), at(1), 1.6, 1.85, GUN, 8, HEAT))
        out.band("turret", "spd", lambda t: tube(at(.53), at(.76), 1.8, 1.8, t))
    out.broken("base", "spd", box((-11.3, .6, -2.5), (-8.8, 5.2, .5), RUST, 1, -.08) + box((-11.5, 1.6, -5), (-10.4, 3.4, 7), RUST))


def repair(out, spec):
    """A nano tank across the turret's back, between the exhausts."""
    y, z, l = 11.2, 9.4, 4.2
    out.body("turret", "rep", wedge((-2.2, 7.2, 7.6), (2.2, 10, 11), GUN, .4, .4)
             + sum((tube((s * l, y, z), (s * l * .62, y, z), 1.5, 2., TEAM) for s in (1, -1)), []) + tube((-l * .62, y, z), (l * .62, y, z), 1.8, 1.8, NANO))
    out.band("turret", "rep", lambda t: sum((tube((s * l * .5, y, z), (s * l * .68, y, z), 2.15, 2.15, t) for s in (1, -1)), []))


def crest(out, spec):
    """Legendary's fins stand on the turret, as the gun would knock them off the tracks."""
    for s in (1, -1):
        x = s * 2.4
        out.legendary("turret", wedge((x - .55, 9.1, 1.6), (x + .55, 13.6, 5.4), parts.stripe(parts.LEGENDARY), .2, .2, 1.4, .5, 1.8))


SPEC = dict(
    mat=CAMO,
    makers=dict(dmg=damage, rate=rate, arm=armour, spd=speed, rep=repair),
    crest=crest,
)


# the original picture was taken of a tan player's tank, and the game has that paint too
PAINT = {t: "tan " + t for t in ("32xlogos", "32xgouraud", "core32dk")}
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
    """The game's button is a cut from its picture, and the tank fills it: both have their ground sown from the picture's left edge."""
    paint(False)
    from gui import pcx
    p, r = np.array(pcx("unitpics/corgator.pcx").convert("RGB")).astype(float), np.random.default_rng(4)
    x0, y0, wide = (9.5, 18.4, 78) if size == 64 else (3, 5, 90)
    top = 23
    edge = round((top - y0) * size / wide)
    o = np.zeros((size, size, 3))
    o[:edge] = np.array(Image.fromarray(p.astype(np.uint8)).resize((size, edge), Image.LANCZOS, (x0, y0, x0 + wide, top)))
    for y in range(edge, size):
        x = 0
        while x < size:
            w = min(int(r.integers(3, 7)), size - x)
            row = min(94, max(top, round(y0 + y * wide / size) + int(r.integers(-1, 2))))
            at = int(r.integers(1, 11 - w))
            o[y, x:x + w] = p[row, at:at + w]
            x += w
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))


PICTURE = dict(
    yaw=3.62, el=.5, far=35,            # worked out from eight corners of the tank in the game's button
    scale=1.8, foot=(27.6, 36), large_x=0,
    light=(80, 1.1, 52),
    shadow=((-14, 14), (2, 18), (30, 11), (38, -8), (34, -20), (4, -16)),
    scene=scene,
    hide=["flare"],
)


def adjust(mods, tier):
    """The longer barrel would go out of the frame on the right, and the casings and exhausts reach out of it on the left."""
    paint(True)
    if "dmg" in mods:
        return dict(scale=1.55, foot=(27, 36.5), stance={"turret": (0, -3, 0)})
    if {"spd", "arm"} & set(mods):
        return dict(scale=1.55, foot=(28, 37))
    return {}
