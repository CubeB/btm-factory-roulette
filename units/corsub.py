"""Snake: a submarine in one piece, with a torpedo tube in the front of each side pod. Nothing stands on a leg or a turret, so it has makers
of its own: tubes on the pods, a launcher on the foredeck, plates over the pods, jets and a tank behind the cabin."""
import numpy as np

import parts
from parts import BORE, GUN, HEAT, NANO, RUST, TEAM, VENT, box, solid, tube, wedge

SKIN = ("corsea1a", "corsea1b", "corsea1b", "corsea1d")
TOP = 15.6                                   # the cabin's top edge, at z 10.3


def slab(s, corners, way, thick, tx, draw=.88):
    """A plate on a sloping side: four corners (x outward, y, z) on the slope, and its top `thick` further out along `way`."""
    low, n = np.array(corners, float), np.array(way, float)
    c = low.mean(0)
    top = c + (low - c) * draw + n / np.linalg.norm(n) * thick
    return solid(np.concatenate([low, top]) * (s, 1, 1), parts._BOX, tx)


def damage(out, spec):
    """A big torpedo tube out of the front of each pod. Its sleeve is in the player's colour, as it stands over the fins. Scrap: a bent one."""
    for s in (1, -1):
        at = lambda z: (s * 11, 7.6, z)
        out.body("base", "dmg", tube(at(-1.5), at(-7.4), 2.7, 2.9, TEAM) + tube(at(-8.9), at(-12.6), 3.1, 3.5, GUN, 8, BORE))
        out.band("base", "dmg", lambda t: tube(at(-7.4), at(-8.9), 3.45, 3.45, t))
    out.broken("base", "dmg", tube((11, 7.6, -1.5), (11, 7.6, -6.4), 2.8, 2.6, TEAM, 6) + tube((11, 7.6, -6.2), (12.8, 5.4, -11), 2.2, 2, RUST, 6))


def rate(out, spec):
    """A twin launcher on the foredeck, with its magazine before the cabin. Scrap: one knocked askew."""
    out.body("base", "rate", wedge((-4, 7.4, -3), (4, 11.7, 3.6), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .6, .6, .9, .6)
             + sum((tube((x, 9.8, -2.6), (x, 9.8, -13), 1.6, 1.6, GUN, 8, BORE) for x in (-1.95, 1.95)), [])
             + wedge((-2.6, 6, -10), (2.6, 8.8, -8), GUN))
    out.band("base", "rate", lambda t: wedge((-3.9, 7.9, -10.2), (3.9, 11.7, -8.2), t, .5, .5))
    out.broken("base", "rate", box((-3.2, 7.2, -4), (3.6, 10.8, 2.4), (TEAM[0],) + RUST[1:], .85, -.16) + tube((1.6, 9, -3.6), (4, 7.8, -12), 1.5, 1.4, RUST, 6))


def armour(out, spec):
    """Plates over each pod's shoulder, top and flank. Scrap: a loose sheet."""
    front = [(9.4, 11.5, 1.9), (14.9, 9.1, 1.9), (13.5, 8.7, -2.5), (9.6, 10.4, -2.5)]
    top = [(9.3, 11.5, 2.5), (14.8, 9.1, 2.5), (12.4, 9.1, 17), (9, 10.6, 17)]
    flank = [(14.9, 9.4, .6), (12.4, 9.4, 17.4), (12.4, 5, 17.4), (14.9, 5, .6)]
    for s in (1, -1):
        out.body("base", "arm", slab(s, front, (.35, .85, -.4), 2.2, SKIN) + slab(s, top, (.4, .91, 0), 2.4, SKIN) + slab(s, flank, (.99, 0, .14), 2.4, SKIN)
                 + slab(s, [(9.8, 11.2, 10.6), (13.3, 9.5, 10.6), (12.6, 9.4, 15.4), (9.6, 10.7, 15.4)], (.4, .91, 0), 2.8, TEAM))
        out.band("base", "arm", lambda t: slab(s, [(9.2, 11.6, 4.6), (14.7, 9.1, 4.6), (14, 9.1, 8.6), (9.1, 11.3, 8.6)], (.4, .91, 0), 2.9, t))
    out.broken("base", "arm", slab(1, [(9, 12.6, -1), (15.4, 10.6, 0), (13.6, 9.8, 13), (8.8, 11.2, 12)], (.4, .91, 0), 1.2, RUST)
               + slab(1, [(10.4, 13.4, 2), (13.6, 12.2, 2), (13, 11.6, 7.4), (10.2, 12.8, 7)], (.4, .91, 0), 1.2, RUST))


