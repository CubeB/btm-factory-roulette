"""Lurker: a submarine in one piece, with a torpedo pod on each side. Nothing stands on a leg or a turret, so it has makers of its own."""
import numpy as np

import parts
from parts import BORE, GUN, HEAT, NANO, TEAM, VENT, box, solid, tube, wedge

DECK, POD, RIDGE = 9., 11.5, 14.1            # the tops of the hull, the pods and the cabin with the ridge behind it
RUST = ("paint1-100-20-0", "rust1", "rust2", "rust3")  # a redder top than the others' rust, which goes pink in the blue light of the picture
SKIN = ("plate1b", "corv07c", "corv07c", "plate1c")


def slab(s, corners, way, thick, tx, draw=.9):
    """A plate on a sloping side of a pod: four corners (x outward, y, z) on the slope, and its top `thick` further out along `way`."""
    low, n = np.array(corners, float), np.array(way, float)
    c = low.mean(0)
    top = c + (low - c) * draw + n / np.linalg.norm(n) * thick
    return solid(np.concatenate([low, top]) * (s, 1, 1), parts._BOX, tx)


def damage(out, spec):
    """A big torpedo tube through the front of each pod. Scrap: a bent, patched one."""
    for s in (1, -1):
        x, y = s * 12.4, 3.7
        at = lambda z: (x, y, z)
        out.body("base", "dmg", tube(at(-17), at(-23.6), 3.1, 3.1, GUN) + tube(at(-24.9), at(-27.8), 3.3, 3.7, GUN, 8, BORE))
        out.band("base", "dmg", lambda t: tube(at(-23.6), at(-24.9), 3.75, 3.75, t))
    out.broken("base", "dmg", tube((12.4, 3.9, -17), (12.4, 3.9, -23.6), 3.2, 2.9, RUST, 6) + tube((12.4, 3.9, -23.4), (13.8, 1.6, -28), 2.3, 2.1, RUST, 6))


def rate(out, spec):
    """A second, twin launcher on top of each pod, with its magazine. Scrap: one knocked askew."""
    for s in (1, -1):
        x = s * 10.4
        out.body("base", "rate", wedge((x - 2.9, POD - .2, -11.5), (x + 2.9, POD + 3.9, -4.6), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .5, .5, .8, 1)
                 + sum((tube((x + d, POD + 1.8, -11.2), (x + d, POD + 1.8, -20.5), 1.35, 1.35, GUN, 6, BORE) for d in (-1.45, 1.45)), []))
        out.band("base", "rate", lambda t: wedge((x - 3, POD + .1, -17.6), (x + 3, POD + 3.5, -16), t, .3, .3))
    out.broken("base", "rate", box((7.8, POD - .4, -11.5), (13, POD + 3, -5), (TEAM[0],) + RUST[1:], .85, -.2) + tube((10, POD + 1.2, -11), (12.4, POD - .2, -20), 1.4, 1.3, RUST, 6))


def armour(out, spec):
    """Plates over each pod's sloping front and side. Scrap: a loose sheet."""
    front = [(8, 11.3, -17.3), (13.3, 11.3, -14), (17.3, 6.9, -16.2), (8, 6.9, -21.8)]
    flank = [(13.6, 11.2, -13.6), (13.6, 11.2, -7.4), (17.8, 6, -4.8), (17.8, 6, -16)]
    skirt = [(17.8, 6.6, -16), (17.8, 6.6, -5), (19, 1, -4.4), (19, 1, -16.6)]
    for s in (1, -1):
        out.body("base", "arm", slab(s, front, (.35, .66, -.66), 1.7, SKIN) + slab(s, flank, (.76, .64, 0), 2, SKIN) + slab(s, skirt, (.97, .24, 0), 2, SKIN))
        out.band("base", "arm", lambda t: slab(s, [(13.9, 11.4, -12), (13.9, 11.4, -9.6), (17.8, 6.6, -9.2), (17.8, 6.6, -12.4)], (.76, .64, 0), 2.5, t))
    out.broken("base", "arm", slab(1, [(12, 12.6, -15), (12.5, 13, -7), (19, 7.4, -4), (18.6, 6.2, -16)], (.76, .64, 0), 1.2, RUST) + slab(1, [(13, 13.2, -13), (13.2, 13.2, -9), (16.6, 10.2, -8), (16.4, 10, -13)], (.76, .64, 0), 1.2, RUST))


