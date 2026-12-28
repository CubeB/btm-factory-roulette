"""Sumo: a squat body between two leg blocks, with a small turret on top. Its two barrels lie side by side, so the parts on them are square and go outward."""
import numpy as np
from PIL import Image

import parts
import sprites
from parts import BORE, GUN, LEGENDARY, NANO, RUST, TEAM, box, stripe, tube, wedge

_tex = sprites.tex


def tex(name, team):
    """The game's textures, and for this unit's pictures "corsumo NAME TIMES GAIN": one repeated down its height, and made paler or darker."""
    if name[:8] != "corsumo ":
        return _tex(name, team)
    _, name, times, gain = name.split()
    return np.clip(np.tile(_tex(name, team), (int(times), 1, 1)) * float(gain), 0, 255)


sprites.tex = tex

SIZE = 1.25  # of the stock parts


def across(s, a, b):
    return min(s * a, s * b), max(s * a, s * b)


def damage(out, spec):
    """Two heavy square barrels in place of the thin ones, each with a block of a muzzle brake."""
    for s, piece in ((-1, "rbarrel"), (1, "lbarrel")):
        def block(a, b, y0, y1, z0, z1, tx):
            lo, hi = across(s, a, b)
            return box((lo, y0, z0), (hi, y1, z1), tx)
        out.body(piece, "dmg", block(.15, 3.3, 23.9, 27.1, -14.4, -7.3, spec["mat"]) + block(.6, 2.7, 27.05, 27.3, -13.6, -7.9, TEAM) + block(.4, 3, 24.2, 26.8, -17.2, -15.8, GUN)
                 + block(.1, 4.1, 23.4, 27.7, -21.4, -17.2, GUN) + block(.9, 3.2, 24.4, 26.7, -21.5, -21.2, BORE))
        out.band(piece, "dmg", lambda t: block(.12, 3.7, 23.6, 27.4, -15.9, -14.2, t))
    out.broken("rbarrel", "dmg", tube((-1.7, 25.5, -8), (-1.7, 25.5, -13), 2.1, 1.9, RUST, 6) + tube((-1.7, 25.6, -12.6), (-2.2, 23, -18), 1.3, 1.2, RUST, 6))


def rate(out, spec):
    """The stock second barrel and ammo box, clear of the heavy barrels, on an arm from the gun."""
    parts.rate(out, dict(spec, guns=[dict(at=(s * 3.2, 26.7, -13.5), r=2, piece=p) for s, p in ((-1, "rgun"), (1, "lgun"))]))
    for s, p in ((-1, "rgun"), (1, "lgun")):
        lo, hi = across(s, 2, 5)
        out.body(p, "rate", box((lo, 24.8, -6.6), (hi, 26.4, -4), GUN))


def armour(out, spec):
    """The stock plates on the leg blocks' shoulders. Their fins would be in the way of the turning guns, so `crest` puts these on the turret."""
    some = parts.Parts()
    parts.armour(some, parts._shrunk(spec, SIZE))
    for (piece, mod, tiers), faces in some.of.items():
        if mod:
            for points, _ in faces:
                points *= SIZE
            out._add(piece, mod, tiers, faces)


def repair(out, spec):
    """The nano tank lies along the top of the turret, where the picture and the match both see its whole length, ahead of the exhausts."""
    y = 32.3
    out.body("turret", "rep", wedge((-2.6, 29.6, -.5), (2.6, 31.4, 7), GUN, .5, .5) + tube((0, y, -4), (0, y, -1.6), 2.1, 2.8, TEAM) + tube((0, y, 9.4), (0, y, 7.2), 2.1, 2.8, TEAM)
             + tube((0, y, -1.6), (0, y, 7.2), 2.5, 2.5, NANO))
    out.band("turret", "rep", lambda t: tube((0, y, -2), (0, y, -.6), 3, 3, t) + tube((0, y, 6.2), (0, y, 7.6), 3, 3, t))


