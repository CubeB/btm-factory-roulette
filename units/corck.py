"""Construction Kbot of the Core. To build, its gun tips up out of the cover on its left, swings over the clamp on its right and points ahead, while
the torso turns to the work. So everything is on the torso or the clamp, and nothing stands where the gun passes: z 2.4 to 13 behind the torso's
ridge, and ahead of the clamp."""
import parts
from parts import GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, box, solid, stripe, tube, wedge

HAZARD = ("arm4b", "arm4c", "arm4b", "graynoise4")
EDGED = (TEAM[0], "arm4c", "arm4b", "graynoise4")  # the player's colour on top, the unit's own stripes round it


def brow(z):
    """How high the torso's front slope is."""
    return 26 + (z + 8) * 3.5 / 6


def slab(x0, x1, z0, z1, low, high, tx, inset=0.):
    """A plate that lies along the front slope, from `low` to `high` above it, its top drawn in by `inset`."""
    i = inset
    under = [(x, brow(z) + low, z) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
    over = [(x, brow(z) + high, z) for x, z in ((x0 + i, z0 + i), (x1 - i, z0 + i), (x1 - i, z1 - i * .4), (x0 + i, z1 - i * .4))]
    return solid(under + over, parts._BOX, tx)


def building(out, spec):
    """Two emitters out of the front plate, below the brow."""
    for k, x in enumerate((.7, 7.1)):
        y, z = 20.7, -9.2
        out.body("torso", "bld", wedge((x - 2.4, y - 2.5, z - 2.4), (x + 2.4, y + 2.5, z + 1.6), TEAM, .4, .4, .5, 0) + tube((x, y, z - 2), (x, y, z - 4), 1.8, 1.8, GUN)
                 + tube((x, y, z - 5.2), (x, y, z - 8.4), 2.15, 1.2, NANO))
        out.band("torso", "bld", lambda t: tube((x, y, z - 4), (x, y, z - 5.2), 2.5, 2.5, t))
    out.broken("torso", "bld", tube((.9, 20.7, -8), (.9, 20.4, -12.4), 2.1, 1.9, RUST, 6) + tube((.9, 20.6, -12), (-.2, 17.2, -15.6), 1.4, 1.2, RUST, 6))


def armour(out, spec):
    """A thick brow and a cheek on the torso, and a plate on each arm of the clamp."""
    out.body("torso", "arm", slab(-2.2, 10.2, -10, -2.7, -.5, 2.2, EDGED, 1.1) + wedge((8.6, 18.6, -8), (12.2, 26.4, 3.4), EDGED, 0, 1.7, 1.4, 1.2))
    out.band("torso", "arm", lambda t: slab(3, 5, -9.2, -3.2, 2, 2.65, t))
    for lo, hi, f, b in ((-1.9, .7, 1.2, 0), (14.2, 16.6, 0, 1.2)):
        out.body("gunclamp", "arm", wedge((-11.6, 16.4, lo), (-3.4, 25.6, hi), TEAM, 1.6, 1.6, f, b))
    out.broken("torso", "arm", slab(-1.9, 6.4, -9.4, -3.4, -.4, 1, RUST) + slab(-.4, 9, -7, -4.4, .8, 1.9, (TEAM[0],) + RUST[1:]))
    # the fins: one on the torso's left, and one on the clamp's rear arm, where it hides neither the tank nor the emitters
    out.legendary("torso", wedge((8, 26, -7), (9.4, 35, -2.2), stripe(LEGENDARY), .3, .3, 1.8, .9, 2.4))
    out.legendary("gunclamp", wedge((-9.4, 24.4, 13), (-5.4, 33.4, 14.4), stripe(LEGENDARY), -1.4, 3.2, .2, .2))


def speed(out, spec):
    """A pack held out behind the gun, with two exhausts."""
    faces, bands = box((3.6, 17, 1.5), (7.8, 19, 14.4), GUN) + wedge((1.2, 17, 14), (11.8, 26, 17.4), ("graynoise2", "graynoise4", "graynoise4", "noise6d"), .4, .4, 0, 1.2), []
    for x in (3.4, 9.6):
        faces += tube((x, 21, 16.4), (x, 30, 17.2), 1.9, 1.9, GUN) + tube((x, 31.6, 17.4), (x, 35.2, 18.2), 2.1, 2.5, GUN, 8, HEAT)
        bands.append(((x, 30, 17.2), (x, 31.6, 17.4)))
    out.body("torso", "spd", faces)
    out.band("torso", "spd", lambda t: sum((tube(p, q, 2.4, 2.4, t) for p, q in bands), []))
    out.broken("rleg", "spd", box((-11, 2.6, .4), (-9.2, 10.8, 3.8), RUST, 1, .14) + box((-10.8, 4.4, -1.4), (-3.4, 6.8, 1.6), RUST, 1, -.12))


def repair(out, spec):
    """A nano tank across the torso's ridge."""
    c, y, z, l = 3.6, 32.4, -.2, 5.4
    ends = [((c - s * l, y, z), (c - s * l * .74, y, z), (c - s * l * .56, y, z)) for s in (1, -1)]
    out.body("torso", "rep", wedge((c - 3, 26, z - 1.8), (c + 3, 31, z + 1.8), GUN, .3, .3) + sum((tube(p, q, 1.9, 2.35, TEAM) for p, q, _ in ends), [])
             + tube(ends[0][1], ends[1][1], 2.15, 2.15, NANO))
    out.band("torso", "rep", lambda t: sum((tube(q, r, 2.6, 2.6, t) for _, q, r in ends), []))


SPEC = dict(mat=HAZARD, makers={"bld": building, "arm": armour, "spd": speed, "rep": repair})

PICTURE = dict(
    yaw=4.01, el=.47, far=80,                # worked out from the corners of the original
    scale=1.49, foot=(35.8, 51.9), large_x=0,
    clear=(1, 7), top=21, top_small=3,         # the clamp is close to the edge in the button
    light=(80, 1.22, 95),
)


def adjust(mods, tier):
    """The emitters reach out to the right, the exhausts, the tank and the fins over the top."""
    if tier == 1 or not mods:
        return {}
    if not tier:
        return dict(scale=1.44, foot=(34.8, 51.4))
    if len(mods) > 1 or tier == 5:
        return dict(scale=1.27, foot=(31 if "bld" in mods else 34, 53.4))
    return {"bld": dict(scale=1.36, foot=(30.3, 51)), "arm": dict(scale=1.42, foot=(35, 51.8)), "rep": dict(scale=1.33, foot=(34.5, 53.6)),
            "spd": dict(scale=1.28, foot=(34, 53.6))}[mods[0]]
