"""Shark: a submarine in one piece, with a torpedo pod low on each side of its nose and team coloured fins behind them. Nothing stands on a leg
or a turret, so it has makers of its own: tubes out of the pods, a launcher on the nose, plates on the flanks, jets over the tail and a tank
behind the cabin."""
import numpy as np

import parts
from parts import BORE, GUN, HEAT, TEAM, VENT, box, solid, tube, wedge

RUST = ("paint1-100-20-0", "rust1", "rust2", "rust3")  # a red top, as the other submarines': the game's brown goes grey in the blue light of the picture
NANO = tuple("paint%d-48-146-58" % i for i in range(4))   # a brighter green, for the same reason
SKIN = ("metal3a", "metal3b", "metal3b", "metal3c")
half = lambda z: 7.8 - .146 * (z + 4.9)      # the deck behind its widest place, z -4.9: half its width, and its height
deck = lambda z: 11.2 - .051 * (z + 4.9)


def damage(out, spec):
    """A big torpedo tube out of the front of each pod. Scrap: a bent, patched one."""
    for s in (1, -1):
        at = lambda z: (s * 6.1, 7.2, z)
        out.body("base", "dmg", tube(at(-17.2), at(-23.2), 2.5, 2.6, GUN) + tube(at(-24.6), at(-28.8), 2.8, 3.2, GUN, 8, BORE))
        out.band("base", "dmg", lambda t: tube(at(-23.2), at(-24.6), 3.15, 3.15, t))
    out.broken("base", "dmg", tube((-6.1, 7.2, -17.2), (-6.1, 7.2, -23.2), 2.7, 2.5, RUST, 6) + tube((-6.1, 7.2, -23), (-8.2, 5, -27.8), 2, 1.8, RUST, 6))


def rate(out, spec):
    """A twin launcher on the nose, with its magazine before the cabin. Scrap: one knocked askew."""
    out.body("base", "rate", wedge((-3.9, 9.4, -21.4), (3.9, 14, -15.6), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .6, .6, .9, .6)
             + sum((tube((x, 11.8, -21), (x, 11.8, -30.4), 1.6, 1.6, GUN, 8, BORE) for x in (-1.95, 1.95)), [])
             + wedge((-1.9, 7.8, -27.4), (1.9, 10.6, -25.4), GUN))
    out.band("base", "rate", lambda t: wedge((-3.9, 9.8, -27.6), (3.9, 13.7, -25.6), t, .5, .5))
    out.broken("base", "rate", box((-3.4, 9.6, -21.6), (3.4, 13, -15.8), (TEAM[0],) + RUST[1:], .85, .16) + tube((-1.4, 11.2, -21.2), (-3.8, 9.8, -29.4), 1.6, 1.5, RUST, 6))


def plate(s, z0, z1, tx, more=0., low=4.6):
    """A length of armour with a corner in it, from the deck over its edge and down the flank. It thins at both ends."""
    out, ends = [], ((z0, z0 + 1.6), (z1, z1 - 1.2))
    for a, b in ((0, 1), (1, 2)):
        v = []
        for up in (0, 1):
            for (z, inner), way in zip(ends, ((a, b), (b, a))):
                h, y, q = half(z), deck(z), inner if up else z
                line = [(h - 2.9, y - .3), (h - .3, y - .3), (h - .3, low)] if not up else [(h - 2.4, y + 2.6 + more), (h + 2.1 + more, y + 2.1 + more), (h + 2.9 + more, low + .8 - more)]
                v += [(line[i][0] * s, line[i][1], q) for i in way]
        out += solid(v, parts._BOX, tx)
    return out


def armour(out, spec):
    """Plates along each flank behind the fins, over the edge of the deck. Scrap: a loose sheet."""
    for s in (1, -1):
        out.body("base", "arm", plate(s, -4, 10, SKIN) + plate(s, 3.6, 8.8, TEAM, .15, 5.6))
        out.band("base", "arm", lambda t: plate(s, -2.4, 3.4, t, .4))
    out.broken("base", "arm", solid([(-6, 11.6, -3), (-9.8, 11.6, -3), (-8.4, 10.8, 9), (-4.4, 10.8, 9), (-6, 12.8, -3), (-9.4, 12.8, -3), (-8.2, 12, 9), (-4.4, 12, 9)], parts._BOX, RUST)
               + solid([(-8, 12.4, -3.6), (-8, 5.4, -1), (-7, 4.6, 8), (-6.4, 11.6, 8), (-9.6, 12.4, -3.6), (-10.4, 5.4, -1), (-9.4, 4.6, 8), (-8.2, 11.6, 8)], parts._BOX, RUST))


