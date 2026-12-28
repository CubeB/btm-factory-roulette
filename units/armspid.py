"""Spider: a long-nosed body with a six-sided engine at the back and a small twin gun on top of it, on six thin legs. The gun swings right
round just above the engine, so the parts on the body stay lower than the barrels or out of their reach, and clear of the legs' roots."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import parts
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

BOX = (TEAM[0], VENT[1], TEAM[2], VENT[3])


def plate(face, s, u0, u1, v0, v1, lift, tx, under=.3, draw=0.):
    """A slab on one of the body's sloped faces. `face` is its four corners on the unit's left: two along the top, two along the bottom.
    It covers from u0 to u1 along it and v0 to v1 down it, stands `lift` proud, and its outer side is drawn in by `draw`."""
    a, b, c, d = (np.array(p, float) for p in face)
    n = np.cross(b - a, d - a)
    n /= np.linalg.norm(n)
    n = n if n[1] > 0 else -n
    at = lambda u, v, h: ((a + (b - a) * u) * (1 - v) + (d + (c - d) * u) * v + n * h) * (s, 1, 1)
    low = [at(u, v, -under) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
    top = [at(u, v, lift) for u, v in ((u0 + draw, v0 + draw), (u1 - draw, v0 + draw), (u1 - draw, v1 - draw), (u0 + draw, v1 - draw))]
    return solid(low + top, parts._BOX, tx)


# the engine's upper side faces, and the nose
FRONT = [(4.5, 18.9, 6.2), (8.9, 18.9, 13.4), (12.5, 12.9, 13.4), (6.2, 12.9, 3.3)]
REAR = [(8.9, 18.9, 13.4), (4.5, 18.9, 20.4), (6.2, 12.9, 23.3), (12.5, 12.9, 13.4)]
NOSE = [(-6.2, 12.9, -12.4), (6.2, 12.9, -12.4), (2, 8.1, -23.4), (-2, 8.1, -23.4)]


def damage(out, spec):
    """A fat barrel with a muzzle brake over each thin one. Scrap: one of them patched and bent."""
    for s, piece in ((1, "barrel2"), (-1, "barrel1")):
        c = lambda z: (s * 2.6, 20.8, z)
        out.body(piece, "dmg", tube(c(8.8), c(1.6), 1.6, 1.8, (TEAM[0], VENT[1], TEAM[2], TEAM[3])) + tube(c(.2), c(-1.6), 1.4, 1.4, GUN) + tube(c(-1.6), c(-5.6), 2.1, 2.4, GUN, 8, BORE))
        out.band(piece, "dmg", lambda t: tube(c(1.6), c(.2), 2.1, 2.1, t))
    out.broken("barrel2", "dmg", tube((2.5, 20.5, 6), (2.5, 20.5, 1), 1.7, 1.6, RUST, 6) + tube((2.5, 20.5, 1.2), (4.3, 18.6, -4), 1.1, 1, RUST, 6))


def rate(out, spec):
    """A second barrel outside each of the two, fed from an ammo box on the turret's side."""
    for s, piece in ((1, "barrel2"), (-1, "barrel1")):
        X = s * 6.4
        out.body("turret", "rate", wedge((X - 2.3, 19.1, 8.2), (X + 2.3, 23.2, 15.4), BOX, .5, .5, .7, .7))
        out.band("turret", "rate", lambda t: wedge((X - 1.7, 23.1, 10), (X + 1.7, 23.6, 12.6), t))
        c = lambda z: (X, 20.7, z)
        out.body(piece, "rate", tube(c(9), c(-1.4), 1.45, 1.35, GUN, 8, BORE))
        out.band(piece, "rate", lambda t: tube(c(2.4), c(.8), 1.8, 1.8, t))
    out.broken("turret", "rate", box((3.6, 19.3, 8.4), (7.4, 23.4, 14.4), (TEAM[0],) + RUST[1:], .85, -.25) + tube((5.8, 20.6, 9), (7.4, 19.8, 1.6), 1.1, 1, RUST, 6))


