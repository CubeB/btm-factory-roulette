"""Advanced Construction Sub. When it builds, the two halves of its ridge swing up and drop into the hull, and the nano arm rises between them to 26 to 30
high and turns, reaching 17 from the middle of the post: nothing may stand on the ridge, nor over it that high. So the plates go on the bow wing and
down the pods' sides, a tank on each pod, the emitters on the pods' noses and the jets along the hull's shoulders, over the fins."""
import numpy as np

import parts
from parts import GUN, HEAT, TEAM, solid, stripe, tube, wedge

# a redder top than the rust of the others, and a brighter green: theirs go grey in the blue light of the picture
RUST = ("paint1-100-20-0", "rust1", "rust2", "rust3")
NANO = tuple("paint%d-48-156-58" % i for i in range(4))
SKIN = ("graynoise2", "metal3b", "metal3b", "metal3d")
SIDES = (1, -1)
POD, WING = 13.3, 8.9                        # the middle of a pod, whose top is at 12.8, and the top of the wing


def slab(s, corners, way, thick, tx, draw=.9):
    """A plate on a sloping side: four corners (x outward, y, z) on the slope, and its top `thick` further out along `way`."""
    low, n = np.array(corners, float), np.array(way, float)
    c = low.mean(0)
    top = c + (low - c) * draw + n / np.linalg.norm(n) * thick
    return solid(np.concatenate([low, top]) * (s, 1, 1), parts._BOX, tx)


def armour(out, spec):
    """Plates on the wing's ends and its leading edge, and down each pod's outer side. Scrap: a loose sheet, on the side without its bent emitter."""
    end = [(17.6, WING - .2, -14), (25.2, WING - .2, -14), (20.4, WING - .2, -24.4), (17.6, WING - .2, -25.4)]
    edge = [(1, WING + .1, -31), (19.6, WING + .1, -24.2), (17.6, 5.2, -29.8), (1, 5.2, -36)]
    flank = [(15.4, 13, -13.6), (18, 8.6, -13.6), (18, 8.6, 3.6), (15.4, 13, 3.6)]
    skirt = [(17.7, 9.4, -13.4), (15.6, 4.6, -13.4), (15.6, 4.6, 3.4), (17.7, 9.4, 3.4)]
    for s in SIDES:
        out.body("base", "arm", slab(s, end, (0, 1, 0), 3.4, TEAM) + slab(s, edge, (.2, .8, -.56), 3, SKIN)
                 + slab(s, flank, (.87, .5, 0), 3.2, SKIN) + slab(s, skirt, (.88, -.48, 0), 2.6, SKIN))
        out.band("base", "arm", lambda t: slab(s, [(17.5, WING, -17.4), (23.8, WING, -17.4), (21.9, WING, -21.6), (17.5, WING, -21.6)], (0, 1, 0), 4, t, .97)
                 + slab(s, [(15.3, 13.2, -7), (18.1, 8.6, -7), (18.1, 8.6, -2.4), (15.3, 13.2, -2.4)], (.87, .5, 0), 3.7, t, .97))
    out.broken("base", "arm", slab(-1, [(15, 9.6, -15), (25.6, 10.6, -13.4), (21.4, 8.8, -25.6), (13, 8.8, -27)], (0, 1, 0), 1.3, RUST)
               + slab(-1, [(16.6, 10.6, -17), (22.6, 11.2, -16), (20.4, 10, -22), (16, 10, -22.6)], (0, 1, 0), 1.3, RUST))


def speed(out, spec):
    """A water jet along each shoulder of the hull, its nozzle over the stern. The front of it is in the player's colour, as it hides the fin."""
    for s in SIDES:
        p, q = np.array([s * 10, 13.4, 9.5]), np.array([s * 10.8, 16.4, 40])
        at = lambda k: p + (q - p) * k
        out.body("base", "spd", tube(p, at(.52), 2, 2.8, TEAM) + tube(at(.52), at(.68), 2.8, 2.8, GUN) + tube(at(.78), q, 3.1, 3.9, GUN, 8, HEAT)
                 + wedge((min(s * 7, s * 12), 8.6, 15), (max(s * 7, s * 12), 13.4, 23), GUN))
        out.band("base", "spd", lambda t: tube(at(.68), at(.78), 3.5, 3.5, t))
    out.broken("base", "spd", tube((9.8, 13, 9.5), (10, 13.4, 19), 2.2, 2.4, TEAM, 6) + tube((10, 13.2, 18.4), (13, 18.6, 27), 2.2, 1.9, RUST, 6))


