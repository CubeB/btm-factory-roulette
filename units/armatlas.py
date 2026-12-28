"""Atlas: the air transport, three fan pods round a flat hull. In the air each pod slides out on its strut and the side ones turn a little, so the
plates go on the pods (and move with them), and all else is on the hull, inside the pods' places at rest."""
import numpy as np

import parts
from parts import GUN, HEAT, NANO, RUST, TEAM, VENT, box, solid, tube, wedge

SKIN = ("descamo1", "descamo4", "descamo3", "corv07c")
DECK, CAB, POD = 7.1, 9.6, 4.8   # the tops of the hull, of the cab on it, and of the pods
MID = -4.65                      # the side pods' middle, along the hull


def slab(s, rings, tx):
    """A closed stack of outlines, each (y, corners (x out, z)), on one side of the unit: the walls between them, and the lid."""
    out = []
    for (y0, a), (y1, b) in zip(rings, rings[1:]):
        out += solid([[s * x, y0, z] for x, z in a] + [[s * x, y1, z] for x, z in b], [(i, (i + 1) % 6, (i + 1) % 6 + 6, i + 6) for i in range(6)], tx)
    return out


def lid(s, y, a, thick, tx):
    """A six cornered sheet, in two halves: its top and its rim."""
    v = [[s * x, y, z] for x, z in a] + [[s * x, y + thick, z] for x, z in a]
    return solid(v, [(6, 7, 8, 11), (8, 9, 10, 11)] + [(i, (i + 1) % 6, (i + 1) % 6 + 6, i + 6) for i in range(6)], tx)


def outline(x0, x1, x2, long, short):
    """A side pod's shape from above: straight inside from x0 to x1, and cut off at the corners out to x2."""
    return [(x0, MID - long), (x1, MID - long), (x2, MID - short), (x2, MID + short), (x1, MID + long), (x0, MID + long)]


def armour(out, spec):
    """A sloped cap over each side pod: a camouflaged skirt, and a lid in the player's colour, which the pod's own top has. Scrap: a loose
    sheet on the hull's shoulder."""
    low, high = outline(11.6, 15.6, 20.6, 9.6, 5.6), outline(12.1, 15, 18.9, 7.4, 3.9)
    for s, piece in ((1, "arm1"), (-1, "arm2")):
        out.body(piece, "arm", slab(s, [(1.6, low), (4.6, low), (7.2, high)], SKIN) + lid(s, 7.2, high, .5, TEAM))
        x0, x1 = sorted((s * 12, s * 19.2))
        out.band(piece, "arm", lambda t: wedge((x0, 7.1, MID - 1.3), (x1, 8.2, MID + 1.3), t))
    out.broken("base", "arm", box((4.9, DECK + .2, -8.4), (11.4, DECK + 1.5, 1.2), RUST, .92, -.2) + box((5.6, DECK + 1.4, -6), (9.4, DECK + 2.6, -1.6), RUST, 1, -.2))


def speed(out, spec):
    """A rocket along each side of the cab, ending short of the tail pod. Scrap: one bent and rusty."""
    faces, bands = [], []
    for s in (1, -1):
        p, q = np.array([s * 7.5, DECK + 1.9, -1]), np.array([s * 8.3, DECK + 4.2, 17])
        at = lambda k: p + (q - p) * k
        faces += wedge((s * 7.5 - 2.2, DECK - .2, -3.4), (s * 7.5 + 2.2, DECK + 4.3, 3.6), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .5, .5, 1.8, .4)
        faces += tube(at(.2), at(.6), 1.9, 2.1, GUN) + tube(at(.76), q, 2.2, 2.7, GUN, 8, HEAT)
        bands.append((at(.6), at(.76)))
    out.body("base", "spd", faces)
    out.band("base", "spd", lambda t: sum((tube(a, b, 2.6, 2.6, t) for a, b in bands), []))
    out.broken("base", "spd", tube((7.4, DECK + 1.6, 2.4), (7.6, DECK + 1.8, 9), 2, 2.1, RUST, 6) + tube((7.6, DECK + 1.9, 8.6), (10.6, DECK + .6, 15), 1.9, 1.7, RUST, 6))


