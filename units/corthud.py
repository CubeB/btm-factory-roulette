"""Thud: two long barrels out of pods of the player's colour, which pitch together beside a peaked body."""
import copy

import numpy as np
from PIL import Image

import parts

SPEC = dict(
    guns=[dict(at=(6.6, 20, -18), r=1.8, piece="lgun"), dict(at=(-6.6, 20, -18), r=1.8, piece="rgun")],
    # on the pods, whose tops are the player's colour
    pads=[dict(at=(7.1, 22.6, 6.8), size=(4.6, 9.5), piece="gun", drop=4, team=True), dict(at=(-7.1, 22.6, 6.8), size=(4.6, 9.5), piece="gun", drop=4, team=True)],
    back=dict(half=3.8, low=16, high=24.9, z=10.6, piece="torso"),
    leg=dict(at=(6.8, 8.5, 6.5), piece="lleg"),
    mat=("metal3b", "metal3b", "metal3c", "noise6d"),
)


def rate(out, spec):
    """The stock second barrel, a little further back, so that its box sits between the pod and the muzzle."""
    parts.rate(out, dict(spec, guns=[dict(g, at=(g["at"][0], 20, -15.5)) for g in spec["guns"]]))


SPEC["makers"] = {"rate": rate}


def scene(unit, size):
    """The ground sown again, but for the button without the tip of the left barrel, which reaches over the columns it's sown from."""
    u = copy.copy(unit)
    u.pose = {k: v for k, v in unit.pose.items() if k != "scene"}
    a = np.array(unit.button())
    a[28:33], a[33:38] = a[23:28], a[38:43]
    u.button = lambda: Image.fromarray(a)
    return u.scene(size)


STANCE = {"torso": 14, "lthigh": (0, 0, -7), "rthigh": (0, 0, 7), "lfoot": (0, 0, 7), "rfoot": (0, 0, -7)}  # it leans over its guns, legs apart

PICTURE = dict(
    yaw=2.62, el=.36, far=95,
    scale=1.58, foot=(33.4, 54.6),
    stance=STANCE, scene=scene, light=(80, 1.12, 99),
    clear=(2, 12), top=16, large_x=0,
    hide=["lfirept", "rfirept"],
)


def adjust(mods, tier):
    """The longer barrels, and what stands on its back, would go out of the frame."""
    if not mods:
        return {}
    if "dmg" in mods and tier:
        return dict(scale=1.3, foot=(35.2, 54))
    return dict(scale=1.44, foot=(33, 54.5))
