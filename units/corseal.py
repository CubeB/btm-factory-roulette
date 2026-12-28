"""Crock: a flat amphibious tank between two big square tracks, with a low turret at the back of its deck and two guns side by side.

The guns swing round less than a unit above the tracks, so what is on the tracks stays below 11.8, what is on the guns stays above it, and
all that is taller goes with the turret. The turret is the only thing in the player's colour."""
import numpy as np

from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, stripe, tube, wedge

MAT = ("corsea1b", "corsea1b", "corsea1c", "noise3b")
PALE = ("graynoise1", "graynoise1", "graynoise2", "graynoise4")
SIDES = (1, -1)  # its left first: the near one in the picture


def damage(out, spec):
    """A thick sleeve over each thin barrel and a wide muzzle brake, a little higher than the barrel to clear the tracks."""
    for n, s in ((2, 1), (1, -1)):
        at = lambda z: (s * 3, 14.4, z)
        out.body(f"barrel{n}", "dmg", tube(at(-7.6), at(-13), 1.8, 1.95, MAT) + tube(at(-14.8), at(-16.2), 1.7, 1.7, GUN) + tube(at(-16.2), at(-23.8), 2.25, 2.7, PALE, 8, BORE))
        out.band(f"barrel{n}", "dmg", lambda t: tube(at(-13), at(-14.8), 2.5, 2.5, t))
    out.broken("barrel2", "dmg", tube((2.9, 12.9, -9.6), (2.9, 12.9, -14.6), 1.7, 1.6, RUST, 6) + tube((2.9, 12.9, -14.2), (4.8, 11.6, -20), 1.25, 1.15, RUST, 6))


def rate(out, spec):
    """A second, thinner gun outside each of the two, out of an ammo box on the turret's shoulder."""
    for n, s in ((2, 1), (1, -1)):
        x, y = s * 7.4, 14.6
        lo, hi = sorted((s * 4.8, s * 10.2))
        l, r = (.3, .8) if s > 0 else (.8, .3)
        out.body(f"sleeve{n}", "rate", tube((x, y, 1.6), (x, y, -8), 1.25, 1.25, GUN) + tube((x, y, -8), (x, y, -12.6), 1.8, 1.8, GUN, 8, BORE))
        out.body("turret", "rate", wedge((lo, 11.3, .2), (hi, 17.4, 7.6), (TEAM[0], VENT[1], TEAM[2], VENT[3]), l, r, .8, .6))
        out.band("turret", "rate", lambda t: wedge((lo - .15, 11.3, 1.8), (hi + .15, 17.75, 4.8), t, l, r))
    out.broken("turret", "rate", box((5, 11.6, 1), (8.8, 15.2, 6.8), (TEAM[0],) + RUST[1:], .85, -.2))
    out.broken("sleeve2", "rate", tube((7, 13.4, 1.4), (8.6, 12.4, -6.6), 1.1, 1, RUST, 6))


def armour(out, spec):
    """A sloped casing over the middle of each track, with a skirt outside it."""
    for s in SIDES:
        l, r = (.5, 2.4) if s > 0 else (2.4, .5)
        lo, hi = sorted((s * 11.1, s * 20.6))
        a, b = sorted((s * 19.4, s * 21.6))
        out.body("base", "arm", wedge((lo, 7, -15.4), (hi, 11.7, 11), MAT, l, r, 1.6, 1.2)
                 + wedge((a, 1.8, -13), (b, 8.2, 10), MAT, 0 if s > 0 else .6, .6 if s > 0 else 0, 1.2, .6))
        out.band("base", "arm", lambda t: wedge((lo, 7, -9.4), (hi + .2 * (s > 0), 11.95, -5), t, l, r))
    out.broken("base", "arm", box((11.6, 9.4, -13), (20, 11, 3), RUST, .92, -.14) + box((13, 10.9, -8), (17.6, 11.7, 0), RUST, 1, -.14))


def speed(out, spec):
    """An exhaust out of the back of each track, from a housing on its end."""
    for s in SIDES:
        x = s * 15.3
        at = lambda z: (x, 9, z)
        out.body("base", "spd", wedge((x - 3.7, 6.6, 11.4), (x + 3.7, 11.7, 19), (TEAM[0], TEAM[1], TEAM[1], VENT[3]), .8, .8, 1.2, 1.4)
                 + tube(at(18), at(20), 2.4, 2.4, GUN) + tube(at(24), at(30.4), 2.5, 2.8, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(20), at(24), 2.9, 2.9, t))
    out.broken("base", "spd", tube((15.3, 9.6, 10), (15.3, 9.6, 20), 2.1, 2.1, RUST, 6) + tube((15.3, 9.8, 19.4), (18.6, 7, 27), 1.9, 1.7, RUST, 6))


