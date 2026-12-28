"""A.K.: two lasers for forearms, hung from square shoulders of the player's colour, and a long head over a narrow body."""
SPEC = dict(
    guns=[dict(at=(8.5, 13.4, -9.4), r=1.9, piece="lloarm"), dict(at=(-8.5, 13.4, -9.4), r=1.9, piece="rloarm")],
    # the skirts end above the ammo boxes on the forearms
    pads=[dict(at=(7.6, 20.4, 3.4), size=(5.6, 5.4), piece="luparm", team=True, drop=4), dict(at=(-7.6, 20.4, 3.4), size=(5.6, 5.4), piece="ruparm", team=True, drop=4)],
    back=dict(half=3.9, low=14, high=22, z=8.9, piece="torso"),
    leg=dict(at=(-4.9, 7, 6), piece="rleg"),  # the right one: the rust on the left forearm would hide the other
    mat=("graynoise3", "metal3c", "metal3b", "noise6a"),
)


def repair(out, spec):
    """The stock tank, but wider, with more of it green, and further back: it stands on a block of the player's colour behind the long head and shows at its sides."""
    from parts import GUN, NANO, TEAM, tube, wedge
    y, z = 23.7, 9.1
    out.body("torso", "rep", wedge((-3.7, 20.2, 7), (3.7, 22.8, 11.3), TEAM, .3, .3) + tube((-4.4, y, z), (4.4, y, z), 2.1, 2.1, NANO)
             + tube((-6.4, y, z), (-4.6, y, z), 1.8, 2.3, TEAM) + tube((6.4, y, z), (4.6, y, z), 1.8, 2.3, TEAM))
    out.band("torso", "rep", lambda t: tube((3.9, y, z), (4.7, y, z), 2.45, 2.45, t) + tube((-3.9, y, z), (-4.7, y, z), 2.45, 2.45, t))


SPEC["makers"] = {"rep": repair}


def arms(a):
    return {"lloarm": a, "rloarm": a, "head": 8}


PICTURE = dict(
    yaw=2.35, el=.45, far=95,
    scale=1.78, foot=(27.5, 52.7),
    stance=arms(87),
    clear=(1, 12), top=16, large_x=0,
    shadow=((-6, 1), (8, -6), (24, -21), (38, -20), (37, -10), (28, 0), (14, 3)),
    light=(80, 1.7, 115),
    hide=["lfire", "rfire"],
)


def adjust(mods, tier):
    """The longer barrels would go into the ground with its arms down, and what stands on its back or shoulders out of the frame."""
    m = set(mods)
    if not tier:  # the rust on its forearm, clear of the ground
        return dict(stance=arms(36 if "dmg" in m else 52), scale=1.66, foot=(31, 52)) if {"dmg", "rate"} & m else {}
    out = {}
    if "dmg" in m:
        out = dict(stance=arms(38), scale=1.55, foot=(33, 50))
    elif "rate" in m:
        out = dict(stance=arms(62), scale=1.64, foot=(30, 51.5))
    if tier == 5 or {"spd", "rep"} & m:
        out.update(scale=1.5 if len(m) == 1 else 1.45, foot=(31, 51))
    return out
