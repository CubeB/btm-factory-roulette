"""Thunder: a delta winged bomber. In the air (and in its picture) the outer wings swing out and the jets turn to the rear, so every part
is on the hull and the fixed wings, clear of both."""
import numpy as np

import parts
from parts import BORE, GUN, HEAT, NANO, RUST, TEAM, VENT, box, solid, tube, wedge

SKIN = ("descamo1", "descamo4", "descamo3", "corv07c")
WING, HULL = 5.1, 7.5  # the tops of the wings and the hull


def bomb(x, y, z, r, long, n=8):
    """A fat bomb from its tail at z + long to its nose at z, without its band."""
    return (tube((x, y, z + long), (x, y, z + long * .55), r * .55, r, GUN, n) + tube((x, y, z + long * .55), (x, y, z + long * .3), r, r, GUN, n)
            + tube((x, y, z + long * .3), (x, y, z), r, r * .35, GUN, n))


def damage(out, spec):
    """A heavy bomb under each wing, its nose out ahead of the leading edge. Scrap: one bent and rusty."""
    for s in (1, -1):
        x, y, z, r = s * 17.5, .5, -30, 3.4
        out.body("base", "dmg", bomb(x, y, z, r, 25) + wedge((x - .8, y + 2, -15), (x + .8, 3.6, -7), GUN))
        out.band("base", "dmg", lambda t: tube((x, y, z + 9.5), (x, y, z + 12.5), r * 1.14, r * 1.14, t))
    out.broken("base", "dmg", tube((17.5, .6, -8), (17.5, .6, -22), 2.6, 2.9, RUST, 6) + tube((17.5, .6, -21.6), (20, -.6, -29), 2.5, 1.2, RUST, 6))


def rate(out, spec):
    """A bomb rack on each wing beside the hull: a box, and two small bombs ready ahead of it. Scrap: one torn open."""
    for s in (1, -1):
        x = s * 8.2
        out.body("base", "rate", wedge((x - 3.3, WING - .2, -18), (x + 3.3, WING + 4.6, -5), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .6, .6, 1, 1.6)
                 + sum((tube((x + d, WING + 1.9, -17.5), (x + d, WING + 1.9, -25), 1.35, 1.35, GUN, 6) + tube((x + d, WING + 1.9, -25), (x + d, WING + 1.9, -28), 1.35, .4, GUN, 6) for d in (-1.6, 1.6)), []))
        out.band("base", "rate", lambda t: wedge((x - 3, WING + 4.4, -14), (x + 3, WING + 5, -10.6), t, .3, .3))
    out.broken("base", "rate", box((5.4, WING + .3, -17), (11.6, WING + 4, -7), (TEAM[0],) + RUST[1:], .85, -.18) + tube((8, WING + 1.6, -16), (10, WING + .8, -25), 1.3, 1.2, RUST, 6))


def plate(s, edge, y0, y1, draw, tx):
    """A slab over a wing: `edge` its four corners (x out, z), its top drawn in to the middle by `draw`."""
    e = np.array(edge, float)
    c = e.mean(0)
    top = c + (e - c) * draw
    return solid([[s * x, y0, z] for x, z in e] + [[s * x, y1, z] for x, z in top], parts._BOX, tx)


def armour(out, spec):
    """A sloped plate on each wing, round its leading edge. Scrap: a loose sheet."""
    whole = [(12.6, -22.8), (24, -9.9), (21.4, -2.2), (12.6, 4.6)]
    for s in (1, -1):
        out.body("base", "arm", plate(s, whole, WING - .9, WING + 2.4, .78, SKIN) + plate(s, [(14.1, -10.5), (20.6, -7.2), (19.4, -3.7), (14.1, .2)], WING + 2.3, WING + 2.7, .97, TEAM))
        out.band("base", "arm", lambda t: plate(s, [(13.9, -17.4), (22, -8.8), (21, -5.8), (13.9, -12)], WING + 2.2, WING + 3, .97, t))
    out.broken("base", "arm", box((12.5, WING + .3, -11), (22, WING + 1.5, .5), RUST, .9, -.12) + box((13, WING + 1.6, -8), (18.5, WING + 2.8, -2), RUST, 1, -.12))


