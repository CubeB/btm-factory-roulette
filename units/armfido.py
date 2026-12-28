"""Fido: a four-legged walker with one long gauss gun on a small turret over its hips."""
import copy

import numpy as np
from PIL import Image

from parts import BORE, GUN, HEAT, NANO, RUST, TEAM, VENT, box, tube, wedge

# The turret turns right round, and the back of the gun dips as it aims up: what stands on the turret stays over the body's top (20.5),
# and beside the gun, not behind it


def rate(out, spec):
    """A second, thinner gun out of an ammo box on the left of the first, short of the repair tank. Scrap: a jammed one."""
    x, y = 5, 24.2
    at = lambda z: (x, y, z)
    out.body("gauss", "rate", tube(at(-6.5), at(-11.6), 1.3, 1.25, GUN) + tube(at(-11.6), at(-14.6), 1.6, 1.65, GUN, 8, BORE)
             + wedge((2.3, 21.6, -7.6), (7.7, 27.4, -1.8), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .4, .8, .8, .4))
    out.band("gauss", "rate", lambda t: wedge((2.2, 21.5, -5.6), (7.9, 27.75, -3.6), t, .4, .8))
    out.broken("gauss", "rate", box((2.3, 21.8, -7.4), (6.6, 26, -2.2), (TEAM[0],) + RUST[1:], .85, -.2) + tube((4.6, 23.8, -7), (6.2, 22.4, -12.6), 1.2, 1.1, RUST, 6))


def speed(out, spec):
    """An engine under the back of the gun, with a stack on each side of it. Scrap: a splint on the outside of a foreleg."""
    out.body("turret", "spd", wedge((-6.4, 19.6, 7), (6.4, 22, 10.8), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .5, .5, 0, .8))
    for s in (1, -1):
        at = lambda k: (s * (5.3 + 1.3 * k), 20.8 + 9.4 * k, 8.9 + 3.6 * k)
        out.body("turret", "spd", tube(at(0), at(.66), 1.7, 1.8, GUN) + tube(at(.82), at(1), 1.95, 2.25, GUN, 8, HEAT))
        out.band("turret", "spd", lambda t: tube(at(.66), at(.82), 2.2, 2.2, t))
    out.broken("lloarm", "spd", box((10.9, 2.8, -4.4), (12.5, 10, -1.8), RUST, 1, .06) + box((10.8, 5, -5), (12.9, 6.7, .2), RUST, 1, -.1))


def repair(out, spec):
    """A nano tank along each side of the turret."""
    for s in (1, -1):
        x, y = s * 6.5, 24.1
        at = lambda z: (x, y, z)
        lo, hi = sorted((s * 3.6, s * 6.6))
        out.body("turret", "rep", wedge((lo, 20.7, 1.8), (hi, 23.4, 5), GUN) + tube(at(-1.5), at(-.4), 1.5, 2.2, TEAM) + tube(at(7), at(5.9), 1.5, 2.2, TEAM) + tube(at(-.4), at(5.9), 2.2, 2.2, NANO))
        out.band("turret", "rep", lambda t: tube(at(-.6), at(.2), 2.5, 2.5, t) + tube(at(5.3), at(6.1), 2.5, 2.5, t))


SPEC = dict(
    guns=[dict(at=(0, 24.5, -11.3), r=2, piece="gauss")],
    pads=[dict(at=(9.7, 16.6, -2.9), size=(5.6, 7.4), piece="luparm", drop=4), dict(at=(-9.7, 16.6, -2.9), size=(5.6, 7.4), piece="ruparm", drop=4)],
    mat=("camoc02", "camoc01", "camoc04", "camoc04"),
    makers=dict(rate=rate, spd=speed, rep=repair),
    moves=[{"turret": (0, 50, 0), "gauss": -15}, {"luparm": 25, "ruparm": -25, "lthigh": -20, "rthigh": 20}, {"turret": (0, 180, 0), "gauss": -20}, {"turret": (0, -90, 0), "gauss": 10}],
)


def scene(unit, size):
    """The usual ground, but in the button without the tip of the right forefoot, which reaches over the columns it's sown from."""
    u = copy.copy(unit)
    u.pose = {k: v for k, v in unit.pose.items() if k != "scene"} | dict(clear=(1, 8) if size == 64 else (1, 16))
    a = np.array(unit.button())
    a[46:51], a[51:55] = a[41:46].copy(), a[55:59].copy()
    u.button = lambda: Image.fromarray(a)
    return u.scene(size)


PICTURE = dict(
    yaw=2.38, el=.4, far=95,
    scale=1.58, foot=(28, 50),
    large=dict(scale=1.02, foot=(28, 44.5), shadow=((-9, 3), (5, 6), (24, 2), (30, -6), (22, -14), (14, -15), (3, -5))),
    stance={"gauss": 5},
    top=16, scene=scene,
    # the gun is dark in a match but pale steel in the original picture, and the forelegs are in camouflage
    paint={"metal3d": "metal3a", "metal3c": "metal3b", "armpanel2": "metal3b", "noise6c": "graynoise4", "32xlogos": "armcam2b"},
    light=(80, 1.15, 78),
    shadow=((-14, 5), (8, 10), (34, 6), (36, -14), (22, -22), (4, -8)),
    hide=["flash"],
)


def adjust(mods, tier):
    """The longer barrel, the stacks and Legendary's fins would go out of the button's frame. The large picture has room for them."""
    if not mods:
        return {}
    if "spd" in mods and tier:
        scale, foot = 1.36, (31.5 if "dmg" in mods else 29, 52)
    elif "dmg" in mods:
        scale, foot = 1.4, (32, 50.5)
    else:
        scale, foot = 1.52, (28.5, 50.5)
    return dict(scale=scale, foot=foot, large={**PICTURE["large"], "scale": PICTURE["large"]["scale"] * PICTURE["scale"] / scale})
