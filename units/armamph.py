"""Pelican: a walking hull with two legs that it swims with too. In the water they turn forward and lie along its sides, with the feet for bows.

Its build picture has it swimming, with a pair of `pontoons` for legs that a match never shows. So the pictures draw those and leave the legs
out, and a match does the opposite (Hidden, below). The armour is on the legs, on the side that is uppermost when it swims, and PICTURE's
stance turns the legs that nobody sees so that the plates come to lie on the pontoons.
"""
import numpy as np

import parts
from parts import GUN, HEAT, NANO, RUST, TEAM, VENT, box, solid, tube, wedge

HULL = ("metal3a", "metal3c", "metal3b", "metal3d")
LEGS = ["lupleg", "rupleg", "lleg", "rleg", "lfoot", "rfoot"]


class Hidden(list):
    """The pieces not drawn: the hips, which are under the ground, and the pontoons, but the legs in a build picture. `adjust` is called just before each of those is drawn."""
    picture = False

    def __iter__(self):
        some, self.picture = ["flare", "lhippivot", "rhippivot"] + (LEGS if self.picture else ["pontoons"]), False
        return iter(some)


HIDE = Hidden()


PLATE = ("colorsmd", "colorsdk", "colorsmd", "colordk2")


def shin(s, x0, x1, y0, y1, a, b, tx, draw=0., sink=0.):
    """A slab on the outside of a shin, from x0 out to x1 and y0 up to y1. The shin leans: `a` to `b` is its depth from the front, measured at
    the slab's middle. Its outer face is drawn in by `draw`, and lies `sink` nearer at the bottom."""
    lean = lambda y: 2.6 + (y - 7) * .52
    v = [[s * (x - (sink if y == low and x == x1 else 0)), y, lean(y) + z] for x, d in ((x0, 0), (x1, draw)) for low in (y0 + d,)
         for y, z in ((low, a + d), (low, b - d), (y1 - d, b - d), (y1 - d, a + d))]
    return solid(v, parts._BOX, tx)


def armour(out, spec):
    """A thick plate down the outside of each leg, in the player's colour as the leg is. Scrap: a loose sheet."""
    for s, piece in ((1, "lleg"), (-1, "rleg")):
        out.body(piece, "arm", shin(s, 8.6, 12.7, 1.8, 12.4, -4.2, 3.6, PLATE, 1.2))
        out.band(piece, "arm", lambda t: shin(s, 8.8, 13.1, 5.8, 8.2, -4.1, 3.5, t, .4))
    out.broken("lleg", "arm", shin(1, 10.4, 11.9, 3, 12, -4.2, 3, PLATE, .2, 1.4) + shin(1, 11, 12.5, 6, 9.6, -3.2, 1.4, RUST, .2))


def rate(out, spec):
    """A thinner laser at each side of the main one, with a box for its cells."""
    for s in (1, -1):
        x, y = s * 4.3, 22
        out.body("lasbarrel", "rate", tube((x, y, -1), (x, y, -9.4), 1.15, 1.05, GUN, 8, parts.BORE)
                 + wedge((x - 2, y - 2, -4), (x + 2, y + 2.4, 3), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .5, .5, .8, .8))
        out.band("lasbarrel", "rate", lambda t: wedge((x - 1.7, y + 2.2, -2), (x + 1.7, y + 2.8, .8), t))
    out.broken("lasbarrel", "rate", box((2.6, 19.6, -3.6), (6, 23.4, 2.4), (TEAM[0],) + RUST[1:], .85, -.3) + tube((4.4, 21.4, -3), (6.2, 20, -8.4), 1.1, 1, RUST, 6))


def speed(out, spec):
    """A jet on the deck at each side of the tail."""
    faces, bands = [], []
    for s in (1, -1):
        p, q = np.array([s * 4.2, 15.6, 8]), np.array([s * 6.2, 18.8, 20.5])
        at = lambda k: p + (q - p) * k
        faces += wedge((s * 3.9 - 2, 12.8, 7.6), (s * 3.9 + 2, 17.6, 12), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .5, .5, 1.2, .4)
        faces += tube(at(.2), at(.6), 1.8, 2, GUN) + tube(at(.76), q, 2.1, 2.6, GUN, 8, HEAT)
        bands.append((at(.6), at(.76)))
    out.body("body", "spd", faces)
    out.band("body", "spd", lambda t: sum((tube(a, b, 2.5, 2.5, t) for a, b in bands), []))
    out.broken("body", "spd", tube((4, 15.4, 7.6), (4.6, 16, 13.4), 1.9, 2, RUST, 6) + tube((4.6, 16, 13), (7.8, 13.6, 18), 1.7, 1.5, RUST, 6))


