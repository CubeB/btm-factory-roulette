"""Phalanx: a flak truck. Its four guns lean up one by one, on a turret that swings them round over the whole hull. So what is on the hull
stays below 17, and the exhausts and the ammunition go with the turret."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, stripe, tube, wedge

MAT = ("cl01a", "cl01a", "cl02a", "noise4b")
STEEL = ("graynoise2", "graynoise1", "graynoise2", "graynoise3")  # paler than GUN: the muzzles face the camera from the shade
SIDES = (1, -1)  # its left first: the near one in the picture
# (piece, x, y, muzzle, how thick): the upper two are shorter, and there is little room between them and the lower ones
BARRELS = [("gun4", 5, 18.25, -14, 1.35), ("gun1", -5, 18.25, -14, 1.35), ("gun3", 3, 20.25, -9.5, 1.05), ("gun2", -3, 20.25, -9.5, 1.05)]


def muzzle(p, q, r0, r1):
    """A brake with a pale rim round its bore."""
    x, y, z = q
    return tube(p, q, r0, r1, STEEL) + tube((x, y, z + .5), (x, y, z - .12), r1 * .62, r1 * .62, BORE)


def damage(out, spec):
    """A thick sleeve and a wide muzzle brake on each of the four guns. Scrap: the near one is patched, and bent down."""
    for piece, x, y, z, r in BARRELS:
        at = lambda n: (x, y, z - n)
        out.body(piece, "dmg", tube(at(-3.6), at(.2), r, r * 1.12, MAT) + tube(at(1.4), at(2.3), r, r, GUN) + muzzle(at(2.3), at(5.6), r * 1.38, r * 1.5))
        out.band(piece, "dmg", lambda t: tube(at(.2), at(1.4), r * 1.42, r * 1.42, t))
    piece, x, y, z, r = BARRELS[0]
    out.broken(piece, "dmg", tube((x, y, z + 5), (x, y, z - .4), 1.7, 1.55, RUST, 6) + tube((x, y, z - .2), (x + 1.4, y - 2, z - 4.4), 1.2, 1.1, RUST, 6))


def rate(out, spec):
    """A fifth and a sixth gun outside the others, each out of an ammunition box on the turret's side."""
    for s, piece in zip(SIDES, ("gun4", "gun1")):
        x, y = s * 9.1, 18.4
        a, b = sorted((s * 6.4, s * 11.6))
        out.body(piece, "rate", tube((x, y, .5), (x, y, -7), 1.05, 1.05, GUN) + muzzle((x, y, -7), (x, y, -10.4), 1.5, 1.6))
        out.band(piece, "rate", lambda t: tube((x, y, -5.8), (x, y, -7.2), 1.75, 1.75, t))
        out.body("turret", "rate", wedge((a, 16.4, -.6), (b, 21.2, 7.4), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .5, .5, .8, .6))
        out.band("turret", "rate", lambda t: wedge((a - .15, 16.3, 2.2), (b + .15, 21.55, 4.7), t, .5, .5))
    out.broken("turret", "rate", box((6.4, 16, 0), (10.4, 20, 6.6), (TEAM[0],) + RUST[1:], .85, -.25) + tube((8.6, 17.8, .6), (10.6, 16.2, -5.6), 1.15, 1, RUST, 6))


def armour(out, spec):
    """A sloped casing along each side, over the wheels. The roof beside it keeps the player's colour."""
    for s in SIDES:
        l, r = (.2, 2) if s > 0 else (2, .2)
        a, b = sorted((s * 9.9, s * 15))
        c, d = sorted((s * 14.1, s * 15.5))
        out.body("base", "arm", wedge((a, 7.8, -11), (b, 12.9, 13), MAT, l, r, 3.4, 1.6) + wedge((c, 3.8, -9.6), (d, 8.8, 12), MAT, 0 if s > 0 else .5, .5 if s > 0 else 0, .8, .8)
                 + wedge((a + l + .5, 12.85, .4), (b - r - .5, 13.15, 10.6), TEAM))
        out.band("base", "arm", lambda t: wedge((a, 7.8, -5.4), (b + .2, 13.2, -2), t, l, r) if s > 0 else wedge((a - .2, 7.8, -5.4), (b, 13.2, -2), t, l, r))
    out.broken("base", "arm", box((10, 9, -8.6), (15.2, 10.4, 5), RUST, .92, -.24) + box((10.8, 10.2, -5), (14, 11.2, .6), RUST, 1, -.24))


