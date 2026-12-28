"""Merl: a wide rocket truck. Its cab and a spine stand on its right, and on its left a bay with two doors that a rocket swings up out of.

The doors lie at 14.1 from x -2.4 to 9.9, and stand up on their outer edges to open, so nothing fixed is over them. The arm lifts the
rocket by its tail, 90 degrees back, and what goes with it has to clear the bay. The wheels are in four pods, narrower on the outside."""
import numpy as np
from PIL import Image

from parts import _BOX, BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

MAT = ("armcam2b", "armcam2b", "armcam2b", "noise6d")
SIDES = (1, -1)  # its left first: the near one in the picture


def damage(out, spec):
    """A rocket too big for the bay: its nose comes out of the bay's front, beside the cab. It goes up with the arm."""
    x, y = 6.2, 10.2
    at = lambda z: (x, y, z)
    out.body("arm", "dmg", tube(at(18.6), at(-14), 3.4, 3.4, GUN) + tube(at(-17.4), at(-20.6), 3.6, 3.6, GUN) + tube(at(-20.6), at(-28), 3.6, .9, TEAM))
    out.band("arm", "dmg", lambda t: tube(at(-14), at(-17.4), 3.9, 3.9, t))
    out.broken("arm", "dmg", tube(at(-9), at(-15.4), 2.7, 2.5, RUST, 6) + tube(at(-15), (x + .8, y - 2, -21.6), 2, 1, RUST, 6))


def rate(out, spec):
    """A second launcher on the spine: two rocket tubes out of a magazine, which has the player's colour that it stands on."""
    y = 20.8
    out.body("base", "rate", wedge((-9.8, 17.6, -10.4), (-2.7, 23.6, 4.8), (TEAM[0], VENT[1], TEAM[0], VENT[3]), .4, .4, .5, .6))
    for x in (-8.1, -4.4):
        out.body("base", "rate", tube((x, y, -10), (x, y, -13.6), 1.55, 1.55, GUN) + tube((x, y, -15.8), (x, y, -18), 1.65, 1.75, GUN, 8, BORE))
        out.band("base", "rate", lambda t: tube((x, y, -13.6), (x, y, -15.8), 1.85, 1.85, t))
    out.band("base", "rate", lambda t: wedge((-10, 17.6, -5.6), (-2.5, 23.8, -3.8), t, .4, .4))
    out.broken("base", "rate", box((-9.2, 17.5, -11.6), (-3.8, 22.2, -3.4), (TEAM[0], RUST[1], TEAM[0], RUST[3]), .95, -.14) + tube((-6, 19.9, -11), (-4.4, 18.6, -18.4), 1.6, 1.3, RUST, 6))


def casing(s, z0, z1, w0, w1, y0, y1, x0, x1, dx, dz, tx):
    """A sloped block of a pod's own shape: from z0 to z1 at the hull, and from w0 to w1 outside. Its top is drawn in by dx and dz."""
    return solid([[s * x0, y0, z0], [s * x1, y0, w0], [s * x1, y0, w1], [s * x0, y0, z1],
                  [s * x0, y1, z0 + dz], [s * (x1 - dx), y1, w0 + dz], [s * (x1 - dx), y1, w1 - dz], [s * x0, y1, z1 - dz]], _BOX, tx)


def armour(out, spec):
    """A sloped casing over each of the four pods."""
    for s in SIDES:
        for z0, z1, w0, w1 in ((-25.4, -6.6, -20.6, -7.6), (6.6, 25.4, 7.6, 20.6)):
            out.body("base", "arm", casing(s, z0, z1, w0, w1, 4.6, 12.8, 10.05, 20.6, 2, 1.2, MAT)
                     + casing(s, z0 + 3, z1 - 3, w0 + 2.4, w1 - 2.4, 12.75, 13.1, 11.2, 17.6, 0, 0, TEAM))
            m = (w0 + w1) / 2
            out.band("base", "arm", lambda t: casing(s, m - 1.3, m + 1.3, m - 1.3, m + 1.3, 4.6, 13.3, 10.05, 20.9, 2, 0, t))
    out.broken("base", "arm", box((10.4, 9.6, -20.6), (19.2, 11.4, -4.4), RUST, .9, -.14) + box((12.4, 11.2, -15.6), (17.4, 12.5, -8.4), RUST, 1, -.14))


