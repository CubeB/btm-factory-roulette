"""Leviathan: a big submarine in one piece, with a torpedo pod on the end of each wing. Its launcher is never shown and its deck doors never open,
so the deck is free. Nothing stands on a leg or a turret, so it has makers of its own: tubes out of the pods, launchers on the wings, plates on
the bow and pods, jets over the engines and a tank across the deck. The player's colour is on the bow's hump, which stays clear."""
import numpy as np

import parts
from parts import BORE, GUN, HEAT, TEAM, VENT, box, solid, tube, wedge

# a red top to the rust, as the other submarines have, and a brighter green: the usual ones go grey in the blue light of the picture
RUST = ("paint1-100-20-0", "rust1", "rust2", "rust3")
NANO = tuple("paint%d-48-146-58" % i for i in range(4))
SKIN = ("metal3a", "metal3b", "metal3b", "metal3d")
SIDES = (1, -1)
POD, MID = 31.05, 8.25                       # the pods' middle: how far out, and how high
DECK = 17.


def slab(s, corners, way, thick, tx, draw=.9):
    """A plate on a sloping side: four corners (x outward, y, z) on the slope, and its top `thick` further out along `way`."""
    low, n = np.array(corners, float), np.array(way, float)
    c = low.mean(0)
    top = c + (low - c) * draw + n / np.linalg.norm(n) * thick
    return solid(np.concatenate([low, top]) * (s, 1, 1), parts._BOX, tx)


def damage(out, spec):
    """A big torpedo tube out of the front of each pod. Scrap: a bent, patched one."""
    for s in SIDES:
        at = lambda z: (s * POD, MID, z)
        out.body("base", "dmg", tube(at(1), at(-8), 4.2, 4.5, SKIN) + tube(at(-10.4), at(-17), 4.8, 5.6, GUN, 8, BORE))
        out.band("base", "dmg", lambda t: tube(at(-8), at(-10.4), 5.5, 5.5, t))
    x = -POD
    out.broken("base", "dmg", tube((x, MID, 1), (x, MID, -8), 4.5, 4.1, RUST, 6) + tube((x, MID, -7.6), (x + 3.4, MID - 3.4, -15), 3.4, 3, RUST, 6))


def rate(out, spec):
    """A second, thinner tube on each wing, out of an ammo box. Scrap: one knocked askew."""
    for s in SIDES:
        x, y = s * 19.4, 15.4
        out.body("base", "rate", tube((x, y, 0), (x, y, -13), 3, 3, GUN) + tube((x, y, -13), (x, y, -19), 3.3, 3.5, GUN, 8, BORE)
                 + wedge((x - 4.2, 10, -2), (x + 4.2, 19.8, 11.6), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .9, .9, 1.4, 1.4))
        out.band("base", "rate", lambda t: tube((x, y, -9.6), (x, y, -13), 4.1, 4.1, t))
    x = -19.4
    out.broken("base", "rate", box((x - 4, 10, -2), (x + 4, 17.6, 10), (TEAM[0],) + RUST[1:], .85, .2) + tube((x, 14.6, -1), (x + 3.4, 12.4, -15), 2.6, 2.4, RUST, 6))


def bow(k, part):
    """A corner of the bow, k of the way down it: its front's edge, or its side's rear one."""
    return (5 - .4 * k, 17.1 - 16.7 * k, -32 - 11.7 * k) if part == "front" else (8.7 + 6.8 * k, 17.1 - 16.7 * k, -26.2)


def armour(out, spec):
    """Plates over the bow's front and sides, and over the top and outer side of each pod. Scrap: a loose sheet."""
    ahead, away = (0, .57, -.82), (.8, .33, -.5)
    front = lambda a, b: [(-bow(a, "front")[0], *bow(a, "front")[1:]), bow(a, "front"), bow(b, "front"), (-bow(b, "front")[0], *bow(b, "front")[1:])]
    flank = lambda a, b: [bow(a, "front"), bow(a, "side"), bow(b, "side"), bow(b, "front")]
    out.body("base", "arm", slab(1, front(.14, .94), ahead, 3, SKIN))
    out.band("base", "arm", lambda t: slab(1, front(.3, .5), ahead, 3.6, t, .97))
    for s in SIDES:
        out.body("base", "arm", slab(s, flank(.14, .94), away, 3, SKIN)
                 + slab(s, [(26.6, 11.4, 4.4), (35.4, 11.4, 4.4), (35.4, 11.4, 29), (26.6, 11.4, 29)], (0, 1, 0), 2.6, SKIN)
                 + slab(s, [(34.7, 13, 4.4), (34.7, 4, 4.4), (34.7, 4, 29), (34.7, 13, 29)], (1, 0, 0), 2.4, SKIN)
                 + slab(s, [(28.2, 13.4, 16), (33.8, 13.4, 16), (33.8, 13.4, 26), (28.2, 13.4, 26)], (0, 1, 0), 1.1, TEAM))
        out.band("base", "arm", lambda t: slab(s, flank(.3, .5), away, 3.6, t, .97)
                 + slab(s, [(26.4, 11.5, 8.4), (37.4, 11.5, 8.4), (37.4, 11.5, 13), (26.4, 11.5, 13)], (0, 1, 0), 3.1, t, .97))
    out.broken("base", "arm", slab(-1, [(24.4, 14.6, 5), (36, 12, 3), (37.4, 11.8, 24), (26.4, 13.4, 26)], (0, 1, 0), 1.6, RUST)
               + slab(-1, [(27, 15.6, 8), (34, 14, 7), (34.6, 13.8, 16), (28, 15.4, 17)], (0, 1, 0), 1.5, RUST))


