"""Eagle: an unarmed radar plane, with a wide six-sided dish that spins just over its back, two thin fins that lean out, and a forked nose.

In the air its outer wings (lwing, rwing) slide 11.1 units out from inside the hull's own, so everything here is on the hull (base): that part of
the wings never moves. The dish turns through all within 9.8 of (0, 5), from 6 to 8.4 high, so the parts keep under it or outside of that.
"""
import numpy as np
from PIL import Image, ImageFilter

import parts
import view
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, solid, stripe, tube, wedge

SKIN = ("descamo1", "graynoise4", "graynoise4", "noise6d")
FACES = [(4, 5, 6, 7), (0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def wing(x):
    """How high the top of the hull's wing is."""
    return 3.5 - .12 * (abs(x) - 3.2)


def slab(s, plan, thick, tx, inset=0., low=.5):
    """A plate lying on the hull's wing of side s: `plan` is its four corners as (x, z), its top drawn in by `inset`, a part of its size."""
    c = np.mean(plan, 0)
    top = [c + (np.array(p) - c) * (1 - inset) for p in plan]
    return solid([[s * x, wing(x) - low, z] for x, z in plan] + [[s * x, wing(x) + thick, z] for x, z in top], FACES, tx)


def armour(out, spec):
    """A thick plate over the front of each wing. Scrap: two loose, rusty ones."""
    for s in (1, -1):
        out.body("base", "arm", slab(s, [(4.6, -7.5), (17.6, -2.9), (16.4, 7.4), (4.6, 7.4)], 1.9, SKIN, .1, .9)
                 + slab(s, [(6, -4.8), (11.4, -2.9), (11.4, 5.6), (6, 5.6)], 2.15, TEAM, 0, -1.6))
        out.band("base", "arm", lambda t: slab(s, [(12.4, -2.6), (14.6, -1.8), (14.3, 5.8), (12.4, 5.8)], 2.35, t, 0, -1.6))
    out.broken("base", "arm", slab(-1, [(7, -5.6), (16.8, -1.6), (14.6, 6.4), (8.4, 4)], 1, RUST, .05) + slab(-1, [(9.6, -3), (15.4, -.4), (13.4, 3.6), (10, 2)], 2, RUST, .05))


def speed(out, spec):
    """A jet on the back of each wing, outside the fins. Scrap: one, crushed."""
    for s in (1, -1):
        x, y = s * 9.8, 5.4
        out.body("base", "spd", wedge((x - 1.4, 2, 11), (x + 1.4, 4.4, 15.6), GUN) + tube((x, y, 17), (x, y, 10.4), 2.7, 2.3, TEAM, 8, BORE)
                 + tube((x, y, 18.7), (x, y, 21.4), 2.5, 2.7, GUN) + tube((x, y, 21.4), (x, y, 23.6), 2.2, 1.7, HEAT))
        out.band("base", "spd", lambda t: tube((x, y, 17), (x, y, 18.7), 3.1, 3.1, t))
    x, y = 9.8, 4.6
    out.broken("base", "spd", tube((x, y, 10.8), (x, y, 17.4), 2.2, 2.3, RUST, 6) + tube((x, y, 17.2), (x + 2.2, y + 1.6, 22), 1.8, 2, RUST, 6))


def repair(out, spec):
    """A nano tank across the spine, ahead of the dish."""
    y, z, l = 8.5, -9.6, 5.8
    out.body("base", "rep", wedge((-2.1, 5.7, z - 1.9), (2.1, 7.4, z + 1.9), GUN, .3, .3, .3, .3) + tube((-3, y, z), (3, y, z), 2.45, 2.45, NANO)
             + sum((tube((s * l, y, z), (s * 3.8, y, z), 1.8, 2.6, TEAM) for s in (1, -1)), []))
    out.band("base", "rep", lambda t: sum((tube((s * 2.9, y, z), (s * 3.9, y, z), 2.9, 2.9, t) for s in (1, -1)), []))


def crest(out, spec):
    """Legendary: a gold fin on each wing, clear of the dish."""
    for s in (1, -1):
        x = s * 15.2
        out.legendary("base", wedge((x - .7, 1.6, 1.2), (x + .7, 9.6, 6.4), stripe(LEGENDARY), .3, .3, 2, .3, 3))


SPEC = dict(guns=[], pads=[], mat=SKIN, makers=dict(arm=armour, spd=speed, rep=repair), crest=crest,
            moves=[{"radar": (0, 30, 0)}, {"radar": (0, 90, 0)}, {"radar": (0, 200, 0)}])

# ---- the picture: the game's own shows it flying with its wings out. A stance can only turn pieces, so `scene` draws the unit itself, wings out,
# on the cleaned sky, and `foot` keeps the one that make_files draws out of the frame. The button is the large picture made smaller.

OUT = 11.1  # how far the wings are out
YAW, EL, FAR = 2.677, .426, 700
SCALE, FOOT, LIGHT = 1.275, (26.5, 37.6), (74, 1.2, 32)
now = dict(mods=(), tier=1)  # what `picture` is drawing: it calls adjust just before scene
skies = {}


def flying(unit, mods, tier):
    """The unit's triangles with its wings out: they are those that turn with them."""
    rest = unit.triangles(mods, tier)
    out = list(rest)
    for s, piece in ((1, "lwing"), (-1, "rwing")):
        for i, turned in enumerate(unit.triangles(mods, tier, {piece: (0, 40, 0)})):
            if np.abs(rest[i][0] - turned[0]).max() > 1e-6:
                out[i] = (rest[i][0] + (s * OUT, 0, 0), *rest[i][1:])
    return out


def drawn(unit, mods, tier, size):
    """The unit on a clear picture of that size, where the original has it."""
    k = size / 64
    i = view.raster(flying(unit, mods, tier), YAW, SCALE * k, el=EL, far=FAR)
    fx, fy = i.info["foot"]
    o = Image.new("RGBA", (size, size))
    o.paste(i, (round(FOOT[0] * k - fx), round(FOOT[1] * k - fy)))
    return o


def sky(unit, size):
    """The original's sky without the plane: the hole is closed from its edge inwards with the patches of the same sky that fit best."""
    if size in skies:
        return skies[size].copy()
    import make_files
    p = np.array((make_files.pcx(f"unitpics/{unit.name}.pcx") if size > 64 else unit.button()).convert("RGB")).astype(float)
    n = len(p)
    if n == 64:
        p[0], p[-1], p[:, 0], p[:, -1] = p[1], p[-2], p[:, 1], p[:, -2]
    grown = lambda w: np.array(drawn(unit, (), 1, n).getchannel("A").filter(ImageFilter.MaxFilter(w))) > 0
    odd = grown(9) & ((p[..., 0] > p[..., 2] + 4) | (p.max(2) < 170))
    todo = grown(3) | (np.array(Image.fromarray((odd * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0)
    R, S = 3, 7
    windows = np.lib.stride_tricks.sliding_window_view
    clean = ~windows(todo, (S, S)).any((2, 3))
    source = windows(p, (S, S), (0, 1))[clean].transpose(0, 2, 3, 1).copy()  # every patch with only sky in it
    where = np.argwhere(clean) + R
    while todo.any():
        known = windows(np.pad(~todo, R), (S, S)).sum((2, 3)) * todo
        y, x = np.unravel_index(known.argmax(), known.shape)
        y, x = np.clip([y, x], R, n - 1 - R)
        box = (slice(y - R, y + R + 1), slice(x - R, x + R + 1))
        have = ~todo[box]
        far = np.hypot(*(where - (y, x)).T)
        cost = (((source - p[box]) ** 2).sum(3) * have).sum((1, 2)) / max(have.sum(), 1) + far * 25
        p[box] = np.where(have[..., None], p[box], source[cost.argmin()])
        todo[box] = False
    skies[size] = Image.fromarray(p.astype(np.uint8)).resize((size, size), Image.LANCZOS if size > 64 else 0)
    return skies[size].copy()


def scene(unit, size):
    b, i = sky(unit, size), drawn(unit, now["mods"], now["tier"], size)
    a, (dark, gain, light) = np.array(i).astype(float), LIGHT
    a[..., :3] = np.clip((a[..., :3] - dark) * gain + light, 0, 255)
    i = Image.fromarray(a.astype(np.uint8), "RGBA")
    b.paste(i, (0, 0), i)
    return b


# the original has the fins and the nose, which are the player's colour, in dark camouflage
PICTURE = dict(yaw=YAW, el=EL, far=FAR, scale=.2, foot=(-900, -900), shadow=False, scene=scene,
               paint={"32xlogos": "descamo2", "noise6b": "descamo2", "noise6c": "descamo2", "descamo1": "descamo2", "metal3d": "noise6b"})


def adjust(mods, tier):
    """Tells `scene` which roll it is drawing. All of the parts are inside the plane's own outline or close to it, so it stays as large."""
    now.update(mods=tuple(mods), tier=tier)
    return {}
