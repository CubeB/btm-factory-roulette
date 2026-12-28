"""Leveler: a low riot tank of two long pontoons, with one square gun on a turret at its back."""
import numpy as np
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, stripe, tube, wedge

STEEL = ("metal3b", "metal3c", "metal3c", "metal3d")
CAMO = ("corcam4b", "corcam4b", "corve02c", "corcam4d")
SKIRT = ("corcam5c", "corve02c", "corve02c", "corcam4d")
# The turret and the gun swing over the pontoons, whose tops are at 6: what stands on the hull stays under the gun, at 6.7


def damage(out, spec):
    """A thick sleeve over the gun and a large muzzle brake. Scrap: a patched stub."""
    y, at = 8.95, lambda z, y=8.95: (0, y, z)
    out.body("barrel", "dmg", tube(at(-6.5), at(-14.6), 2.2, 2.35, STEEL) + tube(at(-16.2), at(-18), 1.7, 1.7, GUN) + tube(at(-18), at(-23), 2.35, 2.5, GUN, 8, BORE))
    out.band("barrel", "dmg", lambda t: tube(at(-14.6), at(-16.2), 2.5, 2.5, t))
    out.broken("barrel", "dmg", tube(at(-9.5), at(-15), 2.35, 2.2, RUST, 6) + tube(at(-14.6), at(-20, 7.9), 1.5, 1.35, RUST, 6))


def rate(out, spec):
    """A second, thinner gun out of an ammo box on the left of the first."""
    x, y = 4.7, 9.1
    out.body("sleeve", "rate", tube((x, y, -4), (x, y, -12), 1.15, 1.1, GUN) + tube((x, y, -12), (x, y, -15), 1.5, 1.5, GUN, 8, BORE)
             + wedge((2.1, 7, -6), (7.4, 12.4, .1), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .4, .8, .8, .4))
    out.band("sleeve", "rate", lambda t: wedge((2, 6.9, -4.1), (7.55, 12.65, -1.9), t, .4, .8))
    out.broken("sleeve", "rate", box((2.3, 7.2, -5.4), (6.4, 11.2, -.2), (TEAM[0],) + RUST[1:], .85, -.2) + tube((4.6, 9, -5), (6, 7.6, -11), 1.1, 1, RUST, 6))


def armour(out, spec):
    """A sloped casing over each wing of the turret, and a nose and a skirt on each pontoon."""
    for s in (1, -1):
        X = lambda a, b: sorted((s * a, s * b))
        out_ = lambda lo, hi, tx, inner, outer, *more: wedge(*zip(X(lo[0], hi[0]), (lo[1], hi[1]), (lo[2], hi[2])), tx, *((inner, outer) if s > 0 else (outer, inner)), *more)
        out.body("turret", "arm", out_((4, 6.8, .6), (13.6, 11.6, 10.8), (TEAM[0], CAMO[1], TEAM[2], CAMO[3]), .2, 4.4, 2, 1.6))
        out.band("turret", "arm", lambda t: out_((4.3, 11.5, 4.4), (9.2, 11.95, 6.6), t, .1, .1))
        out.body("base", "arm", out_((5.9, 2, -17.4), (14.7, 6.6, -5.5), CAMO, .3, .8, 6, .6) + out_((13.6, 1.2, -5.7), (15.6, 6.3, 12.5), SKIRT, 0, .9, .6, 1.4))
        out.band("base", "arm", lambda t: out_((5.75, 2, -9.9), (14.85, 6.8, -7.7), t, .3, .8))
        out.legendary("turret", out_((10.9, 8, 4), (12.1, 15.4, 8.6), stripe(LEGENDARY), .3, .3, 2, .6, 2.4))
    out.broken("base", "arm", box((6, 5, -13), (14.8, 6.3, -5.6), RUST, .92, -.04) + box((8, 5.8, -10.5), (12, 6.5, -7.5), RUST, 1, -.04))


def speed(out, spec):
    """An engine on each flank of the turret behind its wings, with an exhaust. Scrap: a splint on a pontoon."""
    for s in (1, -1):
        p, q = np.array([s * 4.6, 10, 11.5]), np.array([s * 6.6, 18.6, 17.5])
        at = lambda n: p + (q - p) * n
        lo, hi = sorted((s * 2.6, s * 6.8))
        out.body("turret", "spd", wedge((lo, 7.6, 10.4), (hi, 13, 15.4), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .4, .4, .6, .4)
                 + tube(at(.2), at(.64), 1.75, 1.8, GUN) + tube(at(.78), q, 1.95, 2.2, GUN, 8, HEAT))
        out.band("turret", "spd", lambda t: tube(at(.64), at(.78), 2.2, 2.2, t))
    out.broken("base", "spd", box((12.8, 1.4, -4), (15.4, 6.6, -.6), RUST, 1, .12) + box((12.9, 2.6, -8), (15, 4.6, 3), RUST, 1, .05))


