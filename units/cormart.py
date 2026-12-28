"""Pillager: a wide, low hull between two tracks, with a long gun rocking between the turret's two cheeks.

The gun swings right round and tips up, its breech going down between the tracks, so what is on the hull stays below 12 and all that
is taller goes with the turret or the gun. The unit's left is the near side in the button, and its right in the large picture."""
import numpy as np
from PIL import Image

from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, stripe, tube, wedge

STEEL = ("metal3b", "metal3c", "metal3c", "metal3d")
CASE = ("32xlogos", "cocam9a", "cocam9b", "noise3d")  # the tracks' own: the player's colour on top and camouflage round it
SIDES = (1, -1)


def damage(out, spec):
    """A thick sleeve along the front of the gun and a wide muzzle brake."""
    at = lambda z: (0, 16.1, z)
    out.body("barrel", "dmg", tube(at(-10), at(-20), 2.5, 2.8, STEEL) + tube(at(-22), at(-25), 2.3, 2.3, GUN) + tube(at(-25), at(-31), 3.1, 3.6, GUN, 8, BORE))
    out.band("barrel", "dmg", lambda t: tube(at(-20), at(-22), 3.3, 3.3, t))
    out.broken("barrel", "dmg", tube(at(-16), at(-24.6), 2.7, 2.5, RUST, 6) + tube(at(-24.4), (1.6, 13.8, -30.6), 1.8, 1.7, RUST, 6))


def rate(out, spec):
    """A second, thinner gun above the first and to its left, out of an ammo box. They tip up with the gun."""
    x, y = 5, 19.9
    out.body("sleeve", "rate", tube((x, y, -3), (x, y, -14), 1.4, 1.4, GUN) + tube((x, y, -14), (x, y, -18.6), 2, 2, GUN, 8, BORE)
             + wedge((2.2, 17, -4), (7.8, 22.8, 5), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .4, .8, 1.2, .6))
    out.band("sleeve", "rate", lambda t: wedge((2.1, 16.9, -1.2), (7.95, 23.1, 1.6), t, .4, .8))
    out.broken("sleeve", "rate", box((2.6, 16.4, -3), (7, 21, 4.4), (TEAM[0],) + RUST[1:], .85, -.25) + tube((5, 18.4, -2.6), (6.8, 16.6, -10.4), 1.2, 1.1, RUST, 6))


def armour(out, spec):
    """A sloped casing over each track, with a skirt outside it."""
    for s in SIDES:
        l, r = (.4, 1.8) if s > 0 else (1.8, .4)
        lo, hi = sorted((s * 9.4, s * 18))
        a, b = sorted((s * 16.6, s * 18.6))
        out.body("base", "arm", wedge((lo, 6.4, -16.4), (hi, 11.2, 16.4), CASE, l, r, 4.6, 4) + wedge((a, 2.2, -13.4), (b, 7.6, 13.4), CASE, 0 if s > 0 else .5, .5 if s > 0 else 0, 1.4, 1.4))
        out.band("base", "arm", lambda t: wedge((lo - (.2 if s < 0 else 0), 6.4, -7.6), (hi + (.2 if s > 0 else 0), 11.5, -4.6), t, l, r))
        # Scrap's leave the player's colour on top alone: a crooked plate over the front of each track, and one hanging at its side
        a, b = sorted((s * 9.8, s * 17.8))
        out.broken("base", "arm", wedge((a, 3.2, -20.4), (b, 9.2, -12.4), RUST, .5, .5, 6.2, 0))
        a, b = sorted((s * 17, s * 18.4))
        out.broken("base", "arm", box((a, 1.4, -8), (b, 7.4, 5), RUST, .95, .16 * s))


def speed(out, spec):
    """An exhaust standing behind each cheek, turning with the turret. Scrap: a short bent one."""
    for s in SIDES:
        p, q = np.array([s * 5.4, 13, 7.6]), np.array([s * 7.8, 23.6, 13])
        at = lambda n: p + (q - p) * n
        lo, hi = sorted((s * 3.5, s * 7.4))
        out.body("turret", "spd", wedge((lo, 11.4, 4), (hi, 15, 10), (TEAM[0], TEAM[1], TEAM[2], VENT[3]), .4, .4, .4, .6)
                 + tube(p, at(.56), 1.7, 1.8, GUN) + tube(at(.76), q, 2, 2.35, GUN, 8, HEAT))
        out.band("turret", "spd", lambda t: tube(at(.56), at(.76), 2.3, 2.3, t))
        out.broken("turret", "spd", tube((s * 5, 11.6, 5.4), (s * 5.2, 16.4, 8), 1.6, 1.6, RUST, 6) + tube((s * 5.2, 16.2, 7.8), (s * 7.4, 17, 12.6), 1.5, 1.4, RUST, 6))


