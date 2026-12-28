"""Panther: a low, wide tank with a lightning gun on its turret and a missile launcher on a post behind it.

The gun swings round above the hull and the tracks, so what is on the hull stays below 8. The launcher turns by itself, above 14 and out to 9 from
its post, so what is on the turret stays below or outside that."""
import numpy as np
from PIL import Image

from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, stripe, tube, wedge

MAT = ("cl02a", "cl02a", "cl02a", "noise6d")
SIDES = (1, -1)  # its left first: the near one in the picture


def damage(out, spec):
    """A thick lightning gun over the thin one, with a wide mouth."""
    at = lambda z: (.1, 10.2, z)
    out.body("lgun", "dmg", tube(at(-5.6), at(-11.4), 2.3, 1.9, MAT) + tube(at(-12.8), at(-14.8), 1.5, 1.5, GUN) + tube(at(-14.8), at(-18.6), 2.1, 2.6, GUN, 8, BORE))
    out.band("lgun", "dmg", lambda t: tube(at(-11.4), at(-12.8), 2.4, 2.4, t))
    out.broken("lgun", "dmg", tube(at(-7), at(-12.4), 2.1, 1.8, RUST, 6) + tube(at(-12.2), (2, 9.2, -17), 1.3, 1.2, RUST, 6))


def rate(out, spec):
    """A second, thinner gun on the turret's left, out of an ammo box."""
    x, y = 6, 10.9
    out.body("lgun", "rate", tube((x, y, -3), (x, y, -9.8), 1.15, 1.15, GUN) + tube((x, y, -11), (x, y, -14), 1.6, 1.75, GUN, 8, BORE)
             + wedge((3.7, 8.4, -4), (8.4, 13.5, 4), TEAM, .3, .8, .9, .6))
    out.band("lgun", "rate", lambda t: wedge((3.55, 8.35, -2.4), (8.55, 13.8, .2), t, .3, .8) + tube((x, y, -9.8), (x, y, -11), 1.95, 1.95, t))
    out.broken("lgun", "rate", box((4, 8.8, -1.6), (7.4, 12, 3.8), (TEAM[0],) + RUST[1:], .85, -.2) + tube((5.6, 10.4, -1), (7.2, 9.4, -8), 1, .9, RUST, 6))


def armour(out, spec):
    """A sloped casing over each track, with a skirt outside it."""
    for s in SIDES:
        l, r = (.3, 3.4) if s > 0 else (3.4, .3)
        lo, hi = sorted((s * 9.4, s * 16.6))
        a, b = sorted((s * 15.4, s * 17))
        out.body("base", "arm", wedge((lo, 4.4, -13.4), (hi, 8, 7), MAT, l, r, 3, 1) + wedge((a, 2, -10), (b, 5, 6.4), MAT, 0 if s > 0 else .4, .4 if s > 0 else 0, 1.2, .6)
                 + wedge((lo + l + .4, 7.95, -2.6), (hi - r - .4, 8.2, 5.2), TEAM))
        out.band("base", "arm", lambda t: wedge((lo - (.3 if s < 0 else 0), 4.6, -7.4), (hi + (.3 if s > 0 else 0), 8.3, -4.6), t, l, r))
    out.broken("base", "arm", box((9.6, 5.2, -11.6), (16, 6.6, -1), RUST, .92, -.36) + box((10.6, 6.4, -8), (14.6, 7.4, -3), RUST, 1, -.36))


def speed(out, spec):
    """Two exhausts standing at the corners of the turret's back, on a manifold. Scrap: a split pipe on a track."""
    out.body("lturret", "spd", wedge((-6.6, 7.6, 7.4), (6.8, 10.2, 11.4), (TEAM[0], TEAM[1], TEAM[1], VENT[3]), .5, .5, .4, .8))
    for s in SIDES:
        p, q = np.array([s * 6.2, 9, 9.8]), np.array([s * 9, 15.8, 13.8])
        at = lambda n: p + (q - p) * n
        out.body("lturret", "spd", tube(p, at(.55), 1.5, 1.6, GUN) + tube(at(.75), q, 1.8, 2.1, GUN, 8, HEAT))
        out.band("lturret", "spd", lambda t: tube(at(.55), at(.75), 2.05, 2.05, t))
    out.broken("base", "spd", tube((12.6, 6.4, 2), (12.6, 6.4, 9), 1.7, 1.7, RUST, 6) + tube((12.6, 6.5, 8.6), (15, 4.6, 14.6), 1.5, 1.4, RUST, 6))


