"""Makes the crate that a factory builds for a Buy or a Roll: its model, and a unit type for each price.

    uv run --no-project --with numpy --with pillow crate.py dist/mod
"""
import sys
from pathlib import Path

import make_files as m
import parts
from linnet import newell

SLOT_METAL, ROLL_METAL, ENERGY_FOR_METAL = ((150, 200, 275, 350), (300, 400, 550, 700)), (100, 250), 3  # slots.c and mod/panel.lua have the same
SECONDS = dict(roll=9, buy=11)
WORK = (90, 180)  # what a factory of each level does in a second

FBI = """[UNITINFO]
	{{
	UnitName={name};
	Version=1;
	Side=ARM;
	Objectname=RLCRATE;
	Designation=;
	Name={title};
	Description={about};
	FootprintX=2;
	FootprintZ=2;
	BuildCostEnergy={energy};
	BuildCostMetal={metal};
	MaxDamage=500;
	MaxWaterDepth=255;
	MaxSlope=255;
	MaxWaterSlope=255;
	EnergyUse=0;
	BuildTime={time};
	WorkerTime=0;
	BMcode=1;
	Builder=0;
	ThreeD=1;
	ZBuffer=1;
	NoAutoFire=1;
	SightDistance=60;
	RadarDistance=0;
	SoundCategory=NONE;
	EnergyStorage=0;
	MetalStorage=0;
	Category=ARM NOTAIR NOTSUB NOWEAPON ;
	TEDClass=TANK;
	Copyright=Copyright 1997 Humongous Entertainment. All rights reserved.;
	MaxVelocity=0.1;
	BrakeRate=1;
	Acceleration=0.1;
	TurnRate=100;
	canmove=1;
	canstop=1;
	DefaultMissionType=Standby;
	}}
"""


def model():
    """A steel crate with the player's colour round it and a ribbed lid."""
    steel, dark = ("metal3a", "metal3b", "metal3b", "noise6d"), parts.VENT
    faces = parts.box((-11, 0, -11), (11, 3, 11), dark)
    faces += parts.box((-10, 3, -10), (10, 8, 10), steel)
    faces += parts.box((-10.8, 8, -10.8), (10.8, 11, 10.8), parts.TEAM)
    faces += parts.box((-10, 11, -10), (10, 15, 10), steel)
    faces += parts.wedge((-11, 15, -11), (11, 18, 11), dark, 2, 2, 2, 2)
    for x in (-5.5, 0, 5.5):
        faces += parts.box((x - 1.4, 18, -7), (x + 1.4, 19.2, 7), parts.TEAM if not x else steel)
    out = []
    for points, tex in faces:
        q = [tuple(round(float(c) * m.ONE) for c in v) for v in points]
        if sum(a * b for a, b in zip(newell([list(map(float, v)) for v in points]), parts.ways[id(points)])) < 0:
            q = q[::-1]
        out.append((q, m.paint(tex), 1))
    return m.sharpen.write([dict(name="base", parent=-1, at=(0, 0, 0), sel=-1, faces=out)])


if __name__ == "__main__":
    to = Path(sys.argv[1])
    (to / "units").mkdir(exist_ok=True)
    (to / "objects3d/rlcrate.3do").write_bytes(model())
    for level in (0, 1):
        jobs = [(f"RLROLL{level + 1}", "Roll", "A random unit", ROLL_METAL[level], SECONDS["roll"])]
        jobs += [(f"RLBUY{level + 1}{k + 2}", f"Slot {k + 2}", "A new slot and a roll", metal, SECONDS["buy"]) for k, metal in enumerate(SLOT_METAL[level])]
        for name, title, about, metal, seconds in jobs:
            text = FBI.format(name=name, title=title, about=about, metal=metal, energy=metal * ENERGY_FOR_METAL, time=seconds * WORK[level])
            (to / "units" / f"{name.lower()}.fbi").write_text(text.replace("\n", "\r\n"), newline="")