def speed(out, spec):
    """A water jet on each side of the stern, its nozzle up behind the cabin. Scrap: a bent, rusty one."""
    for s in (1, -1):
        p, q = np.array([s * 6.2, 11.6, 11]), np.array([s * 7.4, 17.9, 26.4])
        at = lambda k: p + (q - p) * k
        out.body("base", "spd", tube(p, at(.4), 2, 2.2, TEAM) + tube(at(.4), at(.7), 2.2, 2.3, GUN) + tube(at(.82), q, 2.5, 3, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.7), at(.82), 2.85, 2.85, t))
    out.broken("base", "spd", tube((6.2, 11.6, 11), (6.6, 14, 17), 2, 2, TEAM, 6) + tube((6.6, 13.8, 16.6), (9, 18, 20.4), 1.9, 1.7, RUST, 6))


def repair(out, spec):
    """A nano tank across the cabin's top."""
    y, z = TOP + 1.6, 11.6
    out.body("base", "rep", wedge((-2.6, TOP - 1.6, z - 1.6), (2.6, TOP + .4, z + 2), GUN) + tube((-3.4, y, z), (-6, y, z), 2.7, 2, TEAM) + tube((3.4, y, z), (6, y, z), 2.7, 2, TEAM)
             + tube((-3.4, y, z), (3.4, y, z), 2.45, 2.45, NANO))
    out.band("base", "rep", lambda t: tube((2.5, y, z), (3.7, y, z), 2.95, 2.95, t) + tube((-3.7, y, z), (-2.5, y, z), 2.95, 2.95, t))


def crest(out, spec):
    """Legendary's gold tail fins, one on each pod."""
    for s in (1, -1):
        out.legendary("base", wedge((s * 11.3 - .8, 9.4, 10), (s * 11.3 + .8, 18, 16.4), parts.stripe(parts.LEGENDARY), .3, .3, 2, .8, 3))


SPEC = dict(
    mat=SKIN,
    makers={"dmg": damage, "rate": rate, "arm": armour, "spd": speed, "rep": repair},
    crest=crest,
)

# round the submarine, in pixels: the game's button and its larger picture show it from different places
EDGE = {
    64: [(1, 37), (8, 34), (16, 31), (20, 24), (14, 20), (14, 14), (28, 6), (35, 4), (48, 4), (61, 11), (62, 25), (45, 34), (46, 47), (41, 53), (31, 42), (23, 50), (8, 52), (7, 41), (1, 42)],
    96: [(6, 72), (26, 62), (30, 55), (15, 50), (15, 39), (30, 31), (47, 20), (62, 20), (87, 25), (92, 35), (90, 46), (84, 56), (65, 66), (69, 80), (58, 82), (54, 75), (44, 79), (30, 80), (23, 76), (9, 77)],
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
    gone |= (p[..., 1] > p[..., 2]) & (p[..., 1] > 90)      # green specks left round its edge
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
    yaw=2.7, el=.44, far=70, scale=1.53, foot=(34.4, 32.2), large_x=0,
    shadow=False, light=(20, np.array([.9, 1.04, 1.06]), np.array([0, 16, 40.])), scene=sea,      # blue, as under water
)


def adjust(mods, tier):
    if not tier:
        return dict(scale=1.4, foot=(33.5, 33.5))
    if {"spd", "rep"} & set(mods) or tier == 5:
        return dict(scale=1.29, foot=(33, 36))
    return dict(scale=1.4, foot=(33.5, 33.5)) if mods else {}
