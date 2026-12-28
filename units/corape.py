"""Rapier: a gunship. Its wings stand up on the ground and lie down flat in the air, turning about the hull's edges, so what goes with a wing is
given here as it is at rest: the face that looks at the hull is its top in the air. Its guns are three barrels that turn about their middle by
thirds as they fire, so what goes with them is round. None of the stock parts suits an aircraft, so all are made here."""
import numpy as np
from PIL import Image, ImageFilter

import parts
import view
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

SKIN = ("corcam5b", "corcam5c", "corcam5d", "corcam5c")
PLATE = ("graynoise3",) * 4  # for what turns over with a wing: no side of it is always underneath
STEEL = ("graynoise1", "graynoise2", "graynoise2", "graynoise4")
OUT = {"winga": (0, 0, -90), "wingb": (0, 0, 90)}  # the wings as it flies
SPEC = dict(mat=SKIN, moves=[OUT, {**OUT, "base": (0, 180, 0)}, {**OUT, "gun1": (0, 0, 60), "gun2": (0, 0, 60), "base": (12, 90, 15)}, {"winga": (0, 0, -45), "wingb": (0, 0, 45)}])
SIDES = ((1, "wingb", "gun2"), (-1, "winga", "gun1"))  # its left is +x


def cannon(out, spec):
    """Damage: one big barrel in place of each gun's three. Scrap: a bent one."""
    for s, _, gun in SIDES:
        x, y = s * 7.5, 3.5
        out.body(gun, "dmg", tube((x, y, -11.2), (x, y, -16.4), 2.5, 2.3, GUN, 12) + tube((x, y, -18), (x, y, -19.6), 1.9, 1.9, GUN, 12) + tube((x, y, -19.6), (x, y, -23.4), 2.5, 2.8, STEEL, 12) + tube((x, y, -23.2), (x, y, -23.6), 1.8, 1.8, STEEL, 12, BORE))
        out.band(gun, "dmg", lambda t: tube((x, y, -16.4), (x, y, -18), 2.75, 2.75, t, 12))
    out.broken("gun1", "dmg", tube((-7.5, 3.5, -11.2), (-7.5, 3.5, -15.6), 2.5, 2.2, RUST, 6) + tube((-7.5, 3.5, -15.2), (-9.4, 2, -20.6), 1.7, 1.5, RUST, 6))


def twin(out, spec):
    """Rate of fire: a twin gun and its ammunition on the deck above each gun. Scrap: one, jammed."""
    for s, _, _ in SIDES:
        x, y = s * 7.5, 7.7
        out.body("base", "rate", wedge((x - 2.4, 5.1, -10.2), (x + 2.4, 9.3, -2.6), TEAM, .5, .5, .9, 1.2)
                 + tube((x - 1.2, y, -9.6), (x - 1.2, y, -17.4), 1.05, 1, STEEL, 8, BORE) + tube((x + 1.2, y, -9.6), (x + 1.2, y, -17.4), 1.05, 1, STEEL, 8, BORE))
        out.band("base", "rate", lambda t: wedge((x - 1.9, 9.25, -7.6), (x + 1.9, 9.75, -5), t))
    out.broken("base", "rate", box((-9.8, 5, -9.6), (-5.2, 8, -3), (TEAM[0],) + RUST[1:], .85, .22) + tube((-7.4, 7, -9), (-8.8, 5.9, -16), 1.1, 1, RUST, 6))


def slab(s, plan, tx, low, high, inset=0.):
    """A flat piece on a wing: `plan` its corners (out from the hinge, z), from `low` to `high` above what is its top in the air."""
    skin = lambda h: 10 + h * .041
    c = np.array(plan, float).mean(0)
    lid = [np.array(p) + (c - p) / np.linalg.norm(c - p) * inset for p in np.array(plan, float)]
    v = [(s * (skin(h) - low), 3.3 + h, z) for h, z in plan] + [(s * (skin(h) - high), 3.3 + h, z) for h, z in lid]
    return solid(v, parts._BOX, tx)


UNDER = ((1.6, -2.6), (10.8, 14.6), (10.8, 20.4), (1.6, 16.8))


def plates(out, spec):
    """Armour: a thick plate on each wing, clear of the tail fins when the wings are up, and one on its other face, which is what shows of it on
    the ground. Scrap: loose patches."""
    for s, wing, _ in SIDES:
        out.body(wing, "arm", slab(s, ((2.4, -2), (10.4, 12.6), (10.4, 18.8), (2.4, 16)), PLATE, -.9, 1.7, .9) + slab(s, ((3.5, 2), (9, 12.4), (9, 16.8), (3.5, 14.6)), TEAM[:1] * 4, 1.6, 1.9))
        out.body(wing, "arm", slab(s, UNDER, PLATE, -1, -3, 1) + slab(s, ((3.4, 2), (9.2, 13.2), (9.2, 18.4), (3.4, 15.8)), TEAM[:1] * 4, -2.8, -3.2))
        out.band(wing, "arm", lambda t: slab(s, ((5, 5), (7.4, 9.7), (7.4, 17.6), (5, 16.5)), t, -2.9, -3.5))
        out.band(wing, "arm", lambda t: slab(s, ((5, 5.2), (7.4, 9.7), (7.4, 17), (5, 16.2)), t, 1.8, 2.2))
        if s < 0:
            out.broken(wing, "arm", slab(s, ((2.6, 1), (10, 11), (9, 18), (3.4, 13.6)), RUST, -.4, .9) + slab(s, ((4.6, 2.6), (11.4, 14), (8.4, 15.6), (4, 9)), RUST, .8, 1.7))


