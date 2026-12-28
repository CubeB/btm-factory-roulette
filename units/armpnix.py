"""Phoenix: a heavy bomber. Its outer wings lie inside the hull's own wings at rest, and slide 17 units out and 4 back in the air, so every part
is on the hull, or outside its wings, clear of them. Its bombs come from its belly and its laser turret is under that, where nobody looking down
could see a part, so more damage is a heavy bomb under each wing and a faster rate a rack of small ones."""
import numpy as np
from PIL import Image, ImageFilter

import parts
import view
from parts import GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

SKIN = ("descamo1", "descamo4", "descamo3", "corv07c")
WING, RIDGE = 3.1, 11.2                    # the tops of the hull's wings, and of its ridge


def roof(x, z):
    """The height of the hull's slopes, which go down from the ridge to the shoulders, and ahead of z -6.4 to the nose too."""
    return RIDGE - (x - .2) * .433 + min(z + 6.4, 0) * .283


def damage(out, spec):
    """A heavy bomb under each wing, its nose out ahead of the leading edge. Scrap: one bent and rusty."""
    for s in (1, -1):
        x, y, r = s * 10.4, .9, 2.7  # no lower than its own turret, which stands on the ground
        out.body("base", "dmg", tube((x, y, -4), (x, y, -12), 1.7, r, TEAM) + tube((x, y, -12), (x, y, -17.6), r, r, TEAM)
                 + tube((x, y, -20.4), (x, y, -23), r, r * .86, GUN) + tube((x, y, -23), (x, y, -26.6), r * .86, r * .25, GUN))
        out.band("base", "dmg", lambda t: tube((x, y, -17.6), (x, y, -20.4), r * 1.14, r * 1.14, t))
    out.broken("base", "dmg", tube((10.4, .9, -7), (10.4, .9, -18), 2.4, 2.8, (TEAM[0],) + RUST[1:], 6) + tube((10.4, .9, -17.6), (13, -.4, -24.6), 2.5, 1.1, RUST, 6))


def rate(out, spec):
    """A bomb rack on each of the hull's wings: a box, and two small bombs ready ahead of it. Scrap: one torn open."""
    for s in (1, -1):
        x, y = s * 13.1, WING + 2
        out.body("base", "rate", wedge((x - 2.5, WING - .2, -7), (x + 2.5, WING + 4.4, 4), TEAM, .4, .4, .8, 1.2)
                 + sum((tube((x + d, y, -6.6), (x + d, y, -13), 1.2, 1.2, GUN, 6) + tube((x + d, y, -13), (x + d, y, -15.6), 1.2, .35, GUN, 6) for d in (-1.3, 1.3)), []))
        out.band("base", "rate", lambda t: wedge((x - 2.2, WING + 4.2, -4), (x + 2.2, WING + 4.9, -.8), t, .2, .2))
    out.broken("base", "rate", box((10.6, WING + .3, -6), (15.4, WING + 3.8, 3), (TEAM[0],) + RUST[1:], .85, -.18) + tube((12.6, WING + 1.6, -5), (14.6, WING + .8, -13.6), 1.3, 1.1, RUST, 6))


def slab(s, plan, low, high, tx, draw=0.):
    """A sheet lying on the hull's slope: `plan` its four corners (x out, z), its top drawn in by `draw`."""
    c = np.array(plan, float).mean(0)
    top = [np.array(p) + (c - p) / np.abs(c - p) * draw for p in np.array(plan, float)]
    return solid([(s * x, roof(x, z) + low, z) for x, z in plan] + [(s * x, roof(x, z) + high, z) for x, z in top], parts._BOX, tx)


def armour(out, spec):
    """A thick plate over each slope of the hull, down to its shoulder, and another ahead of it. Scrap: a loose sheet."""
    whole, bow = ((3.4, -5.6), (10.6, -5.6), (10.6, 9.2), (3.4, 9.2)), ((2, -17), (7.2, -17), (9.9, -7), (2, -7))
    for s in (1, -1):
        out.body("base", "arm", slab(s, whole, -.7, 2.6, SKIN, 1.1) + slab(s, bow, -.7, 1.8, SKIN, .8) + slab(s, ((5.6, 1.6), (8.7, 1.6), (8.7, 6.6), (5.6, 6.6)), 2.3, 2.85, TEAM))
        out.band("base", "arm", lambda t: slab(s, ((5.2, -3), (9, -3), (9, -.2), (5.2, -.2)), 2.3, 3.1, t))
    out.broken("base", "arm", slab(1, ((3.6, -4), (10.8, -5.4), (10, 6), (4.4, 7.4)), .2, 1.3, RUST, .3) + slab(1, ((5, -1.6), (9.6, -2.6), (9, 3), (5.4, 3.4)), 1.2, 2.5, RUST, .2))


