"""Advanced Construction Kbot of the Core. To build, the case behind its torso slides out to the right and the one below to the left, both swing round to
point ahead, their doors go up and their guns come out. So the emitters are on the torso's sides where no case comes to stand, the exhausts and
the tank keep to the middle and behind, and the plates go with the cases and the legs."""
import copy
import struct

import parts
import sprites
from parts import GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, solid, stripe, tube, wedge

EDGED = (TEAM[0], "arm4b", "arm4c", "arm4c")        # the player's colour on top, the unit's own stripes round it


def slope(x0, x1, foot, ridge, u0, u1, low, high, tx, back=False, inset=0.):
    """A plate that lies on the slope of a case, whose middle edge is at height `foot` and whose ridge at `ridge`. It goes from u0 to u1 of the
    way up, from `low` to `high` above it. Where it reaches the ridge its end is upright, to meet the one behind it."""
    def at(x, u, h):
        y, z = foot + (ridge - foot) * u + .7 * h, 3.9 + 4.6 * u - .7 * h
        if u >= 1:
            y, z = y + .7 * h, 8.5
        return x, y, 17 - z if back else z
    i = inset
    d = 0 if u1 >= 1 else i * .15
    return solid([at(x0, u0, low), at(x1, u0, low), at(x1, u1, low), at(x0, u1, low), at(x0 + i, u0 + i * .15, high), at(x1 - i, u0 + i * .15, high),
                  at(x1 - i, u1 - d, high), at(x0 + i, u1 - d, high)], parts._BOX, tx)


def upper(x0, x1, u0, u1, low, high, tx, back=False, inset=0.):
    return slope(x0, x1, 27.4, 31.9, u0, u1, low, high, tx, back, inset)


def knee(s, tx, x0=3.6, x1=11.4, up=0.):
    """A cap over a front leg's knee, drawn in toward its point. With `up`, a stripe that stands so much out of it."""
    i, j = (0, 0) if up else (.8, .5)
    v = [(x0, 12.6, -4), (x1, 12.6, -4), (x1 - j, 8.3, -9.2), (x0 + j, 8.3, -9.2), (x0 + i, 14.8 + up, -4.2), (x1 - i, 14.8 + up, -4.2),
         (x1 - i - j, 9.9 + up * .6, -10.6 - up), (x0 + i + j, 9.9 + up * .6, -10.6 - up)]
    return solid([(s * x, y, z) for x, y, z in v], [(4, 5, 6, 7), (0, 1, 2, 3), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], tx)


def armour(out, spec):
    """A thick roof on the upper case, a plate on the back of the lower one, and a cap on each front knee."""
    for back in (False, True):
        out.body("rnanocase", "arm", upper(-6.2, 3.7, .06, 1, -.3, 1.9, EDGED, back, .6))
        out.band("rnanocase", "arm", lambda t: upper(-3.6, -1.6, .1, 1, 1.7, 2.3, t, back))
    out.legendary("rnanocase", wedge((1.4, 29.6, 6.6), (2.6, 38.8, 11.4), stripe(LEGENDARY), .2, .2, 1.8, .6, 2.2))
    out.body("lnanocase", "arm", slope(-3.7, 6.2, 17.9, 22.4, -.04, .72, -.3, 1.8, EDGED, True, .6))
    for s, piece in ((1, "lforeleg"), (-1, "rforeleg")):
        out.body(piece, "arm", knee(s, TEAM))
        out.band(piece, "arm", lambda t: knee(s, t, 6.5, 8.5, .4))
    out.broken("rnanocase", "arm", upper(-5.4, 1.6, .2, .9, .1, 1.3, RUST) + upper(-2.6, 4, .4, .75, 1.1, 2, (TEAM[0],) + RUST[1:]))


def building(out, spec):
    """An emitter on each side of the torso: low on its right, high on its left, where the open cases leave room."""
    for k, (x, y) in enumerate(((-6.6, 19.9), (6.4, 26.6))):
        s, z = 1 if x > 0 else -1, -2.6
        lo, hi = sorted((s * 3, x + s * 1.9))
        out.body("torso", "bld", wedge((lo, y - 2.1, z - .8), (hi, y + 2.1, 3.4), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .4, .4, .5, .4)
                 + tube((x, y, z), (x, y, z - 2.4), 1.7, 1.7, GUN) + tube((x, y, z - 3.8), (x, y, z - 8), 2.1, 1.1, NANO))
        out.band("torso", "bld", lambda t: tube((x, y, z - 2.4), (x, y, z - 3.8), 2.5, 2.5, t))
        if not k:
            out.broken("torso", "bld", box((-7, y - 1.2, -1), (-3, y + 1.2, 2), RUST) + tube((x, y, 2), (x, y - .4, -4), 2, 1.8, RUST, 6) + tube((x, y - .2, -3.6), (x - 1.4, y - 3.6, -8), 1.4, 1.2, RUST, 6))


