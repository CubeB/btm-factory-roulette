"""Zeus: it carries its lightning gun on its back and draws it to shoot. Its script hides the one or the other, but not our pieces, so the
gun's parts sit on the right forearm, which points where the gun does: under the drawn gun, and as an arm cannon while the gun is away."""
import parts
from parts import BORE, GUN, HEAT, LEGENDARY, NANO, RUST, TEAM, VENT, box, stripe, tube, wedge

ARM = "rloarm"  # hangs at rest, so its parts point down there, and end at the ground


def damage(out, spec):
    """A wide barrel round the forearm with a heavy muzzle. Scrap: a patched stub."""
    at = lambda y: (-10.9, y, 2.5)
    out.body(ARM, "dmg", tube(at(14.4), at(12.2), 3.5, 3.7, TEAM) + tube(at(12.2), at(7.6), 3.7, 3.9, spec["mat"]) + tube(at(6.2), at(5), 3.3, 3.3, GUN) + tube(at(5), at(.3), 4, 4.5, GUN, 8, BORE))
    out.band(ARM, "dmg", lambda t: tube(at(7.6), at(6.2), 4.25, 4.25, t))
    out.broken(ARM, "dmg", tube(at(11), at(6), 3.7, 3.5, RUST, 6) + tube(at(6), (-11.8, .6, .9), 2.2, 2.1, RUST, 6))


def rate(out, spec):
    """A second barrel on the outside of the forearm, with an ammo box at its breech. Scrap: a jammed feed hanging off."""
    x = -16.6
    out.body(ARM, "rate", tube((x, 8, 1.6), (x, .3, 1.6), 1.6, 1.5, GUN, 8, BORE) + box((x, 8.6, .6), (-12.4, 10.6, 3.6), GUN)
             + wedge((x - 2, 7.2, -1.6), (x + 2, 14.4, 5.4), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .5, .5, .6, .6))
    out.band(ARM, "rate", lambda t: wedge((x - 2.3, 9.4, -1.9), (x + 2.3, 11, 5.7), t, .1, .1, .1, .1))
    out.broken(ARM, "rate", box((-16.6, 6.4, 0), (-12.6, 12, 4.6), (TEAM[0],) + RUST[1:], .85, .3) + box((-16.4, 1.4, 1), (-14, 7, 3.4), RUST, 1, -.2))


def armour(out, spec):
    """The stock plates, with Legendary's fins further out and upright, clear of the gun on its back."""
    parts.armour(out, spec)
    for s, piece in ((-1, "ruparm"), (1, "luparm")):
        lo, hi = sorted((s * 10.6, s * 12.4))
        del out.of[piece, None, (LEGENDARY,)]
        out.legendary(piece, wedge((lo, 25, -2.2), (hi, 34.4, 3), stripe(LEGENDARY), .35, .35, 1.6, .6, .6))


def speed(out, spec):
    """Two stacks on the pack, tall enough to be seen over the head. Scrap: the stock splint."""
    at = lambda s, k: (s * (3.1 + 1.5 * k), 23 + 13.4 * k, 12.2 + 2.6 * k)
    faces = wedge((-4.9, 20.4, 9.8), (4.9, 27.4, 13.6), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .4, .4, 0, 1)
    for s in (1, -1):
        faces += tube(at(s, 0), at(s, .5), 2, 2, TEAM) + tube(at(s, .5), at(s, .74), 1.7, 1.7, GUN) + tube(at(s, .87), at(s, 1), 2.1, 2.4, GUN, 8, HEAT)
    out.body("torso", "spd", faces)
    out.band("torso", "spd", lambda t: sum((tube(at(s, .72), at(s, .87), 2.3, 2.3, t) for s in (1, -1)), []))
    stock = parts.Parts()
    parts.speed(stock, spec)
    out.broken("lleg", "spd", stock.of["lleg", "spd", (parts.SCRAP,)])


