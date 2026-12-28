"""Warrior: a laser cannon on its right arm, an EMG on its left, and pods of the player's colour for shoulders."""
import numpy as np
from PIL import Image, ImageDraw

import parts


def rate(out, spec):
    """The stock second barrels. Scrap's jammed feed has a lug that holds it to the EMG."""
    parts.rate(out, spec)
    out.broken("lemg", "rate", parts.box((10.8, 13.2, -13.6), (13.4, 14.8, -11.6), parts.RUST))


def crest(out, spec):
    """A foot under each of Legendary's fins, so that they stand on the unit when it has no plates."""
    for p in spec["pads"]:
        (x, y, z), low = p["at"], 1.4
        out.legendary(p["piece"], parts.wedge((x - .9, y - low, z - 1.2), (x + .9, y + 1.75, z + 3.4), parts.stripe(parts.LEGENDARY), 0, 0, 0, -.6))

SPEC = dict(
    guns=[dict(at=(10, 14, -14.2), r=1.9, piece="lemg"), dict(at=(-10, 14, -13), r=1.8, piece="rgun")],
    pads=[dict(at=(9.9, 25.2, 1.5), size=(4.4, 11), piece="luparm", team=True), dict(at=(-9.9, 25.2, 1.5), size=(4.4, 11), piece="ruparm", team=True)],
    back=dict(half=4.8, low=20, high=30, z=8.6, piece="torso"),  # the pack behind the head
    leg=dict(at=(5, 7, 0), piece="lleg"),
    mat=("arctcam1", "arctcam2", "arctcam3", "arctcam4"),
    makers={"rate": rate},
    crest=crest,
)

# what the unit and its shadow cover in the original picture, in its 96 columns and rows
UNIT = [(35, -1), (60, -1), (62, 8), (79, 14), (80, 32), (96, 32), (96, 73), (76, 75), (72, 86), (62, 92), (50, 92), (44, 88), (34, 90), (25, 88), (26, 60), (9, 61), (9, 48),
        (22, 46), (17, 36), (18, 16), (35, 14)]


def scene(unit, size):
    """The original's hillside with the Warrior taken out: each row filled from what is left of it at both sides, the nearer the likelier."""
    import make_files as m
    p = np.array((m.pcx(f"unitpics/{unit.name}.pcx") if size > m.SMALL else unit.button()).convert("RGB"))
    n, r = p.shape[0], np.random.default_rng(4)
    k = n / 96
    hole = Image.new("L", (n, n))
    ImageDraw.Draw(hole).polygon([(x * k, y * k) for x, y in UNIT], fill=255)
    hole, o = np.array(hole) > 0, p.copy()
    for y in range(n):
        xs = np.flatnonzero(hole[y])
        if not len(xs):
            continue
        x, end = xs[0], xs[-1] + 1
        first, last = x, end
        while x < end:
            w = min(int(r.integers(2, 6)), end - x)
            right = n - 2 - last > 8 * k and r.random() < (x - first) / (last - first)
            row = int(np.clip(y + r.integers(-1, 2), 2, n - 3))
            a, b = (last, n - 2) if right else (2, first)
            some = [c for c in range(a, b - w) if not hole[row, c:c + w].any()]
            if not some:
                row, some = y, list(range(a, max(a + 1, b - w)))
            c = int(r.choice(some))
            o[y, x:x + w] = p[row, c:c + w]
            x += w
    return Image.fromarray(o).resize((size, size), Image.LANCZOS)


PICTURE = dict(
    yaw=2.8, el=.5, far=95,
    scale=1.4, foot=(34.5, 52), large_x=-1,
    stance={"larm": 0},
    scene=scene,
    light=(95, 1.1, 88),
    hide=["emgflare", "gunflare"],
)


def adjust(mods, tier):
    """Smaller with parts on: the exhausts, the tank and Legendary's fins stand over the head, and the barrels reach out to the sides."""
    if not tier:
        return {}
    if tier == 5 or {"spd", "rep"} & set(mods):
        return dict(scale=1.28, foot=(34.5, 53))
    return dict(scale=1.36, foot=(34.5, 52)) if {"dmg", "rate", "arm"} & set(mods) else {}