def repair(out, spec):
    """A nano tank lying across the hull's front, under the gun. Its back is at z -10.8: the breech comes down behind it when the gun
    points backwards and up. It stands on the two points of the hull, as there is nothing in the middle there."""
    y, z, l = 8.9, -13.7, 9.2
    out.body("base", "rep", sum((wedge((min(s * 3.6, s * 7.4), 4, z - 1.4), (max(s * 3.6, s * 7.4), y - .8, z + 2.4), GUN, .3, .3, .3, .3) for s in SIDES), [])
             + sum((tube((s * l, y, z), (s * l * .76, y, z), 1.9, 2.5, TEAM) for s in SIDES), []) + tube((-l * .76, y, z), (l * .76, y, z), 2.5, 2.5, NANO))
    out.band("base", "rep", lambda t: sum((tube((s * l * .66, y, z), (s * l * .8, y, z), 2.85, 2.85, t) for s in SIDES), []))


def crest(out, spec):
    """Legendary's fins stand on the gun's housing, short of its end so as to clear the nano tank when the gun points backwards and up."""
    for x in (2.3, -2.3):
        out.legendary("sleeve", wedge((x - .5, 18.6, 5.9), (x + .5, 25, 10.1), stripe(LEGENDARY), .2, .2, 1.8, .5, 1.3))


SPEC = dict(guns=[dict(at=(0, 16.1, -25.7), r=1.5, piece="barrel")], mat=CASE, makers=dict(dmg=damage, rate=rate, arm=armour, spd=speed, rep=repair), crest=crest,
            moves=[{"sleeve": -35}, {"turret": (0, 90, 0), "sleeve": -35}, {"turret": (0, -40, 0), "sleeve": -10}, {"turret": (0, 180, 0), "sleeve": -40}])


def clean(y, size):
    """The columns of a row, of 64 or 96, with only ground in them."""
    if size == 96:
        return 1, 24
    return (1, 63) if y < 12 else (53, 63) if y < 29 else (1, 15) if y < 39 else (1, 28)


def scene(unit, size):
    """The original's ground with no unit. The two pictures were taken from different sides, and the gun of the button's
    reaches both its edges, so the ground beside it comes from whichever side is free."""
    from gui import pcx
    p = np.array(unit.button() if size == 64 else pcx(f"unitpics/{unit.name}.pcx").convert("RGB")).astype(float)
    full, r = len(p), np.random.default_rng(4)
    top = 0 if size == 64 else 8  # the sky
    edge = round(top * size / full)
    o = np.zeros((size, size, 3))
    if edge:
        o[:edge] = np.array(Image.fromarray(p[:top].astype(np.uint8)).resize((size, edge), Image.LANCZOS))
    for y in range(edge, size):
        x = 0
        while x < size:
            row = min(full - 2, max(top, 1, round(y * full / size) + int(r.integers(-1, 2))))
            if size == 64 and 29 <= row < 33:  # the end of the gun is here
                row = int(r.integers(33, 36))
            a, b = clean(row, full)
            w = min(int(r.integers(3, 7)), size - x, b - a)
            at = int(r.integers(a, b - w + 1))
            o[y, x:x + w] = p[row, at:at + w]
            x += w
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))


PICTURE = dict(
    yaw=2.05, el=.6, far=45, scale=.8, foot=(37.2, 32.4), stance={"sleeve": 5},
    shadow=((0, 8), (8, 15), (24, 14), (30, 4), (30, -9), (18, -9)),
    large=dict(yaw=3.88, el=.65, far=59, scale=.575, foot=(29.4, 33.2), stance={}, shadow=((-2, 5), (6, 6), (22, 4), (27, 2), (20, -10), (10, -10))),
    scene=scene, light=(92, 1.35, 88),
    # the original button's tracks have a yellow camouflage, and neither picture shows the hazard stripes and lamps on the turret
    paint={"32xlogos": "corcam2a", "cocam9a": "corcam2b", "cocam9b": "corcam2b", "cocam11b": "corcam2c", "core32lt": "metal3a", "metal3d": "metal3b",
           "tredside2": "tredside1", "corveh03c": "tredside1", "corve03d": "tredside1", "corse10b": "corve01b", "corse10c": "corve01c", "corv04a": "corve01a", "corv04b": "corve01a", "corv04c": "corve01b",
           "corv04d": "corve01c", "corveh01": "corve01b", "corveh8a": "corve01b", "corv07b": "corve01b", "corv07d": "corve01c", "corv03c": "corve01c"},
    hide=["flare"],
)


def adjust(mods, tier):
    """The longer barrel would go out of the button on the left. The large picture has room."""
    if "dmg" in mods:
        return dict(scale=.75, foot=(41.5, 32.8))
    return {}
