"""Valkyrie: the air transport, a ridge backed hull over four legs. In the air the legs swing out sideways from under the hull (about 55 degrees),
below y 5.3, so every part is on the hull and above that line. The tail has all of the player's colour, so nothing stands over it."""
import numpy as np

import parts
from parts import GUN, HEAT, NANO, RUST, TEAM, VENT, solid, tube, wedge

SKIN = ("corcam5c", "corcam5d", "corcam5d", "metal3d")
ROOF = 11.4                                     # the top of the hull, 3 either side of the middle; its flanks slope down to 8.4 at y 5.3
DOWN, OUT = np.array([5.4, -6.1]), np.array([6.1, 5.4]) / np.hypot(5.4, 6.1)  # down a flank, and straight out of it (x out, y)


def sheet(s, a, b, z0, z1, low, high, tx, cut=0., slope=0.):
    """A plate lying on a flank (s: 1 the left one), from a to b down it (0 its top edge, 1 its bottom one), from `low` to `high` off its skin.
    `cut` draws its outer face in at the front and back, and `slope` at the top and bottom."""
    at = lambda k, h: np.array([3., ROOF]) + DOWN * k + OUT * h
    v = []
    for h, c, e in ((low, 0, 0), (high, cut, slope)):
        for k, z in ((a + e, z0 + c), (b - e, z0 + c), (b - e, z1 - c), (a + e, z1 - c)):
            x, y = at(k, h)
            v.append([s * x, y, z])
    return solid(v, parts._BOX, tx)


def armour(out, spec):
    """A thick sloped plate over the front half of each flank. Scrap: a loose sheet on one."""
    z0, z1 = -14.6, 1.4
    for s in (1, -1):
        out.body("base", "arm", sheet(s, -.02, .98, z0, z1, -.3, 2.7, SKIN, 1.5, .1) + sheet(s, .16, .82, z0 + 2.4, -5.8, 2.6, 3.1, TEAM))
        out.band("base", "arm", lambda t: sheet(s, .06, .9, -4.6, -1.6, 2.6, 3.25, t))
    out.broken("base", "arm", sheet(1, -.12, .8, -11.5, -1, .5, 1.6, RUST) + sheet(1, .2, .97, -7.5, -3.6, 1.5, 2.5, RUST))


def speed(out, spec):
    """A rocket on each rear flank, ending below the tailplanes and short of them. Scrap: one bent and rusty."""
    faces, bands = [], []
    for s in (1, -1):
        p, q = np.array([s * 7.6, 9.6, 3]), np.array([s * 8.4, 10.6, 20])
        at = lambda k: p + (q - p) * k
        faces += wedge((s * 7.4 - 2.4, 6.6, 2.2), (s * 7.4 + 2.4, 12.2, 8), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .5, .5, 1.8, .4)
        faces += tube(at(.25), at(.6), 2, 2.2, GUN) + tube(at(.76), q, 2.3, 2.9, GUN, 8, HEAT)
        bands.append((at(.6), at(.76)))
    out.body("base", "spd", faces)
    out.band("base", "spd", lambda t: sum((tube(a, b, 2.75, 2.75, t) for a, b in bands), []))
    out.broken("base", "spd", tube((7.2, 9.4, 3), (7.4, 9.6, 10.5), 2.1, 2.2, RUST, 6) + tube((7.4, 9.7, 10), (10.4, 8.2, 17), 2, 1.8, RUST, 6))


def repair(out, spec):
    """A nano tank across the roof, between the plates and the rockets."""
    y, z, l = ROOF + 2.3, 4.9, 4.7
    out.body("base", "rep", wedge((-2.4, ROOF - .3, z - 1.8), (2.4, ROOF + .9, z + 1.8), GUN) + tube((-l * .6, y, z), (-l, y, z), 2.6, 1.8, TEAM)
             + tube((l * .6, y, z), (l, y, z), 2.6, 1.8, TEAM) + tube((-l * .6, y, z), (l * .6, y, z), 2.4, 2.4, NANO))
    out.band("base", "rep", lambda t: tube((l * .44, y, z), (l * .68, y, z), 2.85, 2.85, t) + tube((-l * .44, y, z), (-l * .68, y, z), 2.85, 2.85, t))


def crest(out, spec):
    """Legendary's gold fins, on the shoulders."""
    for x in (4.4, -4.4):
        out.legendary("base", wedge((x - .8, 9, -12.4), (x + .8, 18, -7.2), parts.stripe(parts.LEGENDARY), .3, .3, 1.8, .4, 3))


SPEC = dict(mat=SKIN, makers={"arm": armour, "spd": speed, "rep": repair}, crest=crest)


