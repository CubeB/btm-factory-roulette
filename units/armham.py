"""Hammer: two short cannons side by side over a low body, their muzzles in cases of the player's colour that hinge open to fire."""
import parts

SPEC = dict(
    guns=[dict(at=(7.9, 22.4, -8.4), r=2.0, piece="lcannon"), dict(at=(-7.9, 22.4, -8.4), r=2.0, piece="rcannon")],
    # on the cases' lids: they tip up and slide back 11 units over the breeches to fire, so nothing can stand on what's behind them
    pads=[dict(at=(8, 26, -4.4), size=(6, 6.8), piece="upcase2", drop=0, team=True), dict(at=(-8, 26, -4.4), size=(6, 6.8), piece="upcase2", drop=0, team=True)],
    back=dict(half=3.8, low=19, high=25.6, z=13, piece="torso"),
    leg=dict(at=(5, 7, 10), piece="lleg"),
    mat=("arctcam1", "arctcam2", "arctcam3", "arctcam4"),
)


def rate(out, spec):
    """The stock second barrel, but moved out so that it runs along the outside of the wide case and clears it when it opens."""
    moved = lambda x: dict(spec, guns=[dict(g, at=(s * x, 22.6, -8.4)) for g, s in zip(spec["guns"], (1, -1))])
    parts.rate(out, moved(10.6))
    for s, piece in ((1, "lcannon"), (-1, "rcannon")):  # a strut to the cannon, behind the case and under where its lid goes
        lo, hi = sorted((s * 8.6, s * 12.8))
        out.body(piece, "rate", parts.box((lo, 19.7, 0), (hi, 21, 1.4), parts.GUN))
    near = parts.Parts()  # Scrap's jammed feed hangs against the case
    parts.rate(near, moved(9))
    out.of["lcannon", "rate", (parts.SCRAP,)] = near.of["lcannon", "rate", (parts.SCRAP,)]


def crest(out, spec):
    """A foot under each of Legendary's fins, so that they stand on the unit when it has no plates."""
    for p in spec["pads"]:
        (x, y, z), low = p["at"], .5
        out.legendary(p["piece"], parts.wedge((x - .9, y - low, z - 1.2), (x + .9, y + 1.75, z + 4), parts.stripe(parts.LEGENDARY), 0, 0, 0, 0))


SPEC["makers"] = {"rate": rate}
SPEC["crest"] = crest


def splayed(a):
    """Its legs apart by so many degrees and its feet flat, as the original stands."""
    return {"lthigh": (0, 0, -a), "rthigh": (0, 0, a), "lfoot": (0, 0, a), "rfoot": (0, 0, -a)}


PICTURE = dict(
    yaw=2.52, el=.46, far=95,
    scale=1.6, foot=(28, 55),
    stance=splayed(11),
    clear=(1, 12), top=16, large_x=1,
    shadow=((-6, -4), (4, -13), (20, -22), (35, -26), (37, -12), (30, -2), (12, 3)),
    hide=["lfirept", "rfirept"],
)


def adjust(mods, tier):
    """The longer barrels, and what stands on its back or its sides, would go out of the frame."""
    if not mods:
        return {}
    if tier == 5:  # the fins
        return dict(scale=1.36, foot=(31, 54))
    if "dmg" in mods and tier:
        return dict(scale=1.46, foot=(31, 53))
    return dict(scale=1.46, foot=(31, 54))