def crest(out, spec):
    """A fin at each side of the turret, turning with it."""
    for s in (-1, 1):
        lo, hi = across(s, 4.7, 6.5)
        out.legendary("turret", wedge((lo, 25.5, 3.4), (hi, 35, 8.4), stripe(LEGENDARY), .35, .35, 2, .8, 2.6))


SPEC = dict(
    guns=[dict(at=(s * 1.3, 25.5, -11.9), r=1.1, piece=p) for s, p in ((-1, "rbarrel"), (1, "lbarrel"))],
    pads=[dict(at=(s * 11, 21, 3.8), size=(6, 9.5), piece=p, team=True) for s, p in ((-1, "rightchunk"), (1, "leftchunk"))],
    back=dict(half=4.8, low=20, high=29.6, z=9.5, piece="turret"),
    leg=dict(at=(-14, 8, -4), piece="rightchunk"),
    mat=("metal3a", "metal3b", "metal3c", "noise6d"),
    size_of_parts=SIZE,
    makers={"dmg": damage, "rate": rate, "arm": armour, "rep": repair},
    crest=crest,
    moves=[{"turret": (0, 90, 0)}, {"turret": (0, -60, 0), "lgun": (-15, 0, 0), "rgun": (-15, 0, 0)}, {"turret": (0, 180, 0)}, {"lgun": (15, 0, 0), "rgun": (15, 0, 0)}],
)

def scene(unit, size):
    """The original's plain, with patches of it from beside and below the unit laid where it stood. They are large enough to keep its slanting tufts."""
    import make_files as m
    p = np.array(m.pcx("unitpics/corsumo.pcx") if size > m.SMALL else unit.button()).astype(float)
    full, r = len(p), np.random.default_rng(7)
    rim, k = (0 if size > m.SMALL else 1), full / 96
    top = round((12 if size > m.SMALL else 2) * k)
    out = np.zeros_like(p)
    free = lambda y: (rim, round((94 if y > 90 * k else 17 if y > 74 * k else 11 if size > m.SMALL else 7) * k))  # the columns with only ground in them
    for y in range(top, full, 4):
        x = 0
        while x < full:
            a, b = free(y)
            h, w = min(4, full - y), min(int(r.integers(5, 10)), full - x, b - a)
            row = min(max(top, y + int(r.integers(-1, 2))), full - rim - h)
            a, b = free(row)
            at = int(r.integers(a, max(b - w, a) + 1))
            out[y:y + h, x:x + w] = p[row:row + h, at:at + w]
            x += w
    out[:top] = p[:top]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).resize((size, size), Image.NEAREST if size == full else Image.BICUBIC)


PICTURE = dict(
    yaw=3.82, el=.52, far=95,
    scale=1.2, foot=(32, 41.9),
    stance={"turret": (0, 32, 0)},
    scene=scene,
    large=dict(scale=1.06, foot=(35, 43)),
    light=(84, 1.25, 66),
    paint={"armv01b": "corsumo corsea5a 3 .82", "armv01a": "corsumo corsea5c 3 1.15", "corcl08": "noise3b", "corcl09": "noise3c", "corut1b": "noise3c", "noise2b": "corsumo corve02c 1 .8",
           "metal3c": "graynoise4", "graynoise1": "graynoise3", "graynoise2": "graynoise2", "graynoise3": "graynoise4", "32xlogos": "graynoise3", "solgradb": "graynoise3", "32xgouraud": "graynoise4",
           "colorslt": "graynoise4"},
    shadow=((-12, 11), (4, 13), (20, 10), (31, 0), (29, -29), (14, -30), (0, -12)),
    hide=["lflare", "rflare"],
)


def adjust(mods, tier):
    """Smaller and lower with parts that stand up, and moved over for the long barrels."""
    if not mods or not tier:
        return {}
    up, long = tier == 5 or {"spd", "rep"} & set(mods), "dmg" in mods
    out = dict(scale=1.08 if tier == 5 else 1.12 if up else 1.16, foot=(30.5 if long else 32.5, 45.5 if up else 43))
    return dict(out, large=dict(scale=1.06, foot=(32 if long else 34, 45.5 if up else 43)))
