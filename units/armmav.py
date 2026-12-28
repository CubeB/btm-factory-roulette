"""Maverick: its pistols are in its hands only while it aims, and hidden otherwise, so the gun parts go on its forearms, which always show.
Its arms hang at rest and swing up to aim: what is ahead on an arm at rest is on top then."""
import numpy as np
from PIL import Image, ImageDraw

import parts
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, stripe, tube, wedge

ARMS = ((-1, "r"), (1, "l"))


def across(s, a, b, y0, y1, z0, z1, tx, inner=0., outer=0., f=0., k=0., shift=0.):
    """A wedge from a to b out from the middle, on side `s`."""
    lo, hi = sorted((s * a, s * b))
    return wedge((lo, y0, z0), (hi, y1, z1), tx, inner if s > 0 else outer, outer if s > 0 else inner, f, k, shift)


def damage(out, spec):
    """A heavy barrel out of the end of each forearm, beside the pistol. It clears the boots when the arm hangs."""
    for s, side in ARMS:
        x, z, arm = s * 11.9, 2.6, side + "arm"
        down = lambda a, b, r, q, tx, *end: tube((x, a, z), (x, b, z), r, q, tx, 8, *end)
        out.body(arm, "dmg", down(16, 9.6, 2.9, 2.9, spec["mat"]) + down(8, 5, 2.2, 2.2, GUN) + down(5, 1, 2.8, 3.1, GUN, BORE))
        out.band(arm, "dmg", lambda t: down(9.6, 8, 3.1, 3.1, t))
        if s < 0:
            out.broken(arm, "dmg", down(14, 8.6, 2.9, 2.6, RUST) + tube((x, 9, z), (x - 1.8, 3.4, z - 1), 1.6, 1.5, RUST, 6))


def rate(out, spec):
    """A second, thin barrel on the outside of each forearm, under an ammo box whose band is on top when the arm aims."""
    for s, side in ARMS:
        x, z, arm = s * 16.8, 2.6, side + "arm"
        out.body(arm, "rate", tube((x, 14, z), (x, 4.4, z), 1.5, 1.4, GUN, 8, BORE)
                 + across(s, 13.4, 19, 12.6, 21, -.8, 6, (TEAM[0], VENT[1], TEAM[2], VENT[3]), 0, .9, .6, .6))
        out.band(arm, "rate", lambda t: across(s, 13.8, 18.8, 15.4, 17.8, -1.3, 1, t))
        if s < 0:
            out.broken(arm, "rate", box((-18.4, 13, -.2), (-13.4, 19.6, 5), (TEAM[0],) + RUST[1:], .85, -.3) + box((-17.6, 6.4, 1.2), (-15.2, 14, 3.8), RUST, 1, .25))


def armour(out, spec):
    """A plate over the top and one down the front of each shoulder: the front one is on top when the arm aims."""
    for s, side in ARMS:
        piece = side + "shoulder"
        out.body(piece, "arm", across(s, 7, 15.6, 32, 35, -3, 7.9, spec["mat"], .5, 2.4, 1.8, 1.4) + across(s, 7.4, 15.2, 23.4, 32.2, -3.6, -.9, spec["mat"], .3, .3, 0, 0)
                 + across(s, 8.4, 11, 34.9, 35.2, -.6, 6, TEAM))
        out.body(side + "uparm", "arm", across(s, 13.8, 15.6, 22.6, 31.8, -.8, 6.6, spec["mat"], 0, .4, .3, .3))
        out.band(piece, "arm", lambda t: across(s, 11.2, 12.8, 34.9, 35.4, -1.1, 6.3, t) + across(s, 11.2, 12.8, 23.6, 32, -4, -3, t))
        if s < 0:
            out.broken(piece, "arm", box((-15, 31.9, -1.6), (-7.4, 33.5, 6.6), RUST, .92, .22) + box((-12.4, 33.2, .4), (-8.6, 34.3, 4), TEAM, 1, .22))


def speed(out, spec):
    """Two stacks on its back, tall enough to be seen at either side of its head."""
    faces, at = wedge((-4.6, 22.6, 5.3), (4.6, 28.6, 8.6), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .4, .4, 0, 1), lambda s, k: (s * (4.4 + 3.6 * k), 24 + 16 * k, 8.4 + 3.4 * k)
    for s in (1, -1):
        faces += tube(at(s, 0), at(s, .74), 1.8, 1.9, GUN) + tube(at(s, .86), at(s, 1), 2.1, 2.4, GUN, 8, HEAT)
    out.body("torso", "spd", faces)
    out.band("torso", "spd", lambda t: sum((tube(at(s, .74), at(s, .86), 2.3, 2.3, t) for s in (1, -1)), []))
    small = parts.Parts()
    parts.speed(small, spec)
    out.broken("llegmain", "spd", small.of["llegmain", "spd", (parts.SCRAP,)])


def repair(out, spec):
    """A nano tank held up behind the head, between the stacks."""
    y, z, l = 36.6, 7.6, 5
    out.body("torso", "rep", wedge((-1.8, 25, 5), (1.8, 35.4, 9.4), GUN, .2, .2, .8, 0) + tube((-l, y, z), (-l * .54, y, z), 1.9, 2.5, TEAM)
             + tube((l, y, z), (l * .54, y, z), 1.9, 2.5, TEAM) + tube((-l * .54, y, z), (l * .54, y, z), 2.2, 2.2, NANO))
    out.band("torso", "rep", lambda t: tube((l * .42, y, z), (l * .6, y, z), 2.7, 2.7, t) + tube((-l * .42, y, z), (-l * .6, y, z), 2.7, 2.7, t))