def engines(out, spec):
    """Speed: a pair of jets between the tail fins. Scrap: one, crushed."""
    for s, _, _ in SIDES:
        x, y = s * 3, 6.9
        out.body("base", "spd", wedge((x - 1.7, 3.7, 5.4), (x + 1.7, 6.4, 13.6), (TEAM[0], VENT[1], TEAM[2], VENT[3])) + tube((x, y, 12.6), (x, y, 4), 2.4, 2, TEAM, 8, BORE)
                 + tube((x, y, 14.2), (x, y + .3, 19.4), 2.3, 2.8, GUN, 8, HEAT))
        out.band("base", "spd", lambda t: tube((x, y, 12.6), (x, y, 14.2), 2.75, 2.75, t))
    out.broken("base", "spd", tube((-3, 6, 5), (-3, 6, 11), 2.1, 2.4, TEAM, 6) + tube((-3, 6, 11), (-3, 6, 12.6), 2.2, 2.2, RUST, 6) + tube((-3, 6, 12.2), (-4.6, 5.2, 17.4), 2.1, 1.5, RUST, 6))


def tank(out, spec):
    """Repair: a nano tank across the spine, behind the cockpit."""
    y, z = 8.9, -1.4
    out.body("base", "rep", wedge((-2.4, 5, z - 2), (2.4, 7.4, z + 2), GUN, .3, .3) + tube((-3, y, z), (3, y, z), 2.6, 2.6, NANO)
             + tube((-5, y, z), (-3, y, z), 2, 2.9, TEAM) + tube((5, y, z), (3, y, z), 2, 2.9, TEAM))
    out.band("base", "rep", lambda t: tube((2.2, y, z), (3.1, y, z), 3.1, 3.1, t) + tube((-2.2, y, z), (-3.1, y, z), 3.1, 3.1, t))


def crest(out, spec):
    """Legendary: a gold tip on each tail fin."""
    for s, _, _ in SIDES:
        x = s * 7.5
        out.legendary("base", wedge((x - .7, 8.9, 14.4), (x + .7, 15.6, 22), stripe(LEGENDARY), .3, .3, 1.6, 1, 4.4))


SPEC.update(makers=dict(dmg=cannon, rate=twin, arm=plates, spd=engines, rep=tank), crest=crest)

# ---- the picture

SAME_SKY = ("corca", "armca", "corveng", "corshad", "armatlas", "armpnix", "armlance", "coraca", "armbrawl", "corape")
BUTTON = (7, 10, 78)  # the piece of the large picture that the button is: its left, top and size, of 96
skies = {}


def sky(unit, size):
    """The original's own sky, and where the unit is in it, what the other nine of the game's pictures with the same sky have there. Where fewer than
    three of them agree there is always an aircraft in the way, and the clouds round it are drawn together."""
    if size not in skies:
        import make_files
        s = np.array([np.array(make_files.pcx(f"unitpics/{n}.pcx").convert("RGB")) for n in SAME_SKY])
        key = s.astype(int) @ (65536, 256, 1)
        votes = (key[:, None] == key[None]).sum(1)
        p = np.take_along_axis(s, votes.argmax(0)[None, ..., None], 0)[0].astype(float)
        hole = np.array(Image.fromarray(((votes.max(0) < 3) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)))[..., None] > 0
        q = np.where(hole, p[~hole[..., 0]].mean(0), p)
        for _ in range(1500):
            e = np.pad(q, ((1, 1), (1, 1), (0, 0)), "edge")
            q = np.where(hole, (e[:-2, 1:-1] + e[2:, 1:-1] + e[1:-1, :-2] + e[1:-1, 2:]) / 4, p)
        clean, small = Image.fromarray(q.astype(np.uint8)), size <= 64
        o, (x, y, w) = (unit.button() if small else make_files.pcx(f"unitpics/{unit.name}.pcx")).convert("RGB"), BUTTON
        if small:
            clean = clean.resize((64, 64), Image.BILINEAR, box=(x, y, x + w, y + w))
        f, k = PICTURE if small else PICTURE["large"], o.width / 64
        i = view.raster(unit.triangles((), 1, OUT), PICTURE["yaw"], f["scale"] * k, el=PICTURE["el"], far=PICTURE["far"])
        there = Image.new("L", o.size)
        there.paste(255, (round(f["foot"][0] * k - i.info["foot"][0]), round(f["foot"][1] * k - i.info["foot"][1])), i.getchannel("A"))
        o.paste(clean, (0, 0), there.filter(ImageFilter.MaxFilter(7)))
        skies[size] = o.resize((size, size), Image.LANCZOS)
    return skies[size].copy()


PICTURE = dict(yaw=3.595, el=.42, far=1000, scale=1.275, foot=(42.2, 37.5), stance=OUT, shadow=False, scene=sky, light=(80, 1.3, 74),
               large=dict(scale=1.018, foot=(39.3, 37.3)),  # it is farther off in the large picture
               paint={"32xlogos": "noise6d", "32xgouraud": "noise6d", "solid3a": "noise6d", "solid3b": "noise6d", "corv01b": "corv4c", "corv01c": "corv4c"})


def adjust(mods, tier):
    """The barrels would come out of the right side of the frame."""
    if tier and "dmg" in mods:
        return dict(scale=1.16, foot=(38.4, 36.6), large=dict(scale=1.018, foot=(38, 37)))
    if tier and "rate" in mods:
        return dict(scale=1.2, foot=(40, 37.5))
    return {}
