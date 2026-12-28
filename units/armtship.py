"""Hulk: an unarmed transport ship. A long flat hull with two hatches, and a tall crane that turns at its stern.

What moves: the hatches (door1, door2) stand up about the edges of the deck, x -25 and 22.5; the crane (turret) turns about (-2, 42) and sweeps
23 round it above the deck; its beam (arm1) tips about the pillars' tops with the counterweight behind it, which comes down to about y 45.
So the plates hang outside the hull, the engines stand outside the crane's sweep, and the tank lies on top of the pillars, over the beam.
"""
import numpy as np
import parts
from parts import GUN, HEAT, NANO, RUST, TEAM, box, tube, wedge

HULL = ("arm01b", "arm02c", "arm02d", "noise6d")


def armour(out, spec):
    """Thick plates along both sides of the hull, and over its bow."""
    for s, x in ((1, 26.6), (-1, -29.6)):  # the hull's side
        def plate(z0, z1, low, high, thick, tx, slope=2.6):
            a, b = sorted((x - s * .8, x + s * thick))
            return wedge((a, low, z0), (b, high, z1), tx, 0 if s > 0 else slope, slope if s > 0 else 0, 2, 2)
        out.body("base", "arm", plate(-31.5, -9.5, 8.2, 20.6, 8.4, HULL, 5.6) + plate(-3.5, 19.5, 8.2, 20.6, 8.4, HULL, 5.6)
                 + plate(-27, -14, 9.6, 18.4, 8.7, TEAM, 4) + plate(1.5, 14.5, 9.6, 18.4, 8.7, TEAM, 4))
        out.band("base", "arm", lambda t: plate(-9.7, -3.3, 7.8, 22, 9.6, t, 5.9))
    # the bow: a plate on each slanting side of it, and one across
    faces = [(4, 5, 6, 7), (0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    for a, b in (((9.5, -58.5), (28, -40.5)), ((-12.1, -58.5), (-30.6, -40.5))):
        a, b = np.array(a), np.array(b)
        n = np.array([b[1] - a[1], -(b[0] - a[0])]) / np.linalg.norm(b - a)
        n = n if n[1] < 0 else -n
        def slab(u, v, low, high, more, tx):
            """A piece of the bow's plate, from u to v of its length."""
            p, q = a + (b - a) * u, a + (b - a) * v
            foot, top = (p - n * 6, q - n * 6, q + n * more, p + n * more), (p - n * 6, q - n * 6, q + n * (more - 2.6), p + n * (more - 2.6))
            return parts.solid([[x, low, z] for x, z in foot] + [[x, high, z] for x, z in top], faces, tx)
        out.body("base", "arm", slab(0, 1, 8.2, 19.2, .4, HULL))
        out.band("base", "arm", lambda t: slab(.38, .62, 7.9, 20.2, 1.5, t))
    out.broken("base", "arm", box((25.6, 7.6, -26), (29.4, 20, -4), RUST, .9, -.2) + box((27.6, 10.5, -19), (31.4, 17, -9), RUST, 1, -.2))


def speed(out, spec):
    """A jet engine on each side of the stern, outside the crane's sweep."""
    for s, x in ((1, 32.6), (-1, -35.2)):
        y = 17.6
        rise = lambda z: y + (z - 26) * .16
        at = lambda z: (x, rise(z), z)
        inner = x - s * 4
        a, b = sorted((inner, x - s * 8.5))
        out.body("base", "spd", tube(at(24), at(28), 4.6, 6.2, GUN, 8, parts.BORE) + tube(at(28), at(44), 6.4, 6.4, TEAM) + tube(at(48), at(57), 6.2, 5, GUN)
                 + tube(at(57), at(62), 4.4, 3.6, HEAT) + wedge((a, 11, 31), (b, 17.4, 46), GUN))
        out.band("base", "spd", lambda t: tube(at(44), at(48), 7.1, 7.1, t))
    x, y = 31, 15
    out.broken("base", "spd", tube((x, y, 27), (x, y, 45), 5, 4.6, RUST, 6) + tube((x, y, 44), (x + 3, y + 7, 57), 3.4, 3.8, RUST, 6))


def repair(out, spec):
    """A nano tank across the tops of the crane's pillars."""
    y, z = 85.6, 44
    faces = []
    for x in (15.4, -19.4):
        faces += wedge((x - 2.6, 79, z - 5.6), (x + 2.6, 84, z + 5.6), GUN, .4, .4, 1, 1)
    out.body("turret", "rep", faces + tube((13.2, y, z), (18.6, y, z), 5.4, 3.6, TEAM) + tube((-17.2, y, z), (-22.6, y, z), 5.4, 3.6, TEAM)
             + tube((-13.6, y, z), (9.6, y, z), 4.8, 4.8, NANO))
    out.band("turret", "rep", lambda t: tube((9.6, y, z), (13.2, y, z), 5.8, 5.8, t) + tube((-13.6, y, z), (-17.2, y, z), 5.8, 5.8, t))


def crest(out, spec):
    """Legendary: a gold blade on each side of the bow."""
    for x in (24.6, -27.2):
        out.legendary("base", wedge((x - 1.3, 16.8, -39), (x + 1.3, 33, -30), parts.stripe(parts.LEGENDARY), .6, .6, 4, .5, 5))


SPEC = dict(guns=[], pads=[], mat=HULL, makers=dict(arm=armour, spd=speed, rep=repair), crest=crest)

VIEW = (10.5, 9.5, 79.)  # the part of the 96 pixel picture that the button shows: left, top, size
_seas = {}


def sea(unit, size):
    """The original's sea and sky without the ship, its shade on the water kept: each row is closed with water of the same row."""
    if size in _seas:
        return _seas[size]
    from PIL import Image, ImageFilter
    from gui import pcx
    small = size <= 64
    p = np.array((unit.button() if small else pcx("unitpics/armtship.pcx")).convert("RGB")).astype(int)
    n = len(p)
    ship = p[..., 2] - p[..., 0] < 40
    ship[:2 if small else 12] = False
    if small:
        ship[:, :1] = ship[:, -1:] = ship[-1:] = False
        ship[:5, :22] = ship[:5, 58:] = False
    ship = np.array(Image.fromarray((ship * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.MaxFilter(5))) > 0
    r, out = np.random.default_rng(2), p.copy()
    keep = ~ship
    keep[:, :1] = keep[:, -1:] = False
    low = [np.flatnonzero(ship[:, x]).max() if ship[:, x].any() else -1 for x in range(n)]
    for y in range(n):
        for x in np.flatnonzero(ship[y]):
            deep = 2 * low[x] + 1 - y
            if low[x] - y < 7 and deep < n - 1 and low[x] > n * .6:  # just under the hull its shade goes on
                out[y, x] = p[deep, x]
                continue
            near = [c for c in np.flatnonzero(keep[y]) if (c - x) % 4 == 0]
            near = sorted(near or np.flatnonzero(keep[y]), key=lambda c: abs(c - x))[:4]
            out[y, x] = p[y, near[int(r.integers(len(near)))]]
    i = Image.fromarray(out.astype(np.uint8))
    if not small:
        x, y, w = VIEW
        i = i.resize((size, size), Image.LANCZOS, box=(x, y, x + w, y + w))
    _seas[size] = i
    return i


PICTURE = dict(yaw=2.52, el=.463, far=179, scale=.505, foot=(31.8, 48.7), stance={"arm1": -2.3, "magnet": -2.8},
               shadow=False, scene=sea, large_x=0, light=(60, 1.12, 74))


def adjust(mods, tier):
    """The tank on top and the engines at the side need a little more room."""
    if tier >= 2 and "rep" in mods:
        return dict(scale=.475, foot=(31.4, 50))
    return dict(scale=.49, foot=(31.2, 48.9)) if tier >= 2 else {}