def repair(out, spec):
    """A nano tank along the turret's right side, across from the second gun."""
    x, y = -6, 11.8
    at = lambda z: (x, y, z)
    glow = (NANO[1],) * 4  # the lightest comes out grey in the palette
    out.body("lturret", "rep", wedge((x - 1.6, 7.8, -3.4), (x + 2, y - 1, 6), TEAM, .3, 0) + tube(at(-5.2), at(-4), 1.3, 1.9, TEAM) + tube(at(7), at(3.2), 1.7, 2.3, TEAM)
             + tube(at(-4), at(3.2), 2.2, 2.2, glow))
    out.band("lturret", "rep", lambda t: tube(at(-4.2), at(-3.2), 2.5, 2.5, t) + tube(at(2.6), at(3.6), 2.5, 2.5, t))


def crest(out, spec):
    """Legendary's fins stand on the launcher, over all that turns."""
    for x in (2.1, -1.9):
        out.legendary("rgun", wedge((x - .5, 16.4, 5), (x + .5, 20.6, 9), stripe(LEGENDARY), .2, .2, 1.6, .4, 2))


SPEC = dict(guns=[dict(at=(.1, 9.7, -14.7), r=1.5, piece="lgun")], mat=MAT, makers=dict(dmg=damage, rate=rate, arm=armour, spd=speed, rep=repair), crest=crest,
            moves=[{"lturret": (0, 60, 0)}, {"lturret": (0, 180, 0), "rturret": (0, 90, 0)}, {"rturret": (0, 180, 0), "lgun": (-20, 0, 0)}, {"lturret": (0, -90, 0), "rturret": (0, -40, 0), "rgun": (-30, 0, 0)}])


def scene(unit, size):
    """The picture's mountains, and its ground with no tank: each row is sown from where the original has only ground. The rows that the
    tank and its shadow fill are sown from those above and below them."""
    from gui import pcx
    p, r = np.array(pcx(f"unitpics/{unit.name}.pcx").convert("RGB")).astype(float), np.random.default_rng(4)
    x0, y0, wide, top = (1, 0, 95, 18) if size == 64 else (0, 0, 96, 18)
    edge = round((top - y0) * size / wide)
    o = np.zeros((size, size, 3))
    o[:edge] = np.array(Image.fromarray(p[y0:top, x0:x0 + wide].astype(np.uint8)).resize((size, edge), Image.LANCZOS))
    for y in range(edge, size):
        x = 0
        while x < size:
            w = min(int(r.integers(3, 7)), size - x)
            row = min(94, max(top, y0 + round(y * wide / size) + int(r.integers(-1, 2))))
            if 45 <= row < 64:
                row = int(r.integers(39, 46) if r.random() < (64 - row) / 19 else r.integers(63, 70))
            last = 38 if row < 27 else 26 if row < 36 else 14 if row < 70 else 34 if row < 84 else 90
            at = int(r.integers(1, last - w))
            o[y, x:x + w] = p[row, at:at + w]
            x += w
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))


PICTURE = dict(
    yaw=2.659, el=.466, far=41,
    scale=1.48, foot=(34, 40), large=dict(scale=1.42, foot=(33, 39)),
    scene=scene, light=(80, 1.1, 64),
    paint={"32xlogos": "noise6c", "32xgouraud": "noise2c", "noise3a": "noise3b", "noise3c": "armv01b"},
    shadow=((-22, 2), (-6, 12), (14, 18), (24, 17), (31, -8), (26, -15), (0, -12)),
    hide=["lflare", "rflare1"],
)


def adjust(mods, tier):
    """The casings are wider than the tracks, which nearly fill the frame. The fins stand high."""
    return dict(scale=1.36, foot=(34.6, 40)) if "arm" in mods else dict(scale=1.42, foot=(33.6, 40)) if "dmg" in mods or "spd" in mods else {}
