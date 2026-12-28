"""Gimp: a boxy body between two finned legs, with a head on top that turns all the way round to aim. The head carries a laser on its right
and a gun on its left, so all that is tall goes with it, and what is on the legs stays below the guns."""
import numpy as np

import parts
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, stripe, tube, wedge

CAMO = ("corcam2a", "corcam1b", "corcam1a", "corcam2c")
GLASS = ("glass1", "glass1", "glass2", "glass3")
BOX = (TEAM[0], VENT[1], TEAM[2], VENT[3])
SIDES = ((-1, "laser"), (1, "gun"))


def damage(out, spec):
    """A heavy barrel with a muzzle brake on the gun, and a big crystal in a collar on the laser. Scrap: a bent stub on the gun."""
    g, l = (lambda z: (6.75, 25.5, z)), (lambda z: (-6.7, 25.6, z))
    out.body("gun", "dmg", tube(g(-11.4), g(-18.2), 1.8, 2, GUN) + tube(g(-19.8), g(-25.8), 2.7, 3.1, GUN, 8, BORE))
    out.band("gun", "dmg", lambda t: tube(g(-18.2), g(-19.8), 2.75, 2.75, t))
    out.body("laser", "dmg", tube(l(-13), l(-17.4), 1.7, 2.8, GUN) + tube(l(-19), l(-27.4), 2.9, .9, GLASS))
    out.band("laser", "dmg", lambda t: tube(l(-17.4), l(-19), 3.25, 3.25, t))
    out.broken("gun", "dmg", tube(g(-13.4), g(-18.6), 2, 1.9, RUST, 6) + tube(g(-18.2), (7.6, 23.2, -24), 1.4, 1.2, RUST, 6))


def rate(out, spec):
    """A second barrel out of an ammo box, on the outside of each gun's sleeve. Scrap: one hanging off."""
    for s, piece in SIDES:
        X = lambda a, b: sorted((s * a, s * b))
        def block(near, far, y0, y1, z0, z1, tx, **k):
            lo, hi = X(near, far)
            return wedge((lo, y0, z0), (hi, y1, z1), tx, **k)
        x = s * 10.9
        out.body(piece, "rate", tube((x, 25.3, -9), (x, 25.3, -17.4), 1.25, 1.2, GUN, 8, BORE) + block(8.3, 13.2, 23, 28, -10.8, -3.6, BOX, l=.5, r=.5, f=.8, b=.8))
        out.band(piece, "rate", lambda t: block(8.4, 13.5, 22.9, 28.35, -8.4, -6, t, l=.45, r=.45))
    out.broken("gun", "rate", box((8.2, 24, -9), (10.4, 25.4, -6.6), RUST) + box((9.4, 22.6, -10.6), (13.4, 27.2, -4), (TEAM[0],) + RUST[1:], .85, .3)
               + tube((11.6, 24.6, -10), (13, 22.8, -16), 1.2, 1.1, RUST, 6))


def armour(out, spec):
    """The stock plates, over the legs. Their Legendary fins would be in the way of the guns: see crest."""
    some = parts.Parts()
    parts.armour(some, spec)
    for (piece, mod, tiers), faces in some.of.items():
        if mod:
            out._add(piece, mod, tiers, faces)


def speed(out, spec):
    """Two exhausts on a manifold behind the head. Scrap: the stock splint on a leg."""
    out.body("head", "spd", wedge((-5.6, 23, 1), (5.6, 26.8, 6.4), BOX, .4, .4, .3, .8))
    for s in (1, -1):
        p, q = np.array([s * 5, 25, 4.6]), np.array([s * 7.8, 32.8, 8.2])
        at = lambda n: p + (q - p) * n
        out.body("head", "spd", tube(p, at(.58), 1.8, 1.95, GUN) + tube(at(.76), q, 2.1, 2.5, GUN, 8, HEAT))
        out.band("head", "spd", lambda t: tube(at(.58), at(.76), 2.45, 2.45, t))
    small = parts.Parts()
    parts.speed(small, dict(spec, back=dict(half=5, low=10, high=20, z=8, piece="body")))
    out.broken("rleg", "spd", small.of["rleg", "spd", (parts.SCRAP,)])