def crest(out, spec):
    """Legendary's fins stand on the body, so that they stay up when the arms aim."""
    for s in (1, -1):
        out.legendary("torso", across(s, 4.9, 6.7, 28.6, 37.6, -1.6, 4, stripe(LEGENDARY), .4, .4, 1.8, .8, 2.4))


SPEC = dict(
    leg=dict(at=(4.4, 13, 2.4), piece="llegmain"),
    back=dict(half=5, low=20, high=29, z=5.9, piece="torso"),
    mat=("arm3d", "armcam4b", "armcam4c", "armcam4c"),
    makers={"dmg": damage, "rate": rate, "arm": armour, "spd": speed, "rep": repair},
    crest=crest,
    moves=[{"rshoulder": -90, "lshoulder": -90}, {}, {"torso": (0, 50, 0), "rshoulder": -90, "lshoulder": -90},
           {"rlegmain": -30, "llegmain": 20, "rshoulder": 24, "lshoulder": -24, "luparm": (0, 0, -12), "ruparm": (0, 0, 12)}],
)

# what the unit and its shadow cover in the original picture, in its 96 columns and rows
UNIT = [(34, 9), (47, 9), (49, 11), (62, 11), (72, 20), (79, 32), (97, 32), (97, 58), (82, 58), (66, 70), (65, 82), (45, 84), (44, 89), (28, 89), (17, 78), (22, 60), (22, 48),
        (12, 36), (11, 24), (22, 16), (32, 24)]
# the same in the 64 pixel button
SMALL = [(18, 1), (32, 1), (46, 2), (57, 10), (60, 20), (64, 20), (64, 42), (50, 48), (46, 60), (30, 64), (15, 64), (7, 54), (13, 42), (10, 28), (3, 22), (3, 12), (12, 6), (18, 10)]


def scene(unit, size):
    """The original's slope with the Maverick taken out: each row filled from what is left of it at both sides, the nearer the likelier."""
    import make_files as m
    p = np.array((m.pcx(f"unitpics/{unit.name}.pcx") if size > m.SMALL else unit.button()).convert("RGB"))
    n, r = p.shape[0], np.random.default_rng(4)
    k = n / 96
    hole = Image.new("L", (n, n))
    ImageDraw.Draw(hole).polygon(UNIT if size > m.SMALL else SMALL, fill=255)
    hole, o = np.array(hole) > 0, p.copy()
    for y in range(n):
        xs = np.flatnonzero(hole[y])
        if not len(xs):
            continue
        x, end = xs[0], xs[-1] + 1
        first, last = x, end
        while x < end:
            w = min(int(r.integers(2, 6)), end - x)
            right = n - 2 - last > 8 * k and r.random() < (x - first) / (last - first)
            row = at = int(np.clip(y + r.integers(-1, 2), 2, n - 3))
            a, b = (last, n - 2) if right else (2, first)
            some = [c for c in range(a, b - w) if not hole[row, c:c + w].any()]
            for row in (y + d * q for d in range(2, 30) for q in (1, -1)) if not some else ():  # no room here: from the nearest row with some
                if 2 <= row < n - 2 and not some:
                    at, some = row, [c for c in range(2, n - 2 - w) if not hole[row, c:c + w].any()]
            c = int(r.choice(some))
            o[y, x:x + w] = p[at, c:c + w]
            x += w
    return Image.fromarray(o).resize((size, size), Image.LANCZOS)


PICTURE = dict(
    yaw=3.76, el=.57, far=95,
    scale=1.36, foot=(24.5, 55),
    large=dict(scale=1.15, foot=(27.5, 51.7)),
    stance={"rshoulder": -86, "rarm": (-12, 0, 14), "lshoulder": -63, "larm": (-32, 0, 14)},   # both pistols out, side by side
    scene=scene,
    paint={"32xgouraud": "arctcam3", "32xlogos": "arctcam3", "noise3c": "arctcam4", "noise4b": "noise4c", "arm3d": "armcam4b"},
    light=(80, 1.4, 86),
    shadow=[(-6, 1), (8, -12), (22, -33), (42, -35), (42, -12), (30, -5), (18, 3)],
    hide=["flare1", "flare2", "rgunhide", "lgunhide"],
)


def adjust(mods, tier):
    """Its size, and with barrels on, its forearms straight, as those show better from the side than end on."""
    out = framed(mods, tier)
    if {"dmg", "rate"} & set(mods):
        out["stance"] = {"rshoulder": -86, "lshoulder": -63}
    return out


def framed(mods, tier):
    """Smaller with parts on, so that they stay in the frame: the stacks, the tank and Legendary's fins stand over the head."""
    if not mods:
        return {}
    x = 27 if "arm" in mods else 25  # the plate on its right shoulder reaches out to the left
    if not tier:
        return dict(scale=1.26, foot=(x + .5, 54.5))
    if tier == 5 or {"spd", "rep"} & set(mods):
        return dict(scale=1.14 if {"dmg", "rate"} & set(mods) else 1.18, foot=(x, 56), large=dict(scale=1.15, foot=(28, 54)))
    return dict(scale=1.17 if len(mods) > 1 else 1.22, foot=(x, 54), large=dict(scale=1.15, foot=(27.5, 52)))
