"""Brawler: a gunship. In the air its wings and the gun boxes under them slide 7 units out of the hull together, and its tail fins fold up, so
what goes with a wing or a gun starts outside the hull at rest, and what is on the deck keeps clear of the fins. All the parts are its own."""
import numpy as np
from PIL import Image, ImageFilter

import parts
import view
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

DECK = 6.5                                         # the top of the hull behind the canopy
WINGS = ((1, "wing2"), (-1, "wing1"))              # its left is +x
GUNS = ((1, "weapon1"), (-1, "weapon2"))
SKIN = ("rockcam1", "rockcam3", "rockcam3", "rockcam4")
SPEC = dict(mat=SKIN, moves=[{"tail1": (0, 0, 56), "tail2": (0, 0, -66)}, {"tail1": (0, 0, -56), "tail2": (0, 0, 66)}, {"base": (12, 0, 20)}, {"base": (-10, 0, -20)}])


def barrels(out, spec):
    """Damage: both guns of each box get a long, thick barrel. The inner ones only show when the boxes are out. Scrap: a bent one."""
    y = 2.2
    for s, piece in GUNS:
        faces, xs = [], (s * 11.7, s * 3.5)
        for x in xs:
            faces += tube((x, y, -4.4), (x, y, -9), 2, 1.8, GUN) + tube((x, y, -10.4), (x, y, -13), 1.5, 1.5, GUN) + tube((x, y, -13), (x, y, -17.4), 2, 2.2, GUN, 8, BORE)
        out.body(piece, "dmg", faces)
        out.band(piece, "dmg", lambda t: sum((tube((x, y, -9), (x, y, -10.4), 2.1, 2.1, t) for x in xs), []))
    x = -11.7
    out.broken("weapon2", "dmg", tube((x, y, -4.4), (x, y, -10), 2, 1.8, RUST, 6) + tube((x, y, -9.6), (x - 2.4, y - 1.6, -15), 1.4, 1.3, RUST, 6))


def feed(out, spec):
    """Rate of fire: a third gun outside each box, with its ammunition. Scrap: one torn loose."""
    for s, piece in GUNS:
        x, y = s * 16, 2.7
        out.body(piece, "rate", tube((x, y, -3), (x, y, -12), 1.25, 1.15, GUN, 8, BORE)
                 + wedge((min(s * 13.2, s * 18.4), .4, -4.6), (max(s * 13.2, s * 18.4), 5.6, 3), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .5, .5, .9, .6))
        out.band(piece, "rate", lambda t: wedge((x - 1.9, 5.55, -2.2), (x + 1.9, 6, .4), t))
    out.broken("weapon2", "rate", box((-17.4, -.6, -4), (-13.2, 3.8, 2.6), RUST, .85, .3) + tube((-15.4, 1.8, -3.6), (-17.4, .2, -10), 1.1, 1, RUST, 6))


