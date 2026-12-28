"""Piranha: a submarine in one piece, with a torpedo pod low on each side of its nose. Nothing stands on a leg or a turret, so it has makers
of its own: tubes out of the pods, a launcher on the foredeck, plates on the flanks, jets beside the tail fin and a tank behind the sail."""
import numpy as np

import parts
from parts import BORE, GUN, HEAT, TEAM, VENT, box, solid, tube, wedge

RUST = ("paint1-100-20-0", "paint1-100-20-0", "paint1-100-20-0", "paint3-100-20-0")  # red all round, as the other submarines' tops: browns go olive, pink or grey in the blue light of the picture
NANO = tuple("paint%d-48-156-58" % i for i in range(4))  # brighter than the stock green, which goes grey there
SKIN = ("metal3a", "metal3b", "metal3b", "metal3c")
MID = .7                                     # the model stands a little to its left of the middle
SAIL = 15.8                                  # the sail's top


def slab(s, corners, way, thick, tx, draw=.9):
    """A plate on a sloping side: four corners (out from the middle, y, z) on the slope, and its top `thick` further out along `way`."""
    low, n = np.array(corners, float), np.array(way, float)
    c = low.mean(0)
    top = c + (low - c) * draw + n / np.linalg.norm(n) * thick
    return solid(np.concatenate([low, top]) * (s, 1, 1) + (MID, 0, 0), parts._BOX, tx)


def damage(out, spec):
    """A big torpedo tube out of the front of each pod. Scrap: a bent, patched one."""
    for s in (1, -1):
        at = lambda z: (MID + s * 6.7, 6.6, z)
        out.body("base", "dmg", tube(at(-20.5), at(-26), 2.6, 2.7, GUN) + tube(at(-27.4), at(-31.4), 2.9, 3.3, GUN, 8, BORE))
        out.band("base", "dmg", lambda t: tube(at(-26), at(-27.4), 3.25, 3.25, t))
    x = MID - 6.7
    out.broken("base", "dmg", tube((x, 6.6, -20.5), (x, 6.6, -26), 2.7, 2.5, RUST, 6) + tube((x, 6.6, -25.8), (x - 1.8, 4.4, -30.4), 2, 1.8, RUST, 6))


def rate(out, spec):
    """A twin launcher on the foredeck, with its magazine before the sail. Scrap: one knocked askew."""
    x = MID
    out.body("base", "rate", wedge((x - 4, 8.8, -16.6), (x + 4, 14, -10.4), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .6, .6, .9, .6)
             + sum((tube((x + d, 11.6, -16.2), (x + d, 11.6, -26), 1.6, 1.6, GUN, 8, BORE) for d in (-1.95, 1.95)), [])
             + wedge((x - 2.4, 7.4, -23), (x + 2.4, 10.4, -21), GUN))
    out.band("base", "rate", lambda t: wedge((x - 3.9, 9.6, -23.2), (x + 3.9, 13.5, -21.2), t, .5, .5))
    out.broken("base", "rate", box((x - 3.4, 9, -17), (x + 3.4, 12.8, -10.8), (TEAM[0],) + RUST[1:], .85, .16) + tube((x - 1.4, 11, -16.6), (x - 3.6, 9.4, -25), 1.6, 1.5, RUST, 6))


def plate(s, z0, z1, tx, more=0.):
    """A length of armour with a corner in it, from the deck over its edge and down the flank. It thins at both ends."""
    out = []
    for low, top in (([(4.3, 10.4), (7.4, 9.6)], [(5, 12.7 + more), (9.2 + more, 12.3 + more)]), ([(7.2, 9.8), (8.4, 4.4)], [(9.2 + more, 12.3 + more), (10.9 + more, 5.2)])):
        v = [(d, y, z) for (d, y), z in zip((low[0], low[1], low[1], low[0]), (z0, z0, z1, z1))]
        v += [(d, y, z) for (d, y), z in zip((top[0], top[1], top[1], top[0]), (z0 + 1.6, z0 + 1.6, z1 - 1.2, z1 - 1.2))]
        out += solid(np.array(v) * (s, 1, 1) + (MID, 0, 0), parts._BOX, tx)
    return out


def armour(out, spec):
    """Plates along each flank, over the edge of the deck. Scrap: a loose sheet."""
    for s in (1, -1):
        out.body("base", "arm", plate(s, -13, 5.4, SKIN) + slab(s, [(9.4, 11, -2.4), (9.4, 11, 2.6), (10.7, 5.8, 2.6), (10.7, 5.8, -2.4)], (.96, .27, 0), .5, TEAM))
        out.band("base", "arm", lambda t: plate(s, -9.6, -3.6, t, .4))
    out.broken("base", "arm", slab(-1, [(7.4, 11.8, -11), (7.4, 11, 3), (9.6, 4.6, 5), (9.8, 5.6, -12)], (.96, .27, 0), 1.2, RUST)
               + slab(-1, [(8.4, 11, -7), (8, 11.4, -1), (9.6, 7.4, 0), (9.6, 7, -8)], (.96, .27, 0), 1.6, RUST))


