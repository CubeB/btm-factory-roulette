"""Checks a unit's file: draws everything there is to look at on one sheet, and measures what can be measured.

    uv run --no-project --with numpy --with pillow check.py UNIT [UNIT...]      writes work/check/UNIT.png and prints the measurements

The sheet, from the top:
 1. the game's build button and ours of the plain unit, four times as large: they should look the same but for detail. Then the game's build
    picture and our large one, three times and twice as large.
 2. each modifier's parts alone, at Advanced.
 3. some of Scrap's, Prototype's and Legendary's.
 4. the unit in a match at twice its size, from two sides: plain, with each modifier, and as a Legendary.
 5. all its parts on at once, turned round: what floats, sticks through or hides something shows here.
 6. when SPEC has `moves`: a Legendary with every part in each of those stances (aiming, walking, doors open, wings folded, turret turned).
"""
import math, sys
from pathlib import Path

import make_files as m
import numpy as np
from PIL import Image, ImageDraw
import factories, sprites, view

TEAM = {t for t, (d, f) in sprites.lib.tex.items() if len(f) == 10}


def team_seen(unit, mods, tier):
    """How many pixels of the player's colour the unit shows in a match, over eight headings."""
    real = sprites.tex
    sprites.tex = lambda t, k: np.full((2, 2, 3), (255., 0, 255.) if t.lower() in TEAM else (0, 0, 0.))
    try:
        tris = [(v, uv, t, np.zeros(3)) for v, uv, t, c in unit.triangles(mods, tier, team=0)]
    finally:
        sprites.tex = real
    n = 0
    for h in range(8):
        g = np.array(view.raster(tris, h * math.pi / 4 + .2, 2, "game", ss=2)).astype(int)
        n += ((g[..., 3] > 0) & (g[..., 0] > 120) & (g[..., 1] < 60)).sum()
    return n / 32


def field(unit, mods, tier, yaw, k=2, team=0):
    return view.raster(unit.triangles(mods, tier, team=team), yaw, k, "game")


def sheet(name):
    u = m.Unit(name)
    moves = u.spec.get("moves", [])
    S = Image.new("RGB", (1560, 1500 + 400 * bool(moves)), (70, 92, 52))
    D = ImageDraw.Draw(S)
    big = lambda i, k: i.resize((i.width * k, i.height * k), 0)
    for x, i, text in ((0, big(u.button(), 4), "the game's button"), (262, big(u.picture((), 1, m.SMALL), 4), "ours, plain"), (530, big(m.pcx(f"unitpics/{name}.pcx"), 3), "the game's picture"), (824, big(u.picture((), 1, m.LARGE), 2), "ours, plain")):
        S.paste(i, (x, 0))
        D.text((x + 4, 290 if i.height > 256 else 258), text, fill=(255, 255, 0))
    for n, mod in enumerate(u.pool):
        S.paste(big(u.picture((mod,), 3, m.LARGE), 2), (n * 262, 310))
        S.paste(u.picture((mod,), 3, m.SMALL), (1310 + n % 3 * 66, 310 + n // 3 * 66))
        D.text((n * 262 + 4, 568), mod, fill=(255, 255, 0))
    all_looks = factories.looks(u.pool)
    of = lambda t: [c for q, c in all_looks if q == t]
    some = [(0, c) for c in of(0)][:4] + [(4, of(4)[0]), (4, of(4)[-1])] + [(5, of(5)[0]), (5, of(5)[-1])]
    for n, (t, c) in enumerate(some):
        S.paste(u.picture(c, t, m.LARGE).resize((190, 190), 0), (n * 194, 590))
        D.text((n * 194 + 4, 782), f"{t} " + " ".join(c), fill=(255, 255, 0))
    x = 0
    for mods, t in [((), 1)] + [((q,), 3) for q in u.pool] + [(of(5)[-1], 5)]:
        for row, yaw in enumerate((2.6, 5.4)):
            i = field(u, mods, t, yaw)
            S.paste(i, (x + 10, 805 + row * 150), i)
        x += 215
    for n in range(4):
        tris = u.triangles(tuple(u.pool), 3, team=0)
        i = view.raster(tris, .6 + n * math.pi / 2, 5)
        k = min(380 / i.width, 380 / i.height, 1)
        i = view.raster(tris, .6 + n * math.pi / 2, 5 * k)
        S.paste(i, (n * 390 + 5, 1110), i)
    for n, stance in enumerate(moves[:4]):
        tris = u.triangles(tuple(u.pool), 5, stance=stance, team=0)
        i = view.raster(tris, .6 + n * .5, 5)
        i = view.raster(tris, .6 + n * .5, 5 * min(380 / i.width, 380 / i.height, 1))
        S.paste(i, (n * 390 + 5, 1505), i)
    out = Path("work/check")
    out.mkdir(parents=True, exist_ok=True)
    S.save(out / f"{name}.png")

    ys = [y for p in u.triangles((), 1, team=0) for y in p[0][:, 1]]
    more = [y for p in u.triangles(tuple(u.pool), 3, team=0) for y in p[0][:, 1]]
    print(f"{name}: {u.info['name']}, pool {' '.join(u.pool)}, {len(u.added)} pieces added (under 60 is good), top {max(ys):.1f}, with parts {max(more):.1f}, lowest {min(ys):.1f}, with parts {min(more):.1f}", flush=True)
    base = team_seen(u, (), 1)
    heavy = [(t, c) for t, c in all_looks if t in (0, 3, 4)]
    low = sorted((round(100 * team_seen(u, c, t) / max(base, 1)), t, c) for t, c in heavy)
    bad = [q for q in low if q[0] < 96]
    print(f"  team colour: the plain unit shows {base:.0f} pixels; the least with parts is {low[0][0]}% of that ({low[0][1]} {' '.join(low[0][2])}). " + (f"BELOW 96%: {bad[:8]}" if bad and base > 3 else "ok"), flush=True)


if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(min(len(sys.argv) - 1, 8)) as pool:
        pool.map(sheet, sys.argv[1:], chunksize=1)
