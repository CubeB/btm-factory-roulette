"""Raider: a low, wide tank with a small turret at its back and one gun lying along its middle.

The gun swings round above the hull and the tracks, so what is on the hull stays below 9 and all that is taller goes with the turret."""
import numpy as np
from PIL import Image

from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, stripe, tube, wedge

MAT = ("corcam5c", "corcam5c", "corcam5c", "noise3d")
SIDES = (1, -1)  # its left first: the near one in the picture


def damage(out, spec):
    """A thick sleeve over the thin barrel and a wide muzzle brake."""
    y = 10.9
    at = lambda z: (0, y, z)
    out.body("barrel", "dmg", tube(at(-6), at(-12.4), 1.75, 1.9, MAT) + tube(at(-13.8), at(-15.4), 1.5, 1.5, GUN) + tube(at(-15.4), at(-19.6), 2.2, 2.5, GUN, 8, BORE))
    out.band("barrel", "dmg", lambda t: tube(at(-12.4), at(-13.8), 2.3, 2.3, t))
    out.broken("barrel", "dmg", tube(at(-9.6), at(-14.4), 1.9, 1.75, RUST, 6) + tube(at(-14.2), (1.6, 9.7, -19), 1.25, 1.15, RUST, 6))


def rate(out, spec):
    """A second, thinner gun on the turret's left, out of an ammo box."""
    x, y = 5.5, 11.6
    out.body("sleeve", "rate", tube((x, y, 2), (x, y, -7), 1.05, 1.05, GUN) + tube((x, y, -7), (x, y, -10.6), 1.45, 1.45, GUN, 8, BORE)
             + wedge((3.3, 10, 1), (7.9, 14.9, 8), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .3, .8, .9, .6))
    out.band("sleeve", "rate", lambda t: wedge((3.15, 9.95, 3.4), (8.05, 15.15, 5.5), t, .3, .8))
    out.broken("sleeve", "rate", box((3.6, 10, 2), (7, 13.2, 7.4), (TEAM[0],) + RUST[1:], .85, -.2) + tube((5.2, 11.4, 2.4), (6.6, 10.4, -4), 1.05, .95, RUST, 6))


def armour(out, spec):
    """A sloped casing over each track, with a skirt outside it."""
    for s in SIDES:
        l, r = (.3, 2.) if s > 0 else (2., .3)
        lo, hi = sorted((s * 9.2, s * 15.2))
        a, b = sorted((s * 14.3, s * 15.7))
        out.body("base", "arm", wedge((lo, 4.6, -11.6), (hi, 8.4, 6.6), MAT, l, r, 3.4, 1) + wedge((a, 1.4, -10.4), (b, 5.4, 6), MAT, 0 if s > 0 else .5, .5 if s > 0 else 0, 1.2, .6)
                 + wedge((lo + l + .5, 8.35, -1.6), (hi - r - .5, 8.65, 5), TEAM))
        out.band("base", "arm", lambda t: wedge((lo - (.15 if s < 0 else 0), 4.6, -6.4), (hi + (.15 if s > 0 else 0), 8.7, -3.6), t, l, r))
    out.broken("base", "arm", box((9.4, 5.1, -10.4), (14.9, 6.4, -.4), RUST, .92, -.16) + box((10.4, 6.2, -7), (13.6, 7.2, -2.6), RUST, 1, -.16))


def speed(out, spec):
    """Two exhausts standing at the corners of the turret's back, on a manifold. The tank goes between them. Scrap: a split pipe on a track."""
    out.body("turret", "spd", wedge((-7, 9.7, 8.8), (7, 11.9, 12.4), (TEAM[0], TEAM[1], TEAM[1], VENT[3]), .5, .5, .4, .8))
    for s in SIDES:
        p, q = np.array([s * 6, 10.9, 10.6]), np.array([s * 8, 17, 14.6])
        at = lambda n: p + (q - p) * n
        out.body("turret", "spd", tube(p, at(.55), 1.5, 1.6, GUN) + tube(at(.75), q, 1.75, 2.05, GUN, 8, HEAT))
        out.band("turret", "spd", lambda t: tube(at(.55), at(.75), 2, 2, t))
    out.broken("base", "spd", tube((11.7, 6.2, 2), (11.7, 6.2, 9), 1.7, 1.7, RUST, 6) + tube((11.7, 6.3, 8.6), (14.2, 4.6, 14.6), 1.5, 1.4, RUST, 6))


