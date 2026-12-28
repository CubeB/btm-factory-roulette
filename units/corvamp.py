"""Vamp: a stealth fighter whose wings stand up on the ground, and lie out and a little down in the air, turning about the hull's edges. What goes
with a wing is given here as it is at rest, with the wing up: its inner face is its top in the air. The hull has four fins of the player's colour
at the back, so its parts stand between those. None of the stock parts suits an aircraft, so all are made here."""
import numpy as np
from PIL import Image, ImageFilter

import view
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, box, solid, stripe, tube, wedge

IN_AIR = {"winga": (0, 0, -111.7), "wingb": (0, 0, 111.7)}
SPEC = dict(moves=[IN_AIR] * 4)
STEEL = ("graynoise2",) * 4  # for what turns over with a wing: no side of it is always underneath
WINGS = ((1, "wingb"), (-1, "winga"))
INNER = 8.5  # where the wings' inner faces are, at rest


def prism(low, high, tx):
    """A body between two outlines of four corners each."""
    return solid(list(low) + list(high), [(4, 5, 6, 7), (0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], tx)


def on_wing(s, y0, y1, a, b, tx, thick, inset=0., low=-.3):
    """A plate on a wing's inner face from y0 to y1 up it, `a` and `b` its share of the wing from the leading to the trailing edge."""
    z = lambda y, t: (-2.7 + (y - 3.2) * .99) * (1 - t) + (9.8 + (y - 3.2) * .307) * t
    plan = np.array([(y0, z(y0, a)), (y1, z(y1, a)), (y1, z(y1, b)), (y0, z(y0, b))])
    m = plan.mean(0)
    top = plan + (m - plan) / np.linalg.norm(m - plan, axis=1)[:, None] * inset
    return prism([(s * (INNER - low), y, z) for y, z in plan], [(s * (INNER - thick), y, z) for y, z in top], tx)


def on_nose(z0, z1, tx, thick, inset=0., low=-.3, share=.86):
    """A plate on the nose, ahead of the canopy."""
    half, skin = lambda z: (.8 + (z + 12.6) * .632) * share, lambda z: 1.83 + (z + 12.6) * .361
    at = lambda z, h, up: [(-h, skin(z) + up, z), (h, skin(z) + up, z)]
    ends = lambda a, b, off, up: at(a, half(a) - off, up) + at(b, half(b) - off, up)[::-1]
    return prism(ends(z0, z1, 0, low), ends(z0 + inset, z1 - inset, inset * .6, thick), tx)


def missiles(out, spec):
    """Damage: a heavy missile on each wingtip. Scrap: a bent, rusty one."""
    for s, piece in WINGS:
        x, y = s * 8.7, 16.9
        rail = box((x - .6, 14.2, 8.6), (x + .6, 15.8, 13.2), STEEL)
        fins = box((x - 2.9, y - .3, 13.6), (x + 2.9, y + .3, 16.8), TEAM) + box((x - .3, y - 1, 13.6), (x + .3, y + 2.9, 16.8), TEAM)
        out.body(piece, "dmg", rail + fins + tube((x, y, 16.6), (x, y, 10), 1.8, 1.8, TEAM) + tube((x, y, 10), (x, y, 3.8), 1.75, 1.75, STEEL) + tube((x, y, 2), (x, y, -2.8), 1.75, .3, STEEL))
        out.band(piece, "dmg", lambda t: tube((x, y, 3.8), (x, y, 2), 2.15, 2.15, t))
        if s < 0:
            out.broken(piece, "dmg", box((x - .6, 14.2, 8.6), (x + .6, 15.8, 13), RUST) + tube((x, y, 15.6), (x, y, 11), 1.8, 1.8, TEAM, 6) + tube((x, y, 11), (x, y, 7), 1.75, 1.75, RUST, 6) + tube((x, y, 7), (x + 2, y + 1.2, 1.4), 1.65, .9, RUST, 6))


def cannon(out, spec):
    """Rate: a twin gun and its ammo box on each side of the canopy, inside the wing's hinge. Scrap: one, jammed."""
    for s, _ in WINGS:
        x, y = s * 6.1, 4.9
        out.body("base", "rate", wedge((x - 1.8, 3.1, -3.6), (x + 1.8, 6.4, 2.4), (TEAM[0], GUN[1], TEAM[2], GUN[3]), .4, .4, .9, .7)
                 + tube((x - s * .9, y, -3), (x - s * .9, y, -12.4), .95, .95, GUN, 8, BORE) + tube((x + s * .9, y, -3), (x + s * .9, y, -10), .95, .95, GUN, 8, BORE))
        out.band("base", "rate", lambda t: wedge((x - 1.45, 6.35, -1.9), (x + 1.45, 6.8, .4), t))
        if s < 0:
            out.broken("base", "rate", box((x - 1.7, 3.1, -3), (x + 1.7, 5.8, 2.2), (TEAM[0],) + RUST[1:], .85, .2) + tube((x, y, -2.6), (x, y, -6), 1.1, 1.1, RUST, 6) + tube((x, y, -6), (x - 1.4, y - 1.4, -9.6), 1.1, .9, RUST, 6))


def plates(out, spec):
    """Armour: a thick plate on each wing's top and one on the nose. Scrap: rusty patches."""
    for s, piece in WINGS:
        out.body(piece, "arm", on_wing(s, 6.6, 13.2, .08, .92, TEAM, 1.6, .8))
        out.band(piece, "arm", lambda t: on_wing(s, 8, 9.6, .17, .83, t, 1.95, 0, 1.2))
        if s < 0:
            out.broken(piece, "arm", on_wing(s, 6.2, 11.6, .2, .8, RUST, .9, .4) + on_wing(s, 8.4, 12.6, .3, .96, TEAM, 1.6, .4))
    out.body("base", "arm", on_nose(-12.2, -6.9, TEAM, 1.5, .7))
    out.band("base", "arm", lambda t: on_nose(-9.7, -8.4, t, 1.85, 0, 1.2, .6))
    out.broken("base", "arm", on_nose(-11.4, -7.4, RUST, .9, .3))


def engines(out, spec):
    """Speed: twin engines on the tail, between the inner fins. Scrap: one, crushed."""
    for s, _ in WINGS:
        x, y = s * 2.1, 6.9
        out.body("base", "spd", tube((x, y, 12.2), (x, y, 5.4), 2, 1.8, TEAM, 8, BORE) + tube((x, y, 13.6), (x, y, 17.8), 1.9, 2.3, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube((x, y, 12.2), (x, y, 13.6), 2.35, 2.35, t))
        if s < 0:
            out.broken("base", "spd", tube((x, y, 11.6), (x, y, 5.8), 2.1, 1.8, TEAM, 8, BORE) + tube((x, y, 11.6), (x, y, 13), 1.9, 1.9, RUST, 6) + tube((x, y, 13), (x - 1.2, y - 1, 16.8), 1.9, 1.3, RUST, 6))


def tank(out, spec):
    """Repair: a nano tank across the spine, behind the canopy."""
    y, z = 8.6, 2.1
    out.body("base", "rep", wedge((-2, 4.7, z - 1.5), (2, 7, z + 1.5), GUN, .3, .3) + tube((-3, y, z), (3, y, z), 2.3, 2.3, NANO)
             + sum((tube((s * 5.4, y, z), (s * 3, y, z), 1.8, 2.6, TEAM) for s in (1, -1)), []))
    out.band("base", "rep", lambda t: sum((tube((s * 2.3, y, z), (s * 3.1, y, z), 2.75, 2.75, t) for s in (1, -1)), []))


def crest(out, spec):
    """Legendary: a gold fin on each side, between the hull's own two."""
    for s, _ in WINGS:
        x = s * 5.6
        out.legendary("base", wedge((x - .45, 3.3, 5), (x + .45, 10.6, 10.4), stripe(LEGENDARY), .15, .15, 2, 0, 3))


SPEC.update(makers=dict(dmg=missiles, rate=cannon, arm=plates, spd=engines, rep=tank), crest=crest)

# ---- the picture: the game's own shows it flying, nearer in the button than in the large picture, so `scene` draws the unit itself, wings out, on
# the cleaned sky, and `foot` keeps the one that make_files draws out of the frame.

AWAY = (-900, -900)
YAW, EL, FAR = 3.706, .488, 215
KHAKI, OCHRE = np.array([134, 134, 106.]), np.array([140, 114, 56.])  # what the original picture has for the player's colour, on the hull and on its fins
now = dict(mods=(), tier=1)  # what `picture` is drawing: it calls adjust just before scene
skies = {}


def triangles(unit, mods, tier):
    """The unit's triangles, wings out, with the original picture's colours on the hull."""
    plain = {t[0].tobytes() for t in unit.triangles((), 1, IN_AIR)}
    out = unit.triangles(mods, tier, IN_AIR)
    red, blue = unit.triangles(mods, tier, IN_AIR, team=0), unit.triangles(mods, tier, IN_AIR, team=1)
    for i, (v, uv, tex, c) in enumerate(out):
        if tex is not None:
            team, own = not np.array_equal(red[i][2], blue[i][2]), v.tobytes() in plain
            if team and own:
                tex = tex / tex.mean() * (OCHRE if np.ptp(v[:, 0]) < .01 else KHAKI)
            else:
                tex = tex * (.76 if team else (.84, .88, .84) if own else 1)
            out[i] = (v, uv, np.clip(tex, 0, 255), c)
    return out


def drawn(unit, mods, tier, size):
    """The unit on a clear picture of that size, where the original has it. What would come out of the frame is drawn smaller, and moved in."""
    k, tris = size / 64, triangles(unit, mods, tier)
    scale, x, y = (1.722, 42.86, 33.56) if size == 64 else (1.486, 41.11, 36.94)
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
    a[..., :3] = np.clip((a[..., :3] - 80) * 1.25 + 78, 0, 255)
    i = Image.fromarray(a.astype(np.uint8), "RGBA")
    b.paste(i, (0, 0), i)
    return b


PICTURE = dict(yaw=YAW, el=EL, far=FAR, scale=.2, foot=AWAY, shadow=False, scene=scene)


def adjust(mods, tier):
    now.update(mods=tuple(mods), tier=tier)
    return {}