def armour(out, spec):
    """Thick plates over the engine's flanks and the nose. Scrap: one loose sheet."""
    for s in (1, -1):
        for f, (a, b) in ((FRONT, (.06, 1.02)), (REAR, (-.02, .94))):
            out.body("base", "arm", plate(f, s, a, b, .04, 1.2, 1.7, spec["mat"], draw=.07))
            m = (a + b) / 2
            out.band("base", "arm", lambda t: plate(f, s, m - .1, m + .1, .13, 1.1, 2, t))
        x0, x1 = sorted((s * 4.4, s * 6))
        out.legendary("base", wedge((x0, 10.4, -17), (x1, 17.6, -12), stripe(LEGENDARY), .35, .35, 1.8, .5, 2.4))
    out.body("base", "arm", plate(NOSE, 1, -.06, 1.06, -.05, .86, 1.5, spec["mat"], draw=.07))
    out.band("base", "arm", lambda t: plate(NOSE, 1, .02, .98, .3, .45, 1.8, t))
    out.broken("base", "arm", plate(FRONT, 1, -.08, .8, .1, 1.15, 1.9, RUST, under=-.7) + plate(FRONT, 1, .2, .6, .3, .8, 2.7, (TEAM[0],) + RUST[1:], under=-1.6))


def speed(out, spec):
    """Two stacks behind the engine, further back than the gun reaches. Scrap: a splint on a front leg."""
    faces = wedge((-5.4, 8.4, 22.4), (5.4, 15.6, 28), BOX, .4, .4, 0, 1)
    for s in (1, -1):
        p, q = np.array([s * 5.4, 11, 26.4]), np.array([s * 9.6, 25, 32])
        at = lambda n: p + (q - p) * n
        faces += tube(p, at(.68), 2, 2.1, GUN) + tube(at(.82), q, 2.3, 2.7, GUN, 8, HEAT)
        out.band("base", "spd", lambda t: tube(at(.68), at(.82), 2.6, 2.6, t))
    out.body("base", "spd", faces)
    out.broken("leg6", "spd", box((20.6, 3.6, -17.4), (22, 14, -15.6), RUST, 1, .13)
               + box((18, 11, -17.4), (22, 12.4, -14.4), RUST, 1, -.12) + box((18.8, 5.4, -18.2), (22.6, 6.8, -15.2), RUST, 1, .16))


def repair(out, spec):
    """A nano tank along each side of the cockpit."""
    for s in (1, -1):
        c = lambda z: (s * 4.8, 15, z)
        x0, x1 = sorted((s * 3.6, s * 6.2))
        out.body("base", "rep", box((x0, 12.6, -8.6), (x1, 14, -1.4), GUN) + tube(c(-11), c(-8.8), 1.6, 2.2, TEAM) + tube(c(1), c(-1.2), 1.6, 2.2, TEAM) + tube(c(-8.8), c(-1.2), 2, 2, NANO))
        out.band("base", "rep", lambda t: tube(c(-9.1), c(-7.9), 2.45, 2.45, t) + tube(c(-.9), c(-2.1), 2.45, 2.45, t))


SPEC = dict(
    mat=("camoe01", "camoc02", "camoc03", "camoc04"),
    makers={"dmg": damage, "rate": rate, "arm": armour, "spd": speed, "rep": repair},
    moves=[{"turret": (0, 90, 0), "leg6": (0, 0, -45), "leg4": (0, 0, -31), "leg2": (0, 0, 31)}, {"turret": (0, 160, 0), "leg6": (0, -30, 0), "leg4": (0, -40, -31), "leg1": (0, 44, 31)},
           {"turret": (0, -50, 0), "leg3": (0, 35, 31), "leg5": (0, -37, -31)}],
)

YAW, EL, FAR = 2.677, .467, 64               # worked out from the corners of the original
FRAME = {64: (1.014, 33.6, 35.9), 128: (.901, 31.35, 36.56)}  # scale and foot in the button and in the large picture