def repair(out, spec):
    """The stock tank, wider and higher: seen past the head, and with enough of the player's colour to make up for what it hides."""
    y, z = 31, 8.6
    out.body("torso", "rep", wedge((-3.4, 27.6, z - 1.6), (3.4, 30.2, z + 1.6), TEAM, .4, .4) + tube((-2.1, y, z), (2.1, y, z), 2.3, 2.3, NANO)
             + sum((tube((s * 5.2, y, z), (s * 2.1, y, z), 2.1, 2.6, TEAM) for s in (1, -1)), []))
    out.band("torso", "rep", lambda t: sum((tube((s * 2, y, z), (s * 2.9, y, z), 2.8, 2.8, t) for s in (1, -1)), []))


SPEC = dict(
    guns=[dict(at=(-10.8, 1, 2.3), r=2, piece=ARM, way="down")],
    pads=[dict(at=(-9.2, 27.5, .9), size=(6.4, 5.2), piece="ruparm"), dict(at=(9.2, 27.5, 1.9), size=(6.4, 6.6), piece="luparm")],
    back=dict(half=4.4, low=19.5, high=28, z=10, piece="torso"),
    leg=dict(at=(5.5, 6, 1), piece="lleg"),
    mat=("arctcam1", "arctcam2", "arctcam3", "arctcam4"),
    makers={"dmg": damage, "rate": rate, "arm": armour, "spd": speed, "rep": repair},
    moves=[
        {"rthigh": 17, "lthigh": -49, "lleg": 32, "rleg": 17, "ruparm": -18, "luparm": 28, "rloarm": -46, "lloarm": -60, "gun": 0},   # walking
        {"rthigh": -49, "lthigh": 12, "lleg": 29, "rleg": 33, "ruparm": 15, "luparm": -18, "rloarm": -46, "lloarm": -60},
        {"ruparm": 3, "rloarm": -95, "luparm": -44, "lelbow": (0, 0, 45), "lloarm": (0, 0, 46)},   # aiming
        {"torso": (0, 60, 0), "ruparm": 3, "rloarm": -95, "luparm": -44, "lelbow": (0, 0, 45), "lloarm": (0, 0, 46)},
    ],
)

PICTURE = dict(
    yaw=3.9, el=.68, far=95,
    scale=1.42, foot=(33.7, 54.8),
    clear=(1, 12), top=13,
    large=dict(scale=.9, foot=(33.5, 47.6), shadow=[(-2, 2), (4, -5), (14, -7), (27, 4), (25, 9), (12, 6), (2, 4)]),
    light=(84, 1.35, 84),
    # the original's shoulders are blue with a white side, its forearms white and ribbed, its pack olive, and its face dark
    paint={"graynoise1": "metal1b", "rockcam1": "arm07c", "rockcam3": "graynoise2", "armcam2b": "corsea5a", "metal3c": "graynoise4", "32xlogos": "camod01",
           "colorslt": "graynoise4", "corve01a": "graynoise4", "metal3a": "graynoise2", "corve02a": "graynoise2"},
    shadow=[(-3, 3), (5, -8), (20, -12), (40, 3), (40, 14), (18, 10), (4, 6)],
    hide=["flash", "gun"],
)


def adjust(mods, tier):
    """The right arm raised a little to show the barrels on it, and all of it smaller with parts that stand up or out."""
    if not mods:
        return {}
    arm = tier and {"dmg", "rate"} & set(mods)
    if tier and "spd" in mods:
        out = dict(scale=1.13 if arm else 1.24, foot=(33.7, 51.2 if arm else 55.5))
    else:
        out = dict(scale=1.21, foot=(33.7, 51.3)) if arm and tier == 5 else dict(scale=1.25, foot=(33.7, 50.8)) if arm else dict(scale=1.3 if tier == 5 else 1.36)
    if arm:
        out["stance"] = {"ruparm": -8, "rloarm": -30}
    return out
