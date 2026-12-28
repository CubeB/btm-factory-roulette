"""Diplomat: a rocket truck on tracks. A long camouflaged box with its cab stands on its left, and on its right a bay with an open cradle.

The cradle swings the rocket up, 90 degrees back about its tail at y 9, z 16.8, so nothing fixed stands over x -9.5 to 1. The box's roof
is clear: the second launcher, the tank and the exhausts stand on it, from the front to the back."""
import numpy as np
from PIL import Image

from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, stripe, tube, wedge

MAT = ("cocam12a", "cocam12b", "cocam12c", "noise3d")
SIDES = (-1, 1)  # its right first: the near one in the picture
ROOF = 15.8


def damage(out, spec):
    """A rocket that fills the cradle, with its nose out of the bay's front, beside the cab. It goes up with the cradle."""
    x, y = -3.8, 9.9
    at = lambda z: (x, y, z)
    out.body("cradle", "dmg", tube(at(16), at(-10.6), 3.9, 3.9, GUN) + tube(at(-13.8), at(-16.6), 4, 4, GUN) + tube(at(-16.6), at(-25.4), 4, .9, TEAM))
    out.band("cradle", "dmg", lambda t: tube(at(-10.6), at(-13.8), 4.3, 4.3, t))
    out.broken("cradle", "dmg", tube(at(-4.6), at(-13), 3.1, 2.8, RUST, 6) + tube(at(-12.6), (x - .8, y - 1.6, -20), 2.3, 1.1, RUST, 6))


def rate(out, spec):
    """A second launcher on the roof: two rocket tubes out of a magazine, over the cab."""
    y = 19.4
    out.body("base", "rate", wedge((2.4, ROOF - .1, -8.6), (12.4, 23, 4.6), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .7, .7, .5, .8))
    for x in (4.9, 9.9):
        out.body("base", "rate", tube((x, y, -8.2), (x, y, -12.4), 1.9, 1.9, GUN) + tube((x, y, -14.8), (x, y, -17.4), 2, 2.15, GUN, 8, BORE))
        out.band("base", "rate", lambda t: tube((x, y, -12.4), (x, y, -14.8), 2.3, 2.3, t))
    out.band("base", "rate", lambda t: wedge((2.2, ROOF - .1, -3.4), (12.6, 23.25, -1), t, .7, .7))
    out.broken("base", "rate", box((3.4, ROOF - .3, -7.6), (10.6, 20.4, 2), (TEAM[0],) + RUST[1:], .85, -.12) + tube((5, 18.4, -7), (3.8, 16.4, -15.6), 1.6, 1.4, RUST, 6))


def armour(out, spec):
    """Three sloped plates over each track, with skirts outside them."""
    for s in SIDES:
        l, r = (.2, 3.4) if s > 0 else (3.4, .2)
        lo, hi = sorted((s * 13.9, s * 20.4))
        a, b = sorted((s * 19.3, s * 20.9))
        for z0, z1, f in ((-17.6, -4.8, 3.6), (-4, 8.8, .8), (9.6, 22.4, .8)):
            out.body("base", "arm", wedge((lo, 4.6, z0), (hi, 9.8, z1), MAT, l, r, f, .8)
                     + wedge((a, 1.3, z0 + f * .7), (b, 5.4, z1 - .6), MAT, 0 if s > 0 else .6, .6 if s > 0 else 0, f * .3, .4))
        out.body("base", "arm", wedge((lo + l + .3, 9.75, 11.2), (hi - r - .3, 10.05, 20.8), TEAM))
        for z in (-9.6, 2.4):
            out.band("base", "arm", lambda t: wedge((lo - (.25 if s < 0 else 0), 4.6, z - 1.6), (hi + (.25 if s > 0 else 0), 10.1, z + 1.6), t, l, r))
    out.broken("base", "arm", box((-19.6, 5.2, -14.6), (-13.8, 6.6, 2.6), RUST, .92, .14) + box((-18.4, 6.4, -9), (-14.8, 7.5, -2), RUST, 1, .14))


