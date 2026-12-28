"""Freaker: a tall runner with thin wings for shoulders and a jet on its back. Its whole left forearm is the gun, which it lifts to aim."""
import numpy as np
from PIL import Image, ImageDraw

import parts
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

STEEL = ("graynoise1", "graynoise1", "graynoise3", "noise6d")
PIPE = ("graynoise1", "graynoise1", "graynoise2", "noise6d")   # lighter than the stock barrels, as the forearm is
FED = (TEAM[0], "graynoise1", TEAM[2], VENT[3])


def muzzle(y):
    """The middle of the gun at a height: the forearm hangs a little outward."""
    return 8 + .108 * (27.7 - y), y, 1.3


def damage(out, spec):
    """A fat round barrel out of the end of the forearm."""
    m = muzzle
    out.body("llarm", "dmg", tube(m(15), m(7.8), 2.2, 2.2, PIPE) + tube(m(6.4), m(2.2), 2.75, 3.2, PIPE, 8, BORE))
    out.band("llarm", "dmg", lambda t: tube(m(7.8), m(6.4), 3.2, 3.2, t))
    out.broken("llarm", "dmg", tube(m(14), m(8), 2.3, 2.1, RUST, 6) + tube(m(8.4), (12.2, 3.6, .2), 1.5, 1.3, RUST, 6))


def rate(out, spec):
    """A thinner barrel down the outside of the forearm, fed by a box."""
    at = lambda y: (muzzle(y)[0] + 4.1, y, -.4)
    x = at(20)[0]
    out.body("llarm", "rate", tube(at(18), at(7.4), 1.4, 1.3, PIPE, 8, BORE) + wedge((x - 2.2, 16.6, -3.6), (x + 2, 24.4, 3.4), FED, .4, .4, .6, .6))
    out.band("llarm", "rate", lambda t: wedge((x - 2.1, 19.2, -3.9), (x + 2.2, 21.2, 3.7), t, .1, .1, .1, .1))
    out.broken("llarm", "rate", box((x - 2, 16.8, -2.8), (x + 1.2, 22.4, 2.6), (TEAM[0],) + RUST[1:], .85, .3) + box((x - 1, 10.4, -1.6), (x + 1, 17.6, 1), RUST, 1, -.2))


def on_wing(s, x0, x1, z0, z1, low, high, tx, inset=0.):
    """A plate lying on a shoulder wing's sloping top, from `low` to `high` above it, its top drawn in by `inset`."""
    top = lambda x: 32.9 + .354 * (x - 4.1)
    i = inset
    v = [(x, top(x) + low, z) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))] + [(x, top(x) + high, z) for x, z in ((x0 + i, z0 + i), (x1 - i, z0 + i), (x1 - i, z1 - i), (x0 + i, z1 - i))]
    return solid([(s * x, y, z) for x, y, z in v], parts._BOX, tx)


def armour(out, spec):
    """A thick plate on each wing, in the player's colour as the wing is, with a cheek down its outer end."""
    for s, piece in ((1, "luarm"), (-1, "ruarm")):
        lo, hi = sorted((s * 11, s * 13.4))
        l, r = (0, .6) if s > 0 else (.6, 0)
        out.body(piece, "arm", on_wing(s, 4.5, 12.8, -3.4, 6, -1.2, 2.4, (TEAM[0],) + STEEL[1:], .7) + wedge((lo, 28.6, -2.7), (hi, 36.4, 5.3), STEEL, l, r, .5, .5))
        out.band(piece, "arm", lambda t: on_wing(s, 8, 9.9, -3.75, 6.3, -1.3, 2.75, t, .15))
        fin = [(s * x, y, z) for x, y, z in ((8.2, 33.6, -.6), (9.7, 34, -.6), (9.7, 34, 4), (8.2, 33.6, 4), (8.5, 42.4, 3.6), (9.6, 42.4, 3.6), (9.6, 42.4, 6.4), (8.5, 42.4, 6.4))]
        out.legendary(piece, solid(fin, parts._BOX, stripe(LEGENDARY)))
    out.broken("luarm", "arm", on_wing(1, 4.8, 11.6, -2.6, 2, 0, 1.4, RUST) + on_wing(1, 7.4, 13, .4, 5.4, .4, 2.2, (TEAM[0],) + RUST[1:]))


def speed(out, spec):
    """Two tall stacks from the top of the back, either side of the jet."""
    at = lambda s, k: (s * (4.2 + 3.4 * k), 28.6 + 14 * k, 10.4 + 2 * k)
    faces = wedge((-5.4, 30.8, 5.8), (5.4, 34.4, 12), FED, .5, .5, 1, .5)
    for s in (1, -1):
        faces += tube(at(s, .2), at(s, .7), 1.7, 1.8, PIPE) + tube(at(s, .84), at(s, 1), 2, 2.4, PIPE, 8, HEAT)
    out.body("torso", "spd", faces)
    out.band("torso", "spd", lambda t: sum((tube(at(s, .7), at(s, .84), 2.3, 2.3, t) for s in (1, -1)), []))
    out.broken("llleg", "spd", box((1.4, 5.4, -6), (7.6, 7.6, -1), RUST, 1, -.16) + box((5.2, 1.4, -5), (7, 11.6, -2.4), RUST, 1, .14))