def speed(out, spec):
    """A jet over each engine, its nozzle up behind the stern. Scrap: a bent, rusty one."""
    for s in SIDES:
        p, q = np.array([s * 10.4, 13, 14]), np.array([s * 14, 24, 47])
        at = lambda k: p + (q - p) * k
        out.body("base", "spd", tube(p, at(.4), 3, 3.6, TEAM) + tube(at(.4), at(.66), 3.6, 3.7, GUN) + tube(at(.76), q, 4.1, 5.2, GUN, 8, HEAT)
                 + wedge((s * 11.4 - 1.8, 12, 27), (s * 11.4 + 1.8, 18, 35), GUN))
        out.band("base", "spd", lambda t: tube(at(.66), at(.76), 4.7, 4.7, t))
    out.broken("base", "spd", tube((-10.4, 13, 14), (-11.4, 16.6, 26), 3, 3.4, TEAM, 6) + tube((-11.4, 16.2, 25), (-17, 25, 34), 3.3, 2.9, RUST, 6))


def repair(out, spec):
    """A nano tank across the deck, behind the hump."""
    y, z = DECK + 4.4, 3
    out.body("base", "rep", wedge((-5, DECK - 1, z - 3.4), (5, y - 1.6, z + 3.4), GUN, .6, .6, .8, .8) + tube((-6.6, y, z), (-11.4, y, z), 4.6, 3.2, TEAM)
             + tube((6.6, y, z), (11.4, y, z), 4.6, 3.2, TEAM) + tube((-6.6, y, z), (6.6, y, z), 4.2, 4.2, NANO))
    out.band("base", "rep", lambda t: tube((5, y, z), (7.2, y, z), 5, 5, t) + tube((-7.2, y, z), (-5, y, z), 5, 5, t))


def crest(out, spec):
    """Legendary's gold fins, one on the back of each pod."""
    for s in SIDES:
        out.legendary("base", wedge((s * POD - 1.2, 11, 18), (s * POD + 1.2, 25, 28), parts.stripe(parts.LEGENDARY), .5, .5, 3.4, 1.2, 4))


SPEC = dict(
    mat=SKIN,
    makers={"dmg": damage, "rate": rate, "arm": armour, "spd": speed, "rep": repair},
    crest=crest,
)

# round the submarine, in the button's pixels; the larger picture is the same, half as large again. Its shadow on the sea bed stays
EDGE = [(18, 57.6), (29, 58.6), (41.6, 46.5), (36.8, 37), (37.3, 35), (45, 31.6), (51.6, 28), (51.6, 32.6), (59.7, 32.6), (59.7, 15.8), (52.8, 15.6), (51.8, 18.8), (43.8, 20.5),
        (46.3, 13), (44, 10), (41, 9.8), (31, 9.4), (27.6, 12), (27.4, 17.8), (21, 17.8), (20.8, 12.2), (16, 12.2), (7.6, 21), (7.6, 27.4), (14.6, 27.4), (15.6, 28.8), (19.2, 32), (16.8, 36), (14.4, 42.5)]


def sea(unit, size):
    """The original's sea with the submarine cleaned out: the water beside it runs in, with its own grain."""
    from gui import pcx
    from PIL import Image, ImageDraw, ImageFilter
    small = size <= 64
    p = np.array((unit.button() if small else pcx(f"unitpics/{unit.name}.pcx")).convert("RGB")).astype(float)
    n = len(p)
    gone = Image.new("L", (n, n))
    ImageDraw.Draw(gone).polygon([(x * n / 64, y * n / 64) for x, y in EDGE], fill=255)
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
    paint={"explauncher": "noise6d", "corv03a": "metal3a"},      # the pods are plain there
    yaw=2.94, el=.62, far=120, scale=.715, foot=(32.4, 32.3), large_x=0, hide=["launcher"],
    shadow=False, light=(24, np.array([.78, .92, .9]), np.array([4, 39, 73.])), scene=sea,      # blue, as under water
)


def adjust(mods, tier):
    if not tier:
        return dict(scale=.68, foot=(32.3, 32.6))
    if "spd" in mods or tier == 5:
        return dict(scale=.65, foot=(32.3, 34))
    return dict(scale=.68, foot=(32.3, 32.6)) if mods else {}
