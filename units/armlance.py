"""Lancet: a torpedo bomber. In the air its outer wings slide out and back, and the two tail booms part. So every part is on the hull, on top of
it or ahead of it, where neither goes. None of the stock parts suits it, so all are made here."""
import numpy as np
from PIL import Image, ImageFilter

import parts
import view
from parts import GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

SKIN = ("camob4", "descamo3", "descamo2", "corv07c")
PLATE = ("32xlogos", "solid3a", "solid3a", "colordk2")  # the player's colour as its wings have it, which is camouflage in the pictures
DECK, SPINE = 4.0, 6.5  # the tops of the hull and of the ridge along it


def torpedoes(out, spec):
    """Damage: a heavy torpedo in the root of each wing, its nose out ahead. Its body has the player's colour, as the wing under it does.
    Scrap: a bent, rusty one."""
    for s in (1, -1):
        x, y, r = s * 12.4, 3.5, 3.1
        out.body("base", "dmg", tube((x, y, -6), (x, y, -17), r * .72, r, TEAM) + tube((x, y, -19.6), (x, y, -26), r, r, GUN) + tube((x, y, -26), (x, y, -31), r, r * .4, GUN))
        out.band("base", "dmg", lambda t: tube((x, y, -17), (x, y, -19.6), r * 1.16, r * 1.16, t))
    x = -12.4
    out.broken("base", "dmg", tube((x, 3.4, -8), (x, 3.4, -18), 2.2, 2.7, (TEAM[0],) + RUST[1:], 6) + tube((x, 3.4, -17.6), (x - 2.6, 2.4, -26), 2.6, 1.3, RUST, 6))


def rack(out, spec):
    """Rate of fire: a box on each side of the ridge with two small torpedoes ready ahead of it. Scrap: one torn open."""
    for s in (1, -1):
        x, y = s * 5.9, DECK + 1.7
        out.body("base", "rate", wedge((x - 2.7, DECK - .2, -13), (x + 2.7, DECK + 4.4, -2), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .5, .5, 1, 1.4)
                 + sum((tube((x + d, y, -12.5), (x + d, y, -19), 1.25, 1.25, GUN, 6) + tube((x + d, y, -19), (x + d, y, -22), 1.25, .4, GUN, 6) for d in (-1.35, 1.35)), []))
        out.band("base", "rate", lambda t: wedge((x - 2.4, DECK + 4.2, -9.4), (x + 2.4, DECK + 4.8, -6), t, .2, .2))
    out.broken("base", "rate", box((-8.6, DECK + .2, -12), (-3.4, DECK + 3.6, -3), (TEAM[0],) + RUST[1:], .85, .18) + tube((-6, DECK + 1.6, -11), (-7.8, DECK + 1, -20), 1.3, 1.1, RUST, 6))


def plate(s, edge, y0, y1, draw, tx):
    """A slab on a wing: `edge` its four corners (x out, z), its top drawn in to the middle by `draw`."""
    e = np.array(edge, float)
    c = e.mean(0)
    top = c + (e - c) * draw
    return solid([[s * x, y0, z] for x, z in e] + [[s * x, y1, z] for x, z in top], parts._BOX, tx)


def armour(out, spec):
    """A thick plate over each wing of the hull, all in the player's colour as it covers that. Scrap: a loose sheet."""
    for s in (1, -1):
        out.body("base", "arm", plate(s, [(9, -4.6), (15.2, -4.6), (18.2, 1.4), (9, 12)], DECK - 1.4, DECK + 2.6, .84, PLATE))
        out.band("base", "arm", lambda t: plate(s, [(10.2, -1), (15.4, -1), (16.4, 2), (10.2, 4.2)], DECK + 2.4, DECK + 3.2, .97, t))
    out.broken("base", "arm", box((-16, DECK + .3, -4.5), (-8.8, DECK + 1.4, 6), TEAM, .9, .12) + box((-14.4, DECK + 1.4, -3), (-11, DECK + 2.6, 1.6), RUST, 1, .12))


def rockets(out, spec):
    """Speed: two rockets along the back of the ridge, over the gap between the booms. Scrap: a splint on a fin."""
    faces, bands = wedge((-3.4, DECK - .2, 4.4), (3.4, SPINE + 2.6, 12), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .5, .5, 2, .5), []
    for s in (1, -1):
        p, q = np.array([s * 2.2, SPINE + 2, 7]), np.array([s * 2.7, SPINE + 5, 25])
        at = lambda k: p + (q - p) * k
        faces = faces + tube(p, at(.58), 1.9, 2.1, GUN) + tube(at(.74), q, 2.2, 2.6, GUN, 8, HEAT)
        bands.append((at(.58), at(.74)))
    out.body("base", "spd", faces)
    out.band("base", "spd", lambda t: sum((tube(a, b, 2.5, 2.5, t) for a, b in bands), []))
    out.broken("tail1", "spd", box((-6.2, 5.6, 26), (-1.8, 7.4, 34.6), RUST, 1, -.9) + box((-5.6, 6.6, 28), (-2.4, 9.6, 31), RUST, 1, -.9))


def tank(out, spec):
    """Repair: a nano tank along the ridge, behind the canopy."""
    y, a, b, r = SPINE + 2.2, -12, 3.6, 2.8
    out.body("base", "rep", wedge((-2, SPINE - .2, -9.6), (2, SPINE + 1, 1.4), GUN) + tube((0, y, a + 2.8), (0, y, a), r * 1.08, r * .7, TEAM)
             + tube((0, y, b - 2.8), (0, y, b), r * 1.08, r * .7, TEAM) + tube((0, y, a + 2.8), (0, y, b - 2.8), r, r, NANO))
    out.band("base", "rep", lambda t: tube((0, y, a + 2.2), (0, y, a + 3.6), r * 1.17, r * 1.17, t) + tube((0, y, b - 3.6), (0, y, b - 2.2), r * 1.17, r * 1.17, t))


