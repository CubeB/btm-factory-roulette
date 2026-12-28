"""Hedgehog: an anti-missile carrier. To move it has its four guards on its deck and its launcher lying down the middle. To shoot, the guards slide
out and down beside its hull (7.6 out, 8.4 down) and the launcher stands up on its tail. So each guard has its own plate that goes with it, the
launcher carries the guns and the tank, and the exhausts stand behind the guards, clear of the launcher."""
import numpy as np
from PIL import Image, ImageDraw

from parts import _BOX, BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

CAMO = ("corcam5b", "corcam4d", "corcam5d", "corcam4d")
SIDES = (1, -1)
GUARDS = ((1, "guard1", -9), (1, "guard2", 6.1), (-1, "guard3", -9), (-1, "guard4", 6.1))   # the side, the piece and where its front is


def slab(s, z, down, along, low, high, tx, bevel=0.):
    """A plate lying on a guard's slope: from and to in parts of the slope from its ridge down, in units behind its front, and in height off it."""
    at = lambda u, w, h: (s * (3.9 + 7.5 * u + .746 * h), 16.8 - 8.4 * u + .666 * h, z + w)
    (a, b), (c, d), k, m = down, along, bevel / 11.3, bevel
    return solid([at(a, c, low), at(b, c, low), at(b, d, low), at(a, d, low), at(a + k, c + m, high), at(b - k, c + m, high), at(b - k, d - m, high), at(a + k, d - m, high)], _BOX, tx)


def damage(out, spec):
    """The launcher's mouth drawn out into a big round barrel."""
    at = lambda z: (0, 7.6, z)
    out.body("box", "dmg", wedge((-4.4, 4, -22), (4.4, 11, -17.6), CAMO, .5, .5, 0, .8) + tube(at(-24.2), at(-26), 3.6, 3.6, GUN) + tube(at(-26), at(-31), 4.3, 4.7, GUN, 8, BORE))
    out.band("box", "dmg", lambda t: tube(at(-21.4), at(-24.2), 4.8, 4.8, t))
    out.broken("box", "dmg", tube(at(-19.6), at(-25), 4.7, 4.3, RUST, 6) + tube(at(-24.6), (2, 5.4, -30.4), 3.1, 2.9, RUST, 6))


def rate(out, spec):
    """A thinner launcher at each side of the big one, out of an ammo box ahead of the guards."""
    y = 11.4
    for s in SIDES:
        x = s * 6.6
        lo, hi = sorted((s * 3.5, s * 9.4))
        out.body("box", "rate", tube((x, y, -14), (x, y, -20.6), 1.7, 1.7, GUN) + tube((x, y, -22.2), (x, y, -25), 2.1, 2.2, GUN, 8, BORE)
                 + wedge((lo, 8.7, -16.4), (hi, 14.6, -9.6), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .5, .5, .8, .5))
        out.band("box", "rate", lambda t: tube((x, y, -20.6), (x, y, -22.2), 2.3, 2.3, t) + wedge((x - 1.2, 14.4, -15.4), (x + 1.2, 15, -10.4), t))
    out.broken("box", "rate", box((3.4, 9.4, -16), (8.8, 14, -10), (TEAM[0],) + RUST[1:], .85, -.25) + tube((6.6, 11, -15), (8.6, 8.2, -22), 1.7, 1.5, RUST, 6))


def armour(out, spec):
    """A thick plate on the slope of each guard, in the player's colour as that is what it covers."""
    for s, piece, z in GUARDS:
        out.body(piece, "arm", slab(s, z, (.06, .97), (-.5, 9.5), -.3, 2.2, TEAM, 1.1))
        out.band(piece, "arm", lambda t: slab(s, z, (.4, .6), (.3, 8.7), 1.5, 2.6, t))
    out.broken("guard1", "arm", slab(1, -9, (.1, .8), (-.4, 7), 0, 1.3, (TEAM[0], RUST[1], TEAM[2], RUST[3])) + slab(1, -9, (.5, .95), (1.6, 5), 1.2, 2, RUST))


def speed(out, spec):
    """An exhaust at each side of the tail, behind the guards. Scrap: a patched outrigger."""
    for s in SIDES:
        p, q = np.array([s * 7.5, 8, 17.6]), np.array([s * 9.3, 21.8, 23])
        at = lambda n: p + (q - p) * n
        lo, hi = sorted((s * 4.2, s * 10.9))
        out.body("base", "spd", wedge((lo, 6, 15.6), (hi, 12, 20.8), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .6, .6, .2, 1) + tube(at(.1), at(.66), 2.1, 2.2, GUN) + tube(at(.8), q, 2.4, 2.8, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.66), at(.8), 2.7, 2.7, t))
    out.broken("base", "spd", box((12.6, 4, .4), (18.4, 6.6, 3.2), RUST, .9, -.2) + box((14.6, 1, 2.4), (20.2, 6.4, 5.6), RUST, .9, .16))


