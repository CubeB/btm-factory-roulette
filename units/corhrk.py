"""Dominator: a broad pod with a missile in each side of it, on two legs, with the head between them.

Only the pod tips to aim, about its hinge at (23, 10), until the missiles point straight up. Its top then faces back and its underside
ahead, so every part is on the pod, and what stands behind it stays short of the ground."""
import copy

import parts
import sprites
from gui import pcx
from parts import BORE, GUN, LEGENDARY, RUST, TEAM, VENT, box, stripe, tube, wedge

POD = "launcher"
CAMO = ("corcam1a", "corcam2b", "corcam2b", "graynoise4")
STEEL = ("graynoise2", "graynoise3", "graynoise4", "noise6d")


def across(s, a, b):
    """The low and the high x of what goes from a to b on one side."""
    return min(s * a, s * b), max(s * a, s * b)


def rate(out, spec):
    """A thinner launch tube on the outside of the pod, out of a magazine. Both stay below the slope in the player's colour."""
    for s in (1, -1):
        lo, hi = across(s, 12.6, 17.4)
        x = s * 15.1
        l, r = (.2, 1) if s > 0 else (1, .2)
        out.body(POD, "rate", tube((x, 22.6, -5), (x, 22.6, -13.4), 1.75, 1.75, GUN, 8, BORE)
                 + wedge((lo, 19.2, -6.2), (hi, 26, 4.4), (TEAM[0], VENT[1], TEAM[2], VENT[3]), l, r, .8, .8))
        out.band(POD, "rate", lambda t: wedge((lo + .8, 25.9, -2.6), (hi - .8, 26.5, .6), t))
    out.broken(POD, "rate", box((13, 18.2, -6), (16.6, 25, 1.6), (TEAM[0],) + RUST[1:], .85, .3) + box((13.4, 13.6, -4.6), (15.6, 19.4, -1.6), RUST, 1, -.25))


def armour(out, spec):
    """A thick plate on both halves of the pod's roof and one on both its flanks, with the slope in the player's colour bare between them."""
    for s in (1, -1):
        lo, hi = across(s, 2.9, 11.2)
        out.body(POD, "arm", wedge((lo, 28.2, -9.4), (hi, 31, 9), CAMO, 1, 1, 1.8, 1.4) + wedge((lo + 1.7, 30.9, -6.4), (hi - 1.7, 31.2, 6.4), TEAM)
                 + wedge((across(s, 12.8, 14.6)[0], 19.6, -4.6), (across(s, 12.8, 14.6)[1], 26.3, 12.8), CAMO, 0 if s > 0 else .9, .9 if s > 0 else 0, 1.2, 1.2))
        out.band(POD, "arm", lambda t: wedge((lo + 3.15, 30.9, -7), (hi - 3.15, 31.5, 7), t))
        out.legendary(POD, wedge((s * 6 - 1, 28, -9.2), (s * 6 + 1, 34.6, -2.2), stripe(LEGENDARY), .4, .4, 2.2, .8, 2.4))
    out.broken(POD, "arm", box((2.6, 29, -7), (11, 30.4, 7.4), RUST, .92, -.16) + box((4, 30.2, -4), (9, 31.1, 1), TEAM, 1, -.16))


SPEC = dict(
    guns=[dict(at=(8.9, 23.5, -9.8), r=2.9, piece=POD), dict(at=(-8.9, 23.5, -9.8), r=2.9, piece=POD)],
    pads=[],
    back=dict(half=7, low=19, high=29, z=15, piece=POD),
    leg=dict(at=(8, 6.6, 6.6), piece="leg2"),
    mat=STEEL,
    makers={"rate": rate, "arm": armour},
    size_of_parts=1.25,
    moves=[
        {"launcher": -90},                                                            # firing
        {"launcher": -45, "head": (0, 60, 0)},                                        # turning and tipping up
        {"thigh1": 12, "thigh2": -45, "leg2": -19, "foot2": 65, "leg1": 5, "foot1": -5},  # walking
        {"thigh2": 20, "thigh1": -31, "leg1": -9, "foot1": 40, "leg2": -6, "foot2": 12, "launcher": -90, "head": (0, 180, 0)},
    ],
)


# ---- the pictures: the missiles look out of the pod, and the side away from the light is all but black

DIM = {"corve02c": .6, "graynoise5": .8, "graynoise4": .6, "metal3c": .5}
now = {}


def posed(on, out=0):
    """The original picture's paint and missiles. `adjust` puts them on just before the unit is drawn, and `scene` takes them off after."""
    serve = sprites.serve
    if now:
        serve.model, sprites.tex = now.pop("model"), now.pop("tex")
    if not on:
        return
    model, tex = now["model"], now["tex"] = serve.model, sprites.tex

    def pieces(blob):
        got = model(blob)
        for p in got:
            if p["name"] in ("missile1", "missile2"):
                p["at"] = [a + b for a, b in zip(p["at"], (0, 0, -out))]
        return got
    serve.model = pieces
    sprites.tex = lambda name, team: tex(name[4:], team) * DIM[name[4:]] if name[:4] == "dim " else tex(name, team)


def scene(unit, size):
    """The ground of the large picture for both: the button, a part of the same picture, has no column clear of the unit."""
    posed(False)
    u = copy.copy(unit)
    u.pose = {k: v for k, v in unit.pose.items() if k != "scene"}
    if size == 64:
        ground = pcx("unitpics/corhrk.pcx").convert("RGB").crop((0, 6, 64, 70))
        u.button, u.pose["clear"] = lambda: ground, (1.5, 8.5)
    return u.scene(size)


PICTURE = dict(
    yaw=2.4, el=.45, far=95,
    scale=1.42, foot=(28.6, 53),
    large=dict(scale=1.35, foot=(28.4, 51.8)),
    paint={"corve02c": "dim corve02c", "graynoise5": "dim graynoise5", "colordk2": "dim graynoise4", "metal3c": "dim metal3c",
           "corcom3a": "corcam2a"},
    clear=(1, 6), top=6, top_small=1, scene=scene,
    light=(80, 1.4, 98),
    shadow=((-8, 2), (8, -4), (24, -24), (35, -26), (38, -12), (14, 7)),
)


def adjust(mods, tier):
    """Puts the missiles out, further in the longer tubes, and draws it smaller with parts on."""
    longer = tier >= 2 and "dmg" in mods
    posed(True, 10.5 if longer else 4.4)
    if not mods or tier == 1:
        return {}
    k, foot = (1.36, (28.5, 53.5)) if not tier else (1.22, (32.5, 54)) if longer else (1.27, (31, 54)) if tier == 5 else (1.3, (31.4, 54)) if "rate" in mods else (1.34, (29.5, 54))
    return dict(scale=k, foot=foot, large=dict(scale=1.35 * k / 1.42, foot=(foot[0] - .5, foot[1] - 1.2)))
