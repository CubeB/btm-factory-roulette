"""Storm: a rocket launcher of three sides on each shoulder, in the player's colour, which tips up about the block between them."""
import copy

import numpy as np

import parts
from parts import BORE, GUN, LEGENDARY, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

OUT = np.array((3.2, 25.9, 0)), np.array((8.4, 23, 0))     # the upper outer slope of the left launcher: its top edge and its outer one
STEEL = ("metal3b", "graynoise3", "graynoise4", "noise6c")


def damage(out, spec):
    """A fat round launch tube out of the front of both launchers."""
    for s, piece in ((1, "launcher"), (-1, "launcher")):
        x, y = s * 5.3, 23
        along = lambda a, b, r, q, tx, *end: tube((x, y, a), (x, y, b), r, q, tx, 8, *end)
        out.body(piece, "dmg", along(-4.6, -6.6, 2.3, 2.5, GUN) + along(-7.9, -9.6, 2.1, 2.1, GUN) + along(-9.6, -13, 2.75, 3, GUN, BORE))
        out.band(piece, "dmg", lambda t: along(-6.6, -7.9, 2.9, 2.9, t))
        if s > 0:
            out.broken(piece, "dmg", along(-4.6, -7.6, 2.5, 2.4, RUST) + tube((x, y, -7.4), (x + .4, y - 2.2, -11.4), 1.6, 1.4, RUST, 6))


def rate(out, spec):
    """A thinner tube under the outer edge of both launchers, with its magazine."""
    for s in (1, -1):
        x = s * 9.3
        out.body("launcher", "rate", tube((x, 20.6, 0), (x, 20.6, -9), 1.5, 1.4, GUN, 8, BORE)
                 + wedge((x - 2.1, 18.8, -3.2), (x + 2.1, 23.6, 4), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .5, .5, .7, .7))
        out.band("launcher", "rate", lambda t: wedge((x - 1.7, 23.5, -1.2), (x + 1.7, 24.1, 1.2), t))
    out.broken("launcher", "rate", box((7.4, 18.8, -3), (10.4, 23, 2.4), (TEAM[0],) + RUST[1:], .85, .3) + box((7.8, 16.8, -7), (9.8, 19.4, -1), RUST, 1, -.25))


def slab(s, u0, u1, z0, z1, h0, h1, tx, edge=.5):
    """A plate lying on a launcher's upper slope: from u0 to u1 down it, z0 to z1 along it, and h0 to h1 above it."""
    a, b = OUT
    d = (b - a) / np.linalg.norm(b - a)
    n = np.array((-d[1], d[0], 0))
    v = [a + d * u + n * h + (0, 0, z) for h, e in ((h0, 0), (h1, edge)) for u, z in ((u0 + e, z0 + e), (u1 - e, z0 + e), (u1 - e, z1 - e), (u0 + e, z1 - e))]
    return solid([(s * x, y, z) for x, y, z in v], parts._BOX, tx)


def armour(out, spec):
    """A plate of the player's colour on the slope of both launchers, and one on the front of both knees."""
    for s, leg in ((1, "lleg"), (-1, "rleg")):
        out.body("launcher", "arm", slab(s, -.4, 6.6, -6.6, 6.6, -.3, 1.7, TEAM, .8))
        out.band("launcher", "arm", lambda t: slab(s, 2.2, 3.7, -5.9, 5.9, 1.6, 2, t, .1))
        x = s * 7.2
        out.body(leg, "arm", wedge((x - 2.9, 7, -10), (x + 2.9, 13, -6.8), spec["mat"], .6, .6, 1.6, 0))
    out.broken("launcher", "arm", slab(1, -.6, 6.2, -5, 6.4, .2, 1.3, TEAM, .2) + slab(1, 1, 6.9, -6.8, -4.6, .1, 1.7, RUST, .2))
    out.broken("rleg", "arm", box((-10, 7.4, -9.8), (-4.6, 12.6, -8.2), RUST, .9, .24))


def crest(out, spec):
    for s in (1, -1):
        x = s * 4.6
        out.legendary("launcher", wedge((x - .8, 24.6, -1), (x + .8, 31.6, 4.4), stripe(LEGENDARY), .3, .3, 1.8, .6, 2.4))


SPEC = dict(
    guns=[dict(at=(5, 23, -5.8), r=1.9, piece="launcher"), dict(at=(-5, 23, -5.8), r=1.9, piece="launcher")],
    pads=[],
    back=dict(half=2.9, low=19, high=25.7, z=4.6, piece="turret"),
    leg=dict(at=(7.2, 7, -3.4), piece="lleg"),
    mat=STEEL,
    makers={"dmg": damage, "rate": rate, "arm": armour},
    crest=crest,
    size_of_parts=.9,
)


def scene(unit, size):
    """The usual ground, but from other columns in the button than in the picture, as its foot is close to the button's left edge."""
    u = copy.copy(unit)
    u.pose = {k: v for k, v in unit.pose.items() if k != "scene"} | dict(clear=(1.5, 6) if size == 64 else (1, 18))
    return u.scene(size)


PICTURE = dict(
    yaw=2.72, el=.5, far=95,
    scale=1.72, foot=(29, 52),
    # its feet are set apart, and the launchers look a little more our way than the legs do
    stance={"turret": (0, 7, 0), "lthigh": (0, 0, -7), "rthigh": (0, 0, 7), "lfoot": (0, 0, 7), "rfoot": (0, 0, -7)},
    scene=scene, top=16,
    shadow=((-14, 2), (2, -8), (16, -15), (32, -15), (30, 0), (14, 5)),
    light=(80, np.array((1.26, 1.22, 1.08)), np.array((101, 98, 84))),  # warmer, for the original's sandy paint
)


def adjust(mods, tier):
    if tier == 1 or not mods:
        return {}
    return dict(scale=1.45, foot=(29, 53))
