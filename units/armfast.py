"""Zipper: a slim runner with one gun, down the front of its right forearm. Its shoulders are boxes stood on an edge, so the plates lie on them like a roof."""
import numpy as np

import parts
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

ALONG, OUT, IN = (np.array(v) / np.linalg.norm(v) for v in ((3.2, 0, 4.4), (-3.1, -3.8, 2.3), (3.1, -3.8, -2.2)))  # the right shoulder's edges
RIDGE = np.array([-8, 28.9, -2.2])                                                                                   # the front end of its top edge


def on_shoulder(s, a, b, c, tx, inset=0.):
    """A block on a shoulder's own axes, from its top front corner: back along the ridge, down the outer slope, down the inner one. The
    shoulder is 5.4 each way. `inset` draws in the far side of the last pair that is given high to low."""
    v = []
    for k, n in ((c[0], 0), (c[1], inset)):
        v += [RIDGE + ALONG * x + OUT * y + IN * k for x, y in ((a[0] + n, b[0] + n), (a[1] - n, b[0] + n), (a[1] - n, b[1] - n), (a[0] + n, b[1] - n))]
    return solid([p * (-s, 1, 1) for p in v], parts._BOX, tx)


def on_front(s, b, c, a0, a1, tx, inset=0.):
    """A plate on the diamond that is a shoulder's front, from a0 ahead of it to a1."""
    v = [RIDGE + ALONG * a + OUT * y + IN * z for a, n in ((a0, 0), (a1, inset)) for y, z in ((b[0] + n, c[0] + n), (b[1] - n, c[0] + n), (b[1] - n, c[1] - n), (b[0] + n, c[1] - n))]
    return solid([p * (-s, 1, 1) for p in v], parts._BOX, tx)


def armour(out, spec):
    """A roof over each shoulder: a big plate down the outer slope, a small one down the inner, and a diamond on the front."""
    for s, piece in ((-1, "ruparm"), (1, "luparm")):
        out.body(piece, "arm", on_shoulder(s, (-1.6, 6.4), (-1.7, 6.8), (.1, -1.8), spec["mat"], .7) + on_shoulder(s, (-1.4, 6), (-1.6, .1), (0, 3.6), spec["mat"])
                 + on_shoulder(s, (3.6, 5.2), (0, 5.4), (-1.7, -2.1), TEAM) + on_front(s, (.2, 6), (.2, 5.6), .1, -1.7, spec["mat"], .8))
        out.band(piece, "arm", lambda t: on_shoulder(s, (.8, 2.7), (-1, 6.1), (-1.7, -2.2), t) + on_front(s, (2.2, 4), (1, 4.8), -1.6, -2.1, t))
        fin = [(x * s, y, z) for x, y, z in ((7.4, 27, -1.6), (9.2, 27, -2.2), (9.8, 26.4, 2.8), (8, 27, 3.4), (9.1, 32.8, 2.2), (9.7, 32.8, 2), (10.1, 32.8, 4.2), (9.5, 32.8, 4.4))]
        out.legendary(piece, solid(fin, parts._BOX, stripe(LEGENDARY)))
    out.broken("luparm", "arm", on_shoulder(1, (-1, 4.6), (-.8, 5.2), (.1, -1.1), RUST) + on_front(1, (.8, 6.4), (1.4, 4.4), .1, -1, RUST))


GX, GZ = -6.2, -2.8  # the gun's middle


def damage(out, spec):
    """A fat round barrel over the gun, set a little out so that it passes the foot."""
    p = lambda y, x=GX: (x, y, GZ)
    out.body("rloarm", "dmg", tube(p(14.8), p(8.2), 2.1, 2.6, spec["mat"]) + tube(p(6.8), p(5.4, -6.7), 1.9, 1.9, GUN) + tube(p(5.4, -7), p(1.2, -7.2), 2.5, 2.9, GUN, 8, BORE))
    out.band("rloarm", "dmg", lambda t: tube(p(8.2), p(6.6), 2.85, 2.85, t))
    out.broken("rloarm", "dmg", tube(p(9.6), p(5.6), 2.1, 1.9, RUST, 6) + tube(p(5.8), (-7.8, 2.2, GZ - .8), 1.2, 1.1, RUST, 6))


