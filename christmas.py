"""Makes a copy of the Christmas mod that goes on top of this one: christmas.py XMAS OUT. XMAS is the btm-xmas checkout, which is only read.

Both mods change the models of the construction units and the decoy Commanders, and a player sees the later mod's. So the hats that
Christmas has on those are put on this mod's models, which have the parts for what was rolled. Everything else is Christmas's own.
"""
import json, os, shutil, sys
from pathlib import Path

xmas, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
sys.path.insert(0, str(xmas))
sys.dont_write_bytecode = True
from xmas.context import Context
from xmas.model import Model
from xmas.features import elves, hats

game = Path(os.environ.get("GAME", Path.home() / ".rwe/Data"))
ctx = Context(game_dir=game, cache_dir=out)
if out.exists():
    shutil.rmtree(out)
shutil.copytree(xmas / "christmas", out)
ours = {p.name.lower(): p for p in Path("dist/mod/objects3d").iterdir()}
written = Model.write
worn = {}
Model.write = lambda self: worn.setdefault(id(self), self) and written(self)  # keeps each model with the hat it was given
n = 0
for feature, names in ((hats, hats.HATS), (elves, elves.ELVES)):
    worn.clear()
    feature.build(ctx)
    for name, theirs in zip(names, list(worn.values()), strict=True):
        if name + ".3do" not in ours:
            continue
        model = Model(ours[name + ".3do"].read_bytes())
        for piece in theirs.pieces:
            if piece.added.faces:
                mine = model.piece(piece.name)
                if not {piece.vertices[i] for f in piece.faces for i in f} <= set(mine.vertices) or model.origin(mine) != theirs.origin(piece):
                    sys.exit(f"{name}: the piece {piece.name} is not the game's own, so its hat would be out of place")
                mine.added = piece.added
        (out / "objects3d" / f"{name}.3do").write_bytes(written(model))
        n += 1
both = {p["path"].lower() for p in json.loads((out / "mod.json").read_text())["parts"] if "path" in p} & {f"objects3d/{o}" for o in ours}
if len(both) != n:
    sys.exit(f"{len(both)} models are in both mods and {n} were given a hat")
print(f"{n} models with a hat and this mod's parts", file=sys.stderr)