def speed(out, spec):
    """A pack held out behind the cases, on a plate that goes between them, with two tall exhausts."""
    faces, bands = box((-1.8, 22.3, 3), (1.8, 22.9, 15), GUN) + wedge((-6, 18.6, 14.2), (6, 26.4, 17.4), VENT, .5, .5, 0, 1.2), []
    for x in (-3.6, 3.6):
        faces += tube((x, 22, 16.4), (x, 33, 17), 1.9, 1.9, GUN) + tube((x, 34.6, 17.1), (x, 38, 17.9), 2.1, 2.5, GUN, 8, HEAT)
        bands.append(((x, 33, 17), (x, 34.6, 17.1)))
    out.body("torso", "spd", faces)
    out.band("torso", "spd", lambda t: sum((tube(p, q, 2.4, 2.4, t) for p, q in bands), []))
    out.broken("rforeleg", "spd", box((-10.6, 2.2, -6.8), (-8.4, 10, -3.6), RUST, 1, -.2) + box((-10.4, 5, -9), (-4.4, 7, -3.6), RUST, 1, .14))


def repair(out, spec):
    """A nano tank across the top of the torso, ahead of the upper case."""
    y, z, l = 30.6, -.4, 5.2
    out.body("torso", "rep", wedge((-2.4, 25.6, z - 1.5), (2.4, 29.6, z + 2.4), GUN, .3, .3) + sum((tube((s * l, y, z), (s * l * .72, y, z), 1.8, 2.35, TEAM) for s in (1, -1)), [])
             + tube((-l * .72, y, z), (l * .72, y, z), 2.15, 2.15, NANO))
    out.band("torso", "rep", lambda t: sum((tube((s * l * .72, y, z), (s * l * .5, y, z), 2.6, 2.6, t) for s in (1, -1)), []))


SPEC = dict(
    mat=EDGED,
    makers={"bld": building, "arm": armour, "spd": speed, "rep": repair},
    moves=[{"torso": -12}, {"torso": (0, 60, 0)}, {"lcasedoor": (0, 0, 90), "rcasedoor": (0, 0, -90)}],
)

def badge():
    """A texture for the pictures only: the Core's badge in a worn red, which the original has on the nose."""
    data, frames = sprites.lib.tex["core32lt"]
    w, h, b = sprites.serve.pixels(data, frames[1])
    worn = [int(((sprites.pal - (c * .5 + 72)) ** 2).sum(1)[1:].argmin()) + 1 for c in sprites.pal]
    sprites.lib.tex["corack badge"] = struct.pack("<HHhhBBHII", w, h, 0, 0, 0, 0, 0, 0, 24) + bytes(4) + bytes(worn[c] for c in b), [0]
    return "corack badge"


_plain = []


def posed(on):
    """The badge on the nose alone, whose paint other faces have too. `adjust` puts it on just before the unit is drawn, and `scene` takes it off after."""
    serve = sprites.serve
    if _plain:
        serve.model = _plain.pop()
    if not on:
        return
    _plain.append(serve.model)
    model = serve.model

    def pieces(blob):
        got = model(blob)
        for p in got:
            if p["name"] == "torso":
                p["f"] = [dict(f, t="corack badge") if f["t"] == "colorslt" and all(p["v"][i][2] < -6 for i in f["i"]) else f for f in p["f"]]
        return got
    serve.model = pieces


def scene(unit, size):
    """The stock one."""
    posed(False)
    u = copy.copy(unit)
    u.pose = {k: v for k, v in unit.pose.items() if k != "scene"}
    return u.scene(size)


badge()
# the large picture has it at two thirds of the button's size
BIG = dict(scale=1.035, foot=(29.2, 48.3), shadow=((-4, .7), (5.3, -6), (22.7, -21.3), (26.7, -18.7), (26.7, -5.3), (9.3, .7)))

PICTURE = dict(
    yaw=3.742, el=.471, far=142,             # worked out from the corners of the original
    scale=1.553, foot=(35, 55.4), large_x=0,
    large=BIG,
    clear=(1, 8), top=21, top_small=5, scene=scene,
    light=(88, 1.5, 104),
    # the ribs of the upper case, and its darker steel elsewhere
    paint={"graynoise1": "corsea5b", "metal3c": "graynoise4", "corcam7c": "graynoise3", "colorslt": "graynoise2", "metal3a": "graynoise3"},
)


def adjust(mods, tier):
    """The roof, the exhausts and the fin stand higher than the upper case. The large picture has room for them as it is."""
    posed(True)
    if tier in (0, 1) or not mods:
        return {}
    scale, foot = (1.25, (34, 56)) if "spd" in mods or tier == 5 else (1.4, (34.6, 56)) if "arm" in mods else (1.5, (34, 55.4))
    return dict(scale=scale, foot=foot, large=dict(BIG, scale=BIG["scale"] * PICTURE["scale"] / scale))