def speed(out, spec):
    """Two water jets along the tail, their nozzles over the stern. Scrap: a bent, rusty one."""
    for s in (1, -1):
        p, q = np.array([s * 3, 10.8, 11]), np.array([s * 4.8, 14.6, 30.4])
        at = lambda k: p + (q - p) * k
        out.body("base", "spd", tube(p, at(.4), 2, 2.3, TEAM) + tube(at(.4), at(.7), 2.3, 2.4, GUN) + tube(at(.82), q, 2.6, 3.2, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.7), at(.82), 2.95, 2.95, t))
    out.broken("base", "spd", tube((-3, 10.6, 11), (-3, 11.4, 17), 1.9, 1.9, TEAM, 6) + tube((-3, 11.4, 17), (-3.6, 12.4, 22.4), 1.9, 1.8, RUST, 6)
               + tube((-3.6, 12.2, 21.8), (-4.8, 17, 25.6), 1.8, 1.6, RUST, 6))


def repair(out, spec):
    """A nano tank across the deck, right behind the cabin."""
    y, z = 13.7, 7.4
    out.body("base", "rep", wedge((-2.4, 10, z - 1.9), (2.4, y - 1.4, z + 1.9), GUN) + tube((-4, y, z), (-6.8, y, z), 3, 2.1, TEAM) + tube((4, y, z), (6.8, y, z), 3, 2.1, TEAM)
             + tube((-4, y, z), (4, y, z), 2.7, 2.7, NANO))
    out.band("base", "rep", lambda t: tube((3, y, z), (4.3, y, z), 3.25, 3.25, t) + tube((-4.3, y, z), (-3, y, z), 3.25, 3.25, t))


def crest(out, spec):
    """Legendary's gold shark fin on the cabin's top."""
    out.legendary("base", wedge((-.9, 13.6, -9.4), (.9, 21, -1.6), parts.stripe(parts.LEGENDARY), .35, .35, 3.4, 1.2, 3))


SPEC = dict(
    mat=SKIN,
    makers={"dmg": damage, "rate": rate, "arm": armour, "spd": speed, "rep": repair},
    crest=crest,
)

# round the submarine, in pixels: in the game's button and in its larger picture
EDGE = {
    64: [(0, 13), (6, 12), (12, 12), (17, 9), (24, 9), (26, 15), (33, 16), (41, 19), (44, 23), (50, 25), (53, 31), (57, 34), (59, 41), (62, 48), (59, 52), (54, 50), (46, 47), (39, 46),
         (31, 41), (20, 40), (16, 37), (18, 33), (17, 27), (13, 24), (3, 22), (0, 17)],
    96: [(11, 27), (22, 26), (29, 23), (39, 23), (41, 29), (51, 32), (59, 35), (70, 41), (73, 48), (79, 54), (80, 60), (85, 68), (81, 73), (74, 71), (58, 67), (47, 60), (36, 59), (29, 54),
         (33, 49), (27, 41), (14, 38), (11, 33)],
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
    paint={"corve03b": "graynoise3", "32xlogos": "graynoise4", "32xgouraud": "graynoise3", "arm01b": "graynoise1", "arm01c": "corsea4a", "arm01d": "noise6d", "corv02c": "noise6d", "corv02e": "noise6d", "corv03c": "noise6d", "corv03b": "noise6d", "corv08b": "graynoise2",
           "noise3b": "graynoise1", "noise3c": "noise6d", "noise3d": "noise6d", "arm3c": "corsea4a", "arm3b": "graynoise1", "corv07c": "graynoise4"},
    yaw=3.8, el=.65, far=62, scale=1.2, foot=(27.7, 34), large=dict(scale=.97, foot=(29.1, 34.7)),
    shadow=False, light=(24, np.array([.76, .87, .82]), np.array([6, 28, 60.])), scene=sea,      # blue, as under water
)


def adjust(mods, tier):
    if not tier:
        return dict(scale=1.06, foot=(27.9, 33.6)) if mods else {}
    if {"dmg", "rate"} & set(mods):  # room for what stands out ahead, near to the camera
        return dict(scale=.99, foot=(26, 34))
    return dict(scale=1.08, foot=(29.5, 35.5)) if "spd" in mods else {}