def repair(out, spec):
    """A nano tank across the back of the head, behind its badge."""
    y, z = 29.9, 3.2
    out.body("head", "rep", wedge((-2.4, 25.6, .8), (2.4, 29.6, 4.8), GUN, .3, .3) + tube((-3.2, y, z), (3.2, y, z), 2.2, 2.2, NANO)
             + sum((tube((s * 5.4, y, z), (s * 3.8, y, z), 1.8, 2.4, TEAM) for s in (1, -1)), []))
    out.band("head", "rep", lambda t: sum((tube((s * 3.9, y, z), (s * 2.7, y, z), 2.65, 2.65, t) for s in (1, -1)), []))


def crest(out, spec):
    """Legendary's gold fins, on the head's edges."""
    for s in (1, -1):
        out.legendary("head", wedge((s * 4.1 - .6, 27, -5), (s * 4.1 + .6, 34, -.6), stripe(LEGENDARY), .25, .25, 1.6, .5, 1.6))


SPEC = dict(
    pads=[dict(at=(s * 11, 17, 3.8), size=(5.6, 7.6), piece=p, drop=6) for s, p in ((1, "lleg"), (-1, "rleg"))],
    leg=dict(at=(-12, 7, 1), piece="rleg"),
    mat=CAMO,
    makers={"dmg": damage, "rate": rate, "arm": armour, "spd": speed, "rep": repair},
    crest=crest,
    # aiming to its left, right and behind, and in the middle of a stride
    moves=[{"head": (0, 90, 0)}, {"head": (0, -60, 0), "lleg": -41, "rleg": 55, "rfoot": -35, "lfoot": 13}, {"head": (0, 180, 0)}, {"lleg": 55, "rleg": -60, "rfoot": 46, "lfoot": -12, "body": 12}],
)

# the unit and its shadow in the game's own pictures, with a little room round them: the outline in the 64 pixel one
FULL = [(2, 26), (11, 9), (20, 6), (36, 6), (47, 8), (50, 15), (64, 15), (64, 56), (52, 63), (36, 58), (18, 54), (4, 50), (10, 40), (10, 28), (2, 29)]


def ground(unit, size):
    """The original's ground without it: the bare part stays, and small patches of that, from about the same height, fill the rest."""
    from PIL import Image, ImageDraw
    from gui import pcx
    p = np.array((unit.button() if size <= 64 else pcx(f"unitpics/{unit.name}.pcx")).convert("RGB")).astype(float)
    n, rng = len(p), np.random.default_rng(4)
    w = 6 * n // 64
    p[0], p[:, 0], p[-1], p[:, -1] = p[1], p[:, 1], p[-2], p[:, -2]  # the button's rim
    mask = Image.new("L", (n, n))
    ImageDraw.Draw(mask).polygon([(x * n / 64, y * n / 64) for x, y in FULL], fill=255)
    full = (np.array(mask) > 0) | (p[..., 0] > p[..., 1] + 30)  # and a few pink specks
    at = [(y, x) for y in range(1, n - w) for x in range(1, n - w) if not full[y:y + w, x:x + w].any()]
    rows = np.array(at)[:, 0]
    out = p.copy()
    for y in range(0, n, w - 2):
        for x in range(0, n, w - 2):
            to = full[y:y + w, x:x + w]
            if not to.any():
                continue
            near = np.argsort(abs(rows - y) + rng.random(len(rows)))[:2 * n]
            a, b = at[rng.choice(near)]
            out[y:y + w, x:x + w][to] = p[a:a + w, b:b + w][:to.shape[0], :to.shape[1]][to]
    return Image.fromarray(out.astype(np.uint8)).resize((size, size), Image.LANCZOS)


PICTURE = dict(
    yaw=2.68, el=.48, far=300,
    scale=1.64, foot=(34.6, 50.6), large_x=0,
    scene=ground,
    light=(86, 1.42, 94),
    paint={"32xgouraud": "juncam03", "colorsmd": "juncam01", "colorsdk": "juncam02", "colordk2": "juncam03", "corelogogouraud": "juncam02", "graynoise2": "graynoise2", "graynoise3": "graynoise3"},
    shadow=((-15, 1), (4, -3), (16, 9), (29, 1), (32, -28), (18, -32), (0, -14)),
    hide=["laserflare", "gunflare"],
)


def adjust(mods, tier):
    """Smaller and lower with what stands up behind the head or out in front, so that it stays in the frame."""
    if not mods:
        return {}
    if tier == 5 or tier and "spd" in mods:
        return dict(scale=1.36, foot=(33.4, 53))
    return dict(scale=1.45, foot=(33.8, 51))
