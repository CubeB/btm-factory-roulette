"""Hawk: a stealth fighter whose wings slide 5 units out of the hull and a little back in the air, so what is on them has to start outside the hull
at rest. The hull's top is flat, at 3.4, with two fins leaning out from beside its spine. None of the stock parts suits an aircraft, so all are
made here."""
import numpy as np
from PIL import Image, ImageFilter

import parts
import view
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, box, solid, stripe, tube, wedge

SPEC = dict(mat=("camob4", "descamo2", "descamo4", "noise6d"))
PLATE = ("camob1", "camob2", "camob2", "noise6d")  # not the hull's own camouflage, so that the plates stand out from it
WINGS = ((1, "wing2"), (-1, "wing1"))
MID = .1   # the hull's middle is a little to its left
SKIN = 3.4  # the height of its flat top


def slab(s, plan, tx, thick, inset=0., low=.4):
    """A flat piece lying on the hull: `plan` its four corners (x, z), its top drawn in by `inset`."""
    c = np.array(plan, float).mean(0)
    top = [np.array(p) + (c - p) / np.linalg.norm(c - p) * inset for p in np.array(plan, float)]
    v = [(MID + s * x, SKIN - low, z) for x, z in plan] + [(MID + s * x, SKIN + thick, z) for x, z in top]
    return solid(v, [(4, 5, 6, 7), (0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], tx)


def missiles(out, spec):
    """Damage: a heavy missile on a rail outside each wingtip. Scrap: a bent, rusty one."""
    for s, piece in WINGS:
        x, y = s * 14.4, 2.5
        lo, hi = sorted((s * 11.4, s * 13.4))
        fins = box((x - 3, y - .25, 9.6), (x + 3, y + .25, 13), GUN) + box((x - .25, y - 1.9, 9.6), (x + .25, y + 3.2, 13), GUN)
        out.body(piece, "dmg", box((lo, 1.1, 3.5), (hi, 2.5, 11), GUN) + fins + tube((x, y, 12.8), (x, y, -1.4), 1.75, 1.75, GUN) + tube((x, y, -3.2), (x, y, -8), 1.75, .3, GUN))
        out.band(piece, "dmg", lambda t: tube((x, y, -1.4), (x, y, -3.2), 2.15, 2.15, t))
        if s > 0:
            out.broken(piece, "dmg", box((lo, 1.1, 3.5), (hi, 2.5, 10), RUST) + tube((x, y, 11), (x, y, 2), 1.7, 1.7, RUST, 6) + tube((x, y, 2), (x + 2, y - 1, -3.4), 1.6, .9, RUST, 6))


def cannon(out, spec):
    """Rate: a gun with its ammunition box on each side of the canopy. Scrap: one torn loose."""
    for s, _ in WINGS:
        x, y = MID + s * 5.6, 5.3
        out.body("base", "rate", wedge((x - 1.9, SKIN - .3, -3.4), (x + 1.9, 7, 2.6), (TEAM[0], GUN[1], TEAM[2], GUN[3]), .5, .5, .9, .6)
                 + tube((x, y, -3), (x, y, -7.6), 1.3, 1.2, TEAM) + tube((x, y, -7.6), (x, y, -12.6), .95, .95, GUN, 8, BORE))
        out.band("base", "rate", lambda t: wedge((x - 1.45, 6.95, -1.6), (x + 1.45, 7.4, .6), t))
        if s > 0:
            out.broken("base", "rate", box((x - 1.8, SKIN - .3, -3), (x + 1.8, 6.4, 2.4), (TEAM[0],) + RUST[1:], .85, .25) + tube((x, 5, -2.4), (x + 1.8, 4.6, -8.6), 1.1, .9, RUST, 6))


def plates(out, spec):
    """Armour: thick plates on the brow and on the back of the hull, each side. Scrap: loose, rusty patches."""
    brow, back = ((1.9, -12.3), (3.1, -12.3), (6.2, -4.2), (3, -4.2)), ((4.7, 3.4), (8.7, 3.4), (8.7, 10.4), (6.9, 14))
    for s, _ in WINGS:
        out.body("base", "arm", slab(s, brow, PLATE, 1.9, .7) + slab(s, back, PLATE, 2.6, 1.1)
                 + slab(s, ((2.6, -10.9), (3.1, -10.9), (4.2, -7.6), (3, -7.6)), TEAM, 2.1, 0, -1.7) + slab(s, ((5.9, 7.2), (7.8, 7.2), (7.8, 9.8), (7, 11.8)), TEAM, 2.8, 0, -2.3))
        out.band("base", "arm", lambda t: slab(s, ((5.6, 4.8), (7.8, 4.8), (7.8, 6.8), (6, 6.8)), t, 3, 0, -2.3) + slab(s, ((3, -7), (4.9, -7), (5.4, -5.6), (3.2, -5.6)), t, 2.3, 0, -1.7))
        if s > 0:
            out.broken("base", "arm", slab(s, ((2.4, -11), (3.6, -11), (6, -4), (3, -4.6)), RUST, 1, .3) + slab(s, ((5, 3), (8.9, 4), (8.3, 10.6), (6.4, 9.6)), RUST, 1, .3)
                       + slab(s, ((6, 5), (9.2, 6), (8.8, 9), (6.4, 8.4)), RUST, 1.9, .3))


def engines(out, spec):
    """Speed: twin engines on the tail, between the fins. Scrap: one, crushed."""
    for s, _ in WINGS:
        x, y = MID + s * 2.15, 7.5
        out.body("base", "spd", box((x - 1.2, 5, 12.4), (x + 1.2, 6.6, 16.6), GUN) + tube((x, y, 16.4), (x, y, 10.6), 2.05, 1.8, TEAM, 8, BORE) + tube((x, y, 17.8), (x, y, 22), 1.95, 2.4, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube((x, y, 16.4), (x, y, 17.8), 2.4, 2.4, t))
        if s > 0:
            out.broken("base", "spd", box((x - 1.2, 5, 13), (x + 1.2, 6.4, 16.6), RUST) + tube((x, y, 11.4), (x, y, 16.6), 1.9, 2.1, (TEAM[0],) + RUST[1:], 6, BORE) + tube((x, y, 16.6), (x + 1.2, y - 1, 20.6), 1.9, 1.3, RUST, 6))


def tank(out, spec):
    """Repair: a nano tank across the spine, behind the canopy."""
    y, z = 7.8, 5.2
    out.body("base", "rep", wedge((MID - 2, 4.8, z - 1.5), (MID + 2, 6.6, z + 1.5), GUN, .3, .3) + tube((MID - 3, y, z), (MID + 3, y, z), 2.2, 2.2, NANO)
             + sum((tube((MID + s * 5.4, y, z), (MID + s * 3, y, z), 1.8, 2.5, TEAM) for s in (1, -1)), []))
    out.band("base", "rep", lambda t: sum((tube((MID + s * 2.3, y, z), (MID + s * 3.1, y, z), 2.65, 2.65, t) for s in (1, -1)), []))


def crest(out, spec):
    """Legendary: a gold fin at each side of the hull, outside its own."""
    for s, _ in WINGS:
        x = MID + s * 8
        out.legendary("base", wedge((x - .5, 3, 7.4), (x + .5, 10.4, 12.6), stripe(LEGENDARY), .15, .15, 2.2, 0, 2.4))


SPEC.update(makers=dict(dmg=missiles, rate=cannon, arm=plates, spd=engines, rep=tank), crest=crest)

# ---- the picture: the game's own shows it flying with its wings out. A stance can only turn pieces, so `scene` draws the unit itself, wings out,
# on the cleaned sky, and `foot` keeps the one that make_files draws out of the frame.

OUT, BACK = 5.3, 1.4  # how far the wings are out, and back
AWAY = (-900, -900)
YAW, EL, FAR = 2.429, .356, 250
now = dict(mods=(), tier=1)  # what `picture` is drawing: it calls adjust just before scene
skies = {}


def flying(unit, mods, tier):
    """The unit's triangles with its wings out: they are those that turn with them."""
    rest = unit.triangles(mods, tier)
    out = list(rest)
    for s, piece in WINGS:
        for i, turned in enumerate(unit.triangles(mods, tier, {piece: (0, 40, 0)})):
            v, *paint = rest[i]
            if np.abs(v - turned[0]).max() > 1e-6:
                out[i] = (v + (s * OUT, 0, BACK), *paint)
    return out


def drawn(unit, mods, tier, size):
    """The unit on a clear picture of that size, where the original has it. The button is nearer than the large picture. What would come out of
    the frame is drawn smaller, and moved in."""
    k, tris = size / 64, flying(unit, mods, tier)
    scale, x, y = (1.746, 24.1, 35.1) if size == 64 else (1.346, 25.7, 37.9)
    cast = lambda s: view.raster(tris, YAW, s * k, el=EL, far=FAR)
    i, room = cast(scale), size - 4 * k
    if tier != 1 and i.width > room:
        scale *= room / i.width
        i = cast(scale)
    fx, fy = i.info["foot"]
    left, top = round(x * k - fx), round(y * k - fy)
    if tier != 1:
        left, top = (max(round(2 * k), min(size - round(2 * k) - w, at)) for at, w in ((left, i.width), (top, i.height)))
    o = Image.new("RGBA", (size, size))
    o.paste(i, (left, top))
    return o


def sky(unit, size):
    """The original's sky with the unit taken out: the hole is filled in from its edges, and given the grain of the sky beside it."""
    if size not in skies:
        import make_files
        p = np.array((make_files.pcx(f"unitpics/{unit.name}.pcx") if size > 64 else unit.button()).convert("RGB")).astype(float)
        full = p.shape[0]
        if full == 64:
            p[:2], p[-2:], p[:, 0], p[:, -1] = p[2], p[-3], p[:, 1], p[:, -2]
        else:
            p[:, -2:] = p[:, -3:-2]
        grown = lambda n: np.array(drawn(unit, (), 1, full).getchannel("A").filter(ImageFilter.MaxFilter(n))) > 0
        rgb = p.astype(int)
        odd = grown(9) & ((rgb[..., 0] > rgb[..., 2] + 6) | (rgb.max(2) < 150))
        hole = grown(3) | (np.array(Image.fromarray((odd * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0)
        q = p.copy()
        q[hole] = p[~hole].mean(0)
        for _ in range(1500):
            e = np.pad(q, ((1, 1), (1, 1), (0, 0)), "edge")
            q[hole] = ((e[:-2, 1:-1] + e[2:, 1:-1] + 2 * e[1:-1, :-2] + 2 * e[1:-1, 2:]) / 6)[hole]
        soft = np.array(Image.fromarray(q.astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(float)
        clear, some = np.argwhere(~hole), np.random.default_rng(4)
        for y, x in np.argwhere(hole):
            near = clear[(np.abs(clear - (y, x)) < full / 4).all(1)]
            near = near[some.integers(0, len(near), 24)]
            a, b = near[np.abs(soft[near[:, 0], near[:, 1]] - soft[y, x]).sum(1).argmin()]
            q[y, x] += p[a, b] - soft[a, b]
        skies[size] = Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)).resize((size, size), Image.LANCZOS if size > 64 else 0)
    return skies[size].copy()


def scene(unit, size):
    b, i = sky(unit, size), drawn(unit, now["mods"], now["tier"], size)
    a = np.array(i).astype(float)
    a[..., :3] = np.clip(np.maximum((a[..., :3] - 80) * 1.2 + 60, a[..., :3] * .5), 0, 255)  # its dark sides are not quite black
    i = Image.fromarray(a.astype(np.uint8), "RGBA")
    b.paste(i, (0, 0), i)
    return b


# the original has the wings' and the spine's player's colour in camouflage
PICTURE = dict(yaw=YAW, el=EL, far=FAR, scale=.2, foot=AWAY, shadow=False, scene=scene, paint={"32xlogos": "descamo1", "camob4": "descamo1", "arm3b": "descamo1", "descamo2": "descamo1", "metal3d": "graynoise3"})


def adjust(mods, tier):
    now.update(mods=tuple(mods), tier=tier)
    return {}