def speed(out, spec):
    """A water jet on each side of the tail fin, its nozzle over the stern. Scrap: a bent, rusty one."""
    for s in (1, -1):
        p, q = np.array([MID + s * 3.3, 11.4, 9]), np.array([MID + s * 4.8, 15.2, 29.6])
        at = lambda k: p + (q - p) * k
        out.body("base", "spd", tube(p, at(.4), 2, 2.3, TEAM) + tube(at(.4), at(.7), 2.3, 2.4, GUN) + tube(at(.82), q, 2.6, 3.2, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.7), at(.82), 2.95, 2.95, t))
    x = MID - 3.2
    out.broken("base", "spd", tube((x, 11.2, 9), (x, 12, 15), 1.9, 1.9, TEAM, 6) + tube((x, 12, 15), (x - .6, 13, 20.6), 1.9, 1.8, RUST, 6)
               + tube((x - .6, 12.8, 20), (x - 1.6, 18, 24), 1.8, 1.6, RUST, 6))


def repair(out, spec):
    """A nano tank across the back of the sail."""
    x, y, z = MID, SAIL + 2.3, 4.2
    out.body("base", "rep", wedge((x - 1.6, SAIL - 5.4, z - 1.4), (x + 1.6, SAIL, z + 1.8), GUN) + tube((x - 4.2, y, z), (x - 7, y, z), 3.1, 2.2, TEAM) + tube((x + 4.2, y, z), (x + 7, y, z), 3.1, 2.2, TEAM)
             + tube((x - 4.2, y, z), (x + 4.2, y, z), 2.8, 2.8, NANO))
    out.band("base", "rep", lambda t: tube((x + 3.2, y, z), (x + 4.5, y, z), 3.35, 3.35, t) + tube((x - 4.5, y, z), (x - 3.2, y, z), 3.35, 3.35, t))


def crest(out, spec):
    """Legendary's gold sail on the sail's front."""
    out.legendary("base", wedge((MID - .9, SAIL - .3, -7), (MID + .9, SAIL + 6, -1.4), parts.stripe(parts.LEGENDARY), .35, .35, 2, .8, 2))


SPEC = dict(
    mat=SKIN,
    makers={"dmg": damage, "rate": rate, "arm": armour, "spd": speed, "rep": repair},
    crest=crest,
)

# round the submarine, in the button's pixels; the larger picture is a wider cut of the same
EDGE = [(1, 13), (4, 10), (9, 10.5), (16, 15), (22, 15.5), (27.5, 15), (28.5, 12), (31.5, 12), (32, 17), (36, 21), (41, 23), (54, 30), (54.5, 35), (61, 41), (60.5, 45), (58, 47.5),
        (46, 44.5), (43, 46.5), (38, 44.5), (32, 40.5), (26, 38), (14, 27), (8, 24.5), (1, 21)]


def sea(unit, size):
    """The original's sea with the submarine cleaned out: the water beside it runs in, with its own grain."""
    from gui import pcx
    from PIL import Image, ImageDraw, ImageFilter
    small = size <= 64
    p = np.array((unit.button() if small else pcx(f"unitpics/{unit.name}.pcx")).convert("RGB")).astype(float)
    n = len(p)
    gone = Image.new("L", (n, n))
    ImageDraw.Draw(gone).polygon(EDGE if small else [(x * 1.33 + 7.2, y * 1.33 + 9) for x, y in EDGE], fill=255)
    gone = np.array(gone.filter(ImageFilter.MaxFilter(3))) > 0
    rim = 2 if small else 1
    p = np.pad(p[rim:n - rim, rim:n - rim], ((rim, rim), (rim, rim), (0, 0)), "edge")
    # the open water's own colour, without what the submarine would bleed into it
    bell = np.exp(-np.subtract.outer(np.arange(n), np.arange(n)) ** 2 / 8.)
    blur = lambda a: bell @ a @ bell
    free = blur(~gone * 1.) + 1e-6
    soft = np.stack([blur(p[..., c] * ~gone) / free for c in range(3)], -1)
    o = np.where(gone[..., None], p[~gone].mean(0), soft)
    for _ in range(2500):
        q = np.pad(o, ((1, 1), (1, 1), (0, 0)), "edge")
        o[gone] = ((q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 4)[gone]
    grain, r, flat = p - soft, np.random.default_rng(4), p.copy()
    for y in range(n):                                      # the grain of the same row, from the nearest open sea
        water = np.flatnonzero(~gone[y])
        for x in np.flatnonzero(gone[y]):
            near = water[np.argsort(abs(water - x))[:n // 8]]
            flat[y, x] = o[y, x] + grain[y, r.choice(near)]
    return Image.fromarray(np.clip(flat, 0, 255).astype(np.uint8)).resize((size, size), Image.LANCZOS)


PICTURE = dict(
    paint={"corve03b": "graynoise4", "arm01c": "noise6d", "corveh03c": "noise6d", "noise2b": "noise6d", "corv03b": "noise6d"},      # its flanks and the sail's side are dark there
    yaw=3.9, el=.578, far=79, scale=1.104, foot=(26.3, 34), large=dict(scale=.98, foot=(27.6, 36.1)),
    shadow=False, light=(24, np.array([.86, .93, .86]), np.array([8, 26, 54.])), scene=sea,      # blue, as under water
)


def adjust(mods, tier):
    if tier and "dmg" in mods:  # room for the big tubes, near to the camera
        return dict(scale=.985, foot=(25.4, 34))
    return dict(scale=1.07, foot=(27.6, 34)) if tier and "spd" in mods else {}
