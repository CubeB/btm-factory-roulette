"""Goliath: a very heavy tank, wide and flat, with a round turret at its back and one short thick gun.

The turret swings round above the hull and the tracks, so what is on these stays below 12 and all that is taller goes with the turret."""
import numpy as np
from PIL import Image, ImageDraw

from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, stripe, tube, wedge

MAT = ("corcam5c", "corcam5c", "corcam5c", "noise3d")
SIDES = (1, -1)  # its left first


def damage(out, spec):
    """A thick sleeve over the thin barrel and a wide muzzle brake, just over the hull's top."""
    y = 14.7
    at = lambda z: (0, y, z)
    out.body("barrel", "dmg", tube(at(-3.6), at(-11.6), 2.2, 2.4, MAT) + tube(at(-13.6), at(-15.6), 2, 2, GUN) + tube(at(-15.6), at(-21.2), 2.9, 3.4, GUN, 8, BORE))
    out.band("barrel", "dmg", lambda t: tube(at(-11.6), at(-13.6), 2.8, 2.8, t))
    out.broken("barrel", "dmg", tube(at(-5.6), at(-11.2), 2.3, 2.1, RUST, 6) + tube(at(-11), (2.2, 13.6, -17.6), 1.6, 1.4, RUST, 6))


def rate(out, spec):
    """A second, thinner gun on the turret's left, out of an ammo box."""
    x, y = 6, 15.6
    out.body("sleeve", "rate", tube((x, y, 2), (x, y, -7), 1.4, 1.4, GUN) + tube((x, y, -7), (x, y, -12), 1.95, 1.95, GUN, 8, BORE)
             + wedge((3.5, 13.6, 1.2), (8.9, 21.8, 10), (TEAM[0], GUN[1], TEAM[2], VENT[3]), .3, .9, 1.1, .7))
    out.band("sleeve", "rate", lambda t: tube((x, y, -5), (x, y, -7), 2.1, 2.1, t) + wedge((3.35, 13.55, 4), (9.05, 22.1, 6.8), t, .3, .9))
    out.broken("sleeve", "rate", box((3.6, 15.8, 2), (7.8, 19.6, 9), (TEAM[0],) + RUST[1:], .85, -.2) + tube((5.8, 17.4, 2.4), (7.6, 16, -5.4), 1.4, 1.25, RUST, 6))


def armour(out, spec):
    """A sloped casing over each track, with a skirt outside it."""
    for s in SIDES:
        l, r = (.3, 3.4) if s > 0 else (3.4, .3)
        lo, hi = sorted((s * 9.4, s * 20.6))
        a, b = sorted((s * 19.4, s * 21.3))
        out.body("base", "arm", wedge((lo, 5.8, -17.4), (hi, 11.6, 16), MAT, l, r, 5, 2.4) + wedge((a, 1.8, -16), (b, 6.9, 14.8), MAT, 0 if s > 0 else .7, .7 if s > 0 else 0, 1.8, 1.2)
                 + wedge((lo + l + 1, 11.5, -1.6), (hi - r - 1, 11.9, 11.6), TEAM))
        out.band("base", "arm", lambda t: wedge((lo - (.2 if s < 0 else 0), 5.8, -9.4), (hi + (.2 if s > 0 else 0), 11.95, -5), t, l, r))
    out.broken("base", "arm", box((10.4, 8.2, -14.6), (18.6, 10, 1), RUST, .92, -.16) + box((12, 9.8, -9.6), (16.6, 11, -3), RUST, 1, -.16))


def speed(out, spec):
    """Two exhausts at the back corners of the turret, on a manifold. Scrap: a split pipe on a track."""
    out.body("turret", "spd", wedge((-8.4, 12.4, 11.6), (8.4, 15.6, 16.8), (TEAM[0], TEAM[1], TEAM[1], VENT[3]), .7, .7, .5, 1))
    for s in SIDES:
        p, q = np.array([s * 6.4, 14, 14.2]), np.array([s * 9, 24.6, 18.4])
        at = lambda n: p + (q - p) * n
        out.body("turret", "spd", tube(p, at(.58), 2, 2.1, GUN) + tube(at(.76), q, 2.3, 2.75, GUN, 8, HEAT))
        out.band("turret", "spd", lambda t: tube(at(.58), at(.76), 2.65, 2.65, t))
    out.broken("base", "spd", tube((14, 9.8, 4), (14, 9.8, 14), 2.2, 2.2, RUST, 6) + tube((14, 10, 13.4), (17.4, 7.4, 21), 1.9, 1.8, RUST, 6))