def clean(unit):
    """The original picture's sky with the transport taken out: the clouds beside it run in, with their grain mirrored at its edges."""
    import view
    from gui import pcx
    from PIL import Image, ImageFilter
    p = np.array(pcx(f"unitpics/{unit.name}.pcx").convert("RGB")).astype(float)
    p[:, -1] = p[:, -2]
    n = len(p)
    # where it stands in the original: our own drawing of it in the same place, a little fattened
    i = view.raster(unit.triangles((), 1, STANCE), YAW, 1.6, el=EL)
    m = Image.new("L", (n, n))
    m.paste(255, (round(48.8 - i.info["foot"][0]), round(62.6 - i.info["foot"][1])), i.getchannel("A"))
    gone = np.array(m.filter(ImageFilter.MaxFilter(7))) > 0

    def blur(q):
        q = np.pad(q, ((6, 6), (6, 6), (0, 0)), "edge")
        w = np.exp(-(np.arange(-6, 7) / 2.) ** 2 / 2)
        for axis in (0, 1):
            q = np.apply_along_axis(np.convolve, axis, q, w / w.sum(), "valid")
        return q
    clear = (~gone[..., None]).astype(float)
    grain = p - blur(p * clear) / np.maximum(blur(clear), 1e-6)
    o = np.where(gone[..., None], p[~gone].mean(0), p)
    for _ in range(3000):
        q = np.pad(o, ((1, 1), (1, 1), (0, 0)), "edge")
        o[gone] = ((q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 4)[gone]
    for y, x in np.argwhere(gone):
        beside = np.flatnonzero(~gone[y])
        near = beside[abs(beside - x).argmin()]
        way = 1 if near > x else -1
        run = beside[(beside >= near) if way > 0 else (beside <= near)][::way]  # the clear sky on that side, from the edge outwards
        k = abs(near - x) % (2 * len(run))
        o[y, x] += grain[y, run[min(k, 2 * len(run) - 1 - k)]]
    return np.clip(o, 0, 255)


def sky(unit, size):
    """The original's sky with nobody in it. The button is a part of the same picture, a little smaller."""
    from PIL import Image
    i = Image.fromarray(clean(unit).astype(np.uint8))
    return i.resize((size, size), Image.LANCZOS, box=(10.4, 10.4, 88, 88) if size <= 64 else None)


YAW, EL, FAR, LIGHT = 2.6, .66, None, (57, 1.75, 72)
BUTTON = (10.4, 10.4, 77.6)  # what the button shows of the large picture: its left, top and size
SCALE, FOOT = 1.601, (50.0, 62.1)
STANCE = {"arm1": (0, 55, 0), "arm2": (0, -55, 0), "arm3": (0, -55, 0), "arm4": (0, 55, 0)}  # the legs out, as it flies
PAINT = {"colorsmd": "noise5b", "solid3b": "noise5b", "metal3c": "metal3d"}  # its tailplanes are tan there, and its legs darker
now = {"roll": ((), 1)}


def dressed(unit, mods, tier):
    """The unit's triangles, with its own hull (and none of the parts) in the paint that the game's picture has: PAINT, by texture."""
    plain = {t[0].tobytes() for t in unit.triangles((), 1, STANCE)}
    usual, grey = unit.triangles(mods, tier, STANCE), type(unit).triangles.__globals__["GREY"]
    kept = dict(grey)
    grey.update(PAINT)
    try:
        own = unit.triangles(mods, tier, STANCE)
    finally:
        grey.clear()
        grey.update(kept)
    dim = lambda q: None if q is None else np.array(q, float) * .72  # the parts, which this picture's hard light would burn out
    return [b if b[0].tobytes() in plain else (a[0], a[1], dim(a[2]), dim(a[3])) for a, b in zip(usual, own)]


def scene(unit, size):
    """The whole picture. The game's button is a part of its large picture, so both are drawn from one place: SCALE and FOOT are in that one's 96
    pixels. The unit that make_files draws itself is put out of the frame."""
    import view
    from PIL import Image
    mods, tier = now["roll"]
    x, y, w = BUTTON if size <= 64 else (0, 0, 96)
    k = size / w
    smaller = 1
    i = view.raster(dressed(unit, mods, tier), YAW, SCALE * k * smaller, el=EL, far=FAR)
    fx, fy = i.info["foot"]
    a, (dark, gain, light) = np.array(i).astype(float), LIGHT
    a[..., :3] = np.clip((a[..., :3] - dark) * gain + light, 0, 255)
    i, b = Image.fromarray(a.astype(np.uint8), "RGBA"), sky(unit, size).copy()
    b.paste(i, (round((FOOT[0] - x) * k - fx), round((FOOT[1] - y) * k - fy)), i)
    return b


PICTURE = dict(yaw=YAW, el=EL, scale=.2, foot=(-500, -500), shadow=False, scene=scene)


def adjust(mods, tier):
    """Tells `scene` which roll it is drawing."""
    now["roll"] = (mods, tier)
    return {}