def repair(out, spec):
    """A nano tank along the top of the launcher."""
    at = lambda z: (0, 12.5, z)
    out.body("box", "rep", wedge((-1.8, 10, -15), (1.8, 11.6, -1), GUN) + tube(at(-13.6), at(-17), 2.6, 1.8, TEAM) + tube(at(-2.4), at(1), 2.6, 1.8, TEAM) + tube(at(-13.6), at(-2.4), 2.4, 2.4, NANO))
    out.band("box", "rep", lambda t: tube(at(-14.2), at(-12.6), 2.8, 2.8, t) + tube(at(-3.4), at(-1.8), 2.8, 2.8, t))


def crest(out, spec):
    """Legendary's fins stand on the deck between the front and rear guards."""
    for s in SIDES:
        out.legendary("base", wedge((s * 7.6 - .9, 8.2, .3), (s * 7.6 + .9, 23.5, 5.8), stripe(LEGENDARY), .35, .35, 2, .6, 2.6))


SPEC = dict(
    guns=[dict(at=(0, 7.5, -23.4), r=3.6, piece="box")], mat=CAMO,
    makers=dict(dmg=damage, rate=rate, arm=armour, spd=speed, rep=repair), crest=crest,
    moves=[{"box": -90}, {"box": -40}, {"base": (10, 0, 10)}, {}],
)

# what the unit and its shadow cover in the original picture, in its 96 columns and rows
UNIT = [(7, 52), (9, 42), (22, 33), (24, 30), (47, 15), (50, 16), (62, 16), (66, 17), (78, 31), (84, 25), (94, 37), (94, 66), (81, 71), (70, 73), (56, 81), (41, 80), (40, 73), (21, 70), (13, 67), (7, 63)]


def scene(unit, size):
    """The original's ground with the Hedgehog taken out: each row is filled from the ground in the rows nearest to it."""
    from gui import pcx
    big = size > 64
    p = np.array((pcx(f"unitpics/{unit.name}.pcx") if big else unit.button()).convert("RGB"))
    n, r = p.shape[0], np.random.default_rng(4)
    mask = Image.new("L", (n, n))
    ImageDraw.Draw(mask).polygon([(x * n / 96, y * n / 96) for x, y in UNIT], fill=255, outline=255)
    hole, o = np.array(mask) > 0, p.copy()
    for y in range(n):
        x = 0
        while x < n:
            w = min(int(r.integers(2, 5)), n - x)
            if hole[y, x:x + w].any():
                free, far = [], 2
                while len(free) < 40:
                    free = [(k, a) for k in range(max(3, y - far), min(n - 3, y + far) + 1) for a in range(2, n - 2 - w) if not hole[k, a:a + w].any()]
                    far += 1
                row, a = free[int(r.integers(len(free)))]
                o[y, x:x + w] = np.where(hole[y, x:x + w, None], p[row, a:a + w], o[y, x:x + w])
            x += w
    return Image.fromarray(o).resize((size, size), Image.LANCZOS)


PICTURE = dict(
    yaw=2.8175, el=.48, far=95,              # worked out from the corners of the original
    scale=1.333, foot=(32, 38.2), large_x=0,
    scene=scene, light=(84, 1.32, 90),
    paint={"32xgouraud": "corcam5c", "32xlogos": "corcam5c", "armv3c": "noise6d", "armv3d": "noise6d", "corve01c": "noise6d", "corve01d": "noise6d", "armv3b": "graynoise4"},
    shadow=[(0, -5), (14, -16), (23.5, -22), (31, -15), (32, 4), (22, 8.5), (14, 10), (4, 14.5), (0, 8)],
)


def adjust(mods, tier):
    """Lower with the exhausts and fins, which stand over the guards, and higher with the big barrel, which hangs out in front."""
    if not tier:
        return dict(scale=1.29, foot=(32.5, 37.8)) if "dmg" in mods else {}
    if tier == 5 or "spd" in mods:
        return dict(scale=1.17, foot=(33.5, 39)) if "dmg" in mods else dict(scale=1.2, foot=(32.5, 41))
    if "dmg" in mods:
        return dict(scale=1.25, foot=(33.5, 37))
    return dict(scale=1.29, foot=(32.5, 38.6)) if {"arm", "rate"} & set(mods) else {}
