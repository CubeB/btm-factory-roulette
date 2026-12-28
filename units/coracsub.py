"""Advanced Construction Sub of the Core. When it builds, its two deck doors swing up and over, 6 out from their hinges, to hang down the hull's sides,
and the nano arm rises to 14 to 18 high and turns, reaching 13 from the middle: nothing may stand on the deck or beside it. So the plates go on the bow
and the engines' outer sides, the emitters on the front wings, the tanks on the second wings and the jets on the engines, clear of the tail's colour."""
import numpy as np

import parts
from parts import GUN, HEAT, TEAM, solid, stripe, tube, wedge

# a red top to the rust, as the other submarines have, and a brighter green: the usual ones go grey in the blue light of the picture
RUST = ("paint1-100-20-0", "rust1", "rust2", "rust3")
NANO = tuple("paint%d-48-156-58" % i for i in range(4))
SKIN = ("metal3a", "metal3b", "metal3b", "metal3d")
SIDES = (1, -1)
OUT, WING = 15.6, 4.2                        # how far out the wings' parts stand, and the wings' height


def slab(s, corners, way, thick, tx, draw=.9):
    """A plate on a sloping side: four corners (x outward, y, z) on the slope, and its top `thick` further out along `way`."""
    low, n = np.array(corners, float), np.array(way, float)
    c = low.mean(0)
    top = c + (low - c) * draw + n / np.linalg.norm(n) * thick
    return solid(np.concatenate([low, top]) * (s, 1, 1), parts._BOX, tx)


def bow(z, part):
    """A corner of the bow at z: its ridge's edge, or its foot."""
    t = (-15.8 - z) / 24.1
    return (7.1 - 5.8 * t, 9.6 - 4.5 * t, z) if part == "edge" else (9.8 - 8.1 * t, 4.2, z)


def armour(out, spec):
    """Plates over the bow, on top and down both sides, and on the engines' outer sides. Scrap: a loose sheet."""
    up, away = (0, .98, -.18), (.86, .42, -.3)
    top = lambda a, b: [(-bow(a, "edge")[0], *bow(a, "edge")[1:]), bow(a, "edge"), bow(b, "edge"), (-bow(b, "edge")[0], *bow(b, "edge")[1:])]
    flank = lambda a, b: [bow(a, "edge"), bow(a, "foot"), bow(b, "foot"), bow(b, "edge")]
    out.body("base", "arm", slab(1, top(-16.4, -25.6), up, 3, SKIN) + slab(1, top(-26.6, -35), up, 2.6, TEAM))
    out.band("base", "arm", lambda t: slab(1, top(-19.4, -22.6), up, 3.5, t, .97))
    for s in SIDES:
        out.body("base", "arm", slab(s, flank(-16.4, -25.6), away, 3, SKIN) + slab(s, flank(-26.6, -35), away, 2.4, SKIN)
                 + slab(s, [(12.3, 8.3, 21), (14.4, 4.2, 21.6), (8.6, 4.2, 34.6), (7, 7.2, 34.2)], (.8, .48, .34), 2.8, SKIN))
        out.band("base", "arm", lambda t: slab(s, flank(-19.4, -22.6), away, 3.5, t, .97)
                 + slab(s, [(11, 8.1, 24.4), (13.2, 4.2, 24.6), (11.4, 4.2, 28.6), (9.6, 7.8, 28.2)], (.8, .48, .34), 3.3, t, .97))
    out.broken("base", "arm", slab(1, [(-8.6, 11.6, -15.6), (7.4, 9.6, -17), (3.6, 7.4, -31), (-5.6, 9.2, -29)], up, 1.3, RUST)
               + slab(1, [(-5.6, 12, -18), (2.6, 11, -18.6), (1.4, 9.8, -25), (-4.4, 10.8, -24.4)], up, 1.3, RUST))


def speed(out, spec):
    """A water jet on top of each engine, its nozzle over the stern. Scrap: a bent, rusty one."""
    for s in SIDES:
        p, q = np.array([s * 10.4, 10, 18.6]), np.array([s * 8.2, 12.6, 43])
        at = lambda k: p + (q - p) * k
        out.body("base", "spd", tube(p, at(.42), 2.2, 2.9, TEAM) + tube(at(.42), at(.6), 2.9, 2.9, GUN) + tube(at(.72), q, 3.2, 4.1, GUN, 8, HEAT)
                 + wedge((s * 8 - 1.8, 5.6, 27), (s * 8 + 1.8, 9.8, 35), GUN))
        out.band("base", "spd", lambda t: tube(at(.6), at(.72), 3.6, 3.6, t))
    out.broken("base", "spd", tube((-10.4, 10, 18.6), (-9.4, 11, 28), 2.4, 2.6, TEAM, 6) + tube((-9.4, 10.8, 27.4), (-12.6, 16.6, 36), 2.4, 2.1, RUST, 6))


def repair(out, spec):
    """A nano tank on each of the second wings."""
    y = WING + 4
    for s in SIDES:
        at = lambda a, b, r, q, t: tube((s * OUT, y, a), (s * OUT, y, b), r, q, t)
        out.body("base", "rep", at(2.2, 10.2, 3.3, 3.3, NANO) + at(.8, -1.4, 3.6, 2.5, TEAM) + at(11.6, 13.8, 3.6, 2.5, TEAM)
                 + wedge((s * OUT - 2, WING - .2, 3), (s * OUT + 2, y - 2, 8.6), GUN))
        out.band("base", "rep", lambda t: at(.8, 2.2, 3.9, 3.9, t) + at(10.2, 11.6, 3.9, 3.9, t))


