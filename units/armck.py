"""Construction KBot: its roof is two flaps that swing out and up when it builds, so the plates go on the flaps and all else stands clear."""
import parts
from parts import GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

HAZARD = ("arm6b", "arm4b", "arm4c", "arm4d")
EDGED = (TEAM[0], "arm4b", "arm4c", "arm4d")       # the player's colour on top, the unit's own stripes round it


def roof(x, z):
    """How high the flaps' tops are."""
    return 24.85 - .075 * abs(x) + .213 * z


def slab(s, x0, x1, z0, z1, low, high, tx, inset=0.):
    """A plate that lies along the roof on side `s`, from `low` to `high` above it, its top drawn in by `inset`."""
    under = [(s * x, roof(x, z) + low, z) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
    i = inset
    over = [(s * x, roof(x, z) + high, z) for x, z in ((x0 + i * .4, z0 + i), (x1 - i, z0 + i), (x1 - i, z1 - i), (x0 + i * .4, z1 - i))]
    return solid(under + over, [(4, 5, 6, 7), (0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], tx)


def armour(out, spec):
    """A thick plate along the front of each flap, with a cheek down its side. They swing with the flaps, and part in the middle."""
    for s, piece in ((1, "lflap"), (-1, "rflap")):
        lo, hi = sorted((s * 11.6, s * 15))
        l, r = (0, 1.9) if s > 0 else (1.9, 0)
        out.body(piece, "arm", slab(s, .9, 13.2, -13.4, 2.3, -.7, 2.5, EDGED, 1.5) + wedge((lo, 18.4, -8.6), (hi, 24.6, 3.4), EDGED, l, r, 1.4, 1))
        out.band(piece, "arm", lambda t: slab(s, 7.6, 9.6, -12.2, 1.2, 2.3, 2.95, t))
        out.legendary(piece, solid([(s * x, y, z) for x, y, z in ((9.4, 24, -1), (11.4, 23.4, -1), (11.4, 24.4, 5), (9.4, 25, 5), (10.6, 33, 6), (11.4, 33, 6), (11.4, 33, 9), (10.6, 33, 9))],
                                   parts._BOX, stripe(LEGENDARY)))
    out.broken("lflap", "arm", slab(1, 1.6, 11.4, -12.6, -3.2, -.4, 1.2, RUST) + slab(1, 5, 12.6, -9.6, -5.6, 1, 2.3, (TEAM[0],) + RUST[1:]))


def speed(out, spec):
    """Two tall exhausts on the pack behind, clear of the roof."""
    faces, bands = wedge((-7, 9.8, 13), (6, 15.4, 16.8), VENT, .5, .5, 0, 1.6), []
    for s in (1, -1):
        x = s * 7.2 - .3
        faces += tube((x, 11.5, 14.8), (x, 27.5, 16), 1.9, 1.9, GUN) + tube((x, 29.2, 16.2), (x, 33, 17.4), 2.2, 2.6, GUN, 8, HEAT)
        bands.append(((x, 27.5, 16), (x, 29.2, 16.2)))
    out.body("pelvis", "spd", faces)
    out.band("pelvis", "spd", lambda t: sum((tube(p, q, 2.5, 2.5, t) for p, q in bands), []))
    out.broken("lfoot", "spd", box((8, 1, -7), (9.6, 6.6, -3.6), RUST, 1, .16) + box((4.4, 3.2, -6.4), (9.2, 5.6, -1.6), RUST, .9, -.1))


def repair(out, spec):
    """A nano tank across the back, held up behind the roof."""
    y, z, l = 28, 15.6, 4.9
    out.body("pelvis", "rep", wedge((-2, 13.5, 11.6), (2, 27, 16.4), GUN, .3, .3, 2, 0) + tube((-l, y, z), (-l * .56, y, z), 1.9, 2.6, TEAM) + tube((l, y, z), (l * .56, y, z), 1.9, 2.6, TEAM)
             + tube((-l * .56, y, z), (l * .56, y, z), 2.35, 2.35, NANO))
    out.band("pelvis", "rep", lambda t: tube((l * .42, y, z), (l * .6, y, z), 2.8, 2.8, t) + tube((-l * .42, y, z), (-l * .6, y, z), 2.8, 2.8, t))


SPEC = dict(
    emitters=[dict(at=(13, 11.6, -4.5), r=2, piece="pelvis"), dict(at=(-13, 11.6, -4.5), r=2, piece="pelvis")],
    mat=HAZARD,
    size_of_parts=1.1,
    makers={"arm": armour, "spd": speed, "rep": repair},
)

PICTURE = dict(
    yaw=2.51, el=.44, far=67,                # worked out from the corners of the original
    scale=1.36, foot=(30, 50), large_x=2,
    clear=(1, 12), top=21, top_small=3,
    light=(112, 1.3, 100),                   # its roof is darker than most
)


def adjust(mods, tier):
    """The exhausts and the tank stand higher than the roof, and the fins too."""
    if not tier:
        return {}
    if "rep" in mods and len(mods) == 1:
        return dict(scale=1.24, foot=(30, 51))
    if {"spd", "rep"} & set(mods) or tier == 5:
        return dict(scale=1.16, foot=(29, 52))
    return dict(scale=1.26, foot=(31, 49.5)) if "bld" in mods else dict(scale=1.29, foot=(30.4, 49.6)) if mods else {}
