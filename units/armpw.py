"""Peewee: the unit the others were worked out from."""
import parts

SPEC = dict(
    # where the muzzles are, how thick the barrels are, and which of the model's pieces they move with
    guns=[dict(at=(8.5, 18.4, -12.9), r=1.9, piece="lloarm"), dict(at=(-8.5, 18.4, -12.9), r=1.9, piece="rloarm")],
    # what the armour covers: the middle of its top, its width and depth. team=True when it would hide the player's colour
    pads=[dict(at=(8.6, 22.3, 1), size=(6.2, 7), piece="luparm"), dict(at=(-8.6, 22.3, 1), size=(6.2, 7), piece="ruparm")],
    # the back, for the exhausts and the tank: half its width, its lowest and highest, and its rearmost
    back=dict(half=4.6, low=16, high=25, z=5.5, piece="torso"),
    leg=dict(at=(4, 6, 1.5), piece="lleg"),
    mat=("arctcam1", "arctcam2", "arctcam3", "arctcam4"),
)

PICTURE = dict(
    yaw=2.65, el=.5, far=95,                 # the camera of the original build picture
    scale=1.5, foot=(28, 50),                # pixels a model unit, and where the middle of its feet stands, in the 64 pixel button
    stance={"lloarm": 88, "rloarm": 88},     # degrees that pieces lean down from the model's rest
    clear=(1, 12), top=16,                   # the columns of the picture with only ground in them, and the rows of its horizon
    hide=["lfire", "rfire"],
)


def adjust(mods, tier):
    """What changes in the picture with the parts on it: the longer barrels would go into the ground, and big ones out of the frame."""
    if not tier:
        return {}
    out = dict(scale=1.46, foot=(28.5, 48)) if {"dmg", "arm", "rate"} & set(mods) else {}
    if "dmg" in mods:
        out["stance"] = {"lloarm": 74, "rloarm": 74}
    return out