def speed(out, spec):
    """Two exhausts on a manifold behind the guns. On the tail, the hull would hide them and the barrels hit them."""
    out.body("turret", "spd", wedge((-5.4, 17.6, 11.6), (5.4, 21.2, 16), (TEAM[0], TEAM[1], TEAM[2], VENT[3]), .5, .5, .2, .9))
    for s in SIDES:
        p, q = np.array([s * 4, 20, 14]), np.array([s * 6.6, 27, 17.6])
        at = lambda n: p + (q - p) * n
        out.body("turret", "spd", tube(p, at(.55), 1.5, 1.6, GUN) + tube(at(.75), q, 1.8, 2.1, GUN, 8, HEAT))
        out.band("turret", "spd", lambda t: tube(at(.55), at(.75), 2.05, 2.05, t))
    out.broken("base", "spd", box((8.4, 8.6, -14.6), (14.4, 10, -7), RUST, .9, -.2) + box((12.6, 2.6, -13.4), (14.1, 9, -10.8), RUST, 1, .1))


def repair(out, spec):
    """The nano tank lies across the sloped nose, under the guns."""
    y, z, r = 12.1, -16.6, 1.95
    bar = lambda a, b, r0, r1, t: tube((a, y, z), (b, y, z), r0, r1, t)
    out.body("base", "rep", wedge((-3, 8.4, z - 1.6), (3, y - .6, z + 2.4), GUN, .3, .3) + bar(-3, 3, r, r, NANO) + bar(-5.6, -3, r * .75, r * 1.08, TEAM) + bar(5.6, 3, r * .75, r * 1.08, TEAM))
    out.band("base", "rep", lambda t: bar(-3.6, -2.3, r * 1.2, r * 1.2, t) + bar(2.3, 3.6, r * 1.2, r * 1.2, t))


def crest(out, spec):
    """Legendary's fins stand on the edges of the roof, low enough for the guns to pass over."""
    for x in (9, -9):
        out.legendary("base", wedge((x - .9, 11.4, 4), (x + .9, 16.3, 9.4), stripe(LEGENDARY), .25, .25, 2, .5, 2.4))


SPEC = dict(
    mat=MAT, makers=dict(dmg=damage, rate=rate, arm=armour, spd=speed, rep=repair), crest=crest,
    moves=[{g: -50 for g in ("gun1", "gun2", "gun3", "gun4")}, {"turret": (0, 90, 0)}, {"turret": (0, 180, 0)}, {"turret": (0, -50, 0), "gun1": -20, "gun4": -20}],
)


def scene(unit, size):
    """The picture's sky, and its ground sown again from what is clear of the unit: a strip at the left, and all of the lowest rows."""
    from gui import pcx
    p, r = np.array(pcx(f"unitpics/{unit.name}.pcx").convert("RGB")).astype(float), np.random.default_rng(4)
    edge = round(12 * size / 96)
    o = np.zeros((size, size, 3))
    o[:edge] = np.array(Image.fromarray(p[1:12, 1:95].astype(np.uint8)).resize((size, edge), Image.LANCZOS))
    for y in range(edge, size):
        x = 0
        while x < size:
            w = min(int(r.integers(3, 7)), size - x)
            row = min(94, max(12, round(y * 96 / size) + int(r.integers(-1, 2))))
            at = int(r.integers(1, (30 if row < 15 else 17 if row < 38 else 9 if row < 56 else 7 if row < 80 else 15 if row < 84 else 33 if row < 89 else 94) - w + 1))
            o[y, x:x + w] = p[row, at:at + w]
            x += w
    k, dark = size / 64, Image.new("L", (size, size))
    ImageDraw.Draw(dark).polygon([(x * k, y * k) for x, y in ((28, 54), (44, 26), (53, 23.5), (70, 23.5), (70, 43), (58, 52), (50, 57), (36, 56))], fill=225)
    o *= 1 - np.array(dark.filter(ImageFilter.GaussianBlur(1.3 * k)))[..., None] / 255 * .9
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))


PICTURE = dict(
    yaw=2.66, el=.512, far=48.8,
    scale=1.313, foot=(36.5, 43.6), large_x=0,
    scene=scene, light=(80, 1.4, 38),
    # its paint is darker there than the model's, and its guns are paler
    paint={"32xlogos": "graynoise4", "cl02a": "cl01a", "metal3a": "graynoise1", "metal3b": "metal3a", "graynoise2": "graynoise1", "graynoise3": "graynoise2",
           "graynoise4": "graynoise3"},
    shadow=False,  # `scene` has it, darker than the usual one
    hide=["flare1", "flare2", "flare3", "flare4"],
)


def adjust(mods, tier):
    """The longer barrels would leave the frame on the left, and the exhausts at its top."""
    if not tier:
        return {}
    if "dmg" in mods or "spd" in mods:
        return dict(scale=1.2, foot=(37, 43))
    if "arm" in mods or "rate" in mods:
        return dict(scale=1.26, foot=(36, 43.4))
    return {}