def speed(out, spec):
    """Two exhausts on the box's tail. Scrap: a split pipe on the near deck."""
    out.body("base", "spd", wedge((2.4, 13.4, 17.4), (12.4, 18.2, 24), (TEAM[0], TEAM[1], TEAM[1], VENT[3]), .5, .5, .4, .8))
    for a, b in ((4.8, 3.6), (10, 11.2)):
        p, q = np.array([a, 16.6, 20.2]), np.array([b, 28.6, 25.4])
        at = lambda n: p + (q - p) * n
        out.body("base", "spd", tube(p, at(.6), 1.9, 2.1, GUN) + tube(at(.8), q, 2.35, 2.8, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.6), at(.8), 2.7, 2.7, t))
    out.broken("base", "spd", tube((-11.6, 7.4, 8), (-11.6, 7.4, -4), 1.9, 1.9, RUST, 6) + tube((-11.6, 7.5, -3.6), (-14.4, 6.8, -12.6), 1.7, 1.5, RUST, 6))


def repair(out, spec):
    """A nano tank across the roof, between the second launcher and the exhausts."""
    x, y, z, l = 7.4, 19.4, 10.6, 7
    out.body("base", "rep", wedge((x - 3.4, ROOF - .1, z - 2), (x + 3.4, y - 1.4, z + 2), GUN, .4, .4) + tube((x - l * .5, y, z), (x + l * .5, y, z), 3.2, 3.2, NANO)
             + sum((tube((x + s * l, y, z), (x + s * l * .5, y, z), 2.3, 3.4, TEAM) for s in SIDES), []))
    out.band("base", "rep", lambda t: sum((tube((x + s * l * .44, y, z), (x + s * l * .64, y, z), 3.65, 3.65, t) for s in SIDES), []))


def crest(out, spec):
    """Legendary's fins stand on the locker behind the bay and on the roof's far edge, clear of the cradle."""
    for x, y in ((-11.5, 13.4), (12.7, 15.2)):
        out.legendary("base", wedge((x - .7, y, 13.6), (x + .7, y + 9.6, 19), stripe(LEGENDARY), .25, .25, 2, .8, 3.4))


SPEC = dict(
    guns=[dict(at=(-3.5, 9.5, -10.6), r=1.6, piece="cradle")],
    mat=MAT,
    makers=dict(dmg=damage, rate=rate, arm=armour, spd=speed, rep=repair), crest=crest,
    moves=[{"cradle": -90}, {"cradle": -45}, {"cradle": -90}, {"cradle": -20}],  # its script turns the cradle and nothing else
)


def scene(unit, size):
    """The picture's own place, with the truck sown over from the ground at each side of it. The button is a cut from the picture, 78 wide
    from (11, 11)."""
    from gui import pcx
    p, r = np.array(pcx(f"unitpics/{unit.name}.pcx").convert("RGB")).astype(float), np.random.default_rng(4)
    o = p.copy()
    for y in range(26, 74):
        x = 12
        while x < 91:
            w = min(int(r.integers(3, 6)), 91 - x)
            row = min(94, max(25, y + int(r.integers(-1, 2))))
            at = int(r.integers(1, 13 - w)) if r.random() < .75 or y > 44 else int(r.integers(88, 96 - w))
            o[y, x:x + w] = p[row, at:at + w]
            x += w
    cut = (11, 11, 89, 89) if size == 64 else (0, 0, 96, 96)
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).resize((size, size), Image.BICUBIC, box=cut)


PICTURE = dict(
    yaw=3.937, el=.479, far=81,              # worked out from thirteen corners of the original
    scale=1.0, foot=(31.4, 34.8),
    large=dict(scale=.813, foot=(32.9, 35.6)),
    scene=scene, light=(80, 1.15, 70),
    # its tracks' tops and the cradle are paler there, and its cab is duller with a dark front
    paint={"cocam9b": "cocam9a", "cocam12d": "cocam13c", "corve03b": "corve02b", "32xgouraud": "corve02b", "32xlogos": "graynoise2", "corve10b": "corve01c", "armbui2c": "armbui2b", "armbui2d": "armbui2b"},
    shadow=((-25, 0), (-6, 12), (8, 11), (30, 5), (31, -5), (0, -12)),
)


def adjust(mods, tier):
    """Room for the exhausts above the button, and for the near plates on its left."""
    if not tier:
        return {}
    if "spd" in mods:
        return dict(scale=.93, foot=(32.4, 37.6))
    if "arm" in mods:
        return dict(scale=.95, foot=(32.6, 35.4))
    return {}