def speed(out, spec):
    """Two rockets along the back of the hull, between the fins. Scrap: a splint on a fin."""
    faces, bands = wedge((-3.2, HULL - .2, 5), (3.2, HULL + 3, 13), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .5, .5, 2, .5), []
    for s in (1, -1):
        p, q = np.array([s * 2.3, HULL + 2.2, 8]), np.array([s * 2.9, HULL + 5.6, 28])
        at = lambda k: p + (q - p) * k
        faces = faces + tube(p, at(.62), 2, 2.2, GUN) + tube(at(.76), q, 2.3, 2.7, GUN, 8, HEAT)
        bands.append((at(.62), at(.76)))
    out.body("base", "spd", faces)
    out.band("base", "spd", lambda t: sum((tube(a, b, 2.65, 2.65, t) for a, b in bands), []))
    out.broken("base", "spd", box((3.4, 6.6, 21), (8, 8.8, 31), RUST, 1, .9) + box((4, 8, 23), (7.6, 11.4, 26), RUST, 1, .9))


def repair(out, spec):
    """A nano tank along the front of the hull's top."""
    y, a, b, r = HULL + 2.9, -11, 4.8, 3.2
    out.body("base", "rep", wedge((-2.4, HULL - .2, -8.5), (2.4, HULL + 1, 2.5), GUN) + tube((0, y, a + 3), (0, y, a), r * 1.08, r * .7, TEAM)
             + tube((0, y, b - 3), (0, y, b), r * 1.08, r * .7, TEAM) + tube((0, y, a + 3), (0, y, b - 3), r, r, NANO))
    out.band("base", "rep", lambda t: tube((0, y, a + 2.4), (0, y, a + 3.7), r * 1.16, r * 1.16, t) + tube((0, y, b - 3.7), (0, y, b - 2.4), r * 1.16, r * 1.16, t))


def crest(out, spec):
    """Legendary's gold winglets."""
    for s in (1, -1):
        out.legendary("base", wedge((s * 22 - .7, WING - .2, -8), (s * 22 + .7, WING + 8, -1.6), parts.stripe(parts.LEGENDARY), .3, .3, 2, .6, 3.6))


SPEC = dict(
    mat=SKIN,
    makers={"dmg": damage, "rate": rate, "arm": armour, "spd": speed, "rep": repair},
    crest=crest,
)


def sky(unit, size):
    """The original's sky with the bomber cleaned out of it: what is beside it runs in, with the grain of the clouds below."""
    from gui import pcx
    from PIL import Image, ImageFilter
    small = size <= 64
    p = np.array((unit.button() if small else pcx(f"unitpics/{unit.name}.pcx")).convert("RGB")).astype(float)
    n = len(p)
    r, g, b = p[..., 0], p[..., 1], p[..., 2]
    gone = (b < 175) & (b < np.maximum(r, g) + 60)
    x0, y0, x1, y1 = (4, 8, 61, 43) if small else (14, 24, 87, 68)
    inside = np.zeros((n, n), bool)
    inside[y0:y1, x0:x1] = True
    gone = np.array(Image.fromarray(((gone & inside) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 0
    if small:  # the button's own frame
        gone[:, :1] = gone[:, -1:] = gone[:1] = gone[-1:] = False
    o = p.copy()
    o[gone] = p[~gone & inside].mean(0)
    for _ in range(1500):
        q = np.pad(o, ((1, 1), (1, 1), (0, 0)), "edge")
        o[gone] = ((q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 4)[gone]
    soft = np.array(Image.fromarray(p.astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.5))).astype(float)
    grain = p - soft
    low = round(n * .7)
    rows = low + np.arange(n) % (n - 3 - low)
    o[gone] += .45 * grain[rows][gone]
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).resize((size, size), Image.LANCZOS)


PICTURE = dict(
    yaw=2.378, el=.469, far=386, scale=.973, foot=(30.6, 30.9), large_x=-1,
    stance={"wing1": (0, -90, 0), "wing2": (0, 90, 0), "jets": 90},
    shadow=False, light=(130, .92, 102), scene=sky,
)


def adjust(mods, tier):
    if tier and "dmg" in mods:  # room for the bombs' noses
        return dict(scale=.86, foot=(34, 30.5))
    return {}
