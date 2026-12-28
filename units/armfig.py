"""Freedom Fighter: a fighter with missiles on its wingtips. The wingtips slide 6 units out of the hull in the air, so what is on them has to
start outside the hull at rest. None of the stock parts suits an aircraft, so all are made here."""
import numpy as np
from PIL import Image, ImageFilter

import parts
import view
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, box, solid, stripe, tube, wedge

SPEC = dict(mat=("descamo1", "corv07c", "corv07c", "corv07c"))
WINGS = ((1, "wing1"), (-1, "wing2"))


def slab(s, plan, tx, thick, inset=0., low=.5):
    """A flat piece lying on the hull's wing: `plan` its four corners (x, z), its top drawn in by `inset`."""
    skin = lambda x: 5.4 - (x - 2.5) * .07  # the height of the hull's top there
    c = np.array(plan, float).mean(0)
    top = [np.array(p) + (c - p) / np.linalg.norm(c - p) * inset for p in np.array(plan, float)]
    v = [(s * x, skin(x) - low, z) for x, z in plan] + [(s * x, skin(x) + thick, z) for x, z in top]
    return solid(v, [(4, 5, 6, 7), (0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], tx)


def missiles(out, spec):
    """Damage: a heavy missile on a rail outside each wingtip. Scrap: a bent, rusty one."""
    for s, piece in WINGS:
        x, y = s * 17.3, 3.4
        rail = box((min(s * 14.8, s * 16.4), 2.6, 9), (max(s * 14.8, s * 16.4), 4.1, 15.5), GUN)
        fins = box((x - 3, y - .25, 13.4), (x + 3, y + .25, 16.6), GUN) + box((x - .25, y - 1.8, 13.4), (x + .25, y + 3.4, 16.6), GUN)
        out.body(piece, "dmg", rail + fins + tube((x, y, 16.4), (x, y, 3.4), 1.6, 1.6, GUN, 8) + tube((x, y, 1.8), (x, y, -2.6), 1.6, .3, GUN, 8))
        out.band(piece, "dmg", lambda t: tube((x, y, 3.4), (x, y, 1.8), 1.95, 1.95, t))
        if s < 0:
            out.broken(piece, "dmg", box((-16.4, 2.6, 9), (-14.8, 4.1, 14), RUST) + tube((x, y, 14.5), (x, y, 6), 1.5, 1.5, RUST, 6) + tube((x, y, 6), (x - 2, y - 1.2, 1.5), 1.4, .8, RUST, 6))


def cannon(out, spec):
    """Rate of fire: a gun with its ammunition box on each side of the hull. Scrap: one torn loose."""
    for s, _ in WINGS:
        x, y = s * 7, 6.3
        out.body("base", "rate", tube((x, y, -1), (x, y, -7), 1.25, 1.15, TEAM) + tube((x, y, -7), (x, y, -11.5), .9, .9, GUN, 8, BORE)
                 + wedge((x - 1.9, 4.6, -2.6), (x + 1.9, 8, 3), TEAM, .5, .5, .9, .6))
        out.band("base", "rate", lambda t: wedge((x - 1.45, 8, -.7), (x + 1.45, 8.4, 1.1), t))
        if s > 0:
            out.broken("base", "rate", box((x - 1.8, 4.6, -2), (x + 1.8, 7.4, 3), TEAM[:2] + RUST[2:], .85, .3) + tube((x, 6, -1), (x + 1.6, 5.6, -7), .9, .8, RUST, 6))


def plates(out, spec):
    """Armour: a thick plate on each side of the hull. Scrap: a patch."""
    for s, _ in WINGS:
        out.body("base", "arm", slab(s, ((4.4, 1.6), (11, 7), (11, 15.4), (4.4, 9.6)), spec["mat"], 1.8, .9))
        out.band("base", "arm", lambda t: slab(s, ((7, 5.2), (8.5, 6.4), (8.5, 12.2), (7, 10.9)), t, 2.15, 0, -1.6))
        if s < 0:
            out.broken("base", "arm", slab(s, ((4.6, 3), (10.4, 6), (9.6, 13), (5, 9)), RUST, .9, .3) + slab(s, ((6.4, 5), (10.8, 8), (10.2, 11), (6, 8.4)), RUST, 1.8, .3))


def engines(out, spec):
    """Speed: an engine at each side of the tail. Scrap: one, crushed."""
    for s, _ in WINGS:
        x, y = s * 4.7, 5
        out.body("base", "spd", tube((x, y, 17), (x, y, 10.4), 2.1, 1.8, GUN, 8, BORE) + tube((x, y, 18.4), (x, y, 22), 2.1, 2.5, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube((x, y, 17), (x, y, 18.4), 2.5, 2.5, t))
        if s > 0:
            out.broken("base", "spd", tube((x, y, 11), (x, y, 17), 1.8, 2, RUST, 6) + tube((x, y, 17), (x + 1, y - 1, 20.5), 1.9, 1.3, RUST, 6))


def tank(out, spec):
    """Repair: a nano tank across the back, behind the canopy."""
    y, z = 8.4, 7.2
    out.body("base", "rep", wedge((-2.2, 5, z - 1.6), (2.2, 7, z + 1.6), GUN, .3, .3) + tube((-3, y, z), (3, y, z), 2.2, 2.2, NANO)
             + tube((-4.8, y, z), (-3, y, z), 1.9, 2.5, TEAM) + tube((4.8, y, z), (3, y, z), 1.9, 2.5, TEAM))
    out.band("base", "rep", lambda t: tube((2.4, y, z), (3.2, y, z), 2.7, 2.7, t) + tube((-2.4, y, z), (-3.2, y, z), 2.7, 2.7, t))


def crest(out, spec):
    """Legendary: a gold tail fin on each side."""
    for s, _ in WINGS:
        x = s * 11.2
        out.legendary("base", wedge((x - .5, 4, 9.5), (x + .5, 10.5, 16), stripe(LEGENDARY), .2, .2, 2.6, 0, 2.6))


SPEC.update(makers=dict(dmg=missiles, rate=cannon, arm=plates, spd=engines, rep=tank), crest=crest)

# ---- the picture: the game's own shows it flying with its wingtips out. A stance can only turn pieces, so `scene` draws the unit itself, wingtips
# out, on the cleaned sky, and `foot` keeps the one that make_files draws out of the frame.

OUT = 5.8  # how far the wingtips are out
AWAY = (-900, -900)
now = dict(mods=(), tier=1)  # what `picture` is drawing: it calls adjust just before scene
skies = {}


def flying(unit, mods, tier):
    """The unit's triangles with its wingtips out (they are those that turn with them), and the hull's player's colour in the khaki that the
    original picture has there."""
    khaki, plain = parts.skin("descamo1"), {t[0].tobytes() for t in unit.triangles((), 1)}
    out = unit.triangles(mods, tier)
    some = [unit.triangles(mods, tier, {piece: (0, 40, 0)}) for _, piece in WINGS]
    red, blue = unit.triangles(mods, tier, team=0), unit.triangles(mods, tier, team=1)
    for i, (v, uv, tex, c) in enumerate(out):
        for (s, _), turned in zip(WINGS, some):
            if np.abs(v - turned[i][0]).max() > 1e-6:
                v = v + (s * OUT, 0, 0)
                break
        if out[i][0].tobytes() in plain and tex is not None and not np.array_equal(red[i][2], blue[i][2]):
            n = np.cross(v[1] - v[0], v[2] - v[0])
            tex = khaki * (.92 if abs(n[1]) > .5 * np.linalg.norm(n) else (.74, .7, .56))
        out[i] = (v, uv, tex, c)
    return out


def drawn(unit, mods, tier, size):
    """The unit on a clear picture of that size, where the original has it. The button is nearer than the large picture. What would come out of
    the frame is drawn smaller, and moved in."""
    k, tris = size / 64, flying(unit, mods, tier)
    scale, x, y = (1.5, 43.6, 39.4) if size == 64 else (1.08, 41.7, 38.1)
    cast = lambda s: view.raster(tris, 3.864, s * k, el=.5, far=250)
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
        hole = np.array(drawn(unit, (), 1, full).getchannel("A").filter(ImageFilter.MaxFilter(7 if full > 64 else 5))) > 0
        rgb = p.astype(int)
        odd = (rgb[..., 0] > rgb[..., 2] + 12) | (rgb.max(2) < 110)
        hole |= np.array(Image.fromarray((odd * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0
        q = p.copy()
        q[hole] = p[~hole].mean(0)
        for _ in range(1500):
            e = np.pad(q, ((1, 1), (1, 1), (0, 0)), "edge")
            q[hole] = ((e[:-2, 1:-1] + e[2:, 1:-1] + 2 * e[1:-1, :-2] + 2 * e[1:-1, 2:]) / 6)[hole]
        soft = np.array(Image.fromarray(q.astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(float)
        grain, d = p - soft, round(full * .42)
        for y, x in zip(*np.nonzero(hole)):
            for a, b in ((y + d, x), (y - d, x), (y + d, x - 9), (y - d, x + 9)):
                if 0 <= a < full and 0 <= b < full and not hole[a, b]:
                    q[y, x] += grain[a, b] * .8
                    break
        skies[size] = Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)).resize((size, size), Image.LANCZOS if size > 64 else 0)
    return skies[size].copy()


def scene(unit, size):
    mods, tier = now["mods"], now["tier"]
    b, i = sky(unit, size), drawn(unit, mods, tier, size)
    a = np.array(i).astype(float)
    a[..., :3] = np.clip((a[..., :3] - 80) * 1.3 + 74, 0, 255)
    i = Image.fromarray(a.astype(np.uint8), "RGBA")
    b.paste(i, (0, 0), i)
    return b


PICTURE = dict(yaw=3.864, el=.5, far=250, scale=.2, foot=AWAY, shadow=False, scene=scene)


def adjust(mods, tier):
    now.update(mods=tuple(mods), tier=tier)
    return {}
