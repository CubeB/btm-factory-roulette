"""Luger: a three-tracked carriage with a long gun held high between two uprights.

The gun swings right round and tips up, its breech going down behind, so what is on the carriage stays below 14 and all that is
taller goes with the turret or the gun. The unit's right is the near side in the picture."""
import numpy as np

from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, stripe, tube, wedge

MAT = ("cl02a", "wheel", "wheel", "noise6d")
STEEL = ("noise6c", "noise6b", "noise6a", "noise6d")
SIDES = (-1, 1)


def damage(out, spec):
    """A thick sleeve along the front of the gun and a wide muzzle brake."""
    at = lambda z: (0, 23.2, z)
    out.body("barrel", "dmg", tube(at(-8), at(-18), 2.2, 2.5, STEEL) + tube(at(-20), at(-22.4), 2, 2, GUN) + tube(at(-22.4), at(-28), 2.9, 3.3, GUN, 8, BORE))
    out.band("barrel", "dmg", lambda t: tube(at(-18), at(-20), 3, 3, t))
    out.broken("barrel", "dmg", tube(at(-14), at(-22.6), 2.4, 2.2, RUST, 6) + tube(at(-22.4), (-1.6, 21, -28.4), 1.6, 1.5, RUST, 6))


def rate(out, spec):
    """A second, thinner gun on the right of the first, out of an ammo box. They are ahead of the uprights and tip up with the gun."""
    x, y = -5.2, 23
    out.body("sleeve", "rate", tube((x, y, -2), (x, y, -14.6), 1.4, 1.4, GUN) + tube((x, y, -14.6), (x, y, -19.4), 2, 2, GUN, 8, BORE)
             + wedge((-7.6, 20.4, -3), (-2.2, 26.4, 6.6), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .8, .3, 1.2, .6))
    out.band("sleeve", "rate", lambda t: wedge((-7.8, 20.3, .2), (-2.1, 26.7, 2.8), t, .8, .3))
    out.broken("sleeve", "rate", box((-7, 19.4, -2), (-2.6, 24.4, 5.6), (TEAM[0],) + RUST[1:], .85, .25) + tube((-5, 21.4, -1.6), (-6.8, 19.6, -9), 1.2, 1.1, RUST, 6))


def armour(out, spec):
    """A sloped casing over each back track with a skirt outside it, and a plate over the front one."""
    for s in SIDES:
        l, r = (.3, 2.) if s > 0 else (2., .3)
        lo, hi = sorted((s * 8.4, s * 16.4))
        a, b = sorted((s * 15.4, s * 17))
        out.body("base", "arm", wedge((lo, 8, -.6), (hi, 13, 22.6), MAT, l, r, 3.4, 2.6) + wedge((a, 3.4, 1.4), (b, 9.4, 20.4), MAT, 0 if s > 0 else .5, .5 if s > 0 else 0, 1, 1)
                 + wedge((lo + l + .5, 12.95, 8.6), (hi - r - .5, 13.25, 18.6), TEAM))
        out.band("base", "arm", lambda t: wedge((lo - (.2 if s < 0 else 0), 8, 4), (hi + (.2 if s > 0 else 0), 13.35, 7), t, l, r))
    out.body("base", "arm", wedge((-4.2, 8.6, -24), (4.2, 13, -7), MAT, 1, 1, 4.4, .8))
    out.band("base", "arm", lambda t: wedge((-4.4, 8.6, -13.6), (4.4, 13.35, -11), t, 1.05, 1.05))
    out.broken("base", "arm", box((-16.2, 10.4, 1), (-8.4, 12, 17), RUST, .92, .14) + box((-14.4, 11.7, 5), (-10, 12.8, 12), RUST, 1, .14))


def speed(out, spec):
    """An exhaust standing outside each upright, turning with the turret. Scrap: a split pipe on a track."""
    for s in SIDES:
        p, q = np.array([s * 6.2, 17.6, 13.4]), np.array([s * 8.4, 29, 18.6])
        at = lambda n: p + (q - p) * n
        lo, hi = sorted((s * 3.6, s * 8))
        out.body("turret", "spd", wedge((lo, 15.2, 10), (hi, 19.4, 16.4), (TEAM[0], TEAM[1], VENT[2], VENT[3]), .4, .4, .8, .4)
                 + tube(p, at(.58), 1.7, 1.8, GUN) + tube(at(.76), q, 2, 2.35, GUN, 8, HEAT))
        out.band("turret", "spd", lambda t: tube(at(.58), at(.76), 2.3, 2.3, t))
    out.broken("base", "spd", tube((-12, 12.4, 4), (-12, 12.4, 13), 1.9, 1.9, RUST, 6) + tube((-12, 12.5, 12.6), (-15, 10.4, 20), 1.7, 1.6, RUST, 6))


def repair(out, spec):
    """A nano tank lying across the two beams ahead of the hull, under the gun."""
    y, z, l = 13.2, -1.8, 7.8
    out.body("base", "rep", wedge((-6.6, 9.6, z - 1.9), (6.6, y - .8, z + 2.4), GUN, .4, .4, .3, .3)
             + sum((tube((s * l, y, z), (s * l * .55, y, z), 2.1, 2.7, TEAM) for s in SIDES), []) + tube((-l * .55, y, z), (l * .55, y, z), 2.4, 2.4, NANO))
    out.band("base", "rep", lambda t: sum((tube((s * l * .44, y, z), (s * l * .62, y, z), 2.9, 2.9, t) for s in SIDES), []))


def crest(out, spec):
    """Legendary's fins stand on the gun's housing."""
    for x in (1.7, -1.7):
        out.legendary("sleeve", wedge((x - .55, 25.6, 9.6), (x + .55, 31, 14.4), stripe(LEGENDARY), .2, .2, 1.8, .5, 2.6))


SPEC = dict(guns=[dict(at=(0, 23.2, -23.3), r=1.8, piece="barrel")], mat=MAT, makers=dict(dmg=damage, rate=rate, arm=armour, spd=speed, rep=repair), crest=crest,
            moves=[{"sleeve": -35}, {"turret": (0, 90, 0), "sleeve": -35}, {"turret": (0, -40, 0), "sleeve": -10}, {"turret": (0, 180, 0), "sleeve": -20}])

# the original's shadow falls away to the right, behind the unit
SHADOW = ((-8, 4), (12, 16), (21, 14), (32, 2), (36, -22), (26, -28), (6, -8))
PICTURE = dict(
    yaw=3.69, el=.7, far=60,
    scale=.98, foot=(29.5, 40), large=dict(scale=.7, foot=(27, 39), shadow=[(x * .7, y * .7) for x, y in SHADOW]),
    clear=(1, 18), top=13, top_small=1, light=(96, 1.5, 92), shadow=SHADOW,
    paint={"noise6a": "metal3a", "noise6b": "metal3a", "noise6c": "metal3a", "colorsmd": "metal3a", "solid3a": "metal3a", "solid3b": "metal3b"},
    hide=["flare"],
)


def adjust(mods, tier):
    """The longer barrel would go out of the button on the right, and the exhausts and fins at its top. The large picture has room."""
    q = {}
    if "dmg" in mods:
        q = dict(scale=.94, foot=(26.5, 39.4))
    if "spd" in mods:
        q = dict(scale=.9, foot=(q.get("foot", (30,))[0], 41.5))
    elif tier == 5:
        q = dict(scale=.94, foot=(q.get("foot", (30,))[0], 40.6))
    return q
