"""Jeffy: a small buggy with a turning twin gun on its rear deck. Its wheels are part of the body, and the gun swings right round just above
it, so whatever stands on the body stays lower than the barrels or out of their reach."""
import numpy as np
from PIL import Image

import parts
from parts import BORE, GUN, HEAT, NANO, RUST, TEAM, VENT, box, tube, wedge

PLATES = .8  # the fenders are smaller than a Peewee's plates

SPEC = dict(
    guns=[dict(at=(0, 12.8, 0), r=1.7, piece="gun", team=True)],
    # fenders, the near front one first: Scrap's loose plate goes there, where the picture shows it
    pads=[dict(at=(7.4, 8.2, -9.2), size=(4.9, 8), piece="base", drop=3.4), dict(at=(-7.4, 8.2, -9.2), size=(4.9, 8), piece="base", drop=3.4),
          dict(at=(-9.8, 8.5, 10.6), size=(5, 8.6), piece="base", drop=3.4), dict(at=(9.8, 8.5, 10.6), size=(5, 8.6), piece="base", drop=3.4)],
    back=dict(half=4.7, low=3, high=10.4, z=14.7, piece="base"),
    leg=dict(at=(9.9, 4, -9), piece="base"),
    mat=("camod01", "juncam03", "juncam04", "juncam04"),
)


def damage(out, spec):
    """The stock barrel over the thin twin ones. Scrap: one of them patched and bent, short enough to leave the player's colour in sight."""
    some = parts.Parts()
    parts.damage(some, spec)
    for (piece, mod, tiers), faces in some.of.items():
        if tiers != (parts.SCRAP,):
            out._add(piece, mod, tiers, faces)
    out.broken("gun", "dmg", tube((1, 12.7, 6), (1, 12.7, 2.6), 1.7, 1.6, TEAM, 6) + tube((1, 12.7, 2.6), (1, 12.7, .6), 1.9, 1.8, RUST, 6)
               + tube((1, 12.7, .8), (3.4, 13.8, -4.4), 1, .95, RUST, 6))


def rate(out, spec):
    """A slimmer barrel and an ammo box on both sides of the gun, just clear of the deck."""
    for s in (1, -1):
        X = s * 3.9
        out.body("gun", "rate", tube((X, 12.5, 6), (X, 12.5, -2.6), 1.05, .95, GUN, 8, BORE)
                 + wedge((X - 1.5, 10.9, 4.6), (X + 1.5, 14.4, 10.8), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .4, .4, .6, .6))
        out.band("gun", "rate", lambda t: wedge((X - 1.15, 14.35, 6.3), (X + 1.15, 14.8, 8.6), t) + tube((X, 12.5, .3), (X, 12.5, -.9), 1.3, 1.3, t))
    out.broken("gun", "rate", box((2.4, 11.4, 4.8), (5.4, 15.1, 9.8), (TEAM[0],) + RUST[1:], .85, -.25) + tube((4, 12.6, 5.5), (5.2, 11.7, -.4), .9, .85, RUST, 6))


def armour(out, spec):
    """The stock plates as fenders over the four wheels. Only the front ones bring Legendary's fins: the gun would hit them on the rear."""
    small = parts._shrunk(spec, PLATES)
    for pads, front in ((small["pads"][:2], True), (small["pads"][2:], False)):
        some = parts.Parts()
        parts.armour(some, {**small, "pads": pads})
        for (piece, mod, tiers), faces in some.of.items():
            if not front and (mod is None or tiers == (parts.SCRAP,)):
                continue
            for points, _ in faces:
                points *= PLATES
            out._add(piece, mod, tiers, faces)


