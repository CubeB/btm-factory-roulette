"""Envoy: an unarmed transport ship. A hull with sloping sides and three hatches, and a crane that turns at its stern.

What moves: the hatches (door1 to door3) slide fore and aft inside x -23.4 to 23.4; the crane (turret) turns about (0, 37.5), and its counterweight
sweeps 38 round it from y 45 up; the boom tips about the tops of the pillars, at y 62.5, by some 30 degrees.
So the plates hang outside the deck on the sloping sides, the engines stand low beside the stern, and the tank lies on top of the pillars.
"""
import numpy as np
import parts
from parts import GUN, HEAT, NANO, RUST, TEAM, box, tube, wedge

HULL = ("corsea6b", "corsea6b", "corsea6d", "noise6d")
_FACES = [(4, 5, 6, 7), (0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def armour(out, spec):
    """Thick sloping plates along both sides of the hull, and on each side of its bow."""
    for s in (1, -1):
        def plate(z0, z1, low, high, foot, head, tx):
            """A plate from the edge of the deck out to `foot` at its bottom and `head` at its top."""
            a, b = sorted((s * 23.9, s * foot))
            l, r = (0, foot - head) if s > 0 else (foot - head, 0)
            return wedge((a, low, z0), (b, high, z1), tx, l, r, 1.6, 1.6)
        out.body("base", "arm", plate(-29.5, -8.5, 2, 17.4, 38.6, 29.2, HULL) + plate(-2.5, 18.5, 2, 17.4, 38.6, 29.2, HULL)
                 + plate(-25, -13, 4.6, 14.8, 38.4, 32, TEAM) + plate(2, 14, 4.6, 14.8, 38.4, 32, TEAM))
        out.band("base", "arm", lambda t: plate(-8.8, -2.2, 1.6, 18.8, 39.9, 29.6, t))
        # the bow: each of its slanting sides has a plate, and the player's colour between them stays clear
        a, b = np.array([s * 10.4, -58.2]), np.array([s * 27, -45.4])
        n = np.array([s * .61, -.79])
        def slab(u, v, low, high, more, tx):
            p, q = a + (b - a) * u, a + (b - a) * v
            foot = (p - n * 6, q - n * 6, q + n * more, p + n * more)
            back = n * (6 + (high - low) * .55)
            top = (p - n * 6 - back * .5, q - n * 6 - back * .5, q + n * more - back, p + n * more - back)
            return parts.solid([[x, low, z] for x, z in foot] + [[x, high, z] for x, z in top], _FACES, tx)
        out.body("base", "arm", slab(0, 1, 2, 16.4, 3.4, HULL))
        out.band("base", "arm", lambda t: slab(.36, .64, 1.6, 17.6, 4.7, t))
    out.broken("base", "arm", box((26, 3, -26), (31.6, 16.6, -4), RUST, .9, .5) + box((29.6, 5, -19), (34.4, 13, -9), RUST, 1, .5))


def speed(out, spec):
    """A jet engine on each side of the stern, under the counterweight's sweep."""
    for s in (1, -1):
        at = lambda z: (s * 32.2, 15.5 + (z - 26) * .14, z)
        a, b = sorted((s * 22, s * 32))
        out.body("base", "spd", tube(at(22), at(26), 4.6, 6.4, GUN, 8, parts.BORE) + tube(at(26), at(42), 6.6, 6.6, TEAM) + tube(at(46), at(55), 6.4, 5.2, GUN)
                 + tube(at(55), at(60), 4.6, 3.8, HEAT) + wedge((a, 7, 28), (b, 15, 42), GUN))
        out.band("base", "spd", lambda t: tube(at(42), at(46), 7.4, 7.4, t))
    x, y = 31, 13
    out.broken("base", "spd", tube((x, y, 25), (x, y, 43), 5.4, 5, RUST, 6) + tube((x, y, 42), (x + 3, y + 7, 55), 3.6, 4, RUST, 6))


def repair(out, spec):
    """A nano tank across the tops of the crane's pillars."""
    y, z = 76.2, 37.5
    feet = sum((wedge((x - 2.1, 68, z - 5), (x + 2.1, 73.6, z + 5), GUN, .3, .3, 1, 1) for x in (6, -6)), [])
    out.body("turret", "rep", feet + tube((11.6, y, z), (17, y, z), 5.4, 3.6, TEAM) + tube((-11.6, y, z), (-17, y, z), 5.4, 3.6, TEAM)
             + tube((-8.4, y, z), (8.4, y, z), 4.8, 4.8, NANO))
    out.band("turret", "rep", lambda t: tube((8.2, y, z), (11.8, y, z), 5.9, 5.9, t) + tube((-8.2, y, z), (-11.8, y, z), 5.9, 5.9, t))


def crest(out, spec):
    """Legendary: a gold blade on each side of the bow."""
    for x in (20.6, -20.6):
        out.legendary("base", wedge((x - 1.4, 11.5, -40), (x + 1.4, 29, -31.6), parts.stripe(parts.LEGENDARY), .6, .6, 4, .5, 5))


SPEC = dict(guns=[], pads=[], mat=HULL, makers=dict(arm=armour, spd=speed, rep=repair), crest=crest)

# where the ship is in the original's 96 pixels: the crane's beam, its magnet, its tower, and the hull
SHIP = [((41, 16), (82, 16), (82, 26), (69, 26), (69, 34), (72, 41), (71, 45), (75, 47), (75, 54), (83, 60), (82, 65), (74, 71), (58, 77), (46, 79), (23, 79), (14, 75), (13, 70),
         (20, 59), (46, 50), (46, 45), (53, 45), (54, 38), (57, 34), (57, 25), (52, 25), (52, 31), (56, 35), (56, 39), (35, 39), (35, 34), (41, 31))]
VIEW = (10.5, 13.5, 78.)  # the part of the picture that the button shows: left, top, size
_seas = {}


def sea(unit, size):
    """The original's sea, sky and hills without the ship, its shade on the water kept: each row is closed with water of the same row."""
    if size in _seas:
        return _seas[size]
    from PIL import Image, ImageDraw
    from gui import pcx
    i = pcx("unitpics/cortship.pcx").convert("RGB")
    m = Image.new("L", i.size)
    for shape in SHIP:
        ImageDraw.Draw(m).polygon(shape, fill=255, outline=255)
    p, ship, r = np.array(i), np.array(m) > 0, np.random.default_rng(2)
    out = p.copy()
    for y in range(len(p)):
        for x in np.flatnonzero(ship[y]):
            low = np.flatnonzero(ship[:, x]).max()
            deep = 2 * low + 1 - y
            if low > 58 and low - y < 9 and deep < len(p) - 1:  # just under the hull its shade goes on
                out[y, x] = p[deep, x]
                continue
            near = [c for c in np.flatnonzero(~ship[y]) if (c - x) % 4 == 0 and 0 < c < len(p) - 1]
            near = sorted(near, key=lambda c: abs(c - x))[:4]
            out[y, x] = p[y, near[int(r.integers(len(near)))]]
    x, y, w = VIEW
    _seas[size] = Image.fromarray(out).resize((size, size), Image.LANCZOS, box=(x, y, x + w, y + w))
    return _seas[size]


PICTURE = dict(yaw=2.537, el=.302, far=202, scale=.538, foot=(32.2, 41.8), shadow=False, scene=sea, large_x=0, light=(60, .92, 62))


def adjust(mods, tier):
    """The tank on top, and the plates and engines at the sides, need a little more room."""
    if tier >= 2 and "rep" in mods:
        return dict(scale=.485, foot=(32.4, 44.6))
    return dict(scale=.51, foot=(32.2, 42.6)) if tier >= 2 else {}