def speed(out, spec):
    """A rocket along each side of the tail, outside the fins. Scrap: one bent and rusty."""
    for s in (1, -1):
        p, q = np.array([s * 8, 7.2, 11]), np.array([s * 9.4, 8.6, 30])
        at = lambda k: p + (q - p) * k
        out.body("base", "spd", wedge((s * 8 - 2.6, 4, 9.6), (s * 8 + 2.6, 10, 16), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .5, .5, 1.6, .4)
                 + tube(at(.2), at(.6), 2.3, 2.5, GUN) + tube(at(.75), q, 2.6, 3.1, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube(at(.6), at(.75), 3, 3, t))
    out.broken("base", "spd", tube((8, 6.6, 11), (8.2, 6.8, 20), 2.3, 2.5, RUST, 6) + tube((8.2, 6.9, 19.6), (11.4, 5.4, 27), 2.3, 1.8, RUST, 6))


def repair(out, spec):
    """A nano tank along the ridge of the hull."""
    y, a, b, r = RIDGE + 1.7, -7, 9.4, 2.9
    out.body("base", "rep", tube((.2, y, a + 3), (.2, y, a), r * 1.06, r * .65, TEAM) + tube((.2, y, b - 3), (.2, y, b), r * 1.06, r * .65, TEAM)
             + tube((.2, y, a + 3), (.2, y, b - 3), r, r, NANO))
    out.band("base", "rep", lambda t: tube((.2, y, a + 2.4), (.2, y, a + 3.8), r * 1.15, r * 1.15, t) + tube((.2, y, b - 3.8), (.2, y, b - 2.4), r * 1.15, r * 1.15, t))


def crest(out, spec):
    """Legendary: a gold winglet on the end of each outer wing, outside the hull's when it is in."""
    for piece, lo, hi in (("wing2", 13.7, 14.7), ("wing1", -13.8, -12.8)):
        out.legendary(piece, wedge((lo, .7, 5.4), (hi, 9.6, 13.4), stripe(LEGENDARY), .25, .25, 2.4, 1, 3.4))


SPEC = dict(mat=SKIN, makers=dict(dmg=damage, rate=rate, arm=armour, spd=speed, rep=repair), crest=crest,
            moves=[{"gun": (0, 90, 0)}, {"gun": (0, 180, 0)}, {"gun": (30, -90, 0)}])

# ---- the picture: the game's own shows it flying with its wings out. A stance can only turn pieces, so `scene` draws the unit itself, wings out,
# on the cleaned sky, and `foot` keeps the one that make_files draws out of the frame.

OUT = {"wing1": (-16.9, 0, 4.4), "wing2": (17.4, 0, 4.6)}  # how far its script slides the wings
YAW, EL, FAR = 2.165, .68, 380
AWAY = (-900, -900)
now = dict(mods=(), tier=1)  # what `picture` is drawing: it calls adjust just before scene
skies = {}


def flying(unit, mods, tier):
    """The unit's triangles with its wings out (they are those that turn with them), and its own faces in the paint of the original picture:
    pale wings, and a dark hull that is pale on its far side."""
    khaki, camo, plain = parts.skin("descamo1"), [parts.skin(t) for t in SKIN[:3]], {t[0].tobytes() for t in unit.triangles((), 1)}
    out = unit.triangles(mods, tier)
    some = {piece: unit.triangles(mods, tier, {piece: (0, 40, 0)}) for piece in OUT}
    for i, (v, uv, tex, c) in enumerate(out):
        own, wing = v.tobytes() in plain, None
        for piece, turned in some.items():
            if np.abs(v - turned[i][0]).max() > 1e-6:
                wing = piece
        if own:
            n = np.cross(v[1] - v[0], v[2] - v[0])
            n = n / np.linalg.norm(n)
            mid = v.mean(0)
            n = n if n @ (mid - (.2, 1.8 if wing or mid[1] < 3.2 else 4, 0)) > 0 else -n
            if wing or v[:, 1].max() < 3.2:
                tex = khaki * ((.92, .92, .98) if n[1] > .9 else .3)
            elif abs(n[0]) > .75 or mid[2] < -19.2 or mid[2] > 26 or v[:, 1].max() > 11.3:
                tex = khaki * (.2, .19, .18)
            else:
                tex = khaki * ((.36, .33, .3) if mid[0] > 0 else (.82, .85, .95))
        elif any(np.array_equal(tex, t) for t in camo):  # the plates' sides have to stand out from the dark hull
            tex = np.minimum(tex * (1.05 if np.array_equal(tex, khaki) else 1.7), 255)
        elif tier == 0 and tex is None:  # and so does rust
            c = np.minimum(np.array(c) * 1.4, 255)
        out[i] = (v + OUT[wing] if wing else v, uv, tex, c)
    return out


def drawn(unit, mods, tier, size):
    """The unit on a clear picture of that size, where the original has it. The button is nearer than the large picture. What would come out of
    the frame is drawn smaller, and moved in."""
    k, tris = size / 64, flying(unit, mods, tier)
    scale, x, y = (.985, 27.3, 30.9) if size == 64 else (.814, 28.4, 37.1)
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
        hole = np.array(drawn(unit, (), 1, full).getchannel("A").filter(ImageFilter.MaxFilter(5))) > 0
        r, g, b = p[..., 0], p[..., 1], p[..., 2]
        odd = (b < 190) & (b < np.maximum(r, g) + 25)
        near = np.array(Image.fromarray((hole * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))) > 0
        hole |= np.array(Image.fromarray(((odd & near) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0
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
    b, i = sky(unit, size), drawn(unit, now["mods"], now["tier"], size)
    a = np.array(i).astype(float)
    a[..., :3] = np.clip((a[..., :3] - 80) * 1.3 + 74, 0, 255)
    i = Image.fromarray(a.astype(np.uint8), "RGBA")
    b.paste(i, (0, 0), i)
    return b


PICTURE = dict(yaw=YAW, el=EL, far=FAR, scale=.2, foot=AWAY, shadow=False, scene=scene)


def adjust(mods, tier):
    now.update(mods=tuple(mods), tier=tier)
    return {}
