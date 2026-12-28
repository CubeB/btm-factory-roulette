"""Jethro: its shoulders are two shells that open like a clam to aim, with the missile rack on the lower one."""
import parts
from parts import GUN, HEAT, LEGENDARY, RUST, TEAM, VENT, box, stripe, tube, wedge


def rate(out, spec):
    """The stock second launcher, on the outside of the lower shell, where it clears the legs when the shell folds down."""
    parts.rate(out, dict(spec, guns=[dict(at=(s * 10.1, 23.1, -6.6), r=1.5, piece=p) for s, p in ((-1, "rloarm"), (1, "lloarm"))]))
    out.broken("rloarm", "rate", box((-13.6, 21.2, -5.2), (-10.8, 22.7, -3.4), RUST))  # what the jammed feed hangs by


def armour(out, spec):
    """Plates on the upper shells. They stay low and lean out, because the two shells meet over the body when they open."""
    for s, piece in ((-1, "ruparm"), (1, "luparm")):
        X = lambda a, b: (min(s * a, s * b), max(s * a, s * b))
        def slab(a, b, y0, y1, z0, z1, tx, inner, outer, f=0, k=0):
            lo, hi = X(a, b)
            return wedge((lo, y0, z0), (hi, y1, z1), tx, inner if s > 0 else outer, outer if s > 0 else inner, f, k)
        out.body(piece, "arm", slab(5.6, 12.4, 27.3, 30, -7.4, 5.2, spec["mat"], .5, 2, 1.7, 1.3) + slab(7, 9.7, 29.9, 30.2, -4.9, 3, TEAM, .2, .2)
                 + slab(10.9, 12.9, 25.3, 28, -5.9, 3.9, spec["mat"], 0, .5, .4, .4))
        out.band(piece, "arm", lambda t: slab(9.0, 10.4, 29.9, 30.4, -5.5, 3.7, t, 0, 0))
        if s < 0:
            out.broken(piece, "arm", box((-12.8, 28.1, -5.2), (-6, 29.5, 4.2), RUST, .92, .24) + box((-10.8, 29.2, -3.2), (-7, 30.2, 1), TEAM, 1, .24))
        lo, hi = X(9.8, 11.6)
        out.legendary(piece, wedge((lo, 26.6, -3.6), (hi, 33, 1.4), stripe(LEGENDARY), .35, .35, 1.6, .6, 2.4))


def speed(out, spec):
    """Two stacks behind the shells, tall enough to be seen over them, on a vent on the body's tail."""
    faces = wedge((-2.9, 14.6, 4.4), (2.9, 20.2, 8), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .4, .4, 0, .9) + tube((-5, 18.6, 7.3), (5, 18.6, 7.3), 1.2, 1.2, GUN, 6)
    at = lambda s, k: (s * (5 + .7 * k), 17 + 12.6 * k, 7.3 + 1.8 * k)
    for s in (1, -1):
        faces += tube(at(s, 0), at(s, .74), 1.7, 1.8, GUN) + tube(at(s, .87), at(s, 1), 1.95, 2.2, GUN, 8, HEAT)
    out.body("torso", "spd", faces)
    out.band("torso", "spd", lambda t: sum((tube(at(s, .74), at(s, .87), 2.15, 2.15, t) for s in (1, -1)), []))
    small = parts.Parts()
    parts.speed(small, spec)
    out.broken("rleg", "spd", small.of["rleg", "spd", (parts.SCRAP,)])


def repair(out, spec):
    """The stock tank between the stacks, on a foot: the open shells need the room above the body."""
    out.body("torso", "rep", wedge((-1.7, 17.5, 3.6), (1.7, 23.8, 8.4), GUN, .2, .2, 1, 0))
    parts.repair(out, spec)


SPEC = dict(
    guns=[dict(at=(-8.4, 24.3, -6.6), r=1.6, piece="rgun"), dict(at=(8.4, 24.3, -6.6), r=1.6, piece="lgun")],
    pads=[],
    back=dict(half=3.6, low=14, high=25.6, z=8.2, piece="torso"),
    leg=dict(at=(-5.5, 5.4, 0), piece="rleg"),
    mat=("arctcam1", "arctcam2", "arctcam3", "arctcam4"),
    makers={"rate": rate, "arm": armour, "spd": speed, "rep": repair},
)

PICTURE = dict(
    yaw=3.75, el=.5, far=95,
    scale=1.6, foot=(30, 52.5),
    clear=(1, 12), top=13,
    light=(84, 1.4, 96),
    shadow=[(-7, 7), (4, -6), (20, -17), (40, -17), (40, 9), (-4, 10)],
)


def adjust(mods, tier):
    """Smaller with parts that stand up or out, so that they stay in the frame."""
    if not mods:
        return {}
    if not tier:
        return dict(scale=1.5)
    if tier == 5 or {"arm", "spd"} & set(mods):
        return dict(scale=1.36 if tier == 5 else 1.42, foot=(31 if "rate" in mods else 29.5, 54))
    return dict(scale=1.46, foot=(30.5 if "rate" in mods else 28.5, 53)) if {"dmg", "rate"} & set(mods) else dict(scale=1.5, foot=(30, 53))
