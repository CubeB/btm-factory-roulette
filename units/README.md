# Unit files

One file a unit, `units/NAME.py`, says where the roulette parts go on its model and how its build picture is posed. `armpw.py` (the Peewee)
is the model to follow. `art/parts.py` has the parts, `make_files.py` uses the file, and `check.py` shows and measures the result.

Coordinates are the model's own: x to the unit's **left**, y up, **-z ahead**. All places are in the whole model's space, at rest.

`SPEC`:
- `guns`: a dict a barrel: `at` the middle of its muzzle, `r` its radius, `piece` the model piece that moves with it, `way` "ahead" (default), "up",
  "down" or a vector. `team=True` when the sleeve would cover the player's colour. Left out if the unit has no weapon.
- `pads`: what armour plates cover: `at` the middle of the top of it, `size` (width across, depth along), `piece`; `drop` how far the outer skirt
  hangs (0: none); `side` 1 or -1 to say which way is out; `team=True` when the plate covers the player's colour.
- `back`: where exhausts and the repair tank stand: `half` its half width, `low`, `high`, `z` its rearmost, `piece`.
- `leg`: `at` and `piece`, where Scrap's splint goes (a leg, a wheel or track, a fin, a rudder).
- `emitters` (builders only): like guns, where the nano emitters go.
- `mat`: four textures of the unit's own: top, front, sides, underneath.
- `size_of_parts`: 1 is the Peewee's. Larger for a tank, a ship.
- `makers`: {"spd": function(out, spec), ...}: your own part in place of a stock one, when that doesn't suit the unit. Use `out.body`,
  `out.band`, `out.broken`, and the shapes `box`, `wedge`, `tube`. `crest`: function(out, spec) for an extra Legendary mark (the plates bring fins).

`PICTURE`: `yaw`, `el`, `far` the camera; `scale` pixels a model unit in the 64 pixel button; `foot` where the model's origin at the ground stands in it;
`stance` {piece: degrees or (pitch, turn, roll)}; `clear` two columns, 0 to 96, of the original picture with only ground in them over its whole height;
`top` the rows of the original's 96 above the ground (its horizon), `top_small` the same in the 64 pixel button; `shadow` False, or a polygon round the
foot in button pixels; `light` (dark, gain, light); `large_x` how far right to move it in the large picture; `hide` pieces not drawn (muzzle flashes);
`scene` function(unit, size) that returns a whole background when sowing the ground again doesn't work (sky, water).
`adjust(mods, tier)` returns what changes with parts on: mostly a smaller `scale` so they stay in the frame.

Also: SPEC `moves`, up to four stances like PICTURE's `stance` ({piece: degrees or (pitch, turn, roll)}) that the unit takes in a match, to see its
parts in on the check sheet. PICTURE `paint`, {texture: texture} for this unit's pictures only, over make_files.py's GREY table (never change GREY itself).
PICTURE `large`, dict(scale, foot, ...) for the large picture's own framing, in the 64 pixel button's units, when the original's two pictures differ.
