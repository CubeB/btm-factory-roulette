"""Fibber: a sonar jamming submarine in one piece, two half shells round a fork, with no weapon. Nothing stands on a leg or a turret, so it
has makers of its own: plates on the shells, jets beside the stern, and a tank across the hull. Nothing goes on the fork, which moves."""
import numpy as np

import parts
from parts import GUN, HEAT, TEAM, box, solid, tube, wedge

SHELL = 8.5                                  # the flat top of the half shells and of the hull
RUST = ("paint1-100-20-0", "rust1", "rust2", "rust3")  # a red top, as the Lurker's: the game's brown goes pink in the blue light
NANO = tuple("paint%d-48-156-58" % i for i in range(4))  # brighter than the stock green, which goes grey there
SKIN = ("graynoise1", "graynoise2", "graynoise2", "noise6c")


def slab(s, corners, way, thick, tx, draw=.9):
    """A plate on a side of a shell: four corners (x outward, y, z) on it, and its top `thick` further out along `way`."""
    low, n = np.array(corners, float), np.array(way, float)
    c = low.mean(0)
    top = c + (low - c) * draw + n / np.linalg.norm(n) * thick
    return solid(np.concatenate([low, top]) * (s, 1, 1), parts._BOX, tx)


def armour(out, spec):
    """Plates over the top and the flanks of each shell. Scrap: a loose sheet."""
    up, side = (0, 1, 0), (.88, .47, 0)
    for s in (1, -1):
        out.body("base", "arm", slab(s, [(4.3, SHELL, -18), (7.6, SHELL, -14.6), (9, SHELL, -7.4), (4.3, SHELL, -7.4)], up, 1.9, SKIN)
                 + slab(s, [(4.3, SHELL, -3.8), (9.4, SHELL, -3.8), (8.3, SHELL, 5.6), (4.3, SHELL, 5.6)], up, 1.9, SKIN)
                 + slab(s, [(8.4, SHELL, -14.4), (9.5, SHELL, -4), (12, 4, -4), (10.8, 4, -13.4)], side, 1.9, SKIN)
                 + slab(s, [(9.5, SHELL, -3.4), (8.6, SHELL, 6), (10.8, 4, 6), (12, 4, -3.4)], side, 1.9, SKIN)
                 + slab(s, [(5, SHELL, -2.6), (8.3, SHELL, -2.6), (7.6, SHELL, 4.4), (5, SHELL, 4.4)], up, 2.3, TEAM))
        out.band("base", "arm", lambda t: slab(s, [(4.1, SHELL, -6.8), (9.4, SHELL, -6.8), (9.7, SHELL, -4.4), (4.1, SHELL, -4.4)], up, 2.5, t)
                 + slab(s, [(9.2, SHELL + 1.4, -6.8), (9.5, SHELL + 1.4, -4.4), (12.1, 4, -4.4), (11.8, 4, -6.8)], side, 2.5, t))
    out.broken("base", "arm", slab(-1, [(3.4, SHELL + .6, -15), (8.6, SHELL + 1.4, -13), (10.4, SHELL + .2, -1), (4.4, SHELL + .2, -3)], up, 1.3, RUST)
               + slab(-1, [(5, SHELL + 1.8, -11), (8.6, SHELL + 2.2, -10), (9, SHELL + 1.4, -5), (5.4, SHELL + 1.4, -6)], up, 1.2, RUST))


def speed(out, spec):
    """A water jet along each side of the hull, on the shell's rear, its nozzle beside the stern. Scrap: a bent, rusty one."""
    for s in (1, -1):
        p, q = np.array([s * 6.4, 10, 7.4]), np.array([s * 8, 10.8, 28.6])
        at = lambda k: p + (q - p) * k
        out.body("base", "spd", tube(p, at(.36), 1.8, 2.3, TEAM) + tube(at(.36), at(.66), 2.3, 2.4, GUN) + tube(at(.8), q, 2.6, 3.1, GUN, 8, HEAT)
                 + box((min(s * 3.4, s * 6.6), 7.2, 13.6), (max(s * 3.4, s * 6.6), 9.8, 18.6), GUN))      # what holds it to the hull
        out.band("base", "spd", lambda t: tube(at(.66), at(.8), 3, 3, t))
    out.broken("base", "spd", tube((-6.4, 10.2, 7), (-6.6, 10.4, 14), 2.1, 2.1, TEAM, 6) + tube((-6.6, 10.4, 14), (-7.2, 10.8, 20), 2.1, 2, RUST, 6)
               + tube((-7.2, 10.6, 19.4), (-8.4, 15.6, 24), 2, 1.7, RUST, 6))


def repair(out, spec):
    """A nano tank across the hull, before the player's stripe."""
    y, z = SHELL + 4.4, 1.6
    out.body("base", "rep", wedge((-2.6, SHELL - .3, z - 2.4), (2.6, y - 1.4, z + 2), GUN) + tube((-3.8, y, z), (-6.8, y, z), 2.8, 2, TEAM) + tube((3.8, y, z), (6.8, y, z), 2.8, 2, TEAM)
             + tube((-3.8, y, z), (3.8, y, z), 2.5, 2.5, NANO))
    out.band("base", "rep", lambda t: tube((2.8, y, z), (4.1, y, z), 3.05, 3.05, t) + tube((-4.1, y, z), (-2.8, y, z), 3.05, 3.05, t))


def crest(out, spec):
    """Legendary's gold tail fin."""
    out.legendary("base", wedge((-.9, 10.6, 19), (.9, 18.4, 25.4), parts.stripe(parts.LEGENDARY), .35, .35, 2.2, .8, 2.4))


SPEC = dict(
    mat=SKIN,
    makers={"arm": armour, "spd": speed, "rep": repair},
    crest=crest,
    moves=[{"fork": (0, 0, 90)}, {"fork": (0, 0, 45)}],
)

# round the submarine, in pixels of the button; the large picture is the same one, half as large again
EDGE = [(5, 55), (5, 41), (8, 31), (21, 19), (33, 12.5), (39, 12.5), (42, 7), (49, 6), (57, 10), (57, 33), (54, 39), (45, 48), (36, 51), (24, 56), (14, 60), (6, 57)]


def sea(unit, size):
    """The original's sea with the submarine cleaned out: the water beside it runs in, with its own grain."""
    from gui import pcx
    from PIL import Image, ImageDraw, ImageFilter
    small = size <= 64
    p = np.array((unit.button() if small else pcx(f"unitpics/{unit.name}.pcx")).convert("RGB")).astype(float)
    n = len(p)
    gone = Image.new("L", (n, n))
    ImageDraw.Draw(gone).polygon(EDGE if small else [(x * 1.5, y * 1.5) for x, y in EDGE], fill=255)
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
    yaw=2.672, el=.621, far=55, scale=1.35, foot=(37, 33.9), large_x=0,
    shadow=False, light=(40, np.array([.92, 1.04, 1.06]), np.array([2, 16, 54.])), paint={"armv3a": "graynoise1", "armv3b": "graynoise1"}, scene=sea,      # blue, as under water
)


def adjust(mods, tier):
    """Room for the jets and the fin over the stern."""
    if not tier:
        return dict(scale=1.25, foot=(36, 34.5)) if mods else {}
    if "spd" in mods or tier == 5:
        return dict(scale=1.21, foot=(35.6, 36.5))
    return dict(scale=1.25, foot=(36, 34.5)) if mods else {}