def crest(out, spec):
    """Legendary: a gold fin at the end of each wing of the hull."""
    for s in (1, -1):
        out.legendary("base", wedge((s * 14.6 - .6, DECK - .4, -2.6), (s * 14.6 + .6, DECK + 8.4, 3.6), stripe(LEGENDARY), .25, .25, 2, .5, 3.2))


SPEC = dict(mat=SKIN, makers=dict(dmg=torpedoes, rate=rack, arm=armour, spd=rockets, rep=tank), crest=crest)

# ---- the picture: the game's own shows it flying. A stance can only turn pieces, not slide them, so `scene` draws the unit itself on the cleaned
# sky, and `foot` keeps the one that make_files draws out of the frame.

# where its own script puts the pieces in the air
FLYING = {"wing1": (-6.5, 0, 12.75), "wing2": (6.75, 0, 13), "tail1": (-4.62, 0, 0), "tail2": (5, 0, 0)}
CAMERA = {64: (1.03, 38.9, 35.2), 128: (1.56, 68.6, 71.2)}  # pixels a model unit, and where the model's origin stands, in each picture
YAW, EL, FAR = 3.787, .386, 371
now = dict(mods=(), tier=1)  # what `picture` is drawing: it calls adjust just before scene
skies = {}


def flying(unit, mods, tier, team=None):
    """The unit's triangles with its wings and booms out. Those of a piece are the ones that turn with it. In the pictures its camouflage is
    darker, as in the original."""
    khaki = [parts.skin(n) for n in ("descamo1", "descamo2", "descamo3", "descamo4")] if team is None else []
    out = unit.triangles(mods, tier, team=team)
    turned = {piece: unit.triangles(mods, tier, {piece: (0, 40, 0)}, team) for piece in FLYING}
    for i, (v, uv, tex, c) in enumerate(out):
        if tex is not None and any(np.array_equal(tex, k) for k in khaki):
            tex = tex * .82
        for piece, by in FLYING.items():
            if np.abs(v - turned[piece][i][0]).max() > 1e-6:
                v = v + by
                break
        out[i] = (v, uv, tex, c)
    return out


def drawn(unit, mods, tier, size):
    """The unit on a clear picture of that size, where the original has it. What would come out of the frame is drawn smaller, and moved in."""
    scale, x, y = CAMERA[size]
    tris, edge = flying(unit, mods, tier), round(size / 32)
    cast = lambda s: view.raster(tris, YAW, s, el=EL, far=FAR)
    i, room = cast(scale), size - 2 * edge
    if tier != 1 and i.width > room:
        i = cast(scale * room / i.width)
    fx, fy = i.info["foot"]
    left, top = round(x - fx), round(y - fy)
    if tier != 1:
        left, top = (max(edge, min(size - edge - w, at)) for at, w in ((left, i.width), (top, i.height)))
    o = Image.new("RGBA", (size, size))
    o.paste(i, (left, top))
    return o


def sky(unit, size):
    """The original's sky with the unit taken out: the hole is filled in from its edges, and given the grain of the clouds below."""
    if size not in skies:
        from gui import pcx
        small = size <= 64
        p = np.array((unit.button() if small else pcx(f"unitpics/{unit.name}.pcx")).convert("RGB")).astype(float)
        n = len(p)
        if small:  # the button's own frame
            p[:2], p[-2:], p[:, 0], p[:, -1] = p[2], p[-3], p[:, 1], p[:, -2]
        r, g, b = p[..., 0], p[..., 1], p[..., 2]
        inside = np.zeros((n, n), bool)
        x0, y0, x1, y1 = (1, 10, 63, 47) if small else (7, 25, 79, 67)
        inside[y0:y1, x0:x1] = True
        gone = inside & (b < np.maximum(r, g) + 25) & (b < 200)
        gone = np.array(Image.fromarray((gone * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0
        shape = drawn(unit, (), 1, size).getchannel("A").resize((n, n), Image.BILINEAR)
        gone |= np.array(shape.filter(ImageFilter.MaxFilter(3))) > 100
        q = p.copy()
        q[gone] = p[~gone].mean(0)
        for _ in range(1500):
            e = np.pad(q, ((1, 1), (1, 1), (0, 0)), "edge")
            q[gone] = ((e[:-2, 1:-1] + e[2:, 1:-1] + e[1:-1, :-2] + e[1:-1, 2:]) / 4)[gone]
        soft = np.array(Image.fromarray(p.astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(float)
        low = round(n * .72)
        rows = low + np.arange(n) % (n - 3 - low)
        q[gone] += .6 * (p - soft).mean(2, keepdims=True)[rows][gone]
        skies[size] = Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)).resize((size, size), Image.LANCZOS)
    return skies[size].copy()


def scene(unit, size):
    b, i = sky(unit, size), drawn(unit, now["mods"], now["tier"], size)
    a = np.array(i).astype(float)
    a[..., :3] = np.clip((a[..., :3] - 80) * 1.25 + 48, 0, 255)
    i = Image.fromarray(a.astype(np.uint8), "RGBA")
    b.paste(i, (0, 0), i)
    return b


PICTURE = dict(
    yaw=YAW, el=EL, far=FAR, scale=.2, foot=(-900, -900), shadow=False, scene=scene,
    paint={"32xlogos": "descamo1", "solid3a": "descamo2", "core32lt": "graynoise4", "colorsmd": "graynoise2", "metal3b": "graynoise4", "metal3d": "graynoise4", "camob4": "descamo1"},
)


def adjust(mods, tier):
    now.update(mods=tuple(mods), tier=tier)
    return {}
