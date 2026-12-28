"""Tells what a unit's file needs to know of its model: every piece, where it is, its paint, and where its shots come from.

    uv run --no-project --with numpy --with pillow tell.py UNIT          prints it, and draws work/tell/UNIT.png: the model from the front, the
                                                                         side, above and behind, on a grid of 10 model units, with each piece named
"""
import sys
from collections import Counter
from pathlib import Path

sys.path[:0] = ["art", str(Path(__file__).resolve().parent.parent / "nanoslop/art")]
import numpy as np
from PIL import Image, ImageDraw
import look, sprites

name = sys.argv[1]
info = look.tdf(look.rd(f"units/{name}.fbi"))["unitinfo"]
place, faces = [], []
print(f"{name}: {info['name']}, {info.get('description')}; weapons", [info.get(f"weapon{i}") for i in (1, 2, 3) if info.get(f"weapon{i}")])
print("piece (parent) | where it is | x y z of its corners, least and most | textures (TEAM: the player's colour)")
for p in sprites.serve.model(sprites.lib.game.read(f"objects3d/{info['objectname'].lower()}.3do")):
    at = np.array(p["at"], float) + (place[p["parent"]][1] if p["parent"] >= 0 else 0)
    place.append((p["name"], at))
    v = np.array(p["v"], float).reshape(-1, 3) + at
    team = lambda t: "TEAM:" + t if t in sprites.lib.tex and len(sprites.lib.tex[t][1]) == 10 else t
    print(f"{p['name']} ({place[p['parent']][0] if p['parent'] >= 0 else '-'}) | {at.round(1).tolist()} | {v.min(0).round(1).tolist() if len(v) else ''} {v.max(0).round(1).tolist() if len(v) else ''} |",
          ", ".join(f"{team(t)} x{n}" for t, n in Counter(f["t"] or "plain" for f in p["f"]).most_common(6)))
    for f in p["f"]:
        t = sprites.tex(f["t"], 0) if f["t"] else None
        faces.append((np.array([v[i] for i in f["i"]]), np.array(t).reshape(-1, 3).mean(0) if t is not None else sprites.pal[f["c"]], len(place) - 1))
every = np.concatenate([f[0] for f in faces])
lo, hi = every.min(0), every.max(0)
k = min(12, 460 / (hi - lo).max())
S = Image.new("RGB", (1040, 1040), (60, 74, 50))
D = ImageDraw.Draw(S)
views = (("front (its left is on the right)", (0, 1), (1, 1), 2, -1), ("its left side (ahead is to the left)", (2, 1), (1, 1), 0, 1), ("above (ahead is up)", (0, 2), (1, -1), 1, 1), ("behind", (0, 1), (-1, 1), 2, 1))
for n, (text, (a, b), (sa, sb), depth, sign) in enumerate(views):
    ox, oy = 10 + n % 2 * 520, 10 + n // 2 * 520
    mid = (lo + hi) / 2
    to = lambda v: (ox + 250 + (v[a] - mid[a]) * sa * k, oy + 250 - (v[b] - mid[b]) * sb * k)
    for g in range(-200, 201, 10):
        for axis, m, s in ((0, a, sa), (1, b, sb)):
            q = 250 + (g - mid[m]) * s * k * (1 if axis == 0 else -1)
            if 0 < q < 500:
                D.line([(ox + q, oy), (ox + q, oy + 500)] if axis == 0 else [(ox, oy + q), (ox + 500, oy + q)], fill=(80, 96, 66) if g else (150, 160, 90))
                D.text((ox + q + 1, oy + 488) if axis == 0 else (ox + 1, oy + q), str(g), fill=(140, 150, 120))
    for pts, c, i in sorted(faces, key=lambda f: sign * f[0][:, depth].mean()):
        if len(pts) > 2:
            D.polygon([to(v) for v in pts], fill=tuple(int(x) for x in c), outline=(20, 20, 20))
    for i, (piece, at) in enumerate(place):
        mine = [f[0] for f in faces if f[2] == i]
        if mine:
            D.text(to(np.concatenate(mine).mean(0)), piece, fill=(255, 255, 0))
    D.text((ox + 4, oy + 2), text, fill=(255, 255, 255))
Path("work/tell").mkdir(parents=True, exist_ok=True)
S.save(f"work/tell/{name}.png")