def repair(out, spec):
    """A nano tank across the back of the turret."""
    y, z, l = 15, 10.2, 7
    out.body("turret", "rep", wedge((-3, 11.4, z - 2), (3, y - 1, z + 1.6), TEAM, .4, .4)
             + sum((tube((s * l, y, z), (s * l * .55, y, z), 1.8, 2.5, TEAM) for s in SIDES), []) + tube((-l * .55, y, z), (l * .55, y, z), 2.2, 2.2, NANO))
    out.band("turret", "rep", lambda t: sum((tube((s * l * .43, y, z), (s * l * .63, y, z), 2.7, 2.7, t) for s in SIDES), []))


def crest(out, spec):
    """Legendary's fins stand on the turret, as the guns would knock them off the tracks."""
    for s in SIDES:
        out.legendary("turret", wedge((s * 3.2 - .7, 13, 4), (s * 3.2 + .7, 19.6, 7.4), stripe(LEGENDARY), .2, .2, 1.4, .3, 1.6))


SPEC = dict(
    guns=[dict(at=(2.9, 12.6, -16), r=.9, piece="barrel2"), dict(at=(-2.9, 12.6, -16), r=.9, piece="barrel1")],
    mat=MAT,
    makers=dict(dmg=damage, rate=rate, arm=armour, spd=speed, rep=repair),
    crest=crest,
    moves=[{"turret": (0, 90, 0)}, {"turret": (0, -130, 0), "sleeve1": -20, "sleeve2": -20}, {"turret": (0, 180, 0)}, {"turret": (0, 15, 0), "sleeve1": -15, "sleeve2": -15}],
)

# the tank and its shadow in the game's 96 pixel picture, and how the 64 pixel button is cut from that
SHAPE = [(12, 52), (12, 59), (29, 70), (44, 71), (53, 78), (64, 79), (74, 75), (84, 69), (93, 61), (93, 46), (82, 43), (82, 38), (72, 38), (64, 38), (57, 35), (49, 35), (40, 37)]
LEFT, TOP, STEP = 8.9, 15.6, 1.247


def desert(unit, size):
    """The original's ground with the tank and its shadow cleaned out: the colours beside it run in, with the ground's own grain."""
    from gui import pcx
    from PIL import Image, ImageDraw, ImageFilter
    small = size <= 64
    p = np.array((unit.button() if small else pcx(f"unitpics/{unit.name}.pcx")).convert("RGB")).astype(float)
    n = len(p)
    gone = Image.new("L", (n, n))
    ImageDraw.Draw(gone).polygon([((x - LEFT) / STEP, (y - TOP) / STEP) if small else (x, y) for x, y in SHAPE], fill=255)
    gone = np.array(gone.filter(ImageFilter.MaxFilter(3))) > 0
    if small:
        p = np.pad(p[1:63, 1:63], ((1, 1), (1, 1), (0, 0)), "edge")
    # the ground's own colour, without what the tank would bleed into it
    bell = np.exp(-np.subtract.outer(np.arange(n), np.arange(n)) ** 2 / 8.)
    blur = lambda a: bell @ a @ bell
    free = blur(~gone * 1.) + 1e-6
    soft = np.stack([blur(p[..., c] * ~gone) / free for c in range(3)], -1)
    o = np.where(gone[..., None], p[~gone].mean(0), soft)
    for _ in range(2500):
        q = np.pad(o, ((1, 1), (1, 1), (0, 0)), "edge")
        o[gone] = ((q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 4)[gone]
    grain, r = p - soft, np.random.default_rng(4)
    open_rows = np.flatnonzero((~gone).sum(1) >= n // 8)
    for y in range(n):                                      # the grain of the same row, or of the nearest with enough open ground
        row = open_rows[abs(open_rows - y).argmin()]
        ground = np.flatnonzero(~gone[row])
        for x in np.flatnonzero(gone[y]):
            p[y, x] = o[y, x] + grain[row, r.choice(ground[np.argsort(abs(ground - x))[:n // 8]])]
    return Image.fromarray(np.clip(p, 0, 255).astype(np.uint8)).resize((size, size), Image.LANCZOS)


SCALE, FOOT = 1.0, (32.8, 35.8)
wide = lambda foot: ((LEFT + STEP * foot[0]) * 2 / 3, (TOP + STEP * foot[1]) * 2 / 3)     # a place in the button, in the large picture

TAN = "tan 32xlogos"        # the original picture was taken of a tan player's tank, and the game has that paint too

PICTURE = dict(
    yaw=2.53, el=.53, far=80, scale=SCALE, foot=FOOT,
    large=dict(scale=SCALE * STEP * 2 / 3, foot=wide(FOOT)),
    shadow=((-8, 10), (12, 13), (25, 8), (34, -2), (34, -12), (26, -17), (0, -8)), scene=desert, light=(85, 1.35, 66),
    paint={"32xlogos": TAN, "32xgouraud": "corve01d", "tredside1": "tredside2", "corsea12b": "corsea12c"},
    hide=["flare1", "flare2"],
)


def adjust(mods, tier):
    """The exhausts come close to the frame on the right."""
    import sprites
    if TAN not in sprites.lib.tex:
        data, frames = sprites.lib.tex["32xlogos"]
        sprites.lib.tex[TAN] = data, frames[9:]
    return dict(scale=.93, foot=(30.5, 37)) if "spd" in mods and tier else {}
