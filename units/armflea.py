"""Flea: a very small four-legged scout. Its turret turns right round a finger's width above the body, so what is on the body stays low,
and what stands tall is on the turret."""
import numpy as np
from PIL import Image, ImageDraw

import parts

STEEL = ("graynoise2", "graynoise3", "metal3a", "graynoise4")
# the body's flank on its left: upper front, upper rear, lower rear, lower front
FLANK = np.array([(1.4, 11.1, -3.4), (.9, 9.5, 2.7), (1.3, 8.0, 5.8), (5.6, 6.4, -2.5)])
OUT = np.array([.68, .72, .15])


def slab(s, u0, u1, v0, v1, low, high, tx, inset=0.):
    """A plate on a flank (s: 1 its left, -1 its right). u goes from the front to the rear, v from the top down, low and high are its height
    off the flank."""
    a, b, c, d = FLANK
    at = lambda u, v, h: (a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v + OUT * h
    i = inset
    v = [at(u, w, low) for u, w in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))] + [at(u, w, high) for u, w in ((u0 + i, v0 + i), (u1 - i, v0 + i), (u1 - i, v1 - i), (u0 + i, v1 - i))]
    return parts.solid(np.array(v) * (s, 1, 1), parts._BOX, tx)


def armour(out, spec):
    """A thick plate on each sloping flank, with a panel of the player's colour."""
    for s in (1, -1):
        out.body("body", "arm", slab(s, -.06, .8, .26, 1.14, -.2, 1.9, STEEL, .09) + slab(s, .36, .68, .42, .98, 1.8, 2.15, parts.TEAM))
        out.band("body", "arm", lambda t: slab(s, .08, .28, .37, 1.03, 1.8, 2.4, t))
    out.broken("body", "arm", slab(-1, -.02, .75, .3, .95, -.1, 1.1, parts.RUST) + slab(-1, .3, .9, .45, .8, 1.0, 1.6, parts.TEAM))


def rate(out, spec):
    """The stock second barrel. Scrap's jammed feed has a lug that holds it to the thin barrel."""
    small = parts.Parts()
    k = spec["size_of_parts"]
    parts.rate(small, parts._shrunk(spec, k))
    for (piece, mod, tiers), faces in small.of.items():
        for points, _ in faces:
            points *= k
        out._add(piece, mod, tiers, faces)
    out.broken("barrel", "rate", parts.box((-2.4, 11.4, -10.2), (-.2, 12.2, -8.8), parts.RUST))


def speed(out, spec):
    """Two exhausts straight out of the tail, low enough for the barrel to pass over. Scrap: the stock splint, on a front leg."""
    faces, pipes = parts.wedge((-1.9, 7.2, 3.6), (1.9, 9.5, 6.6), parts.TEAM, .3, .3, .5, .4), []
    for s in (1, -1):
        p, q = np.array([s * 1.2, 8.3, 5.4]), np.array([s * 2.2, 9.0, 11.2])
        at = lambda k: p + (q - p) * k
        faces += parts.tube(p, at(.6), 1.0, 1.05, parts.GUN) + parts.tube(at(.78), q, 1.15, 1.35, parts.GUN, 8, parts.HEAT)
        pipes.append((at(.6), at(.78)))
    out.body("body", "spd", faces)
    out.band("body", "spd", lambda t: sum((parts.tube(a, b, 1.3, 1.3, t) for a, b in pipes), []))
    out.broken("rfleg", "spd", parts.box((-5.4, .4, -9.2), (-4.2, 5.4, -7.6), parts.RUST, 1, .18) + parts.box((-5.6, 1.8, -9.6), (-1.8, 3.2, -7), parts.RUST, 1, -.18))


def crest(out, spec):
    """Legendary's fins, on the turret's sides so that they turn with it and the barrel never meets them."""
    for s in (1, -1):
        x = s * 2.1
        out.legendary("turret", parts.wedge((x - .55, 11, -1.4), (x + .55, 16.2, 1.8), parts.stripe(parts.LEGENDARY), .2, .2, 1.1, .4, 1.9))


SPEC = dict(
    guns=[dict(at=(0, 11.9, -10.4), r=1.25, piece="barrel", side=-1)],
    pads=[],
    back=dict(half=3.1, low=9, high=12.8, z=3.9, piece="turret"),
    leg=dict(at=(-3.5, 3.6, -7), piece="rfleg"),
    mat=STEEL,
    size_of_parts=.7,
    makers=dict(arm=armour, rate=rate, spd=speed),
    crest=crest,
)


def scene(unit, size):
    """The original's own ground, with the unit filled in from beside it, and its shadow drawn again."""
    import make_files as m
    p = np.array(m.pcx(f"unitpics/{unit.name}.pcx").convert("RGB") if size > m.SMALL else unit.button())
    n, r = len(p), np.random.default_rng(4)
    hole = Image.new("L", (n, n))
    ImageDraw.Draw(hole).polygon([(x * n / 96, y * n / 96) for x, y in ((9, 64), (10, 54), (22, 33), (32, 28), (42, 8), (50, 9), (56, 21), (70, 29), (80, 27), (90, 42), (88, 72), (74, 75), (54, 80), (42, 76), (38, 64), (20, 67))], fill=255)
    hole, whole = np.array(hole) > 0, p.copy()
    if size == m.SMALL:  # its rim isn't ground
        hole[:, :1] = hole[:, 62:] = hole[:1] = hole[62:] = False
    for y in range(n):
        xs = np.nonzero(hole[y])[0]
        x = xs[0] if len(xs) else n
        while len(xs) and x <= xs[-1]:  # short runs from the clear ground of the rows about it, mostly from the nearer side
            w = int(r.integers(2, 6))
            for _ in range(60):
                row = int(np.clip(y + r.integers(-2, 3), 1, n - 3))
                at = int(r.integers(1, n - w - 2))
                if not hole[row, at:at + w].any() and r.random() < np.exp(-abs(at - x) / (n / 5)) + .05:
                    break
            else:
                row, at = y, 1
            w = min(w, xs[-1] + 1 - x)
            whole[y, x:x + w] = p[row, at:at + w]
            x += w
    dark = Image.new("L", (n * 4, n * 4))  # its hard black shadow, as the original's
    ImageDraw.Draw(dark).polygon([(x * n / 24, y * n / 24) for x, y in ((22, 63), (50, 45), (64, 32), (74, 30), (84, 41), (81, 46), (84, 53), (82, 68), (74, 68), (71, 58), (62, 56), (56, 71), (51, 73), (47, 61))], fill=255)
    dark = np.array(dark.resize((n, n), Image.BOX))[..., None] / 255
    whole = (whole * (1 - .86 * dark)).astype(np.uint8)
    if size == n:
        return Image.fromarray(whole)
    big = np.zeros((size, size, 3), np.uint8)  # larger, with the ground's grain as fine as it was
    for y in range(size):
        x = 0
        while x < size:
            w = min(int(r.integers(3, 7)), size - x)
            row, at = min(n - 1, round(y * n / size)), min(n - w, round(x * n / size))
            big[y, x:x + w] = whole[row, at:at + w]
            x += w
    return Image.fromarray(big)


PICTURE = dict(
    yaw=3.634, el=.27, scale=2.27, foot=(30.8, 41.8), large_x=0,
    shadow=False, light=(80, 1, 76),
    hide=["flare"], scene=scene,
)