def speed(out, spec):
    """Two fat exhausts straight out of the tail, under the gun's sweep. Scrap: a wheel patched with rusty plate."""
    out.body("base", "spd", wedge((-4.4, 4, 14.2), (4.4, 9.8, 17), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .5, .5, 0, .8))
    for s in (1, -1):
        p, q = np.array([s * 3.6, 7.4, 15.5]), np.array([s * 6.4, 8.3, 22.5])
        at = lambda n: p + (q - p) * n
        out.body("base", "spd", tube(p, at(.5), 1.7, 1.8, GUN) + tube(at(.7), q, 1.95, 2.3, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.5), at(.7), 2.2, 2.2, t))
    out.broken("base", "spd", box((9.5, .9, -10.6), (10.7, 8.6, -7.8), RUST, 1, -.05) + box((9.6, 3.2, -13.4), (11.2, 5.4, -4.8), RUST, 1, .05))


def repair(out, spec):
    """A nano tank along each flank, between the wheels."""
    for s in (1, -1):
        c = lambda z: (s * 7.6, 6.6, z)
        out.body("base", "rep", box((min(s * 4.4, s * 6.6), 4.6, -1.6), (max(s * 4.4, s * 6.6), 6.6, 2.6), GUN)
                 + tube(c(-3.9), c(-2.1), 1.7, 2.3, TEAM) + tube(c(4.9), c(3.1), 1.7, 2.3, TEAM) + tube(c(-2.1), c(3.1), 2.1, 2.1, NANO))
        out.band("base", "rep", lambda t: tube(c(-2.5), c(-1.6), 2.5, 2.5, t) + tube(c(3.5), c(2.6), 2.5, 2.5, t))


SPEC["makers"] = {"dmg": damage, "rate": rate, "arm": armour, "spd": speed, "rep": repair}

# where the car and its shadow are in the original picture of 96 pixels: from this row, the columns from and to
CAR = {32: (43, 72), 36: (42, 77), 44: (12, 85), 50: (11, 86), 60: (11, 86), 66: (11, 84), 70: (12, 74), 76: (18, 62), 81: (26, 54), 83: (0, 0)}
CROP = (.772, 6.1, 9.3)  # the button is the picture made smaller by this, and moved by so many pixels


def scene(unit, size):
    """The original's place with the car taken out: every row keeps its own ground, and the hole is sown from what lies beside it."""
    small = size == 64
    p = np.array(unit.button() if small else picture_of(unit.name)).astype(float)
    n = p.shape[0]
    full, r, o = n / size, np.random.default_rng(4), np.zeros((size, size, 3))
    for y in range(size):
        v = min(n - 2, max(1 if small else 0, round(y * full)))
        row = (v + CROP[2]) / CROP[0] if small else v
        a, b = CAR[max([k for k in CAR if k <= row], default=83)]
        if small:
            a, b = (a * CROP[0] - CROP[1], b * CROP[0] - CROP[1]) if b else (0, 0)
        a, b, x = int(a), int(np.ceil(b)), 0
        while x < size:
            w = min(int(r.integers(3, 7)), size - x)
            at = round(x * full)
            if b and at + w > a and at < b:  # from the nearer side, if there's room for it there
                left, right = a - 1 - w, n - 1 - w - b
                use_left = left >= 1 and (right < 1 or r.random() > (at - a) / (b - a))
                at = int(r.integers(1, left + 1)) if use_left else b + int(r.integers(0, max(right, 0) + 1))
            at = max(1, min(at, n - 1 - w))
            o[y, x:x + w] = p[v, at:at + w]
            x += w
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))


def picture_of(name):
    from gui import pcx
    return pcx(f"unitpics/{name}.pcx").convert("RGB")


PICTURE = dict(
    yaw=2.16, el=.63, far=44,
    scale=1.36, foot=(28.8, 37.8), large_x=2,
    scene=scene,
    shadow=((-25, 5), (-12, 19), (6, 18), (31, 5), (32, -6), (0, -10)),
    light=(80, 1.35, 82),
    hide=["flare1", "flare2"],
)


def adjust(mods, tier):
    """The exhausts reach out at the right, so the car stands a little smaller and further left."""
    return dict(scale=1.32, foot=(28.2, 37.8)) if tier and "spd" in mods else {}
