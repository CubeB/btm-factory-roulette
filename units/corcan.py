"""Can: a stepped pyramid on two short legs, its gun on the right of its head.

Only the head turns to aim, all the way round, and the gun pitches on it. So what is on the torso stays below 25.6, and all that is taller
goes with the head and stays above that."""
import numpy as np

import parts
import sprites
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, stripe, tube, wedge

_tex = sprites.tex


def tex(name, team):
    """The game's textures, and for this unit's pictures "corcan NAME GAIN": one turned on its side, so that its seams lie level, and made paler or darker."""
    if name[:7] != "corcan ":
        return _tex(name, team)
    _, name, gain = name.split()
    return np.clip(_tex(name, team).transpose(1, 0, 2) * float(gain), 0, 255)


sprites.tex = tex

R, L = -1, 1  # its right side first: the near one in the picture
X0 = .5  # the middle of the head


def rate(out, spec):
    """A second barrel out of an ammo box, on an arm from the gun, ahead of the shoulder plate."""
    x, y = -7.9, 28.2
    out.body("gun", "rate", tube((x, y, -4), (x, y, -10.4), 1.15, 1.15, GUN) + tube((x, y, -10.4), (x, y, -13.4), 1.6, 1.6, GUN, 8, BORE) + box((-6.6, 27.1, -5.6), (-3.4, 28.5, -3.4), GUN)
             + wedge((-9.9, 26.4, -7.4), (-6, 31, -1.6), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .5, .5, .7, .7))
    out.band("gun", "rate", lambda t: wedge((-10.1, 26.3, -5.5), (-5.8, 31.3, -3.3), t, .45, .45))
    out.broken("gun", "rate", box((-6.6, 27.1, -4.6), (-3.4, 28.3, -2.8), RUST) + box((-9.6, 26.4, -7), (-6.2, 31.2, -1.4), (TEAM[0],) + RUST[1:], .85, -.25)
               + tube((-7.6, 28.2, -6), (-8.8, 26.9, -11.4), 1.2, 1.1, RUST, 6))


def armour(out, spec):
    """A thick sloped plate over each shoulder, with a skirt. The rarity's strap goes right over it, so it's seen from the side as well."""
    for s in (R, L):
        def slab(a, b, y0, y1, z0, z1, tx, inner=0, outer=0, f=0, k=0, shift=0):
            lo, hi = sorted((s * a, s * b))
            return wedge((lo, y0, z0), (hi, y1, z1), tx, inner if s > 0 else outer, outer if s > 0 else inner, f, k, shift)
        out.body("torso", "arm", slab(4.9, 12, 22.2, 25.3, -2.8, 8.4, spec["mat"], .4, 2.3, 1.7, 1.3) + slab(10.9, 12.8, 17.6, 23, -1.9, 7.5, spec["mat"], 0, .5, .3, .3)
                 + slab(6, 9.2, 25.2, 25.45, -.8, 1.3, TEAM) + slab(6, 9.2, 25.2, 25.45, 4.3, 6.7, TEAM))
        out.band("torso", "arm", lambda t: slab(4.8, 12.2, 22.2, 25.55, 1.6, 4, t, .4, 2.3) + slab(10.9, 13.1, 17.4, 23.2, 1.6, 4, t, 0, .5))
    out.broken("torso", "arm", box((-12, 22.7, -1.8), (-5, 24.2, 7.4), RUST, .92, .2) + box((-11.4, 24, -.4), (-6.8, 24.9, 5.4), TEAM, 1, .2))


def speed(out, spec):
    """Two exhausts on a manifold behind the head, clear of the shoulders as it turns. Scrap: the stock splint on a leg."""
    out.body("head", "spd", wedge((X0 - 5.6, 26, 5), (X0 + 5.6, 28.6, 8.6), (TEAM[0], TEAM[1], TEAM[1], VENT[3]), .5, .5, .4, .8))
    for s in (R, L):
        p, q = np.array([X0 + s * 5, 27.6, 7]), np.array([X0 + s * 7, 34.2, 11.4])
        at = lambda n: p + (q - p) * n
        out.body("head", "spd", tube(p, at(.55), 1.7, 1.8, GUN) + tube(at(.75), q, 1.95, 2.3, GUN, 8, HEAT))
        out.band("head", "spd", lambda t: tube(at(.55), at(.75), 2.25, 2.25, t))
    small = parts.Parts()
    parts.speed(small, dict(spec, back=dict(half=6, low=16, high=25, z=9, piece="torso")))
    out.broken("rleg", "spd", small.of["rleg", "spd", (parts.SCRAP,)])


def repair(out, spec):
    """A tank across the back of the head, between the exhausts."""
    y, z, l = 29.3, 9.4, 5
    out.body("head", "rep", wedge((X0 - 2.4, 26, 5), (X0 + 2.4, 28.4, 10.6), GUN, .3, .3) + tube((X0 - l * .7, y, z), (X0 + l * .7, y, z), 2.3, 2.3, NANO)
             + sum((tube((X0 + s * l, y, z), (X0 + s * l * .75, y, z), 1.9, 2.5, TEAM) for s in (R, L)), []))
    out.band("head", "rep", lambda t: sum((tube((X0 + s * l * .76, y, z), (X0 + s * l * .56, y, z), 2.7, 2.7, t) for s in (R, L)), []))


def crest(out, spec):
    """Legendary's fin stands on the front of the head: the gun would knock fins off the shoulders, and two would hide the tank."""
    out.legendary("head", wedge((X0 + .3, 27, -1), (X0 + 1.9, 34, 3), stripe(LEGENDARY), .25, .25, 1.2, .5, 1.6))


SPEC = dict(
    guns=[dict(at=(-3.6, 28, -8.6), r=1.6, piece="gun")],
    pads=[],
    leg=dict(at=(-12.6, 6, 1), piece="rleg"),
    mat=("graynoise1", "graynoise2", "noise6b", "noise6d"),
    size_of_parts=1.1,
    makers={"rate": rate, "arm": armour, "spd": speed, "rep": repair},
    crest=crest,
    moves=[{"head": (0, 90, 0)}, {"head": (0, 180, 0), "gun": -20}, {"rthigh": 30, "lthigh": -30, "rleg": -15}, {"head": (0, -70, 0), "gun": 10}],
)

PICTURE = dict(
    yaw=3.95, el=.46, far=95,
    stance={"gun": -11},  # level in the picture
    scale=1.35, foot=(32, 48.6),
    clear=(1, 11), top=16, top_small=4,
    large=dict(scale=.99, foot=(30, 45.8)),
    light=(84, 1.3, 88),
    paint={"coreap01": "corcan noise3c .8", "graynoise4": "corcan corveh03c .85", "noise6a": "corcan corve03a .85", "metal3c": "noise3a",
           "arm01a": "corve02b", "32xlogos": "graynoise2", "arm02a": "graynoise2", "arm02c": "noise3d", "corv3a": "corve01b", "corve10b": "coreap01", "noise6c": "graynoise2", "graynoise3": "graynoise3"},
    shadow=((-12, 11), (4, 12), (19, 9), (29, 0), (22, -12), (0, -12)),
    hide=["firept"],
)


def adjust(mods, tier):
    """Smaller and lower with what stands up behind the head, so that it stays in the frame."""
    if tier == 5 or tier and "spd" in mods:
        return dict(scale=1.25, foot=(32.4, 49.6))
    return dict(scale=1.29, foot=(32, 49.4)) if tier and mods else {}
