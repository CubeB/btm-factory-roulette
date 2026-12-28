"""Decoy Commander: only its left arm shoots, and that arm hangs down until it aims, so the gun parts point down with it."""
import struct

import numpy as np
from PIL import Image

import parts
import sprites
from parts import BORE, GUN, HEAT, RUST, TEAM, VENT, box, stripe, tube, wedge


def rate(out, spec):
    """A second barrel down the outside of the left forearm, its ammo box above it."""
    x, z = 17.2, -.4
    out.body("nanolath", "rate", tube((x, 20, z), (x, 11.8, z), 1.5, 1.4, GUN, 8, BORE) + wedge((14.2, 17.8, -3.4), (19.2, 25, 2.8), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .3, .9, .7, .7))
    out.band("nanolath", "rate", lambda t: wedge((14.6, 20.4, -3.75), (19.35, 22, 3.05), t, .1, .2, .1, .1))
    out.broken("nanolath", "rate", box((14.4, 20, -1.6), (16.4, 22.4, 1.2), RUST) + box((15.6, 17.4, -2.6), (18.8, 23, 2.4), (TEAM[0],) + RUST[1:], .85, .3) + box((16.6, 12, -1.4), (18.4, 18, 1), RUST, 1, .22))


def speed(out, spec):
    """Two stacks, one on the outside of each of the yellow tanks on its back, on a vent across behind them."""
    at = lambda s, k: (s * (8.6 + 1.2 * k), 25 + 15 * k, 8 + 2.4 * k)
    faces, bands = wedge((-8.8, 25, 8.4), (8.8, 27.8, 11), GUN, .4, .4, 0, .8), []
    for s in (1, -1):
        faces += tube(at(s, 0), at(s, .3), 2.4, 2.4, TEAM) + tube(at(s, .3), at(s, .7), 2.1, 2.1, GUN) + tube(at(s, .82), at(s, 1), 2.3, 2.7, GUN, 8, HEAT)
        bands.append((at(s, .7), at(s, .82)))
    out.body("torso", "spd", faces)
    out.band("torso", "spd", lambda t: sum((tube(a, b, 2.6, 2.6, t) for a, b in bands), []))
    small = parts.Parts()
    parts.speed(small, spec)
    out.broken("lleg", "spd", small.of["lleg", "spd", (parts.SCRAP,)])


SPEC = dict(
    guns=[dict(at=(12, 15.2, 0), r=2.5, piece="nanolath", way="down")],
    pads=[dict(at=(9.4, 33, 0), size=(6.2, 6.4), piece="torso"), dict(at=(-9.4, 33, 0), size=(6.2, 6.4), piece="torso")],
    back=dict(half=6.6, low=20, high=37.6, z=8, piece="torso"),
    leg=dict(at=(5, 6, 0), piece="lleg"),
    mat=("camob4", "camob4", "camob5", "camob3"),
    makers={"rate": rate, "spd": speed},
    moves=[
        {"nanolath": -42, "biggun": -62, "torso": (0, 40, 0), "luparm": -36},                        # aiming ahead of it to the left
        {"nanolath": -42, "biggun": -62, "torso": (0, -40, 0), "luparm": -70},                       # aiming up
        {"nanolath": -42, "biggun": -62, "luparm": -12, "ruparm": 11, "lthigh": 25, "rthigh": -28, "lleg": 10},  # walking
        {"nanolath": -42, "biggun": -62, "luparm": 12, "ruparm": -13, "lthigh": -28, "rthigh": 25, "rleg": 10},
    ],
)


def orange():
    """A texture for the pictures only: the yellow tanks' own, a few steps on in the palette, as the original picture has them."""
    data, frames = sprites.lib.tex["glow"]
    w, h, b = sprites.serve.pixels(data, frames[0])
    b = bytes({192: 196, 193: 196, 194: 197, 195: 197, 196: 198, 178: 198}.get(c, c) for c in b)
    sprites.lib.tex["decoy orange"] = struct.pack("<HHhhBBHII", w, h, 0, 0, 0, 0, 0, 0, 24) + bytes(4) + b, [0]
    return "decoy orange"


def scene(unit, size):
    """The original's own place. Its head stands in front of the mountains, so those are filled in from both sides of it, and the ground is
    sown again from the columns at the left edge."""
    import make_files as m
    small = size == m.SMALL
    p = np.array(unit.button() if small else m.pcx(f"unitpics/{unit.name}.pcx").convert("RGB")).astype(float)
    full, (c0, c1), far, (h0, h1) = p.shape[0], (1, 9) if small else (0, 18), 10 if small else 20, (20, 45) if small else (35, 68)
    q = p.copy()
    for x in range(h0, h1):  # each side mirrored, the one going over into the other in the middle
        k = np.clip((x - (h0 + h1) / 2) / 8 + .5, 0, 1)
        p[:far, x] = q[:far, max(2 * h0 - 1 - x, 1)] * (1 - k) + q[:far, min(2 * h1 - 1 - x, full - 2)] * k
    edge, r = round(far * size / full), np.random.default_rng(4)
    o = np.zeros((size, size, 3))
    o[:edge] = np.array(Image.fromarray(p[:far].astype(np.uint8)).resize((size, edge), Image.LANCZOS))
    for y in range(edge, size):
        x = 0
        while x < size:
            w = min(int(r.integers(2, 5)), size - x)
            row, at = min(full - 2, max(far, round(y * full / size) + int(r.integers(-1, 2)))), int(r.integers(c0, c1 - w))
            o[y, x:x + w] = p[row, at:at + w]
            x += w
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))


PICTURE = dict(
    yaw=2.55, el=.27, far=300,
    scale=1.46, foot=(29.4, 60),
    stance={"torso": 6, "head": -4, "lthigh": (-7, 0, -5), "rthigh": (-7, 0, -1), "ruparm": (5, 0, 5), "biggun": 8},
    scene=scene,
    light=(84, 1.35, 88),
    paint={"32xlogos": "graynoise1", "camob5": "camob2", "glow": orange(), "camob3": "camob1", "corve02a": "corve02b", "corve02b": "corve02c"},
    large=dict(scale=1.3, foot=(31.8, 57.4)),
    shadow=[(-2, 0), (12, -7), (22, -16), (36, -21), (38, -8), (20, 1), (8, 3)],
    hide=["rbigflash", "lfirept", "nanospray"],
)


def adjust(mods, tier):
    """The stacks, the tank and the fins stand higher than its head. The gun arm is raised a little to show the barrels on it."""
    out = dict(scale=1.4) if mods else {}
    if tier and (tier == 5 or {"spd", "rep"} & set(mods)):
        out = dict(scale=1.32, foot=(29.6, 58.5))
    if tier and "dmg" in mods:
        out["stance"] = {**PICTURE["stance"], "nanolath": -34}
    return out