def repair(out, spec):
    """A nano tank along the top of the missile launcher, between its rails."""
    x, y = 0, 27.4
    along = lambda a, b, r0, r1, t: tube((x, y, a), (x, y, b), r0, r1, t)
    out.body("misturret", "rep", wedge((-1.4, 23.8, 13), (1.4, 26, 18), GUN, .2, .2) + along(11.4, 10.2, 2, 1.4, TEAM) + along(12.3, 19.3, 2.2, 2.2, NANO) + along(20.2, 21.8, 2, 1.4, TEAM))
    out.band("misturret", "rep", lambda t: along(11.4, 12.6, 2.5, 2.5, t) + along(19, 20.2, 2.5, 2.5, t))


def crest(out, spec):
    """Legendary's gold fin, on the laser's turret."""
    out.legendary("lasturret", wedge((-1, 22.6, -.8), (1, 31, 4), parts.stripe(parts.LEGENDARY), .4, .4, 1.8, .4, 2.6))


SPEC = dict(
    guns=[dict(at=(0, 21.3, -8.2), r=1.5, piece="lasbarrel")],
    pads=[],
    mat=HULL,
    makers={"rate": rate, "arm": armour, "spd": speed, "rep": repair},
    crest=crest,
    moves=[
        {"lasturret": (0, 90, 0), "misturret": (0, 90, 0), "body": 7, "rupleg": 62, "lupleg": -12},
        {"rupleg": -20, "rleg": 5, "lupleg": 48, "lleg": -10, "lasturret": (0, -120, 0)},
        {"lasturret": (0, 180, 0), "misturret": (0, 180, 0), "rupleg": -7, "rleg": -37, "lupleg": 30},
        # swimming, but for the hips, which come down and forward as well
        {"lhippivot": (0, -90, 0), "rhippivot": (0, 90, 0), "lupleg": (0, 0, -90), "rupleg": (0, 0, 90), "lleg": 29, "rleg": 29, "lfoot": 48, "rfoot": 48},
    ],
)

# the swimmer in the game's own pictures, with a little room round it: its outline in the 96 pixel one
SHIP = [(10, 77), (19, 64), (37, 49), (42, 38), (51, 28), (61, 26), (59, 10), (72, 3), (91, 9), (91, 15), (76, 24), (79, 36), (77, 48), (67, 58), (66, 74), (24, 82)]


def sea(unit, size):
    """The original's sea without it: every row sown again from the open water in the rows beside it."""
    from PIL import Image, ImageDraw
    from gui import pcx
    small = size <= 64
    p = np.array((unit.button() if small else pcx(f"unitpics/{unit.name}.pcx")).convert("RGB"))
    n, r = len(p), np.random.default_rng(4)
    full = Image.new("L", (n, n))
    ImageDraw.Draw(full).polygon([(x * .667, y * .667) if small else (x, y) for x, y in SHIP], fill=255)
    free = np.array(full) == 0
    free[:2] = free[-2:] = free[:, :2] = free[:, -2:] = False  # the button's rim
    o = np.zeros((size, size, 3), np.uint8)
    for y in range(size):
        for x in range(0, size, 2):
            row = int(np.clip(y * n // size + r.integers(-1, 2), 2, n - 3))
            at = r.choice(np.flatnonzero(free[row, :-1] & free[row, 1:]))
            o[y, x:x + 2] = p[row, at:at + 2]
    return Image.fromarray(o)


PICTURE = dict(
    yaw=2.52, el=.5, far=250,
    scale=1.41, foot=(37.4, 50.3), large_x=0,
    hide=HIDE, shadow=False, scene=sea, light=(80, 1.4, 84),
    paint={"metal1b": "metal1b", "metal1a": "metal1a", "32xlogos": "juncam01", "colorslt": "juncam01", "colorsmd": "juncam01", "colorsdk": "juncam03", "colordk2": "juncam03", "32xgouraud": "juncam03", "solgradb": "juncam03"},
    stance={"lupleg": (-46.1, 7.2, 12.9), "lleg": (9.9, -51.6, -37.6), "rupleg": (-46.1, -7.2, -12.9), "rleg": (9.9, 51.6, 37.6)},
)


def adjust(mods, tier):
    HIDE.picture = True
    return dict(scale=1.35, foot=(35.8, 50.4)) if tier and "spd" in mods else {}
