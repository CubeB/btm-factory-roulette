"""Slasher: a missile truck. The launcher turns above the bed, close behind the tall cab, so its own parts stay inside its circle (14.5 round
z 6.5) and what is on the hull stays out of it."""
import copy

from PIL import Image
import parts

GUN = "gun"


def tubes(out, spec):
    """Two fat launch tubes on top of the launcher. The stock barrels would go through the cab."""
    for x in (3.1, -3.1):
        at = lambda z: (x, 20.2, z)
        out.body(GUN, "dmg", parts.tube(at(8.5), at(-2.6), 2.3, 2.65, spec["mat"]) + parts.tube(at(-4.1), at(-6.6), 2.8, 3, parts.GUN, 8, parts.BORE)
                 + parts.wedge((x - 1.6, 14.8, -1), (x + 1.6, 18.6, 6), parts.GUN))
        out.band(GUN, "dmg", lambda t: parts.tube(at(-2.4), at(-4.3), 3.05, 3.05, t))
    out.broken(GUN, "dmg", parts.tube((2.2, 17, 7), (2.2, 17, 0), 2, 1.9, parts.RUST, 6) + parts.tube((2.2, 17, .4), (3.6, 19.4, -5), 1.4, 1.3, parts.RUST, 6))


def feeds(out, spec):
    """A second tube and its magazine at each side of the launcher, above the turret's cheeks."""
    for s in (1, -1):
        x = s * 8.2
        a, b = sorted((s * 5.8, s * 10.6))
        c, d = sorted((s * 4, s * 7))
        out.body(GUN, "rate", parts.wedge((a, 18.1, .6), (b, 23, 7.4), (parts.TEAM[0], parts.VENT[1], parts.TEAM[2], parts.VENT[3]), .6, .6, .8, .8)
                 + parts.wedge((c, 14.2, 2), (d, 19.2, 6), parts.GUN) + parts.tube((x, 20.8, 1.2), (x, 20.8, -5.4), 1.6, 1.6, parts.GUN, 8, parts.BORE))
        out.band(GUN, "rate", lambda t: parts.tube((x, 20.8, -2.8), (x, 20.8, -4.3), 1.95, 1.95, t) + parts.wedge((a + 1, 22.95, 2.6), (b - 1, 23.4, 5.4), t))
    out.broken(GUN, "rate", parts.box((5.6, 17.6, 0), (10.4, 21.4, 6), (parts.TEAM[0],) + parts.RUST[1:], .85, -.25) + parts.box((4, 14.4, 2), (6.4, 18.6, 5), parts.RUST))


def stacks(out, spec):
    """An engine pod and an exhaust on each of the bed's back corners, behind the launcher's circle."""
    for s in (1, -1):
        a, b = sorted((s * 8.4, s * 13.4))
        p, q = parts.np.array([s * 11, 10, 20.6]), parts.np.array([s * 13.2, 20.5, 23.6])
        at = lambda n: p + (q - p) * n
        out.body("base", "spd", parts.wedge((a, 7, 17.6), (b, 12.4, 23.4), (parts.TEAM[0], parts.VENT[1], parts.TEAM[2], parts.VENT[3]), .5, .5, .8, .8)
                 + parts.tube(at(0), at(.72), 1.9, 2.1, parts.GUN) + parts.tube(at(.86), q, 2.3, 2.6, parts.GUN, 8, parts.HEAT))
        out.band("base", "spd", lambda t: parts.tube(at(.7), at(.88), 2.6, 2.6, t))
    out.broken("base", "spd", parts.box((6.6, 7.2, -20), (11.4, 9.2, -13), parts.RUST, .9, -.2) + parts.box((10.6, .8, -17.5), (12.2, 8.6, -14.5), parts.RUST, 1, .12))


def tanks(out, spec):
    """A nano tank along each front mudguard, beside the bonnet: on the back it would be in the launcher's way."""
    for s in (1, -1):
        x, y, r = s * 9.2, 10, 2.1
        tube = lambda a, b, r0, r1, t: parts.tube((x, y, a), (x, y, b), r0, r1, t)
        out.body("base", "rep", tube(-13.4, -18.6, r, r, parts.NANO) + tube(-11.2, -13.4, r, r, parts.TEAM) + tube(-18.6, -21, r * 1.1, r * .75, parts.TEAM))
        out.band("base", "rep", lambda t: tube(-12.8, -14, r * 1.2, r * 1.2, t) + tube(-18, -19.2, r * 1.2, r * 1.2, t))


SPEC = dict(
    pads=[dict(at=(14.4, 5.3, 11.8), size=(4.6, 18), piece="base", drop=3.6), dict(at=(-14.4, 5.3, 11.8), size=(4.6, 18), piece="base", drop=3.6)],
    mat=("cocam12a", "cocam12b", "cocam12c", "cocam12d"),
    makers={"dmg": tubes, "rate": feeds, "spd": stacks, "rep": tanks},
)


# the original picture has camouflage on the bonnet, where the model has the player's colour
PAINT = {"corelogogouraud": "cocam12b", "32xgouraud": "cocam12c"}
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


def scene(unit, size):
    """The sown ground of the large picture for both: the button, a part of the same picture, has no column clear of the unit."""
    paint(False)
    plain = copy.copy(unit)
    plain.pose = {k: v for k, v in unit.pose.items() if k != "scene"}
    if size > 64:
        return plain.scene(size)
    return plain.scene(96).resize((size, size), Image.BICUBIC, box=(11.5, 15.3, 88.3, 92.1))


PICTURE = dict(
    yaw=2.55, el=.6, far=95,
    scale=1.18, foot=(30, 37.5),
    clear=(1, 12), top=22, large_x=1, scene=scene,
    light=(80, 1.2, 74),
    shadow=((-6, 4), (8, 0), (24, -20), (34, -20), (33, -6), (14, 8)),
    hide=["flare1", "flare2", "flare3"],
)


def adjust(mods, tier):
    paint(True)
    if tier and {"spd", "rep", "arm"} & set(mods):
        return dict(scale=1.1, foot=(29.5, 38.5))
    return {}