def speed(out, spec):
    """Two exhausts on the spine's tail. Scrap: a split pipe on a pod."""
    out.body("base", "spd", wedge((-9.8, 13.9, 18.4), (-2.7, 18, 24.4), (TEAM[0], TEAM[1], TEAM[1], VENT[3]), .5, .5, .4, .8))
    for a, b in ((-8.2, -10), (-4.4, -2.8)):
        p, q = np.array([a, 16, 20.6]), np.array([b, 28, 26])
        at = lambda n: p + (q - p) * n
        out.body("base", "spd", tube(p, at(.62), 1.75, 1.95, GUN) + tube(at(.8), q, 2.2, 2.6, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.62), at(.8), 2.5, 2.5, t))
    out.broken("base", "spd", tube((14, 11.4, 4), (14, 11.4, 15), 2, 2, RUST, 6) + tube((14, 11.5, 14.6), (17.6, 9.6, 22), 1.8, 1.6, RUST, 6))


def repair(out, spec):
    """A nano tank along the bay's side, over the gap between the pods."""
    x, y, l = 13, 13.6, 7.6
    out.body("base", "rep", wedge((9.8, 9.6, -2), (13.8, 12.6, 2), GUN) + tube((x, y, -l * .7), (x, y, l * .7), 2.75, 2.75, NANO)
             + sum((tube((x, y, s * l), (x, y, s * l * .7), 2.1, 2.95, TEAM) for s in SIDES), []))
    out.band("base", "rep", lambda t: sum((tube((x, y, s * l * .58), (x, y, s * l * .78), 3.1, 3.1, t) for s in SIDES), []))


def crest(out, spec):
    """Legendary's fins stand on the rear pods, clear of the doors."""
    for x in (15.2, -15.2):
        out.legendary("base", wedge((x - .8, 9.4, 9.6), (x + .8, 20, 15.6), stripe(LEGENDARY), .3, .3, 2.2, .8, 3.6))


OPEN = {"door1": (0, 0, -89), "door2": (0, 0, 90), "arm": -90}  # from its script, which also lifts the arm by 7.8 and drops the doors by 6.4

SPEC = dict(
    guns=[dict(at=(1.4, 7.6, -10.4), r=1.1, piece="rocket")],
    mat=MAT,
    makers=dict(dmg=damage, rate=rate, arm=armour, spd=speed, rep=repair), crest=crest,
    moves=[OPEN, {**OPEN, "arm": -45}, OPEN, {**OPEN, "arm": -20}],
)


def outside(on, usual=[]):
    """The bay's walls and doors have an inside and an outside in the same place, and the picture's renderer draws both. `adjust` leaves
    the insides out just before the truck is drawn, and `scene` puts them back after."""
    import sprites
    if on and not usual:
        usual.append(sprites.serve.model)
        sprites.serve.model = lambda data: [dict(p, f=[f for f in p["f"] if f["t"] != "bluenoise1"]) for p in usual[0](data)]
    elif not on and usual:
        sprites.serve.model = usual.pop()


def scene(unit, size):
    """The picture's own place, with the truck sown over from the ground at each side of it. The button is a cut from the picture, 83.5 wide
    from (4.3, 5.6)."""
    outside(False)
    from gui import pcx
    p, r = np.array(pcx(f"unitpics/{unit.name}.pcx").convert("RGB")).astype(float), np.random.default_rng(4)
    o = p.copy()
    for y in range(29, 80):
        x = 9
        while x < 83:
            w = min(int(r.integers(3, 7)), 83 - x)
            row = min(94, max(27, y + int(r.integers(-1, 2))))
            at = int(r.integers(1, 10 - w)) if r.random() < .5 else int(r.integers(83, 95 - w))
            o[y, x:x + w] = p[row, at:at + w]
            x += w
    cut = (4.3, 5.6, 87.8, 89.1) if size == 64 else (0, 0, 96, 96)
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).resize((size, size), Image.BICUBIC, box=cut)


PICTURE = dict(
    yaw=2.67, el=.47, far=96.6,              # worked out from the corners of the original
    scale=.99, foot=(33.8, 42.4),
    large=dict(scale=.861, foot=(32.3, 40.6)),
    scene=scene, light=(80, 1.1, 90),
    paint={"32xlogos": "camoc01", "noise2a": "graynoise1"},
    shadow=((-26, -2), (-22, 7), (-7, 12), (0, 16), (18, 15), (24, 4), (27, -8), (0, -12)),
)


def adjust(mods, tier):
    outside(True)
    return {}