def repair(out, spec):
    """A nano tank across the top of the turret."""
    y, z, l = 17, 11, 5
    out.body("turret", "rep", wedge((-2.3, 14.4, z - 2.2), (2.3, y - .8, z + 2.2), TEAM, .3, .3, .4, .4) + tube((-l, y, z), (-l * .55, y, z), 1.7, 2.25, TEAM)
             + tube((l, y, z), (l * .55, y, z), 1.7, 2.25, TEAM) + tube((-l * .55, y, z), (l * .55, y, z), 2, 2, NANO))
    out.band("turret", "rep", lambda t: tube((l * .43, y, z), (l * .62, y, z), 2.4, 2.4, t) + tube((-l * .43, y, z), (-l * .62, y, z), 2.4, 2.4, t))


SPEC = dict(
    guns=[dict(at=(0, 8.7, -15.2), r=1.5, piece="barrel")],
    mat=STEEL,
    makers=dict(dmg=damage, rate=rate, arm=armour, spd=speed, rep=repair),
)


# the original picture has dark wings, a brighter gun, and no blue or green under the hull
PAINT = {"32xgouraud": "graynoise4", "metal3b": "metal3a", "corsea4b": "noise3d", "corv03b": "corve01c", "corv03c": "corve01d"}
usual = {}


def paint(on):
    """Puts the original picture's paint on the unit. `adjust` does it just before the unit is drawn, and `scene` takes it off after."""
    import sprites
    from make_files import GREY
    if on and not usual:
        for t in PAINT.values():
            if t[:4] == "tan ":
                data, frames = sprites.lib.tex[t[4:]]
                sprites.lib.tex[t] = data, frames[9:]
        usual.update({t: GREY.get(t) for t in PAINT})
        GREY.update(PAINT)
    elif not on and usual:
        for t, was in usual.items():
            GREY.pop(t) if was is None else GREY.update({t: was})
        usual.clear()


def field(unit, size):
    """The meadow with no tank. The tank fills the picture from side to side, so the rows with its left pontoon in them are sown from
    the clean ground above and below, more of the lower the further down they are."""
    paint(False)
    from gui import pcx
    from PIL import Image
    p = np.array(unit.button() if size == 64 else pcx(f"unitpics/{unit.name}.pcx").convert("RGB")).astype(float)
    n, r, o = p.shape[0], np.random.default_rng(4), np.zeros((size, size, 3))
    k, step = n / 96, n / size
    top, above, below, wide = round(21 * k), round(41 * k), round(70 * k), round(26 * k)
    edge = round(top / step)
    o[:edge] = np.array(Image.fromarray(p[:top].astype(np.uint8)).resize((size, edge), Image.LANCZOS))
    for y in range(edge, size):
        x, here = 0, y * step
        while x < size:
            w = min(int(r.integers(3, 7)), size - x)
            row = int(here) + int(r.integers(-1, 2))
            if above < here < below:
                row = int(r.integers(below, below + 3)) if r.random() < (here - above) / (below - above) else int(r.integers(above - 2, above + 1))
            at = int(r.integers(1, wide - w))
            o[y, x:x + w] = p[min(n - 3, max(top, row)), at:at + w]
            x += w
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))


PICTURE = dict(
    yaw=2.482, el=.487, far=47.7,
    scale=1.473, foot=(33.6, 39.3), large_x=0,
    scene=field, light=(80, 1.2, 68),
    shadow=((-30, 3), (-14, 5), (6, 17), (14, 14), (32, -8), (24, -15), (0, -12)),
    hide=["flash"],
)


def adjust(mods, tier):
    """The longer gun, the plates and the exhausts would go out of the frame."""
    paint(True)
    if not tier:
        return {}
    mods = set(mods)
    if "arm" in mods:
        return dict(scale=1.26, foot=(37, 38)) if "dmg" in mods else dict(scale=1.32, foot=(35.3, 38.7))
    if "dmg" in mods:
        return dict(scale=1.3, foot=(37.5, 38.5))
    return {}
