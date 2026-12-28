"""Morty: one long mortar on its left, in a housing of the player's colour that tips beside a block of a body."""
import numpy as np
from PIL import Image, ImageDraw

import parts
from gui import pcx
from parts import BORE, GUN, RUST, TEAM, VENT, box, tube, wedge


def rate(out, spec):
    """A second, shorter mortar on the outside of the housing, with its ammo box behind."""
    x, y = 14.6, 24.6
    out.body("support", "rate", tube((x, y, -4), (x, y, -20), 1.75, 1.6, GUN, 8, BORE)
             + wedge((11.4, 21.4, -5), (17.2, 28.2, 5.6), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .2, .8, 1.2, .8))
    out.band("support", "rate", lambda t: wedge((12, 28.1, -1.6), (16, 28.7, 1.6), t) + tube((x, y, -13), (x, y, -14.6), 2.15, 2.15, t))
    out.broken("support", "rate", box((11.3, 23, -4), (15.6, 30.4, 3), (TEAM[0],) + RUST[1:], .85, -.25) + box((12.4, 18.6, -8.5), (14.8, 24, -2.5), RUST, 1, .2))


def armour(out, spec):
    """The stock plates on its right shoulder and on the housing, and one on the chest, which is what it shows the enemy."""
    parts.armour(out, spec)
    out.body("torso", "arm", wedge((-4.9, 18.4, -8), (4.7, 26.2, -4.6), spec["mat"], .8, .8, .5, 0))
    out.band("torso", "arm", lambda t: wedge((-4.5, 21.6, -8.3), (4.3, 23.2, -5), t, .1, .1))
    out.broken("torso", "arm", box((-4.6, 19, -7.7), (3.4, 24.6, -5), RUST, .94, .2))


SPEC = dict(
    guns=[dict(at=(8.6, 24.8, -26.3), r=2.1, piece="barrel")],
    pads=[dict(at=(-7.9, 28, -.6), size=(5.4, 7), piece="shoulder"), dict(at=(8.7, 27.8, 2.6), size=(5, 9), piece="support", team=True, drop=0)],
    back=dict(half=5, low=18, high=33.8, z=10.4, piece="torso"),
    leg=dict(at=(3.2, 6.5, 0), piece="leg2"),
    mat=("metal3b", "metal3b", "metal3c", "noise6d"),
    makers={"rate": rate, "arm": armour},
    moves=[{"support": -45}, {"torso": (0, 60, 0), "support": -30}, {"thigh1": 35, "leg1": -25, "thigh2": -30, "leg2": -15}],
)

STANCE = {"thigh1": 32, "leg1": 22, "foot1": -40, "thigh2": -6, "leg2": 6, "support": 7, "shoulder": -8, "forearm": -38}  # in mid step


def scene(unit, size):
    """The game's own ground, with other pieces of it laid over the unit and its shadow, which reach nearly from side to side."""
    a = np.array((pcx("unitpics/cormort.pcx") if size > 64 else unit.button()).convert("RGB")).astype(float)
    k = a.shape[0] / 96
    hole = Image.new("L", a.shape[1::-1])
    ImageDraw.Draw(hole).polygon([(x * k, y * k) for x, y in HOLE], fill=255)
    hole, r, w = np.array(hole) > 0, np.random.default_rng(7), round(9 * k)
    edge, n = max(2, round(2 * k)), len(a)
    good = [(y, x) for y in range(edge, n - w - edge) for x in range(edge, n - w - edge) if not hole[y:y + w, x:x + w].any()]
    out, step = a.copy(), max(3, round(5 * k))
    for y in range(edge, n - w - edge + step, step):
        for x in range(edge, n - w - edge + step, step):
            y0, x0 = min(y, n - w - edge), min(x, n - w - edge)
            here = hole[y0:y0 + w, x0:x0 + w]
            if here.any():
                near = [g for g in good if abs(g[0] - y0) <= 7 * k]
                v, u = near[r.integers(len(near))]
                out[y0:y0 + w, x0:x0 + w][here] = a[v:v + w, u:u + w][here]
    return Image.fromarray(out.astype(np.uint8)).resize((size, size), Image.LANCZOS)


# the unit and its shadow in the original, of 96
HOLE = [(14, 8), (38, 3), (52, 8), (52, 14), (70, 20), (90, 16), (96, 16), (96, 45), (91, 50), (91, 64), (76, 66), (66, 74), (57, 91), (42, 91), (42, 82), (27, 82), (17, 52)]

PICTURE = dict(
    yaw=3.49, el=.58, far=95,
    scale=1.35, foot=(26.8, 57.6), large_x=0,
    stance=STANCE, scene=scene, hide=["flare"],
    paint={"32xlogos": "camob1", "metal1b": "metal1b", "metal1a": "metal1a"},
    shadow=[(-2, 1), (2, -20), (14, -38), (20, -45), (34, -46), (34, -30), (22, -28), (12, -10), (4, 1)],
    light=(84, 1.32, 86),
)


def adjust(mods, tier):
    """Room for what stands on its back, and with the longer barrel it looks more our way, so that the muzzle stays in the frame."""
    if not mods:
        return {}
    if "dmg" in mods:
        return dict(scale=1.18, foot=(25.6, 57), yaw=3.42)
    return dict(scale=1.24, foot=(26.4 if "rate" in mods else 27.4, 57.5))
