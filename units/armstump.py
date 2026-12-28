"""Stumpy: a low tank with its turret at the back and its gun on the turret's left."""
import numpy as np
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, stripe, tube, wedge

MAT = ("armcam3b", "armcam3c", "armcam3c", "armcam3d")
SIDES = ((-1, -8.6, -13.2), (1, 7.5, 12.1))  # way out, the hull's side and just outside of the track. The model is half a unit to its right


def rate(out, spec):
    """A second, thinner gun beside the first, out of an ammo box on the turret's left."""
    x, y = 8.1, 11.6
    out.body("barrel", "rate", tube((x, y, 3), (x, y, -8), .95, .95, GUN) + tube((x, y, -8), (x, y, -11.5), 1.35, 1.35, GUN, 8, BORE)
             + wedge((5.9, 10, 1.5), (10.4, 14, 9.5), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .3, .9, 1, .6))
    out.band("barrel", "rate", lambda t: wedge((5.75, 9.95, 4.2), (10.55, 14.25, 6.4), t, .3, .9))
    out.broken("barrel", "rate", box((6, 10, 3), (9.4, 13.4, 8.6), (TEAM[0],) + RUST[1:], .85, -.2) + tube((7.6, 11.4, 3.4), (9.4, 10.8, -3), 1, .9, RUST, 6))


def armour(out, spec):
    """A sloped casing over each track, with a skirt. All of it is lower than the turret and the gun, which swing over it."""
    for s, inner, outer in SIDES:
        lo, hi = sorted((inner, outer))
        l, r = (.2, 1.9) if s > 0 else (1.9, .2)
        a, b = sorted((outer - s * .9, outer + s * .5))
        out.body("base", "arm", wedge((lo, 4.4, -12.4), (hi, 8.4, 7), MAT, l, r, 4, 1) + wedge((a, 1.6, -10), (b, 5.4, 6), MAT, 0 if s > 0 else .5, .5 if s > 0 else 0, 1, .6)
                 + wedge((lo + l + .5, 8.35, -2), (hi - r - .5, 8.65, 5.4), TEAM))
        out.band("base", "arm", lambda t: wedge((lo + (.4 if s < 0 else 0), 5.5, -6.4), (hi - (.4 if s > 0 else 0), 8.7, -3.8), t, min(l, 1.38), min(r, 1.38)))  # down to the skirt
    out.broken("base", "arm", box((-13.2, 4.7, -11), (-8.3, 6, -1), RUST, .92, .16) + box((-12, 5.8, -7.5), (-9, 6.8, -3), RUST, 1, .16))
    for x in (-6.6, .7):  # Legendary's fins, on the turret
        out.legendary("turret", wedge((x - .6, 13, 2.6), (x + .6, 17.2, 6.2), stripe(LEGENDARY), .2, .2, 1.6, .4, 2.2))


def speed(out, spec):
    """An exhaust along the back of each track, turned up at its end. It stays under the swinging gun."""
    for s, inner, outer in SIDES:
        x = (inner + outer) / 2
        p, q = np.array([x, 6.2, 8]), np.array([x + s * 1.2, 7.9, 19])
        at = lambda n: p + (q - p) * n
        out.body("base", "spd", wedge((x - 2.1, 4.4, 7.4), (x + 2.1, 8.6, 11.4), (TEAM[0], VENT[1], VENT[2], VENT[3]), .4, .4, .6, .8)
                 + tube(at(.2), at(.62), 1.75, 1.75, GUN) + tube(at(.76), q, 1.9, 2.2, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.62), at(.76), 2.15, 2.15, t))
    out.broken("base", "spd", tube((-10.9, 6, 3), (-10.9, 6, 10), 1.6, 1.6, RUST, 6) + tube((-10.9, 6.1, 9.6), (-13.6, 4, 14.5), 1.4, 1.3, RUST, 6))


def repair(out, spec):
    """A nano tank across the back of the turret."""
    x, y, z, l = -2.6, 14.7, 11.2, 4.3
    out.body("turret", "rep", wedge((x - 2.6, 12.9, z - 1.5), (x + 2.6, y - 1, z + 1.5), TEAM, .4, .4) + wedge((-4.6, 10.4, 13.6), (1.3, 13.4, 17.2), TEAM, .8, .3, 0, .9) + tube((x - l, y, z), (x - l * .53, y, z), 1.7, 2.2, TEAM)
             + tube((x + l, y, z), (x + l * .53, y, z), 1.7, 2.2, TEAM) + tube((x - l * .53, y, z), (x + l * .53, y, z), 1.95, 1.95, NANO))
    out.band("turret", "rep", lambda t: tube((x + l * .41, y, z), (x + l * .59, y, z), 2.35, 2.35, t) + tube((x - l * .41, y, z), (x - l * .59, y, z), 2.35, 2.35, t))


SPEC = dict(
    guns=[dict(at=(3.65, 11.3, -16.3), r=1.75, piece="barrel")],
    mat=MAT,
    makers=dict(rate=rate, arm=armour, spd=speed, rep=repair),
)


def ground(unit, size):
    """The picture's sky and ground with no tank. The tank fills the button from side to side, so its ground is sown from the larger
    picture too, of which it shows the part from (10, 10), 78 wide."""
    from gui import pcx
    from PIL import Image
    p, r = np.array(pcx(f"unitpics/{unit.name}.pcx")).astype(float), np.random.default_rng(4)
    first, step, top = (10, 78 / 64, 0) if size == 64 else (0, 96 / size, 10)
    o, edge = np.zeros((size, size, 3)), round(top / step)
    if edge:
        o[:edge] = np.array(Image.fromarray(p[:top].astype(np.uint8)).resize((size, edge), Image.LANCZOS))
    for y in range(edge, size):
        x = 0
        while x < size:
            w = min(int(r.integers(3, 7)), size - x)
            row, at = min(94, max(top, int(first + y * step) + int(r.integers(-1, 2)))), int(r.integers(1, 12 - w))
            o[y, x:x + w] = p[row, at:at + w]
            x += w
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))


PICTURE = dict(
    yaw=3.58, el=.57, far=50,
    scale=1.6, foot=(27, 39),
    stance={"turret": (0, 10, 0)},
    scene=ground, light=(80, 1.15, 58), large_x=2,
    shadow=((-14, 14), (6, 13), (34, 7), (37, -12), (30, -17), (0, -10)),
    hide=["flare"],
)


def adjust(mods, tier):
    """The longer barrel would go out of the frame on the right, and the exhausts on the left."""
    if {"dmg", "spd"} <= set(mods):
        return dict(scale=1.22, foot=(29, 37), stance={"turret": (0, 2, 0)})
    if "dmg" in mods:
        return dict(scale=1.36, foot=(25, 37), stance={"turret": (0, 2, 0)})
    if "spd" in mods:
        return dict(scale=1.36, foot=(31, 38))
    return {}