def repair(out, spec):
    """A nano tank across the top of the turret."""
    y, z, l = 23, 9.4, 6.2
    out.body("turret", "rep", wedge((-3.4, 19.4, z - 2.6), (3.4, 21.8, z + 2.6), TEAM, .5, .5)
             + sum((tube((s * l, y, z), (s * l * .55, y, z), 2.1, 2.8, TEAM) for s in SIDES), []) + tube((-l * .55, y, z), (l * .55, y, z), 2.5, 2.5, NANO))
    out.band("turret", "rep", lambda t: sum((tube((s * l * .43, y, z), (s * l * .61, y, z), 3, 3, t) for s in SIDES), []))


def crest(out, spec):
    """Legendary's fins stand on the ends of the turret's wings and turn with it."""
    for s in SIDES:
        lo, hi = sorted((s * 8.2, s * 9.7))
        out.legendary("turret", wedge((lo, 13.4, 5), (hi, 22.6, 10), stripe(LEGENDARY), .3, .3, 2.2, .6, 2.6))


SPEC = dict(guns=[dict(at=(0, 14.5, -10), r=1.2, piece="barrel")], mat=MAT, makers=dict(dmg=damage, rate=rate, arm=armour, spd=speed, rep=repair), crest=crest,
            moves=[{"turret": (0, 90, 0)}, {"turret": (0, -50, 0), "sleeve": -20}, {"turret": (0, 180, 0)}, {"sleeve": 8}])

# where the unit and its shadow are in the game's picture, in its own pixels
STOOD = ((4, 50), (9, 57), (34, 70), (49, 72), (72, 77), (78, 71), (95, 55), (95, 38), (82, 28), (64, 21), (50, 19), (44, 29), (24, 41))


def scene(unit, size):
    """The game's picture with ground laid where the unit stood, in patches from the same rows, large enough to keep its slanting streaks.
    The button is a cut from the picture, and so is ours."""
    import make_files as m
    p = np.array(m.pcx(f"unitpics/{unit.name}.pcx").convert("RGB")).astype(float)
    r, there = np.random.default_rng(4), Image.new("L", (96, 96))
    ImageDraw.Draw(there).polygon(STOOD, fill=1)
    there = np.array(there) > 0
    free = ~there
    free[:, 95] = free[95] = False
    o = p.copy()
    for y in range(18, 80, 3):
        for x in range(0, 96, 5):
            h, w = min(5, 96 - y), min(8, 96 - x)
            if not there[y:y + h, x:x + w].any():
                continue
            for near in range(200):
                row, at = y + int(r.integers(-2 - near // 12, 3 + near // 12)), int(r.integers(0, 96 - w))
                if 17 <= row <= 95 - h and free[row:row + h, at:at + w].all():
                    o[y:y + h, x:x + w] = np.where(there[y:y + h, x:x + w, None], p[row:row + h, at:at + w], o[y:y + h, x:x + w])
                    break
    i = Image.fromarray(o.astype(np.uint8))
    return i.resize((size, size), Image.BICUBIC) if size > 64 else i.crop((5, 7, 89, 91)).resize((size, size), Image.LANCZOS)


PICTURE = dict(
    yaw=2.65, el=.45, far=60,
    scale=1.08, foot=(33.6, 36),
    large=dict(scale=.95, foot=(32.8, 36.8)),
    scene=scene, light=(80, 1.2, 70),
    paint={"corsea12a": "graynoise1", "corsea12b": "graynoise4", "corsea3b": "corve02b", "corsea3c": "corve01c", "32xlogos": "graynoise3", "32xgouraud": "graynoise4", "solid3a": "graynoise4",
           "corcam6c": "corcam6b", "core32lt": "graynoise2", "graynoise2": "graynoise2", "graynoise3": "graynoise3"},
    shadow=((-24, 1), (-6, 11), (18, 15), (29, 0), (29, -13), (18, -18), (0, -12)),
    hide=["flare"],
)
