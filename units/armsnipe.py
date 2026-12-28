"""Shooter: a sniper. Its rifle is folded under its right hand at rest. To aim it holds the gun out ahead, the sleeve below it flips over its
far end and the barrel slides out, so a part goes on "sleave" or "barrel" and never on "gun", which ends up back to front."""
import parts
from parts import BORE, GUN, LEGENDARY, RUST, TEAM, box, stripe, tube, wedge

STEEL = ("metal3a", "metal3b", "metal3b", "metal3c")
X, Y = -10.4, 8.5  # the barrel's middle


def damage(out, spec):
    """A long heavy muzzle on the end of the barrel, ahead of the sleeve, where it also goes when the rifle is out."""
    ahead = lambda a, b, r, q, tx, *end: tube((X, Y, a), (X, Y, b), r, q, tx, 8, *end)
    out.body("barrel", "dmg", ahead(3, -1.6, 1.9, 2.2, TEAM) + ahead(-3.2, -5, 1.7, 1.7, GUN) + ahead(-5, -9.4, 2.5, 2.9, STEEL, ("graynoise3",) * 4) + ahead(-9.4, -9.6, 1.8, 1.7, BORE))
    out.band("barrel", "dmg", lambda t: ahead(-1.6, -3.2, 2.75, 2.75, t))
    out.broken("barrel", "dmg", ahead(3, -1.4, 2.4, 2.1, RUST) + tube((X, Y, -1.2), (X + .6, Y - 2.2, -6), 1.5, 1.4, RUST, 6))


def rate(out, spec):
    """A second barrel on the outer side of the sleeve with its magazine."""
    x = -15
    out.body("sleave", "rate", tube((x, Y + .4, 4), (x, Y + .4, -3), 1.6, 1.5, STEEL, 8, BORE)
             + wedge((x - 2.2, 6, 3), (x + 3, 13.4, 11.4), TEAM, .8, .2, .8, .8))
    out.band("sleave", "rate", lambda t: wedge((x - 2.5, 9.8, 2.4), (x + 2.8, 13.8, 5.6), t, .6, .2, .6, 0))
    out.broken("sleave", "rate", box((x - 1.2, 6.4, 2.4), (x + 2.6, 12, 8.4), (TEAM[0],) + RUST[1:], .85, .3)
               + box((x - .8, 2.2, 3.6), (x + 1.4, 8, 6.4), RUST, 1, -.25))


def armour(out, spec):
    """A pointed shell over the outside of each upper arm, with the arm's own spike standing out of its top."""
    for s, piece in ((-1, "ruparm"), (1, "luparm")):
        def slab(a, b, y0, y1, z0, z1, tx, inner=0, outer=0, f=0, k=0):
            lo, hi = sorted((s * a, s * b))
            return wedge((lo, y0, z0), (hi, y1, z1), tx, inner if s > 0 else outer, outer if s > 0 else inner, f, k)
        out.body(piece, "arm", slab(8.6, 15.8, 27.4, 34, -.8, 13, TEAM, .8, 2.2, 2.6, 2.6) + slab(10.2, 15.4, 22.6, 27.4, 1, 11.2, spec["mat"]))
        out.band(piece, "arm", lambda t: slab(8.3, 16.1, 27, 28.8, -1.1, 13.3, t, .2, .5, .6, .6))
        if s < 0:
            out.broken(piece, "arm", box((-15.4, 27.4, 0), (-9.4, 29.2, 12), RUST, .92, .5) + box((-15.6, 28.6, .8), (-10, 30.2, 11.2), TEAM, .92, .5) + box((-15.6, 22.6, 2), (-13, 28, 9), RUST, .9, -.15))


def repair(out, spec):
    """The stock tank on a post, to stand over the head."""
    out.body("torso", "rep", wedge((-1.8, 26, 5.6), (1.8, 37, 9), TEAM, .2, .2))
    parts.repair(out, spec)


def crest(out, spec):
    """Gold points over the spikes of its shoulders."""
    for s, piece in ((-1, "ruparm"), (1, "luparm")):
        lo, hi = sorted((s * 9.6, s * 14.6))
        i, o = 2.9, .9
        out.legendary(piece, wedge((lo, 32.4, 2.4), (hi, 41.4, 9.8), stripe(LEGENDARY), i if s > 0 else o, o if s > 0 else i, 3, 3))


SPEC = dict(
    guns=[dict(at=(X, Y, 1.2), r=1.7, piece="barrel")],
    pads=[],
    back=dict(half=5.2, low=20, high=37, z=8.6, piece="torso"),
    leg=dict(at=(4, 5.6, -1), piece="lleg"),
    mat=("metal3a", "metal3b", "metal3c", "metal3d"),
    makers={"dmg": damage, "rate": rate, "arm": armour, "rep": repair},
    crest=crest,
    moves=[{"torso": (0, 9, 0), "lupleg": -16, "rupleg": 39, "rleg": -24, "lleg": -9, "ruparm": -35, "luparm": 28, "larm": -41, "lhand": -14, "gun": 25},
           {"torso": (0, -5, 0), "lupleg": 42, "rupleg": -26, "rleg": -7, "lleg": -25, "ruparm": 11, "luparm": -12, "larm": -17, "rarm": -14},
           # the rifle out, but for the slides, which a stance does not have
           {"ruparm": -67, "rarm": -23, "gun": -90, "sleave": 180, "leftshoulder": (0, -27, 0), "luparm": -90, "larm": (0, 0, 35), "lhand": (0, 0, 43)}],
)

PICTURE = dict(
    yaw=2.93, el=.4, far=95,
    scale=1.29, foot=(32, 55.5), light=(84, 1.4, 88), large_x=1.5, hide=["flash", "hip", "leftshoulder"],
    stance={"rupleg": (0, -26, 4), "lupleg": (0, -26, -4)},  # its feet stand apart, and turned a little
    paint={"krog07": "corv01a", "krog11": "corve10b", "32xgouraud": "graynoise4", "32xlogos": "graynoise2", "solgradb": "graynoise4"},  # yellow eyes
    clear=(2, 22), top=1, top_small=1,
    shadow=((2, 0), (10, -15), (20, -25), (34, -30), (34, -14), (20, -4), (10, 3)),
)


def adjust(mods, tier):
    """Smaller with parts on: it fills the frame without them."""
    if not mods:
        return {}
    if tier == 5:
        return dict(scale=1.09, foot=(33.5, 56.5))
    if tier and {"spd", "rep"} & set(mods):
        return dict(scale=1.1, foot=(33.5, 56.5))
    if tier and {"dmg", "rate"} & set(mods):
        return dict(scale=1.2, foot=(33.5, 55))
    return dict(scale=1.22, foot=(32.5, 55.5))
