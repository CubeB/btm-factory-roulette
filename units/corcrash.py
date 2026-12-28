"""Crasher: two missile tubes one over the other in a pod that tips up to aim, between two wings that only turn with it."""
import numpy as np

import parts
from parts import LEGENDARY, RUST, TEAM, solid, stripe, wedge


def rate(out, spec):
    """The stock second launcher, one under the tip of each wing: beside the tubes there is no room between the wings."""
    tips = lambda x, y: dict(spec, guns=[dict(at=(s * x, y, -11.6), r=1.6, piece="turret") for s in (1, -1)])
    good, bad = parts.Parts(), parts.Parts()
    parts.rate(good, tips(9.4, 18.4))
    parts.rate(bad, tips(7.7, 22.6))  # against the wing's tip; the hanging feed has to clear the legs when the turret turns
    for of, scrap in ((good, False), (bad, True)):
        for (piece, mod, tiers), faces in of.of.items():
            if (tiers == (parts.SCRAP,)) == scrap:
                out._add(piece, mod, tiers, faces)


PLATE = ("graynoise1", "graynoise2", "graynoise3", "noise6c")


def on_wing(s, u, v, h):
    """A place on a wing's upper front face: u from its root to its tip, v from its front to its ridge, h off the face."""
    a, b, c, d = (np.array(q, float) for q in ((5.9, 23.4, -10.3), (9.7, 20, -10.3), (12, 20.3, -1.5), (5.9, 25.9, -1.5)))
    p = (a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v + np.array([.66, .75, 0]) * h
    return p * (s, 1, 1)


def plate(s, u0, u1, v0, v1, h0, h1, tx, du=0., dv=0.):
    """A slab lying on that face, its top drawn in by du and dv."""
    low = [on_wing(s, u, v, h0) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
    top = [on_wing(s, u, v, h1) for u, v in ((u0 + du, v0 + dv), (u1 - du, v0 + dv), (u1 - du, v1 - dv), (u0 + du, v1 - dv))]
    return solid(low + top, parts._BOX, tx)


def armour(out, spec):
    """Plates that lie on the wings' slopes and stop at the ridge, so that the player's colour behind it stays in sight."""
    for s in (1, -1):
        out.body("turret", "arm", plate(s, .02, 1.02, -.16, 1.06, -.2, 2.3, PLATE, .13, .1) + plate(s, .2, .44, .12, .86, 2.2, 2.6, TEAM))
        out.band("turret", "arm", lambda t: plate(s, .52, .76, -.03, .93, 2.2, 2.75, t))
        if s > 0:
            out.broken("turret", "arm", plate(s, .1, 1.15, .05, .9, .2, 1.5, RUST, .05, .05) + plate(s, .3, .7, .25, .6, 1.4, 2.4, RUST))
        x = s * 7.7
        out.legendary("turret", wedge((x - .8, 23.4, -5.4), (x + .8, 31, -.6), stripe(LEGENDARY), .3, .3, 1.6, .6, 2.4))


def repair(out, spec):
    """The stock tank, on the pod's roof ahead of the exhausts."""
    parts.repair(out, dict(spec, back=dict(half=4.6, high=29.2, z=2, piece="gunbase")))


SPEC = dict(
    guns=[dict(at=(0, 24.5, -12.5), r=1.75, piece="gun1"), dict(at=(0, 19, -12.5), r=1.75, piece="gun2")],
    pads=[],
    back=dict(half=5, low=17, high=28, z=5.5, piece="gunbase"),
    leg=dict(at=(9, 8, -7.5), piece="lleg"),
    mat=("graynoise2", "graynoise3", "graynoise3", "noise6c"),
    makers={"rate": rate, "arm": armour, "rep": repair},
)

PICTURE = dict(
    yaw=2.5, el=.63, far=95,
    scale=1.53, foot=(34, 46.5),
    stance={"turret": (4, 10, 0)},
    clear=(1, 12), top=16, top_small=1,
    light=(62, 1.12, 88),
    shadow=[(-14, 4), (2, 12), (22, 4), (34, -10), (34, -18), (20, -20), (0, -8)],
)


def adjust(mods, tier):
    """Smaller and lower with parts that stand over the roof, and a little smaller with ones that reach out."""
    if tier in (0, 1) or not mods:
        return {}
    if tier == 5 or {"spd", "rep"} & set(mods):
        out = dict(scale=1.33, foot=(32, 50))
    else:
        out = dict(scale=1.46, foot=(34, 47))
    if "dmg" in mods:
        out["stance"] = {"turret": (5, -5, 0)}  # the tubes more from the side, to show how long they are
    return out
