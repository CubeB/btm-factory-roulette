"""Rocko: a rocket pod on its left arm, which hangs muzzle down at rest and swings up to fire, and a shield on its right."""
import parts
from parts import BORE, GUN, RUST, TEAM, VENT, box, tube, wedge


def damage(out, spec):
    """A fat launch tube below the pod. It stands out from the middle of the pod, and stops short of the foot, to clear the leg."""
    x, z = 12, -2
    down = lambda a, b, r, q, tx, *end: tube((x, a, z), (x, b, z), r, q, tx, 8, *end)
    out.body("lmisspod", "dmg", down(14.5, 11.4, 2.5, 2.6, spec["mat"]) + down(10, 9, 2.1, 2.1, GUN) + down(9, 5.8, 2.6, 2.8, GUN, BORE))
    out.band("lmisspod", "dmg", lambda t: down(11.4, 10, 2.85, 2.85, t))
    out.broken("lmisspod", "dmg", down(13.6, 9.8, 2.6, 2.3, RUST) + tube((x, 10, z), (x + 1.6, 6, z - .4), 1.5, 1.4, RUST, 6))


def rate(out, spec):
    """A second launch tube on the pod's outer side with its magazine. The band is on the front, which is on top when the pod is up."""
    x, z = 16.3, -2
    out.body("lmisspod", "rate", tube((x, 16, z), (x, 8.6, z), 1.6, 1.5, GUN, 8, BORE)
             + wedge((13.2, 14.4, -5), (18.6, 21.8, 1), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .4, 1, .7, .7))
    out.band("lmisspod", "rate", lambda t: box((13.6, 16.6, -5.4), (18.4, 18.8, -3), t))
    out.broken("lmisspod", "rate", box((13.4, 14.6, -4.4), (16.8, 20, .6), (TEAM[0],) + RUST[1:], .85, .3) + box((14, 8.8, -3.2), (16.2, 15.2, -.6), RUST, 1, -.25))


def crest(out, spec):
    """A foot under each of Legendary's fins, so that they stand on the unit when it has no plates."""
    for p in spec["pads"]:
        (x, y, z), low = p["at"], .9
        out.legendary(p["piece"], parts.wedge((x - .9, y - low, z - 1.2), (x + .9, y + 1.75, z + 3), parts.stripe(parts.LEGENDARY), 0, 0, 0, -1))


SPEC = dict(
    guns=[dict(at=(10.5, 11, -2), r=1.9, piece="lmisspod", way="down")],
    # the shield's plate hangs down its outer face, all in the player's colour as the shield is
    pads=[dict(at=(10.9, 24.3, -2), size=(7, 6.4), piece="lmisspod", drop=0),
          dict(at=(-6.8, 26.5, -1.7), size=(5, 7.6), piece="rshield", drop=10, team=True)],
    back=dict(half=3.4, low=15, high=25, z=1.8, piece="torso"),
    leg=dict(at=(6.2, 6, -.9), piece="lleg"),
    mat=("arctcam1", "arctcam2", "arctcam3", "arctcam4"),
    makers={"dmg": damage, "rate": rate},
    crest=crest,
)

PICTURE = dict(
    yaw=2.75, el=.5, far=95,
    scale=1.62, foot=(28, 53),
    stance={"lmisspod": (15, -50, 0), "rshield": 12},   # the pod turned flat side out, as in the original
    clear=(1, 12), top=16,
    light=(80, 1.35, 75),
)


def adjust(mods, tier):
    """Smaller with parts on, so that they stay in the frame. The pod swings its muzzle ahead when there is something new on it to show."""
    if tier == 1 or not mods:
        return {}
    out = dict(scale=1.36, foot=(29, 54)) if tier == 5 else dict(scale=1.48, foot=(28.5, 53))
    if {"dmg", "rate"} & set(mods):
        out["stance"] = {"lmisspod": (-22, -22, 0), "rshield": 12}
    return out