def building(out, spec):
    """A nano emitter on each front wing. Scrap: one bent."""
    y = WING + 3.6
    for s in SIDES:
        at = lambda a, b, r, q, t: tube((s * OUT, y, a), (s * OUT, y, b), r, q, t)
        out.body("base", "bld", wedge((s * OUT - 3.1, WING - .2, -11.6), (s * OUT + 3.1, y + 3.2, -2.6), TEAM, .7, .7, .9, .9) + at(-10.6, -13.6, 2.4, 2.4, GUN) + at(-15.2, -24.6, 3.7, 1.8, NANO))
        out.band("base", "bld", lambda t: at(-13.6, -15.2, 4.2, 4.2, t))
    out.broken("base", "bld", tube((-OUT, y - .6, -3), (-OUT, y - .6, -11.4), 3, 2.7, RUST, 6) + tube((-OUT, y - .6, -10.8), (-OUT + 3, y - 2.4, -19.4), 2, 1.8, RUST, 6))


def crest(out, spec):
    """Legendary's gold fins, on the tips of the front wings."""
    for s in SIDES:
        x = s * 20.2
        out.legendary("base", solid([(x - .9, 4, -8), (x + .9, 4, -8), (x + .9, 4, -1.6), (x - .9, 4, -1.6), (x + s * 2 - .5, 15, -2.4),
                                     (x + s * 2 + .5, 15, -2.4), (x + s * 2 + .5, 15, 1.4), (x + s * 2 - .5, 15, 1.4)], parts._BOX, stripe(parts.LEGENDARY)))


OPEN = {"door1": (0, 0, -228), "door2": (0, 0, 228), "boom": 39, "neck": -39}
SPEC = dict(
    mat=SKIN,
    makers=dict(arm=armour, rep=repair, spd=speed, bld=building),
    crest=crest,
    moves=[{"door1": (0, 0, -100), "door2": (0, 0, 100)}, OPEN, {**OPEN, "neck": (-39, 90, 0)}, {**OPEN, "neck": (-39, 200, 0)}],
)

# round the submarine, in pixels, in the game's two pictures of it
EDGE = {
    64: [(2, 31), (15, 30), (13, 27), (13, 25), (24, 23), (22, 21), (24, 15), (28, 13), (40, 7), (44, 7), (49, 13), (51, 9), (56, 9), (58, 16), (59, 24), (57, 28), (55, 29), (58, 33),
         (55, 34), (51, 35), (56, 37), (59, 40), (50, 43), (40, 42), (38, 45), (26, 52), (20, 56), (14, 56), (14, 39), (6, 37), (3, 33)],
    96: [(4, 47), (23, 46), (18, 39), (36, 36), (33, 32), (36, 28), (36, 24), (40, 21), (62, 12), (67, 14), (73, 20), (76, 15), (83, 15), (87, 26), (89, 37), (85, 43), (81, 44), (88, 50),
         (83, 53), (76, 54), (84, 57), (89, 60), (76, 65), (59, 64), (55, 68), (38, 79), (30, 85), (22, 84), (22, 58), (9, 57), (4, 49)],
}


def sea(unit, size):
    """The original's sea with the submarine cleaned out: the water beside it runs in, with its own grain."""
    from gui import pcx
    from PIL import Image, ImageDraw, ImageFilter
    small = size <= 64
    p = np.array((unit.button() if small else pcx(f"unitpics/{unit.name}.pcx")).convert("RGB")).astype(float)
    n = p.shape[1]
    p = np.pad(p, ((0, n - len(p)), (0, 0), (0, 0)), "edge")      # this unit's button is a row short
    gone = Image.new("L", (n, n))
    ImageDraw.Draw(gone).polygon(EDGE[n], fill=255)
    gone = np.array(gone.filter(ImageFilter.MaxFilter(3))) > 0
    rim = 2 if small else 1
    p = np.pad(p[rim:n - rim, rim:n - rim], ((rim, rim), (rim, rim), (0, 0)), "edge")
    bell = np.exp(-np.subtract.outer(np.arange(n), np.arange(n)) ** 2 / 8.)
    blur = lambda a: bell @ a @ bell
    free = blur(~gone * 1.) + 1e-6           # the open water's own colour, without what the submarine would bleed into it
    soft = np.stack([blur(p[..., c] * ~gone) / free for c in range(3)], -1)
    o = np.where(gone[..., None], p[~gone].mean(0), soft)
    for _ in range(2500):
        q = np.pad(o, ((1, 1), (1, 1), (0, 0)), "edge")
        o[gone] = ((q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 4)[gone]
    grain, r, flat = p - soft, np.random.default_rng(4), p.copy()
    for y in range(n):                       # the grain of the same row, from the nearest open sea
        water = np.flatnonzero(~gone[y])
        for x in np.flatnonzero(gone[y]):
            near = water[np.argsort(abs(water - x))[:n // 8]]
            flat[y, x] = o[y, x] + grain[y, r.choice(near)]
    return Image.fromarray(np.clip(flat, 0, 255).astype(np.uint8)).resize((size, size), Image.LANCZOS)


PICTURE = dict(
    yaw=2.83, el=.467, far=None,             # worked out from the corners of the original, which has no perspective
    scale=1.28, foot=(33.2, 37.2), large=dict(foot=(33.2, 38.4)),
    paint={"metal3b": "graynoise3"},
    shadow=False, light=(42, np.array([.92, .94, .86]), np.array([6, 38, 92.])), scene=sea,      # blue, as under water
)


def adjust(mods, tier):
    """Room for the jets behind and the plates on the bow."""
    if tier == 1:
        return {}
    scale, x, y = (1.14, 31, 42.6) if "spd" in mods else (1.2, 32.6, 37.6)
    return dict(scale=scale, foot=(x, y - .6), large=dict(foot=(x, y)))
