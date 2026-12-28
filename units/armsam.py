"""Samson: a missile truck. The launcher turns above the bed, so what is on the hull stays under it or outside its circle."""
import parts


def tubes(out, spec):
    """The stock bigger barrels, with a Scrap one bent aside: drooping, it would hide the bed, which has the player's colour."""
    stock = parts.Parts()
    parts.damage(stock, spec)
    for (piece, mod, tiers), faces in stock.of.items():
        if tiers != (parts.SCRAP,):
            out._add(piece, mod, tiers, faces)
    x, y, z = spec["guns"][0]["at"]
    out.broken("launcher", "dmg", parts.tube((x, y + .8, z + 1.4), (x, y + .8, z - .4), 2, 1.9, parts.RUST, 6) + parts.tube((x, y + .8, z - .2), (x - 2.4, y + 1.9, z - 3.2), 1.3, 1.2, parts.RUST, 6))


def feeds(out, spec):
    """The stock second tubes and magazines, larger than the missile tubes ask for, or the launcher hides them."""
    stock = parts.Parts()
    parts.rate(stock, dict(spec, guns=[dict(g, r=2.25, at=(g["at"][0], 18.5, 1)) for g in spec["guns"]]))
    for (piece, mod, tiers), faces in stock.of.items():
        if tiers != (parts.SCRAP,):
            out._add(piece, mod, tiers, faces)
    # Scrap's magazine hangs off the launcher's side, and stays above the cab that it swings over
    out.broken("launcher", "rate", parts.box((-5.2, 16, -.8), (-2.2, 20.6, 4.4), (parts.TEAM[0],) + parts.RUST[1:], .85, -.3)
               + parts.tube((-3.8, 17.2, 0), (-6, 16.8, -4), 1.1, 1, parts.RUST, 6))
    for g in spec["guns"]:  # and the rarity's paint round their muzzles: that of the magazines is small in the button
        x, z = g["at"][0] + g["side"] * (2.25 * 1.75 + .4), 1
        out.band("launcher", "rate", lambda t: parts.tube((x, 18.2, z + .9), (x, 18.2, z - .6), 2.1, 2.1, t))


def stacks(out, spec):
    """An engine pod and an exhaust over the back of each track. On the tail, the launcher and the bed would hide them. The left one stays
    low: the long barrels swing over it."""
    for s, end in ((1, (15.9, 13.8, 21.8)), (-1, (-13.8, 20, 21))):
        a, b = sorted((s * 9.4, s * 13.6))
        p, q = parts.np.array([s * 11.7, 9.4, 16]), parts.np.array(end)
        at = lambda n: p + (q - p) * n
        faces = parts.wedge((a, 6.6, 13.7), (b, 11.6, 18.4), (parts.TEAM[0], parts.VENT[1], parts.TEAM[2], parts.VENT[3]), .5, .5, .8, .8)
        out.body("base", "spd", faces + parts.tube(at(0), at(.72), 1.9, 2.1, parts.GUN) + parts.tube(at(.86), q, 2.3, 2.6, parts.GUN, 8, parts.HEAT))
        out.band("base", "spd", lambda t: parts.tube(at(.7), at(.88), 2.6, 2.6, t))
    x, y, z = spec["leg"]["at"]
    out.broken("base", "spd", parts.box((x - 2, y - .4, z - 5), (x + 2.6, y + 1.8, z + 3.4), parts.RUST, .9, .16) + parts.box((x + 1.2, y - 5, z - 1.4), (x + 2.8, y + 1, z + 1.4), parts.RUST, 1, .12))


def tank(out, spec):
    """The nano tank lies across the bonnet, beside the cab. Across the back, as the stock one is, the launcher would hit it."""
    y, z, r = 12.7, -9.9, 2.1
    tube = lambda a, b, r0, r1, t: parts.tube((a, y, z), (b, y, z), r0, r1, t)
    out.body("base", "rep", parts.wedge((-.6, 10.4, z - 1.7), (7.2, 12, z + 1.7), parts.GUN, .4, .4) + tube(-.2, 6.8, r, r, parts.NANO)
             + tube(-2.6, -.2, r * .8, r * 1.1, parts.TEAM) + tube(9.2, 6.8, r * .8, r * 1.1, parts.TEAM))
    out.band("base", "rep", lambda t: tube(-.5, .7, r * 1.2, r * 1.2, t) + tube(5.9, 7.1, r * 1.2, r * 1.2, t))


SPEC = dict(
    guns=[dict(at=(.7, 18.5, 2.6), r=1.85, piece="launcher", side=-1), dict(at=(6.5, 18.5, 2.6), r=1.85, piece="launcher", side=1)],
    pads=[dict(at=(13, 7.8, 6.6), size=(6.5, 12), piece="base"), dict(at=(-13, 7.8, 6.6), size=(6.5, 12), piece="base")],
    leg=dict(at=(11.6, 7, -8.6), piece="base"),
    mat=("camod01", "camob2", "camob3", "noise6d"),
    makers={"dmg": tubes, "rate": feeds, "spd": stacks, "rep": tank},
)

PICTURE = dict(
    yaw=2.55, el=.62, far=95,
    scale=1.2, foot=(30, 41),
    clear=(1, 12), top=22, top_small=10, large_x=1,
    light=(80, 1.1, 68),
    hide=["flare1", "flare2"],
)


def adjust(mods, tier):
    if tier and {"spd", "arm"} & set(mods):
        return dict(scale=1.14, foot=(29.5, 41.5))
    return {}