# the shins of the five further legs, knee to foot: thinner than the pictures' pixels, so the drawing of the model loses them
SHINS = [((s * a, 16.9, z), (s * b, .4, w)) for s, a, b, z, w in ((-1, 19, 21, -16, -17.2), (-1, 21.6, 23.6, -3.1, -3.1), (-1, 19, 21, 10, 11.2), (1, 21.6, 23.6, -3.1, -3.1), (1, 19, 21, 10, 11.2))]
# what the legs' shadows cover in the button: lines, and how thick
SHADES = [((52, 53), (53.5, 34), 2.4), ((50, 34), (59.5, 34.5), 2), ((58, 46), (59.5, 34.5), 1.6), ((4, 39), (6, 28), 1.6), ((6, 28), (18, 31), 2.2), ((11, 30), (16, 26), 2)]


def scene(unit, size):
    """The original's plain with the Spider taken out: each row sown from the columns with only ground in them. The button is a closer view of
    the picture, so both come from the picture. The thin shins and the legs' shadows go on it here."""
    import make_files as m
    p = np.array(m.pcx(f"unitpics/{unit.name}.pcx").convert("RGB"))
    r, o, k = np.random.default_rng(4), np.zeros((size, size, 3), np.uint8), size / 64
    for y in range(size):
        v = y * .75 if size > 64 else (y + 4.9) / .743
        a, b = (1, 95) if v < 20 or v > 81 else (1, 66) if v > 72 else (85, 95)
        x = 0
        while x < size:
            w = min(int(r.integers(3, 7)), size - x)
            row = int(np.clip(round(v + (r.integers(-1, 2) if v > 10 else 0)), 0, 94))
            c = int(r.integers(a, b - w + 1))
            o[y, x:x + w] = p[row, c:c + w]
            x += w
    s, fx, fy = FRAME[size]
    shade = Image.new("L", (size * 4, size * 4))
    q, (bs, bx, by) = s / FRAME[64][0], FRAME[64]
    for (x0, y0), (x1, y1), w in SHADES:
        ImageDraw.Draw(shade).line([(((x - bx) * q + fx) * 4 * k, ((y - by) * q + fy) * 4 * k) for x, y in ((x0, y0), (x1, y1))], fill=165, width=round(w * q * 4 * k))
    o = Image.composite(Image.new("RGB", (size, size), (30, 30, 32)), Image.fromarray(o), shade.filter(ImageFilter.GaussianBlur(2.4 * k)).resize((size, size), Image.BOX))
    cy, sy, ce, se = math.cos(YAW), math.sin(YAW), math.cos(EL), math.sin(EL)

    def at(x, y, z):
        a, b = -x * cy + z * sy, x * sy + z * cy
        f = FAR / (FAR - se * y - ce * b)
        return (fx + s * a * f) * 4 * k, (fy - s * (ce * y - se * b) * f) * 4 * k
    shins = Image.new("L", (size * 4, size * 4))
    for knee, foot in SHINS:
        ImageDraw.Draw(shins).line([at(*knee), at(*foot)], fill=235, width=4 if size == 64 else 6)
    return Image.composite(Image.new("RGB", (size, size), (34, 34, 36)), o, shins.resize((size, size), Image.BOX))


PICTURE = dict(
    yaw=YAW, el=EL, far=FAR,
    scale=FRAME[64][0], foot=FRAME[64][1:],
    large=dict(scale=FRAME[128][0], foot=FRAME[128][1:]),
    scene=scene,
    shadow=((-17, 2), (-14, 9), (-5, 10), (6, 4), (17, 3), (20, -7), (5, -8)),
    light=(90, .95, 78),
    paint={"camoe01": "camoc02"},
    hide=["flare1", "flare2"],
)  # every part has room in the frame as it is, so there is no adjust: the scene's shins have to meet the knees