def speed(out, spec):
    """A water jet along each side of the ridge, its nozzle over the stern. Scrap: a bent, rusty one."""
    for s in (1, -1):
        p, q = np.array([s * 5.6, DECK + 2.3, 8]), np.array([s * 6.8, DECK + 4.4, 29])
        at = lambda k: p + (q - p) * k
        out.body("base", "spd", tube(p, at(.36), 1.7, 2.1, TEAM) + tube(at(.36), at(.68), 2.1, 2.2, GUN) + tube(at(.8), q, 2.4, 2.9, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.68), at(.8), 2.75, 2.75, t))
    out.broken("base", "spd", tube((5, DECK + 1.9, 7), (5, DECK + 2.4, 13), 1.9, 1.9, TEAM, 6) + tube((5, DECK + 2.4, 13), (5, DECK + 3.4, 18.6), 1.8, 1.8, RUST, 6)
               + tube((5, DECK + 3.2, 18), (5.6, DECK + 8.4, 22), 1.8, 1.6, RUST, 6))


def repair(out, spec):
    """A nano tank across the ridge, behind the cabin."""
    y, z = RIDGE + 2.6, 10.4
    out.body("base", "rep", wedge((-2.6, RIDGE - .3, z - 2), (2.6, RIDGE + 1.2, z + 2), GUN) + tube((-3.8, y, z), (-6.6, y, z), 2.8, 2, TEAM) + tube((3.8, y, z), (6.6, y, z), 2.8, 2, TEAM)
             + tube((-3.8, y, z), (3.8, y, z), 2.5, 2.5, NANO))
    out.band("base", "rep", lambda t: tube((2.8, y, z), (4.1, y, z), 3.05, 3.05, t) + tube((-4.1, y, z), (-2.8, y, z), 3.05, 3.05, t))


def crest(out, spec):
    """Legendary's gold sail on the cabin."""
    out.legendary("base", wedge((-.9, RIDGE - .3, -4.6), (.9, RIDGE + 7, 3), parts.stripe(parts.LEGENDARY), .35, .35, 2.4, .8, 2.6))


SPEC = dict(
    mat=SKIN,
    makers={"dmg": damage, "rate": rate, "arm": armour, "spd": speed, "rep": repair},
    crest=crest,
)


def sea(unit, size):
    """The original's sea with the submarine cleaned out: the water and the seabed beside it run in, with their own grain."""
    from gui import pcx
    from PIL import Image, ImageDraw, ImageFilter
    small = size <= 64
    p = np.array((unit.button() if small else pcx(f"unitpics/{unit.name}.pcx")).convert("RGB")).astype(float)
    n = len(p)
    # round the submarine, in pixels of the large picture; the button is a closer cut of the same
    edge = [(10, 58), (10, 43), (19, 34), (40, 30), (54, 19), (71, 18), (78, 27), (86, 45), (86, 73), (55, 78), (52, 64), (24, 71)]
    if small:
        edge = [((x - 9.8) / 1.242, (y - 10) / 1.242) for x, y in edge]
    gone = Image.new("L", (n, n))
    ImageDraw.Draw(gone).polygon(edge, fill=255)
    gone = np.array(gone.filter(ImageFilter.MaxFilter(3))) > 0
    rim = 2 if small else 1
    kept = p[rim:n - rim, rim:n - rim]
    p = np.pad(kept, ((rim, rim), (rim, rim), (0, 0)), "edge")
    soft = np.array(Image.fromarray(p.astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(float)
    o = p.copy()
    o[gone] = p[~gone].mean(0)
    q0 = np.where(gone[..., None], o, soft)
    o = q0.copy()
    for _ in range(2500):
        q = np.pad(o, ((1, 1), (1, 1), (0, 0)), "edge")
        o[gone] = ((q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 4)[gone]
    grain, r, flat = p - soft, np.random.default_rng(4), p.copy()
    for y in range(n):  # the grain of the same row, from the nearest open sea
        free = np.flatnonzero(~gone[y])
        for x in np.flatnonzero(gone[y]):
            near = free[np.argsort(abs(free - x))[:n // 8]]
            flat[y, x] = o[y, x] + grain[y, r.choice(near)]
    return Image.fromarray(np.clip(flat, 0, 255).astype(np.uint8)).resize((size, size), Image.LANCZOS)


PICTURE = dict(
    yaw=2.83, el=.456, far=60, scale=1.2, foot=(35.7, 30.9), large_x=0,
    shadow=False, light=(0, np.array([1.15, 1.35, 1.2]), np.array([-16, 2, 62.])), scene=sea,      # blue, as under water
)


def adjust(mods, tier):
    if not tier:
        return dict(scale=1.12, foot=(34.8, 31)) if {"dmg", "arm"} & set(mods) else {}
    if "dmg" in mods:  # room for the big tubes, near to the camera
        return dict(scale=1.02, foot=(37.4, 29.5))
    return dict(scale=1.12, foot=(35, 31.5)) if {"arm", "rep"} & set(mods) or tier == 5 else {}
