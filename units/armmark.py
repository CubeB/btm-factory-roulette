"""Marky: a radar Kbot, a narrow head between two dishes that spin end over end about an axis through y 15.6, z -.25 while the radar is on.

A dish sweeps a drum 8.4 in radius from x 7.5 to 11, which narrows to 2 at x 4 where it joins the head. So all parts stand on the head and the
shins, and keep inside of that. No dish carries any.
"""
from PIL import Image, ImageDraw, ImageFilter

import parts
from parts import GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, stripe, tube, wedge

CAMO = ("juncam01", "juncam03", "juncam04", "juncam03")
CROWN = (TEAM[0], "juncam01", TEAM[2], "juncam03")         # the player's colour on top, as on the head under it


def armour(out, spec):
    """A thick crown on the head, over the dishes' hubs, and a guard round each knee."""
    out.body("head", "arm", wedge((-5.3, 21, -6), (5.3, 23.9, 3.4), CROWN, 1.5, 1.5, 1.2, 1.2) + wedge((-4.1, 19.2, -3.6), (4.1, 21.1, 2.4), CAMO))
    out.band("head", "arm", lambda t: wedge((-4.5, 22.6, -2.6), (4.5, 24.4, -.6), t, .7, .7, .1, .1))
    for s, piece in ((1, "lshin"), (-1, "rshin")):
        X = lambda a, b: sorted((s * a, s * b))
        (a, b), (c, d), (e, f) = X(1.3, 8.6), X(7, 9.8), X(4, 5.8)
        l, r = (0, 1.3) if s > 0 else (1.3, 0)
        out.body(piece, "arm", wedge((a, 4.3, -7.4), (b, 8.5, -4.5), CAMO, .7, .7, 1.3, 0) + wedge((c, 2, -5.4), (d, 7, 2.2), CAMO, l, r, 1.2, 1))
        out.band(piece, "arm", lambda t: wedge((e, 4.6, -7.75), (f, 8.85, -4.7), t, .1, .1, 1.3, 0))
    out.broken("head", "arm", box((-4.6, 20.8, -4.4), (3.4, 22.2, 2.6), (TEAM[0],) + RUST[1:], .92, -.2) + box((-3.6, 21.6, -2.4), (.4, 22.7, .4), RUST, 1, -.2))
    out.broken("rshin", "arm", box((-9, 3.6, -7.2), (-2.4, 8.4, -5), RUST, .9, .2))


def speed(out, spec):
    """Two tall stacks behind the head, leaning out over the dishes."""
    at = lambda s, k: (s * (3.3 + 2.3 * k), 12.6 + 16.4 * k, 6.2 + 3.8 * k)
    faces = wedge((-3.6, 10.4, 3.6), (3.6, 17.6, 7.2), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .5, .5, 0, 1)
    for s in (1, -1):
        faces += tube(at(s, 0), at(s, .74), 1.6, 1.8, GUN) + tube(at(s, .87), at(s, 1), 1.95, 2.3, GUN, 8, HEAT)
    out.body("head", "spd", faces)
    out.band("head", "spd", lambda t: sum((tube(at(s, .74), at(s, .87), 2.2, 2.2, t) for s in (1, -1)), []))
    out.broken("lshin", "spd", box((7, .8, -6), (9.4, 7.6, -3.6), RUST, 1, .2) + box((2, 4.4, -7.4), (9.4, 6.6, -2.6), RUST, 1, -.16))


def repair(out, spec):
    """A nano tank across the back of the head, between the stacks, on a foot."""
    y, z, l = 25, 6, 4.2
    out.body("head", "rep", wedge((-1.4, 17.6, 3.4), (1.4, 24, 7.4), GUN, .2, .2, .6, 0) + tube((-l, y, z), (-l * .56, y, z), 1.6, 2.2, TEAM)
             + tube((l, y, z), (l * .56, y, z), 1.6, 2.2, TEAM) + tube((-l * .56, y, z), (l * .56, y, z), 2, 2, NANO))
    out.band("head", "rep", lambda t: tube((l * .42, y, z), (l * .6, y, z), 2.45, 2.45, t) + tube((-l * .42, y, z), (-l * .6, y, z), 2.45, 2.45, t))


def crest(out, spec):
    """Legendary: two gold fins on the head."""
    for s in (1, -1):
        lo, hi = sorted((s * 1.5, s * 2.8))
        out.legendary("head", wedge((lo, 20.6, -4), (hi, 29, 0), stripe(LEGENDARY), .3, .3, 1.5, .6, 2.6))


SPEC = dict(
    guns=[], pads=[], mat=CAMO,
    makers=dict(arm=armour, spd=speed, rep=repair), crest=crest,
    moves=[{"ldish": 90, "rdish": -90}, {"ldish": 215, "rdish": 145},
           {"head": (0, -15, 15), "lthigh": -35, "lshin": 60, "lfoot": -25, "rthigh": 15, "rshin": 68, "rfoot": 8, "ldish": 40, "rdish": -40},
           {"head": (0, 15, 15), "rthigh": -49, "rshin": 40, "rfoot": -8, "lthigh": 0, "lshin": 60, "lfoot": -54, "ldish": 130, "rdish": -130}],
)

# the shadow of the original, which is darker and sharper than most, in the large picture's place
SHADOW = [(13, 50), (24, 46), (39, 38), (55, 28), (66, 28), (66, 41), (55, 45), (50, 51), (42, 55), (34, 59), (26, 56), (20, 53)]


def scene(unit, size):
    """The grass sown again, with the shadow of the dishes on it."""
    pose, k = unit.pose, size / 64
    unit.pose = {n: v for n, v in pose.items() if n != "scene"}
    try:
        ground = unit.scene(size).convert("RGB")
    finally:
        unit.pose = pose
    dark = Image.new("L", (size, size))
    a, b = (.955, 2.6) if size == 64 else (1, 0)
    ImageDraw.Draw(dark).polygon([((x * a + b) * k, (y * a + b) * k) for x, y in SHADOW], fill=255)
    return Image.composite(ground.point(lambda c: round(c * .36)), ground, dark.filter(ImageFilter.GaussianBlur(.5 * k)))


PICTURE = dict(
    yaw=2.54, el=.47, far=45,                # worked out from the corners of the original
    scale=1.516, foot=(29.9, 48.5), large=dict(scale=1.587, foot=(29.1, 48.3)),  # the button has it a little smaller
    light=(80, 1.3, 94),
    clear=(1, 10), top=7, top_small=5,
    shadow=False, scene=scene,
    paint={"corv04a": "graynoise2", "corv04b": "graynoise3", "noise6c": "noise3b", "noise4b": "noise3b"},  # its dishes are plain, its nose and feet ribbed
)


def adjust(mods, tier):
    """Smaller with parts that stand over the dishes."""
    if not tier or not mods:
        return {}
    if tier == 5:
        return dict(scale=1.24, foot=(30.6, 51.4), large=dict(scale=1.587, foot=(30, 51.4)))
    if "spd" in mods:
        return dict(scale=1.3, foot=(30.6, 51), large=dict(scale=1.587, foot=(30, 51)))
    return dict(scale=1.4, foot=(30.6, 50), large=dict(scale=1.587, foot=(29.6, 50)))