def repair(out, spec):
    """A nano tank along the top of each pod."""
    for s in SIDES:
        at = lambda a, b, r, q, t: tube((s * POD, 15.6, a), (s * POD, 15.6, b), r, q, t)
        out.body("base", "rep", at(-9.4, 1.4, 3.4, 3.4, NANO) + at(-10.8, -13.2, 3.7, 2.6, TEAM) + at(2.8, 5.4, 3.7, 2.6, TEAM))
        out.band("base", "rep", lambda t: at(-10.8, -9.4, 4, 4, t) + at(1.4, 2.8, 4, 4, t))


def building(out, spec):
    """A nano emitter on each pod's nose, over the wing. Scrap: one bent."""
    y = 12.6
    for s in SIDES:
        at = lambda a, b, r, q, t: tube((s * POD, y, a), (s * POD, y, b), r, q, t)
        out.body("base", "bld", wedge((s * POD - 3.2, WING - .2, -21.6), (s * POD + 3.2, 15.8, -14), TEAM, .7, .7, .9, 0) + at(-21, -23.8, 2.4, 2.4, GUN) + at(-25.4, -34.4, 3.7, 1.8, NANO))
        out.band("base", "bld", lambda t: at(-23.8, -25.4, 4.2, 4.2, t))
    out.broken("base", "bld", tube((POD, 11.6, -14.4), (POD, 11.6, -22), 3, 2.7, RUST, 6) + tube((POD, 11.6, -21.4), (POD + 4, 10.8, -29.6), 2, 1.8, RUST, 6))


def crest(out, spec):
    """Legendary's gold fins, on the ends of the wing."""
    for s in SIDES:
        x = s * 21.6
        out.legendary("base", solid([(x - .9, 8.6, -20), (x + .9, 8.6, -20), (x + .9, 8.6, -14.4), (x - .9, 8.6, -14.4), (x + s * 2 - .5, 20, -14.6),
                                     (x + s * 2 + .5, 20, -14.6), (x + s * 2 + .5, 20, -10.8), (x + s * 2 - .5, 20, -10.8)], parts._BOX, stripe(parts.LEGENDARY)))


SPEC = dict(
    mat=SKIN,
    makers=dict(arm=armour, rep=repair, spd=speed, bld=building),
    crest=crest,
    moves=[{"door1": (0, 0, -67), "door2": (0, 0, 67)}, {"door1": (0, 0, -67), "door2": (0, 0, 67), "post": 0, "gun": (0, 160, 0)}],
)

# round the submarine, in pixels: the game's two pictures of it are cut a little differently
EDGE = {
    64: [(12, 20), (18, 22), (18, 17), (24, 14), (30, 15), (34, 20), (37, 26), (40, 26), (45, 26), (51, 35), (57, 35), (58, 46), (48, 55), (31, 56), (22, 50), (26, 44), (20, 35), (19, 29)],
    96: [(18, 30), (27, 33), (27, 25), (33, 21), (42, 21), (47, 26), (49, 21), (52, 23), (55, 31), (58, 42), (61, 39), (67, 39), (78, 54), (87, 52), (87, 71), (72, 84), (48, 84), (32, 73), (40, 68), (29, 56), (31, 49), (27, 43)],
}


def sea(unit, size):
    """The original's sea with the submarine cleaned out: the water beside it runs in, with its own grain."""
    from gui import pcx
    from PIL import Image, ImageDraw, ImageFilter
    small = size <= 64
    p = np.array((unit.button() if small else pcx(f"unitpics/{unit.name}.pcx")).convert("RGB")).astype(float)
    n = len(p)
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
    yaw=3.585, el=.77, far=900,              # worked out from the corners of the original
    scale=.76, foot=(35, 39.6), large_x=0,
    shadow=False, light=(20, np.array([.65, .84, .88]), np.array([10, 28, 80.])), scene=sea,      # blue, as under water
)


def adjust(mods, tier):
    """Room for the plates beside, and the jets behind."""
    return dict(scale=.71, foot=(34, 39.8)) if tier and ({"arm", "spd"} & set(mods) or tier == 5) else {}
