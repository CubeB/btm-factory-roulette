"""Avenger: a fighter whose wings stand up on the ground and lie down flat in the air, turning about the hull's edges. What goes with a wing is
given here as it is at rest, with the wing up: its outer face is its underside in the air. None of the stock parts suits an aircraft, so all are
made here."""
import numpy as np
from PIL import Image, ImageFilter

import parts
import view
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, box, solid, stripe, tube, wedge

SPEC = dict(mat=("corcam5c", "corcam6b", "corcam5c", "corcam6b"))
STEEL = ("graynoise2",) * 4  # for what turns over with a wing: no side of it is always underneath
WINGS = ((1, "wingb"), (-1, "winga"))
# the hull's panels of the player's colour on its left side: the top one, and the one that slopes down ahead of it
TOP = ((2.9, 5.1, -.6), (8, 2.7, -2.4), (7.6, 2.8, 7.4), (3.1, 5, 7.4))
BROW = ((2.9, 5, -1.7), (7.9, 2.6, -3.4), (8.3, 1.7, -5.8), (4.9, 1.6, -9))
SPINE = ((-2.2, 5.1, -1.1), (2.2, 5.1, -1.1), (.7, 3.2, -5.6), (-.7, 3.2, -5.6))  # the khaki between them


def slab(s, plan, tx, thick, inset=0., sunk=.5, part=((0, 1), (0, 1))):
    """A flat piece lying on a panel of the hull. `part` cuts it down to some of the panel, out from the middle and from front to back."""
    a, b, c, d = np.array(plan, float)
    on = lambda u, w: (a * (1 - u) + b * u) * (1 - w) + (d * (1 - u) + c * u) * w
    (u0, u1), (w0, w1) = part
    p = np.array([on(u0, w0), on(u1, w0), on(u1, w1), on(u0, w1)])
    n = np.cross(p[2] - p[0], p[1] - p[0])
    n *= (1 if n[1] > 0 else -1) / np.linalg.norm(n)
    m = p.mean(0)
    v = np.concatenate([p - n * sunk, p + (m - p) / np.linalg.norm(m - p, axis=1)[:, None] * inset + n * thick]) * (s, 1, 1)
    return solid(v, [(4, 5, 6, 7), (0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], tx)


def missiles(out, spec):
    """Damage: a heavy missile on each wingtip. Scrap: a bent, rusty one."""
    for s, piece in WINGS:
        x, y = s * 13.4, 14.9
        rail = box((x - .7, 11.6, 10.6), (x + .7, 13.8, 14.4), STEEL)
        fins = box((x - 2.9, y - .3, 14.4), (x + 2.9, y + .3, 17.6), TEAM) + box((x - .3, y - 1.9, 14.8), (x + .3, y + 2.9, 17.6), TEAM)
        out.body(piece, "dmg", rail + fins + tube((x, y, 17.4), (x, y, 11), 1.75, 1.75, TEAM) + tube((x, y, 11), (x, y, 4.2), 1.7, 1.7, STEEL) + tube((x, y, 2.4), (x, y, -2.4), 1.7, .3, STEEL))
        out.band(piece, "dmg", lambda t: tube((x, y, 4.2), (x, y, 2.4), 2.1, 2.1, t))
        if s < 0:
            out.broken(piece, "dmg", box((x - .7, 11.6, 10.6), (x + .7, 13.8, 14), RUST) + tube((x, y, 16.6), (x, y, 11.5), 1.8, 1.8, TEAM, 6) + tube((x, y, 11.5), (x, y, 7), 1.7, 1.7, RUST, 6) + tube((x, y, 7), (x - 2.4, y - .4, 1.6), 1.6, .8, RUST, 6))


def cannon(out, spec):
    """Rate: a twin gun and its ammo box on each side of the hull, inside the wing's hinge. Scrap: one, jammed."""
    for s, _ in WINGS:
        x, y = s * 10.4, 3.7
        out.body("base", "rate", wedge((x - 2, 1.9, .4), (x + 2, 5.6, 7), (TEAM[0], GUN[1], TEAM[2], GUN[3]), .5, .5, .9, .9)
                 + tube((x - s * 1.05, y, 1), (x - s * 1.05, y, -9.4), 1, 1, GUN, 8, BORE) + tube((x + s * 1.05, y, 1), (x + s * 1.05, y, -7), 1, 1, GUN, 8, BORE))
        out.band("base", "rate", lambda t: wedge((x - 1.55, 5.55, 2.6), (x + 1.55, 6, 5), t))
        if s < 0:
            out.broken("base", "rate", box((x - 1.9, 1.9, 1), (x + 1.9, 5, 6.4), (TEAM[0],) + RUST[1:], .85, .2) + tube((x, y, 1.4), (x, y, -2.6), 1.1, 1.1, RUST, 6) + tube((x, y, -2.6), (x - 1.4, y - 1.6, -6), 1.1, .9, RUST, 6))


def plates(out, spec):
    """Armour: thick plates over the hull's top and brow. Scrap: a loose one, and rusty patches on the spine."""
    for s, _ in WINGS:
        out.body("base", "arm", slab(s, TOP, TEAM, 2, .8) + slab(s, BROW, TEAM, 1.7, .8) + (slab(1, SPINE, TEAM, 1.3, .5) if s > 0 else []))
        out.band("base", "arm", lambda t: slab(s, TOP, t, 2.35, 0, -1.8, ((.12, .88), (.12, .34))))
        if s < 0:
            out.broken("base", "arm", box((-8.4, 3.9, -.8), (-3.2, 5.2, 6), TEAM, .9, .5) + slab(1, SPINE, RUST, 1.3, .3)
                       + solid([(x, y, z) for y in (4.8, 6.1) for x, z in ((-3.2, -.4), (2, -1.4), (3, 3.4), (-2, 4.6))], [(4, 5, 6, 7), (0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], RUST))


def engines(out, spec):
    """Speed: an engine at each side of the tail, under the fins. Scrap: one, crushed."""
    for s, _ in WINGS:
        x, y = s * 5.9, 4.9
        out.body("base", "spd", tube((x, y, 13.6), (x, y, 8.2), 2.2, 1.9, TEAM, 8, BORE) + tube((x, y, 15), (x, y, 19.5), 2.1, 2.6, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube((x, y, 13.6), (x, y, 15), 2.6, 2.6, t))
        if s < 0:
            out.broken("base", "spd", tube((x, y, 12.6), (x, y, 8.4), 2.3, 1.9, TEAM, 8, BORE) + tube((x, y, 12.6), (x, y, 14), 2.1, 2, RUST, 6) + tube((x, y, 14), (x - 1.2, y - 1, 18), 2, 1.4, RUST, 6))


def tank(out, spec):
    """Repair: a nano tank across the spine, ahead of the fins."""
    y, z = 8.6, 2.7
    out.body("base", "rep", wedge((-2.2, 4.8, z - 1.8), (2.2, 7, z + 1.8), GUN, .3, .3) + tube((-3.1, y, z), (3.1, y, z), 2.5, 2.5, NANO)
             + tube((-6, y, z), (-3.1, y, z), 2, 2.8, TEAM) + tube((6, y, z), (3.1, y, z), 2, 2.8, TEAM))
    out.band("base", "rep", lambda t: tube((2.4, y, z), (3.2, y, z), 3, 3, t) + tube((-2.4, y, z), (-3.2, y, z), 3, 3, t))


def crest(out, spec):
    """Legendary: a gold fin behind each gun."""
    for s, _ in WINGS:
        x = s * 10.4
        out.legendary("base", wedge((x - .5, 1.9, 7.6), (x + .5, 9, 12.4), stripe(LEGENDARY), .15, .15, 2, 0, 2.2))


SPEC.update(makers=dict(dmg=missiles, rate=cannon, arm=plates, spd=engines, rep=tank), crest=crest)

# ---- the picture: the game's own shows it flying, nearer in the button than in the large picture, so `scene` draws the unit itself, wings out, on
# the cleaned sky, and `foot` keeps the one that make_files draws out of the frame.

FLYING = {"winga": (0, 0, -90), "wingb": (0, 0, 90)}
AWAY = (-900, -900)
YAW, EL, FAR = 3.773, .54, 250
BLUE = 6.2  # how far out from the middle the pale blue starts
now = dict(mods=(), tier=1)  # what `picture` is drawing: it calls adjust just before scene
skies = {}


def strips(v, uv, tex, camo):
    """The paint of a triangle of the hull's player's colour: camouflage as on its spine, and pale blue only along the wing."""
    k = (np.arange(24) + .5) / 24
    u, w = np.meshgrid(k, k)
    m = np.array([[q[0], q[1], 1.] for q in uv])
    across = np.abs(np.dstack([u, w, np.ones_like(u)]) @ np.linalg.solve(m, v[:, 0]))
    at = lambda t: t[(k * t.shape[0]).astype(int)][:, (k * t.shape[1]).astype(int)]
    return np.where(across[..., None] > BLUE, at(tex / tex.mean()) * np.array([118, 150, 168.]), at(camo) * .78)


def triangles(unit, mods, tier):
    """The unit's triangles, wings out, with the original picture's colours on the hull."""
    camo = type(unit).triangles.__globals__["sprites"].tex("corcam5b", 0)
    plain = {t[0].tobytes() for t in unit.triangles((), 1, FLYING)}
    out = unit.triangles(mods, tier, FLYING)
    red, blue = unit.triangles(mods, tier, FLYING, team=0), unit.triangles(mods, tier, FLYING, team=1)
    for i, (v, uv, tex, c) in enumerate(out):
        if tex is not None:
            team, own = not np.array_equal(red[i][2], blue[i][2]), v.tobytes() in plain
            tex = strips(v, uv, tex, camo) if team and own else tex * (.76 if team else .87 if own else 1)
            out[i] = (v, uv, np.clip(tex, 0, 255), c)
    return out


def drawn(unit, mods, tier, size):
    """The unit on a clear picture of that size, where the original has it. What would come out of the frame is drawn smaller, and moved in."""
    k, tris = size / 64, triangles(unit, mods, tier)
    scale, x, y = (1.27, 42.2, 35.3) if size == 64 else (.9, 36.2, 36.6)
    cast = lambda s: view.raster(tris, YAW, s * k, el=EL, far=FAR)
    i, room = cast(scale), size - 5 * k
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
        near = np.array(drawn(unit, (), 1, full).getchannel("A").filter(ImageFilter.MaxFilter(9))) > 0
        rgb = p.astype(int)
        odd = near & ((rgb[..., 0] > rgb[..., 2] + 6) | (rgb.max(2) < 150))
        hole = np.array(drawn(unit, (), 1, full).getchannel("A").filter(ImageFilter.MaxFilter(3))) > 0
        hole |= np.array(Image.fromarray((odd * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0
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
    a[..., :3] = np.clip((a[..., :3] - 80) * 1.5 + 74, 0, 255)
    i = Image.fromarray(a.astype(np.uint8), "RGBA")
    b.paste(i, (0, 0), i)
    return b


PICTURE = dict(yaw=YAW, el=EL, far=FAR, scale=.2, foot=AWAY, shadow=False, scene=scene)


def adjust(mods, tier):
    now.update(mods=tuple(mods), tier=tier)
    return {}
