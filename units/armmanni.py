"""Penetrator: four short track pods, with a long energy gun held high above them on a narrow neck.

The turret and its gun swing round above 32, so what stands on the base stays below that, and the rest goes with the turret or the gun."""
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

MAT = ("corve01b", "corve01b", "corve01c", "corve01d")
SIDES = (1, -1)
# the pods' slopes from the side, front and back: (z, y) from the outer low edge to the inner top one
FRONT, REAR = ((-18.6, 7.2), (.6, 17.6)), ((18.8, 7.2), (10.2, 15.4))


def damage(out, spec):
    """A thick sleeve over the thin barrel, and a wide muzzle."""
    at = lambda z: (0, 35, z)
    out.body("barrel", "dmg", tube(at(-17), at(-28), 2.6, 2.8, TEAM) + tube(at(-31), at(-34), 2.3, 2.3, GUN) + tube(at(-34), at(-41), 3.1, 3.5, GUN, 8, BORE))
    out.band("barrel", "dmg", lambda t: tube(at(-28), at(-31), 3.4, 3.4, t))
    out.broken("barrel", "dmg", tube(at(-24), at(-34), 2.9, 2.7, RUST, 6) + tube(at(-33.6), (2.6, 32.4, -42), 2, 1.8, RUST, 6))


def rate(out, spec):
    """A second, thinner gun at the right of the sleeve, out of an ammo box."""
    x, y = -7.8, 36
    out.body("sleeve", "rate", tube((x, y, -5), (x, y, -20), 1.8, 1.8, GUN) + tube((x, y, -20), (x, y, -26), 2.6, 2.6, GUN, 8, BORE)
             + wedge((-12.2, 32, -8), (-3.4, 41, 2.6), (TEAM[0], VENT[1], TEAM[2], VENT[3]), 1.2, .5, 1.2, .8))
    out.band("sleeve", "rate", lambda t: wedge((-12.5, 31.8, -4.8), (-3.2, 41.4, -1.4), t, 1.2, .5))
    out.broken("sleeve", "rate", box((-12, 33, -8), (-4.4, 41, 1.6), (TEAM[0],) + RUST[1:], .85, .25) + tube((-8, 37, -6), (-11.4, 35.6, -19), 2.1, 1.9, RUST, 6))


def plate(x0, x1, line, a, b, thick, tx, inset=0):
    """A slab lying on a pod's slope, from `a` to `b` of the way up it."""
    (z0, y0), (z1, y1) = line
    n = ((z1 - z0) ** 2 + (y1 - y0) ** 2) ** .5
    up = (-(y1 - y0) / n if z1 > z0 else (y1 - y0) / n, abs(z1 - z0) / n)
    at = lambda k, h: (y0 + (y1 - y0) * k + up[1] * h, z0 + (z1 - z0) * k + up[0] * h)
    e = inset / n
    low = [(x, *at(k, -.6)) for x, k in ((x0, a), (x1, a), (x1, b), (x0, b))]
    high = [(x, *at(k, thick)) for x, k in ((x0 + inset, a + e), (x1 - inset, a + e), (x1 - inset, b - e), (x0 + inset, b - e))]
    return solid(low + high, [(4, 5, 6, 7), (0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], tx)


def armour(out, spec):
    """A thick plate on the slope of every pod, with a skirt down its outside."""
    for s in SIDES:
        lo, hi = sorted((s * 7.8, s * 20.8))
        a, b = sorted((s * 19.6, s * 21.6))
        out.body("base", "arm", plate(lo, hi, FRONT, -.02, .98, 2.4, MAT, 1) + plate(lo, hi, REAR, -.02, .98, 2.4, MAT, 1)
                 + wedge((a, 3, -17), (b, 9.4, 1.6), MAT, 0, 0, 4, 0) + wedge((a, 3, 8.6), (b, 9.4, 17), MAT, 0, 0, 0, 3)
                 + plate(lo + 2.4, hi - 2.4, FRONT, .62, .9, 2.7, TEAM))
        out.band("base", "arm", lambda t: plate(lo - .2, hi + .2, FRONT, .3, .48, 2.9, t, .9))
    out.broken("base", "arm", box((8.6, 14, -9), (19.4, 16, 2), RUST, .92, -.2) + box((10, 16, -6), (17, 17.6, 0), RUST, 1, -.2))


def speed(out, spec):
    """Two exhausts behind the neck, leaning out over the rear pods."""
    out.body("base", "spd", wedge((-8.6, 9, 12), (8.6, 15.4, 20.4), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .8, .8, .6, 2))
    for s in SIDES:
        at = lambda n: (s * (7 + 6 * n), 13.4 + 16.4 * n, 15.6 + 6 * n)
        out.body("base", "spd", tube(at(0), at(.6), 2.5, 2.6, GUN) + tube(at(.78), at(1), 2.9, 3.3, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.6), at(.78), 3.3, 3.3, t))
    out.broken("base", "spd", tube((14, 5, -4), (21.6, 5, -9), 2, 2, RUST, 6) + box((19.6, 3, -8), (22, 9.6, 1), RUST, 1, .1))


def repair(out, spec):
    """A nano tank across the back of the turret's roof."""
    y, z, l = 40, 10.4, 7.8
    out.body("turret", "rep", wedge((-3.6, 37, z - 2.4), (3.6, y - 1, z + 2.4), TEAM, .5, .5)
             + sum((tube((s * l, y, z), (s * l * .48, y, z), 2.5, 3.2, TEAM) for s in SIDES), []) + tube((-l * .48, y, z), (l * .48, y, z), 2.9, 2.9, NANO))
    out.band("turret", "rep", lambda t: sum((tube((s * l * .37, y, z), (s * l * .54, y, z), 3.4, 3.4, t) for s in SIDES), []))


def crest(out, spec):
    """Legendary's fins stand on the turret's shoulders."""
    for x in (5.6, -5.6):
        out.legendary("turret", wedge((x - .8, 36, 2.4), (x + .8, 46, 7), stripe(LEGENDARY), .3, .3, 2.4, .6, 3))


SPEC = dict(
    guns=[dict(at=(0, 35, -38.2), r=1.3, piece="barrel")], mat=MAT,
    makers=dict(dmg=damage, rate=rate, arm=armour, spd=speed, rep=repair), crest=crest,
    moves=[{"turret": (0, 70, 0), "sleeve": -20}, {"turret": (0, 180, 0), "sleeve": 12}, {"turret": (0, -120, 0)}],
)

def red():
    """The sensor is red in the original picture: the game has that only as a player's paint."""
    import sprites
    data, frames = sprites.lib.tex["colorsmd"]
    sprites.lib.tex["red paint"] = data, frames[1:2]
    return "red paint"


PICTURE = dict(
    yaw=2.79, el=.5, far=120,
    scale=.855, foot=(32.6, 44), clear=(1, 12), top=11, top_small=7, large_x=0, light=(92, 1.4, 80),
    stance={"turret": (0, -4, 0), "sleeve": 3}, paint={"glow": red()},
    shadow=((8, 10), (12, -8), (22, -17), (34, -19), (34, -3), (23, 8)),
    hide=["flash"],
)


def adjust(mods, tier):
    """Lower and smaller for what stands on the turret."""
    if not tier or not {"rep", "rate", "arm"} & set(mods) and tier < 5:
        return {}
    return dict(scale=.8, foot=(33, 45.4))
