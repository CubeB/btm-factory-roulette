"""Copperhead: a flak tank. Two long guns at the sides of a turret that stands on a bent neck, high above two sloping tracks.

The guns lean up about the turret's middle, so what goes with them stays outside the turret's cheeks (10.4), and the turret swings round well
above the tracks (24), so what is on those stays below 22."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from parts import _BOX, BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

MAT = ("noise2c", "noise2c", "noise2c", "noise2d")
SIDES = (1, -1)  # its left first: the near one in the picture
Y = 28.4  # the guns' height


def slab(x0, x1, z0, z1, low, high, tx, l=0, r=0, f=0, b=0):
    """A wedge that lies along the slope of the tracks: `low` and `high` are heights above their tops."""
    top = lambda z: 4.4 + (z + 14.9) * .457
    return solid([[x0, top(z0) + low, z0], [x1, top(z0) + low, z0], [x1, top(z1) + low, z1], [x0, top(z1) + low, z1],
                  [x0 + l, top(z0 + f) + high, z0 + f], [x1 - r, top(z0 + f) + high, z0 + f], [x1 - r, top(z1 - b) + high, z1 - b], [x0 + l, top(z1 - b) + high, z1 - b]], _BOX, tx)


def damage(out, spec):
    """A thick sleeve and a wide muzzle brake on each gun. Scrap: the near one is patched, and bent down."""
    for s in SIDES:
        at = lambda z: (s * 6.95, Y, z)
        out.body("guns", "dmg", tube(at(-11), at(-20.4), 1.9, 2.05, MAT) + tube(at(-22.4), at(-23.8), 1.6, 1.6, GUN) + tube(at(-23.8), at(-29.8), 2.5, 2.9, GUN, 8, BORE))
        out.band("guns", "dmg", lambda t: tube(at(-20.4), at(-22.4), 2.6, 2.6, t))
    out.broken("guns", "dmg", tube((6.95, Y, -16), (6.95, Y, -24.4), 2.1, 1.9, RUST, 6) + tube((6.95, Y, -24), (8.8, 25.4, -31), 1.6, 1.5, RUST, 6))


def rate(out, spec):
    """A third and a fourth gun outside the others, each out of an ammunition box that leans with them."""
    for s in SIDES:
        x = s * 12.1
        a, b = sorted((s * 9.7, s * 14.5))
        out.body("guns", "rate", tube((x, Y, -5), (x, Y, -16), 1.2, 1.2, GUN) + tube((x, Y, -16), (x, Y, -21), 1.7, 1.8, GUN, 8, BORE)
                 + wedge((a, 25, -6), (b, 31.6, 2.6), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .5, .5, .8, .8))
        out.band("guns", "rate", lambda t: wedge((a - .15, 24.9, -3.2), (b + .15, 31.95, -.4), t, .5, .5) + tube((x, Y, -14.4), (x, Y, -16), 2, 2, t))
    out.broken("guns", "rate", box((9.7, 24.8, -5), (14, 30, 2), (TEAM[0],) + RUST[1:], .85, -.25) + tube((12.2, 27, -4.6), (13.8, 24.6, -12), 1.35, 1.2, RUST, 6))


def armour(out, spec):
    """A casing along the slope of each track, with a skirt outside it."""
    for s in SIDES:
        l, r = (.3, 2.2) if s > 0 else (2.2, .3)
        a, b = sorted((s * 7.6, s * 16.6))
        c, d = sorted((s * 15.6, s * 17.2))
        out.body("base", "arm", slab(a, b, -12.4, 6.4, -.6, 2.5, MAT, l, r, 1.8, 1.4) + slab(c, d, -11, 6, -5.2, .6, MAT, 0 if s > 0 else .5, .5 if s > 0 else 0, .4, .4)
                 + slab(a + l + .6, b - r - .6, -8.4, -2, 2.4, 2.75, TEAM))
        out.band("base", "arm", lambda t: slab(a - .2, b + .2, -.8, 2.4, -.7, 2.85, t, l, r))
    out.broken("base", "arm", solid([[q[0], q[1], q[2]] for q in ((8, 7.6, -9.5), (17, 5.6, -9.5), (17, 11, 2.5), (8, 13, 2.5), (8.4, 9, -9), (16.6, 7, -9), (16.6, 12.4, 2), (8.4, 14.4, 2))], _BOX, RUST)
               + solid([[q[0], q[1], q[2]] for q in ((9.6, 8.8, -7), (14.4, 7.7, -7), (14.4, 10.6, -1), (9.6, 11.7, -1), (9.6, 10.2, -7), (14.4, 9.1, -7), (14.4, 12, -1), (9.6, 13.1, -1))], _BOX, RUST[1:] + RUST[:1]))


def speed(out, spec):
    """Two exhausts at the corners of the turret's back, on a manifold round its end. Scrap: a plate hangs off a track's front."""
    out.body("turret", "spd", wedge((-6.6, 28.8, 11.4), (6.6, 32.4, 17.4), (TEAM[0], TEAM[1], TEAM[2], VENT[3]), .6, .6, .2, 1.2))
    for s in SIDES:
        p, q = np.array([s * 5.6, 31, 14]), np.array([s * 8.4, 39.6, 17.6])
        at = lambda n: p + (q - p) * n
        out.body("turret", "spd", tube(p, at(.55), 1.8, 1.9, GUN) + tube(at(.77), q, 2.1, 2.5, GUN, 8, HEAT))
        out.band("turret", "spd", lambda t: tube(at(.55), at(.77), 2.45, 2.45, t))
    out.broken("base", "spd", box((6.4, 4.2, -17.4), (13.6, 5.8, -11), RUST, .9, -.2) + box((12.4, .4, -17.6), (14, 5, -14.6), RUST, 1, .1))


def repair(out, spec):
    """The nano tank lies between the tracks, ahead of the neck."""
    y, z, r = 11, -7.4, 3
    bar = lambda a, b, r0, r1, t: tube((a, y, z), (b, y, z), r0, r1, t)
    out.body("base", "rep", wedge((-3, 4, z - 1.6), (3, y - .6, z + 2.4), GUN, .3, .3) + bar(-3.8, 3.8, r, r, NANO) + bar(-6.9, -3.8, r * .8, r * 1.08, TEAM) + bar(6.9, 3.8, r * .8, r * 1.08, TEAM))
    out.band("base", "rep", lambda t: bar(-4.6, -3, r * 1.18, r * 1.18, t) + bar(3, 4.6, r * 1.18, r * 1.18, t))


def crest(out, spec):
    """Legendary's fins stand on the tracks' backs, low enough for the turret to pass over."""
    for x in (11.4, -11.4):
        out.legendary("base", wedge((x - 1, 11.6, 4.4), (x + 1, 21, 9.8), stripe(LEGENDARY), .3, .3, 2, .5, 2.6))


SPEC = dict(
    mat=MAT, makers=dict(dmg=damage, rate=rate, arm=armour, spd=speed, rep=repair), crest=crest,
    moves=[{"guns": -70}, {"turret": (0, 90, 0)}, {"turret": (0, 180, 0), "guns": -30}, {"turret": (0, -50, 0), "guns": -15}],
)


def scene(unit, size):
    """The picture's haze and grass, sown again from what is clear of the unit, with the shadows of the turret and the near track."""
    from gui import pcx
    p, r = np.array(pcx(f"unitpics/{unit.name}.pcx").convert("RGB")).astype(float), np.random.default_rng(4)
    o = np.zeros((size, size, 3))
    for y in range(size):
        x = 0
        while x < size:
            row = min(94, max(1, round(y * 96 / size) + (int(r.integers(-1, 2)) if y > 8 else 0)))
            clear = 95 if row < 14 else 46 if row < 24 else 6 if row < 39 else 24 if row < 45 else 30 if row < 63 else 35 if row < 73 else 58 if row < 88 else 95
            w = min(int(r.integers(2, 4) if clear < 9 else r.integers(3, 7)), size - x)
            at = int(r.integers(0, clear - w + 1))
            o[y, x:x + w] = p[row, at:at + w]
            x += w
    k, dark = size / 96, Image.new("L", (size, size))
    draw = ImageDraw.Draw(dark)
    for shape in ([(70, 40), (82, 36), (97, 35), (97, 50), (80, 51), (72, 50)], [(84, 56), (97, 58), (97, 66), (88, 72), (76, 83), (72, 86)], [(32, 47.4), (56, 43.6), (58, 45), (33, 49.4)], [(46, 73), (54, 68), (62, 71), (52, 75)]):
        draw.polygon([(x * k, y * k) for x, y in shape], fill=215)
    o *= 1 - np.array(dark.filter(ImageFilter.GaussianBlur(.9 * k)))[..., None] / 255 * .9
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))


PICTURE = dict(
    yaw=2.525, el=.618, far=59.1,
    scale=.8, foot=(43.7, 44.2), large_x=0,
    scene=scene, light=(80, 1.12, 62), shadow=False,  # `scene` has the shadows
    paint={"graynoise2": "graynoise1", "graynoise3": "graynoise3", "metal3c": "metal3b"},  # its guns are paler there
    hide=["flare1", "flare2"],
)


def adjust(mods, tier):
    """The longer guns would leave the frame on the left, and the exhausts at its top."""
    if "dmg" in mods:
        return dict(scale=.72, foot=(45, 44.2))
    if tier and "spd" in mods:
        return dict(scale=.74, foot=(42.6, 46))
    return {}