def rate(out, spec):
    """A second barrel on the outside of the gun, fed by a box."""
    x = -10.2
    out.body("rloarm", "rate", tube((x, 10, GZ), (x, 5.6, GZ), 1.35, 1.25, GUN, 8, BORE) + wedge((-12.2, 9.4, -5.2), (-6.6, 15.8, .2), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .5, .3, .5, .5))
    out.band("rloarm", "rate", lambda t: wedge((-12.45, 11.3, -5.45), (-6.95, 13.2, .45), t, .15, .1, .15, .15))
    out.broken("rloarm", "rate", box((-8.8, 11, -3.6), (-6.8, 12.4, -1.6), RUST) + box((-11, 9.4, -4.8), (-8.2, 14.2, .2), (TEAM[0],) + RUST[1:], .85, -.3) + box((-10, 4, -3.4), (-8, 10, -1), RUST, 1, .25))


def speed(out, spec):
    """Two tall stacks behind the shoulders, on a vent on the back."""
    faces = wedge((-2.6, 18.6, 3), (2.6, 24, 7.6), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .3, .3, 0, .8) + tube((-5, 20.6, 7.4), (5, 20.6, 7.4), 1.1, 1.1, GUN, 6)
    at = lambda s, k: (s * (4.9 + 1.1 * k), 19 + 14 * k, 7.6 + 2 * k)
    for s in (1, -1):
        faces += tube(at(s, 0), at(s, .74), 1.5, 1.6, GUN) + tube(at(s, .87), at(s, 1), 1.8, 2.1, GUN, 8, HEAT)
    out.body("torso", "spd", faces)
    out.band("torso", "spd", lambda t: sum((tube(at(s, .74), at(s, .87), 2, 2, t) for s in (1, -1)), []))
    out.broken("lleg", "spd", box((4.6, 1.6, -3.2), (6.4, 9.4, -1), RUST, 1, .16) + box((1.2, 4.6, -3.6), (6.6, 6.4, .8), RUST, 1, -.16))


def repair(out, spec):
    """A nano tank across the back, held up behind the head."""
    y, z, l = 30.6, 7.8, 3.7
    out.body("torso", "rep", wedge((-1.3, 20, 3), (1.3, 29.6, 8.8), GUN, .2, .2, 2, 0) + tube((-l, y, z), (-l * .56, y, z), 1.7, 2.2, TEAM) + tube((l, y, z), (l * .56, y, z), 1.7, 2.2, TEAM)
             + tube((-l * .56, y, z), (l * .56, y, z), 2, 2, NANO))
    out.band("torso", "rep", lambda t: tube((l * .44, y, z), (l * .62, y, z), 2.4, 2.4, t) + tube((-l * .44, y, z), (-l * .62, y, z), 2.4, 2.4, t))


SPEC = dict(
    guns=[dict(at=(-5.9, 6.4, -2.8), r=1.6, way="down", piece="rloarm")],
    pads=[],
    back=dict(half=2.9, low=18, high=25.7, z=3.8, piece="torso"),
    leg=dict(at=(3.6, 6, 0), piece="lleg"),
    mat=("arctcam1", "arctcam2", "arctcam3", "arctcam3"),
    makers={"dmg": damage, "rate": rate, "arm": armour, "spd": speed, "rep": repair},
    moves=[{"ruparm": -90}, {"ruparm": -41, "rloarm": -83, "luparm": 45, "lloarm": -73, "rthigh": 30, "rleg": 46, "lthigh": -44, "lleg": 34},  # from its script
           {"ruparm": 32, "rloarm": -80, "luparm": -17, "lloarm": -90, "rthigh": -50, "rleg": 37, "lthigh": 24, "lleg": 54}],
)

PICTURE = dict(
    yaw=2.65, el=.42, far=95,
    scale=1.64, foot=(31.7, 55.5), large=dict(scale=1.46, foot=(32.3, 55)),    # the original's large picture has it smaller
    stance={"lthigh": (0, 0, 4), "rthigh": (0, 0, -4), "lfoot": (0, 0, -4), "rfoot": (0, 0, 4), "rloarm": (0, 0, -4)},   # its feet close together
    paint={"metal1a": "noise6c", "metal1b": "noise6d", "metal1c": "noise6c", "arctcam4": "metal1c", "colordk2": "graynoise3", "colorslt": "graynoise1"},
    light=(80, 1.35, 100),
    clear=(1, 12), top=13,
    shadow=[(-6, 1), (6, 0), (15, -8), (27, -17), (27, -24), (14, -25), (4, -12)],
    hide=["rfirept"],
)


def adjust(mods, tier):
    """Smaller with parts that stand up or out, so that they stay in the frame."""
    if not mods or not tier:
        return {}
    if tier == 5 or {"spd", "rep"} & set(mods):
        return dict(scale=1.36, foot=(32, 57))
    return dict(scale=1.46, foot=(32, 56)) if "arm" in mods else dict(scale=1.55)
