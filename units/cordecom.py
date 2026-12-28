"""Decoy Commander: only its left arm shoots, so the gun parts go on that arm. The other holds a big gun that is a dummy."""
import struct

import numpy as np
from PIL import Image

import parts
import sprites
from parts import GUN, HEAT, TEAM, tube, wedge


def speed(out, spec):
    """Two tall stacks, one at each side of the yellow tank on its back, on a vent across behind it. The repair tank fits between them."""
    at = lambda s, k: (s * (9.3 + 1.1 * k), 25.5 + 19 * k, 10.6 + 2.4 * k)
    faces, bands = wedge((-9.6, 25.6, 10.4), (9.6, 29.6, 13.2), GUN, .4, .4, 0, .9), []
    for s in (1, -1):
        faces += tube(at(s, 0), at(s, .32), 2.3, 2.3, TEAM) + tube(at(s, .32), at(s, .72), 2, 2, GUN) + tube(at(s, .83), at(s, 1), 2.3, 2.7, GUN, 8, HEAT)
        bands.append((at(s, .72), at(s, .83)))
    out.body("torso", "spd", faces)
    out.band("torso", "spd", lambda t: sum((tube(a, b, 2.6, 2.6, t) for a, b in bands), []))
    small = parts.Parts()
    parts.speed(small, spec)
    out.broken("lleg", "spd", small.of["lleg", "spd", (parts.SCRAP,)])


SPEC = dict(
    guns=[dict(at=(11.9, 20.8, -16.2), r=2.5, piece="nanogun")],
    pads=[dict(at=(11.6, 33.9, .1), size=(7.7, 9.8), piece="luparm"), dict(at=(-11.6, 33.9, .1), size=(7.7, 9.8), piece="ruparm")],
    back=dict(half=7.2, low=24, high=36.8, z=10.6, piece="torso"),
    leg=dict(at=(4.6, 8.5, .5), piece="lleg"),
    mat=("camoe01", "camoe01", "camoe02", "camoe02"),
    size_of_parts=1.2,
    makers={"spd": speed},
    moves=[
        {"torso": (0, 35, 0), "nanogun": -12},                                      # aiming to its left
        {"torso": (0, -40, 0), "nanogun": 18, "luparm": 8},
        {"lthigh": -30, "lleg": 14, "rthigh": 26, "rleg": 16, "luparm": 20, "ruparm": -20},   # walking
        {"lthigh": 26, "lleg": 16, "rthigh": -30, "rleg": 14, "luparm": -20, "ruparm": 20},
    ],
)


_plain = []


def posed(on):
    """The original picture's pale muzzle on the left gun, whose own is a flat orange. `adjust` puts it on just before the unit is drawn, and `scene` takes it off after."""
    serve = sprites.serve
    if _plain:
        serve.model = _plain.pop()
    if not on:
        return
    _plain.append(serve.model)
    model = serve.model

    def pieces(blob):
        got = model(blob)
        for p in got:
            if p["name"] == "nanogun":
                p["f"] = [dict(f, t="decoy muzzle") if not f["t"] and f["c"] == 211 else f for f in p["f"]]
        return got
    serve.model = pieces


def scene(unit, size):
    """The original's horizon, and its ground sown again. In the button the big gun reaches nearly to the left edge, so the rows beside it are
    taken from the right."""
    import make_files as m
    posed(False)
    small = size == m.SMALL
    p = np.array(unit.button() if small else m.pcx(f"unitpics/{unit.name}.pcx").convert("RGB")).astype(float)
    full, far, r = p.shape[0], 1 if small else 13, np.random.default_rng(4)
    edge = round(far * size / full)
    o = np.zeros((size, size, 3))
    o[:edge] = np.array(Image.fromarray(p[:far].astype(np.uint8)).resize((size, edge), Image.LANCZOS))
    for y in range(edge, size):
        x = 0
        while x < size:
            w = min(int(r.integers(2, 6)), size - x)
            row = min(full - 2, max(far, round(y * full / size) + int(r.integers(-1, 2))))
            c0, c1 = (1, 20) if not small else (1, 12) if row < 19 else (55, 63) if row < 36 else (1, 16)
            at = int(r.integers(c0, c1 - w))
            o[y, x:x + w] = p[row, at:at + w]
            x += w
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))


def orange():
    """A texture for the pictures only: the yellow tank's own, a few steps on in the palette, as the original picture has it."""
    data, frames = sprites.lib.tex["glow"]
    w, h, b = sprites.serve.pixels(data, frames[0])
    b = bytes({192: 195, 193: 195, 194: 196, 195: 197, 196: 198, 178: 195}.get(c, c) for c in b)
    sprites.lib.tex["decoy orange"] = struct.pack("<HHhhBBHII", w, h, 0, 0, 0, 0, 0, 0, 24) + bytes(4) + b, [0]
    return "decoy orange"


PICTURE = dict(
    yaw=2.64, el=.3, far=250,               # worked out from the corners of the original
    scale=1.34, foot=(33.4, 57.4),
    stance={"nanogun": (0, -16, 0), "biggun": (0, 7, 0), "lthigh": -8, "rthigh": -8},
    scene=scene,
    light=(88, 1.08, 92),
    paint={"glow": orange(), "decoy muzzle": "glass1", "corsea6d": "graynoise3", "corsea5d": "graynoise3", "32xlogos": "graynoise1", "colordk2": "corv1c", "armpanel3": "corut1c", "corsea5a": "corv1b", "corsea5b": "corv1b", "corsea5c": "corv1d", "camod01": "corv1c",
           "descamo2": "camod01", "descamo3": "camob2", "juncam03": "camob2", "camod02": "camod01",
           "graynoise2": "graynoise2", "graynoise3": "graynoise3"},
    large=dict(scale=.83, foot=(31.8, 47)),
    shadow=[(-4, 0), (8, -9), (20, -18), (32, -20), (34, -8), (12, 2)],
    hide=["mlasflsh", "bigflsh", "nanospray"],
)


def adjust(mods, tier):
    """The exhausts, the tank and the fins stand higher than its head."""
    posed(True)
    if tier and (tier == 5 or {"spd", "rep"} & set(mods)):
        return dict(scale=1.16, foot=(33, 57.5))
    return dict(scale=1.29) if mods else {}