def repair(out, spec):
    """A nano tank across the back of the turret."""
    y, z, l = 13.4, 11.4, 4.8
    out.body("turret", "rep", wedge((-2.6, 9.8, z - 1.9), (2.6, y - 1, z + 1.7), TEAM, .4, .4)
             + sum((tube((s * l, y, z), (s * l * .55, y, z), 1.75, 2.3, TEAM) for s in SIDES), []) + tube((-l * .55, y, z), (l * .55, y, z), 2.05, 2.05, NANO))
    out.band("turret", "rep", lambda t: sum((tube((s * l * .43, y, z), (s * l * .61, y, z), 2.45, 2.45, t) for s in SIDES), []))


def crest(out, spec):
    """Legendary's fins stand on the turret, as the gun would knock them off the tracks."""
    for x in (2.2, -2.2):
        out.legendary("turret", wedge((x - .55, 11.3, 4.2), (x + .55, 16.4, 7.8), stripe(LEGENDARY), .2, .2, 1.6, .4, 2))


SPEC = dict(guns=[dict(at=(0, 10.75, -15.1), r=1.2, piece="barrel")], mat=MAT, makers=dict(dmg=damage, rate=rate, arm=armour, spd=speed, rep=repair), crest=crest)


# the original picture was taken of a tan player's tank, and the game has that paint too. Its tracks are grey, and its hull paler
PAINT = {t: "tan " + t for t in ("32xlogos", "32xgouraud", "core32dk", "solgradb", "solid3a")}
PAINT |= {"corsea13b": "corve01c", "corsea13c": "corve01d", "corsea2c": "corsea6c", "corsea3c": "corve02c", "corcam6c": "corcam6b"}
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
    """The picture's mountains, and its ground with no tank. The tank is nearly as wide as the picture, so the few rows that it fills
    are sown from those above and below it. The game's button is a cut from the picture, and so is ours."""
    paint(False)
    from gui import pcx
    p, r = np.array(pcx(f"unitpics/{unit.name}.pcx").convert("RGB")).astype(float), np.random.default_rng(4)
    x0, y0, wide = (2, 14, 83) if size == 64 else (2, 4, 92)
    edge = round((24 - y0) * size / wide)
    o = np.zeros((size, size, 3))
    o[:edge] = np.array(Image.fromarray(p[y0:24, x0:x0 + wide].astype(np.uint8)).resize((size, edge), Image.LANCZOS))
    for y in range(edge, size):
        x = 0
        while x < size:
            w = min(int(r.integers(3, 7)), size - x)
            row = min(94, max(26, y0 + round(y * wide / size) + int(r.integers(-1, 2))))
            if 47 <= row < 78:
                row = int(r.integers(40, 47) if r.random() < (78 - row) / 31 else r.integers(78, 86))
            at = int(r.integers(1, (40 if row < 34 else 22 if row < 47 else 13) - w))
            o[y, x:x + w] = p[row, at:at + w]
            x += w
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))


PICTURE = dict(
    yaw=2.645, el=.52, far=45,
    scale=1.525, foot=(34.4, 38.4), large_x=0,
    scene=scene, light=(80, 1.25, 82),
    shadow=((-22, 2), (-6, 12), (14, 18), (24, 17), (31, -8), (26, -15), (0, -12)),
    hide=["flare"],
)


def adjust(mods, tier):
    """The longer barrel comes close to the frame on the left, and the casings on the right."""
    paint(True)
    if "dmg" in mods or "arm" in mods:
        return dict(scale=1.46, foot=(34.2, 38.4))
    if "spd" in mods:
        return dict(scale=1.5, foot=(34, 38.8))
    return {}