def repair(out, spec):
    """A nano tank across the top of the cab."""
    y, z, l = CAB + 2, 3.7, 5
    out.body("base", "rep", wedge((-2.4, CAB - .8, z - 1.8), (2.4, CAB + .8, z + 1.8), GUN) + tube((-l * .6, y, z), (-l, y, z), 2.5, 1.7, TEAM)
             + tube((l * .6, y, z), (l, y, z), 2.5, 1.7, TEAM) + tube((-l * .6, y, z), (l * .6, y, z), 2.3, 2.3, NANO))
    out.band("base", "rep", lambda t: tube((l * .44, y, z), (l * .68, y, z), 2.75, 2.75, t) + tube((-l * .44, y, z), (-l * .68, y, z), 2.75, 2.75, t))


def crest(out, spec):
    """Legendary's gold fins, on the side pods."""
    for s, piece in ((1, "arm1"), (-1, "arm2")):
        x = s * 16.6
        out.legendary(piece, wedge((x - .8, POD - .3, MID - .6), (x + .8, POD + 8.4, MID + 4), parts.stripe(parts.LEGENDARY), .3, .3, 1.8, .4, 3))


SPEC = dict(mat=SKIN, makers={"arm": armour, "spd": speed, "rep": repair}, crest=crest)


def sky(unit, size):
    """The original's sky with the transport cleaned out of it: what is beside it runs in, with the grain of the clouds below."""
    import view
    from gui import pcx
    from PIL import Image, ImageFilter
    small = size <= 64
    p = np.array((unit.button() if small else pcx(f"unitpics/{unit.name}.pcx")).convert("RGB")).astype(float)
    n = len(p)
    # where it stands in the original: our own drawing of it in the same place, a little fattened
    scale, foot = (PICTURE["scale"], FOOT) if small else (1.486, (50.9, 43.7))
    i = view.raster(unit.triangles((), 1), PICTURE["yaw"], scale, el=PICTURE["el"], far=PICTURE["far"])
    m = Image.new("L", (n, n))
    m.paste(255, (round(foot[0] - i.info["foot"][0]), round(foot[1] - i.info["foot"][1])), i.getchannel("A"))
    gone = np.array(m.filter(ImageFilter.MaxFilter(7))) > 0
    edge = 1 if small else 0  # the button's own frame
    if edge:
        gone[:, :1] = gone[:, -1:] = gone[:1] = gone[-1:] = False
        p[:, 0], p[:, -1], p[0], p[-1] = p[:, 1], p[:, -2], p[1], p[-2]
    soft = np.array(Image.fromarray(p.astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))).astype(float)
    o = np.where(gone[..., None], p[~gone].mean(0), soft)
    for _ in range(1500):
        q = np.pad(o, ((1, 1), (1, 1), (0, 0)), "edge")
        o[gone] = ((q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 4)[gone]
    low = round(n * .83)
    rows = low + np.arange(n) % (n - 4 - low)
    fill = p[rows] - p[low:n - 4].mean((0, 1))
    p[gone] = (o + .6 * fill)[gone]
    return Image.fromarray(np.clip(p, 0, 255).astype(np.uint8)).resize((size, size), Image.LANCZOS)


FOOT, LIGHT = (33.3, 29.5), (105, 1.27, 101)
PAINT = {"metal3d": "metal3c"}

now = {}  # the roll that `picture` is drawing: it calls adjust just before scene


def scene(unit, size):
    """The sky with the unit on it. It is drawn here and not by `picture`, which has no way to use other textures: the original's
    nose is grey, not black."""
    import view
    from PIL import Image
    shared = type(unit).triangles.__globals__["GREY"]
    usual, k = dict(shared), size / 64
    shared.update(PAINT)
    try:
        tris = unit.triangles(*now["roll"], None)
    finally:
        shared.clear()
        shared.update(usual)
    i = view.raster(tris, PICTURE["yaw"], PICTURE["scale"] * k, el=PICTURE["el"], far=PICTURE["far"])
    a = np.array(i).astype(float)
    dark, gain, light = LIGHT
    a[..., :3] = np.clip((a[..., :3] - dark) * gain + light, 0, 255)
    u, b = Image.fromarray(a.astype(np.uint8), "RGBA"), sky(unit, size).convert("RGB")
    b.paste(u, (round(FOOT[0] * k - i.info["foot"][0]), round(FOOT[1] * k - i.info["foot"][1])), u)
    return b


# `foot` keeps the unit that `picture` draws out of the frame
PICTURE = dict(yaw=2.054, el=.789, far=77, scale=1.2, foot=(-900, -900), shadow=False, scene=scene)


def adjust(mods, tier):
    """Tells `scene` the roll. With every part on it, the unit stays inside the frame."""
    now["roll"] = (mods, tier)
    return {}