def slab(s, plan, tx, low, high, inset=0.):
    """A flat piece on a wing: `plan` its corners (x out, z), from `low` to `high` above the wing's top."""
    top = lambda x: 6.2 - x * .061
    c = np.array(plan, float).mean(0)
    lid = [np.array(p) + (c - p) / np.linalg.norm(c - p) * inset for p in np.array(plan, float)]
    v = [(s * x, top(x) + low, z) for x, z in plan] + [(s * x, top(x) + high, z) for x, z in lid]
    return solid(v, [(4, 5, 6, 7), (0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], tx)


def plates(out, spec):
    """Armour: a thick plate over each wing. Scrap: a loose patch."""
    for s, piece in WINGS:
        out.body(piece, "arm", slab(s, ((8.4, -3.6), (14.4, 4.6), (14.4, 12.6), (8.4, 12.6)), SKIN, -.8, 2, .9) + slab(s, ((9.3, .6), (13.4, 6), (13.4, 11.4), (9.3, 11.4)), TEAM, 1.9, 2.4))
        out.band(piece, "arm", lambda t: slab(s, ((10.4, 1.9), (12.3, 4.4), (12.3, 11.7), (10.4, 11.7)), t, 2.3, 2.8))
        if s < 0:
            out.broken(piece, "arm", slab(s, ((8.6, -1), (14.6, 5), (13.4, 12), (9, 10)), RUST, -.3, 1.2) + slab(s, ((10, 2.4), (15.2, 6.4), (14, 9), (9.6, 7)), RUST, 1.1, 2.2))


def engines(out, spec):
    """Speed: a jet along each edge of the deck, short of the tail fins. Scrap: one, crushed."""
    for s, _ in WINGS:
        x, y = s * 6.2, DECK + 2
        out.body("base", "spd", wedge((x - 1.3, DECK - .3, 1.4), (x + 1.3, DECK + 1.2, 8), GUN) + tube((x, y, 8), (x, y + .3, 0), 2, 1.7, GUN, 8, BORE) + tube((x, y, 9.3), (x, y + .2, 13), 2, 2.5, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube((x, y, 8), (x, y, 9.3), 2.4, 2.4, t))
    out.broken("base", "spd", tube((-6.2, DECK + 1.6, 0), (-6.2, DECK + 1.6, 7), 1.7, 1.9, RUST, 6) + tube((-6.2, DECK + 1.6, 6.8), (-7.6, DECK + .8, 11.5), 1.8, 1.3, RUST, 6))


def tank(out, spec):
    """Repair: a nano tank across the deck behind the canopy."""
    y, z = DECK + 2.9, 5
    out.body("base", "rep", wedge((-2, DECK - .3, z - 1.6), (2, DECK + 1.2, z + 1.6), GUN) + tube((-3, y, z), (3, y, z), 2.8, 2.8, NANO)
             + tube((-3, y, z), (-4.2, y, z), 2.9, 2.2, TEAM) + tube((3, y, z), (4.2, y, z), 2.9, 2.2, TEAM))
    out.band("base", "rep", lambda t: tube((2.5, y, z), (3.2, y, z), 3.15, 3.15, t) + tube((-2.5, y, z), (-3.2, y, z), 3.15, 3.15, t))


def crest(out, spec):
    """Legendary: a gold fin at each wingtip."""
    for s, piece in WINGS:
        x = s * 15.6
        out.legendary(piece, wedge((x - .6, 4.6, 6.6), (x + .6, 12.4, 12), stripe(LEGENDARY), .25, .25, 2.4, 0, 2.4))


SPEC.update(makers=dict(dmg=barrels, rate=feed, arm=plates, spd=engines, rep=tank), crest=crest)

# ---- the picture

skies = {}


def scene(unit, size):
    """The original's sky with the unit taken out: the hole is filled in from its edges, and given the grain of the clouds below."""
    if size not in skies:
        import make_files
        small = size <= 64
        p = np.array((unit.button() if small else make_files.pcx(f"unitpics/{unit.name}.pcx")).convert("RGB")).astype(float)
        n = len(p)
        q = PICTURE if small else PICTURE["large"]
        k = n / 64
        i = view.raster(unit.triangles((), 1), PICTURE["yaw"], q["scale"] * k, el=PICTURE["el"], far=PICTURE["far"])
        m = Image.new("L", (n, n))
        m.paste(255, (round(q["foot"][0] * k - i.info["foot"][0]), round(q["foot"][1] * k - i.info["foot"][1])), i.getchannel("A"))
        gone = np.array(m.filter(ImageFilter.MaxFilter(7))) > 0
        x, y = (43, 21) if small else (61, 37)
        gone[y:y + 13, x:x + 11] = True  # its far gun is a little further out there than ours
        if small:  # the button's own frame
            gone[:, :1] = gone[:, -1:] = gone[:1] = gone[-1:] = False
            p[:, 0], p[:, -1], p[0], p[-1] = p[:, 1], p[:, -2], p[1], p[-2]
        o, left = p.copy(), gone.copy()
        while left.any():  # inwards a pixel at a time, so that each edge keeps its own cloud
            e, w = (np.pad(q, ((1, 1), (1, 1), (0, 0)), "edge") for q in (np.where(left[..., None], 0, o), 1. - left[..., None]))
            total, count = (sum(np.roll(q, d, (0, 1)) for d in ((0, 1), (0, -1), (1, 0), (-1, 0)))[1:-1, 1:-1] for q in (e, w))
            now = left & (count[..., 0] > 0)
            o[now] = total[now] / count[now]
            left &= ~now
        soft = np.array(Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1))).astype(float)
        o[gone] = soft[gone]
        low = round(n * .87)
        rows = low + np.arange(n) % (n - 3 - low)
        fill = np.where(gone[rows][..., None], 0, p[rows] - p[low:n - 3].mean((0, 1)))  # not of the nose, which comes down there
        o[gone] += .35 * fill[gone]
        skies[size] = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).resize((size, size), Image.LANCZOS)
    return skies[size].copy()


KHAKI = "juncam01"  # the player's colour in the original
PICTURE = dict(yaw=3.926, el=1.12, far=320, scale=1.34, foot=(33.2, 35.6), shadow=False, scene=scene,
               large=dict(scale=.893, foot=(34.1, 34.4)),
               paint={"armlogogouraud": KHAKI, "colorsmd": KHAKI, "colordk2": KHAKI, "metal3c": "juncam02", "metal3d": "metal3c"}, light=(100, 1, 71))


def adjust(mods, tier):
    """The long guns and Legendary's fins would come up to the frame."""
    return dict(scale=1.27, foot=(32.4, 35)) if tier == LEGENDARY or {"dmg", "rate"} & set(mods) else {}