def repair(out, spec):
    """A nano tank across the back, held up behind the head."""
    y, z, l = 38.4, 7.4, 4.6
    out.body("torso", "rep", wedge((-1.6, 32, 5.2), (1.6, 37.4, 9), GUN, .2, .2, .6, 0) + tube((-l, y, z), (-l * .56, y, z), 1.7, 2.3, TEAM) + tube((l, y, z), (l * .56, y, z), 1.7, 2.3, TEAM)
             + tube((-l * .56, y, z), (l * .56, y, z), 2.1, 2.1, NANO))
    out.band("torso", "rep", lambda t: tube((l * .44, y, z), (l * .62, y, z), 2.5, 2.5, t) + tube((-l * .44, y, z), (-l * .62, y, z), 2.5, 2.5, t))


AIM = {"luarm": -17, "llarm": -68, "rlarm": -35, "ruarm": (0, -11, 0)}   # these are from its script

SPEC = dict(
    guns=[dict(at=muzzle(9), r=2.2, way="down", piece="llarm")],
    pads=[],
    back=dict(half=3, low=26, high=33, z=9, piece="torso"),
    leg=dict(at=(4.5, 6, -1), piece="llleg"),
    mat=STEEL,
    makers={"dmg": damage, "rate": rate, "arm": armour, "spd": speed, "rep": repair},
    moves=[AIM, dict(AIM, torso=(0, 90, 0)),
           {"hip": 11, "torso": 5, "luleg": -32, "llleg": 21, "ruleg": -2, "rlleg": 73, "luarm": 51, "llarm": -18, "ruarm": -30, "rlarm": -78},
           {"torso": -5, "luleg": -82, "llleg": 31, "ruleg": 21, "rlleg": 28, "luarm": 22, "llarm": -13, "ruarm": -16, "rlarm": -39}],
)


def scene(unit, size):
    """The original's own sand and its long shadow, with the unit filled in: sand along the slant of its streaks, and shadow behind the gun."""
    from make_files import pcx
    p = np.array(unit.button() if size == 64 else pcx(f"unitpics/{unit.name}.pcx").convert("RGB"))
    n = p.shape[0]
    k = n / 64

    def area(*shapes):
        m = Image.new("L", (n, n))
        for shape in shapes:
            ImageDraw.Draw(m).polygon([(x * k, y * k) for x, y in shape], fill=255)
        return np.array(m) > 0
    hole = area(((9, 2), (47, 2), (47, 18), (49, 46), (42, 64), (14, 64), (15, 36), (9, 34)))
    dark = area(((34, 23), (50, 23), (50, 46), (42, 48), (31, 61), (21, 61), (28, 44)))
    sand = ~hole & ~area(((38, 18), (64, 19), (64, 40), (58, 48), (48, 49), (34, 64), (20, 64)))
    gloom = np.argwhere(area(((49, 26), (60, 25), (57, 35), (54, 43), (52, 42))))
    r, edge, o = np.random.default_rng(4), max(1, round(1.2 * k)), p.copy()
    sand[:edge] = sand[-edge:] = sand[:, :edge] = sand[:, -edge:] = False
    hole[:edge] = hole[-edge:] = hole[:, :edge] = hole[:, -edge:] = True
    for y, x in np.argwhere(hole):
        if dark[y, x]:
            o[y, x] = p[tuple(gloom[r.integers(len(gloom))])]
            continue
        for _ in range(60):
            u = int(r.integers(edge, n - edge))
            v = round(y + .42 * (x - u) + r.normal() * k)
            if edge <= v < n - edge and sand[v, u]:
                break
        else:
            u, v = int(r.integers(edge, round(9 * k))), min(max(y, edge), n - edge - 1)
        o[y, x] = p[v, u]
    return Image.fromarray(o).resize((size, size), 0)


PICTURE = dict(
    yaw=3.3, el=.22, far=130,                # worked out from the corners of the original
    scale=1.45, foot=(27.9, 58.3), large_x=0,
    scene=scene, shadow=False,               # the scene has the original's
    light=(96, 1.3, 98),
    paint={"core32lt": "corv05b", "colorsmd": "corve02b"},
    hide=["flare"],
)


def adjust(mods, tier):
    """Smaller with the parts that stand up or out, so that they stay in the frame."""
    if not mods or tier == 1:
        return {}
    if not tier:
        return dict(scale=1.4)
    if tier == 5 or "spd" in mods:
        return dict(scale=1.24, foot=(28.5, 59))
    return dict(scale=1.3, foot=(28.5, 58.6)) if "rep" in mods else dict(scale=1.36, foot=(28.4, 58.5))
