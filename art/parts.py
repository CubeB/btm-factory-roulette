"""The parts that a unit's modifiers add to its model: shapes, materials and paint. Model units: x to the unit's left, y up, -z ahead.

A unit's file (units/NAME.py) says where its guns, plates, back and leg are, and `build` puts the parts there. A unit that these don't fit
gives a `fit` of its own, made of the same shapes. Textures are the game's own, so the parts take its paint and the player's colour.
"""
import math

import numpy as np

import sprites as sp

RUST = ("rust0", "rust1", "rust2", "rust3")
GUN = ("graynoise2", "graynoise3", "graynoise4", "noise6d")      # dull steel: top, front, sides, underneath
VENT = ("graynoise3", "graynoise4", "graynoise4", "noise6d")
TEAM = ("colorsmd", "colorsdk", "colordk2", "colordk2")          # the player's colour
NANO = ("nano0", "nano1", "nano2", "nano3")
HEAT = ("heat",) * 4
BORE = ("noise6d",) * 4
PAINT = {2: (104, 164, 62), 3: (66, 168, 186), 4: (150, 84, 184), 5: (206, 156, 48)}  # the rarities' bands
SCRAP, REFINED, LEGENDARY = 0, 2, 5
BETTER = range(REFINED, LEGENDARY + 1)

ways, _keep = {}, []  # which way each face looks, by its id


def stripe(tier):
    return tuple("paint%d-%d-%d-%d" % ((i,) + PAINT[tier]) for i in range(4))


# ---- textures

_skins = {}


def skin(name, team=0):
    """A texture's pixels, the few made-up ones too. The game's team textures come in the player's colour."""
    if name in TEAM:
        return sp.tex(name, team)
    if name not in _skins:
        if name[:4] == "rust":
            i = int(name[4])
            r = np.random.default_rng(i)
            n = r.random((8, 8)).repeat(4, 0).repeat(4, 1) * .5 + r.random((32, 32)) * .35 + .55
            t = np.clip(np.array([112, 68, 44]) * (1.15, .85, .6, .4)[i] * n[..., None], 0, 255)
        elif name[:5] == "paint":
            i, *c = name[5:].split("-")
            r = np.random.default_rng(3)
            n = .82 + .3 * r.random((16, 16)).repeat(2, 0).repeat(2, 1)
            n[r.random((32, 32)) > .93] *= .55
            t = np.clip(np.array([int(k) for k in c]) * (1.12, .95, .72, .5)[int(i)] * n[..., None], 0, 255)
        elif name[:4] == "nano":
            r = np.random.default_rng(5)
            t = np.array([56, 122, 66]) * ((1.35, 1.05, .75, .5)[int(name[4])] * (.85 + .3 * r.random((32, 32))))[..., None]
        elif name == "heat":
            t = np.full((8, 8, 3), (150, 66, 26.))
        else:
            t = sp.tex(name, 0)
            if t is None:
                raise KeyError(f"no texture called {name}")
        _skins[name] = t
    return _skins[name]


def _paint(n, tx):
    return tx[0] if n[1] > .5 else tx[1] if n[2] < -.5 else tx[3] if n[1] < -.5 else tx[2]


# ---- shapes: each gives a list of faces, (4 corners, texture)

def solid(v, faces, tx):
    """Any convex body from its corners `v`, with each face given by four of their numbers."""
    v = np.array(v, float)
    c, out = v.mean(0), []
    for f in faces:
        p = v[list(f)]
        n = np.cross(p[1] - p[0], p[2] - p[0])
        n = n / (np.linalg.norm(n) or 1)
        if n @ (p.mean(0) - c) < 0:
            n = -n
        ways[id(p)] = n
        _keep.append(p)
        out.append((p, _paint(n, tx)))
    return out


_BOX = [(4, 5, 6, 7), (0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def box(lo, hi, tx, taper=1., tilt=0.):
    """A box between two corners. `taper` narrows its top, and `tilt` turns it about the way ahead, in radians."""
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    v = np.array([[cx + (x - cx) * k, y, cz + (z - cz) * k] for y, k in ((y0, 1), (y1, taper)) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))], float)
    if tilt:
        c = v.mean(0)
        q, a, b = v - c, math.cos(tilt), math.sin(tilt)
        v = c + np.stack([q[:, 0] * a - q[:, 1] * b, q[:, 0] * b + q[:, 1] * a, q[:, 2]], 1)
    return solid(v, _BOX, tx)


def wedge(lo, hi, tx, l=0, r=0, f=0, b=0, shift=0):
    """A box whose top is drawn in by so much on the low-x side, the high-x side, the front and the back, and moved back by `shift`."""
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    return solid([[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1], [x0 + l, y1, z0 + f + shift], [x1 - r, y1, z0 + f + shift],
                  [x1 - r, y1, z1 - b + shift], [x0 + l, y1, z1 - b + shift]], _BOX, tx)


def tube(p, q, r0, r1, tx, n=8, end=None):
    """A round bar from p to q, of radius r0 there and r1 here. `end` is the paint of its far end, as BORE for a barrel's."""
    p, q = np.array(p, float), np.array(q, float)
    ax = (q - p) / np.linalg.norm(q - p)
    u = np.cross(ax, [0, 1, 0] if abs(ax[1]) < .9 else [0, 0, 1])
    u /= np.linalg.norm(u)
    w = np.cross(ax, u)
    ring = lambda o, r: [o + r * (math.cos(t) * u + math.sin(t) * w) for t in ((i + .5) * 2 * math.pi / n for i in range(n))]
    v = np.array(ring(p, r0) + ring(q, r1))
    out = solid(v, [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], tx)
    for first, paint, way in ((0, tx[1], -ax), (n, (end[3] if end else tx[1]), ax)):
        c = v[first:first + n].mean(0)
        for i in range(n):
            f = np.array([c, v[first + i], v[first + (i + 1) % n], c])
            ways[id(f)] = way
            _keep.append(f)
            out.append((f, paint))
    return out


# ---- the parts

WAY = {"ahead": (0, 0, -1), "down": (0, -1, 0), "up": (0, 1, 0)}


class Parts:
    """Collects a unit's parts. Each goes with a piece of the unit's own, so it moves with it."""

    def __init__(self):
        self.of = {}  # (piece, modifier or None, rarities): faces

    def body(self, piece, mod, faces):
        """Shown with a modifier in every rarity from Refined up."""
        self._add(piece, mod, tuple(BETTER), faces)

    def band(self, piece, mod, faces):
        """`faces(texture)` is made once in each rarity's paint, and shown in that one."""
        for t in BETTER:
            self._add(piece, mod, (t,), faces(stripe(t)))

    def broken(self, piece, mod, faces):
        """What Scrap has in place of the modifier's part."""
        self._add(piece, mod, (SCRAP,), faces)

    def legendary(self, piece, faces):
        """Shown on every Legendary, whatever its modifiers."""
        self._add(piece, None, (LEGENDARY,), faces)

    def _add(self, piece, mod, tiers, faces):
        self.of.setdefault((piece, mod, tiers), []).extend(faces)


def side(x):
    return 1 if x >= 0 else -1


def damage(out, spec):
    """A longer, thicker barrel with a round muzzle brake on every gun. Scrap: a bent, patched stub."""
    for k, g in enumerate(spec["guns"]):
        d = np.array(WAY.get(g.get("way", "ahead"), g.get("way")), float)
        d /= np.linalg.norm(d)
        c, r, piece = np.array(g["at"], float), max(g["r"], 1.5), g["piece"]
        at = lambda n: c + d * n
        sleeve = TEAM if g.get("team") else spec["mat"]
        out.body(piece, "dmg", tube(at(-5), at(-.4), r * 1.05, r * 1.3, sleeve) + tube(at(.9), at(2.2), r * .95, r * .95, GUN) + tube(at(2.2), at(5.6), r * 1.35, r * 1.5, GUN, 8, BORE))
        out.band(piece, "dmg", lambda t: tube(at(-.4), at(.9), r * 1.36, r * 1.36, t))
        if k == 0:
            bend = np.array([0, -1.8, 0]) if abs(d[1]) < .5 else np.array([1.4, 0, 0])
            out.broken(piece, "dmg", tube(at(-3.5), at(.6), r * 1.35, r * 1.2, RUST, 6) + tube(at(.4), at(4.2) + bend, r * .75, r * .7, RUST, 6))


def rate(out, spec):
    """A second, thinner barrel beside every gun, with an ammo box. Scrap: a jammed feed hanging off."""
    for k, g in enumerate(spec["guns"]):
        d = np.array(WAY.get(g.get("way", "ahead"), g.get("way")), float)
        d /= np.linalg.norm(d)
        x, y, z = g["at"]
        s, r, piece = g.get("side", side(x)), max(g["r"], 1.5), g["piece"]
        X = x + s * (r * 1.75 + .4)
        c = np.array([X, y - .3, z], float)
        e, q = c - d * 7, r * .95 + .5
        out.body(piece, "rate", tube(c - d * 5, c + d * 1.6, r * .72, r * .66, GUN, 8, BORE)
                 + wedge((X - q, e[1] - q - .2, e[2] - 2.4), (X + q, e[1] + q + .9, e[2] + 3), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .5, .5, .7, .7))
        out.band(piece, "rate", lambda t: wedge((X - q * .72, e[1] + q + .9, e[2] - .6), (X + q * .72, e[1] + q + 1.3, e[2] + 1.1), t))
        if k == 0:
            lug = sorted((x + s * r * .5, x + s * (r + 1.2)))
            out.broken(piece, "rate", box((lug[0], y - .7, z), (lug[1], y + .7, z + 1.8), RUST)
                       + box((x + s * (r + 2.1) - 1.5, y - 2.4, z - 1.8), (x + s * (r + 2.1) + 1.5, y + 2.4, z + 3.4), (TEAM[0],) + RUST[1:], .85, .3 * s)
                       + box((x + s * (r + 1.6) - 1, y - 7.5, z - .5), (x + s * (r + 1.6) + 1.2, y - 1.8, z + 2.2), RUST, 1, -.25 * s))


def armour(out, spec):
    """Sloped plates over the unit's shoulders or flanks. `at` is the middle of the top of what a plate covers, `size` its width and depth."""
    for k, p in enumerate(spec["pads"]):
        (x, y, z), (w, d), piece = p["at"], p["size"], p["piece"]
        s, W, E = p.get("side", side(x)), w / 2 + .7, d / 2 + 1
        whole = p.get("team")  # it covers paint of the player's colour, so it is all in it; else it has a panel of it
        l, r = (.4, 2.1) if s > 0 else (2.1, .4)
        drop, e = p.get("drop", 5.2), x + s * W
        faces = wedge((x - W, y - 1.4, z - E), (x + W, y + 1.9, z + E), TEAM if whole else spec["mat"], l, r, 1.6, 1.2)
        if not whole:
            faces += wedge((x - W + l + .5, y + 1.85, z - E + 2.3), (x + W - r - .5, y + 2.05, z + E - 1.9), TEAM)
        if drop > .8:
            faces += wedge((min(e - s * .9, e + s * .9), y - drop, z - E * .82), (max(e - s * .9, e + s * .9), y - .7, z + E * .82), TEAM if whole else spec["mat"], 0 if s > 0 else .5, .5 if s > 0 else 0, .3, .3)
        out.body(piece, "arm", faces)
        c = x + s * (W - 3.3)
        out.band(piece, "arm", lambda t: wedge((c - .65, y + 1.85, z - E + 1.7), (c + .65, y + 2.2, z + E - 1.3), t))
        if k == 0:
            out.broken(piece, "arm", box((x - W * .75, y - .4, z - E * .75), (x + W * .95, y + 1, z + E * .8), TEAM if whole else RUST, .92, -.24)
                       + box((x - W * .1, y + .7, z - E * .45), (x + W * .7, y + 1.7, z + E * .1), RUST, 1, -.24))
        out.legendary(piece, wedge((x - .9, y - 1, z - 1.2), (x + .9, y + 6.4, z + 4), stripe(LEGENDARY), .35, .35, 1.6, .6, 2.4))


def speed(out, spec):
    """Twin exhausts and a vent on the unit's back. Scrap: a splint on a leg, wheel or fin."""
    b = spec["back"]
    h, low, high, z, piece = b["half"], b["low"], b["high"], b["z"], b["piece"]
    faces = wedge((-h * .8, high - 6.5, z - .6), (h * .8, high - 1.4, z + 2.2), (TEAM[0], VENT[1], TEAM[2], VENT[3]), .4, .4, 0, .9)
    faces += wedge((-h * .55, high - 2.2, z + 1.6), (h * .55, high - .6, z + 4.2), TEAM, .3, .3, 0, .5)
    pipes = []
    for s in (1, -1):
        p, q = np.array([s * h * .62, high - 4.5, z + 1.2]), np.array([s * (h * .78 + .4), high + 2.6, z + 5])
        faces += tube(p, p + (q - p) * .72, 1.7, 1.8, GUN) + tube(p + (q - p) * .86, q, 1.95, 2.15, GUN, 8, HEAT)
        pipes.append((p + (q - p) * .72, p + (q - p) * .86))
    out.body(piece, "spd", faces)
    out.band(piece, "spd", lambda t: sum((tube(a, c, 2.15, 2.15, t) for a, c in pipes), []))
    (x, y, z), piece = spec["leg"]["at"], spec["leg"]["piece"]
    out.broken(piece, "spd", box((x + 1.2, y - 5, z - 5.4), (x + 3.6, y + 4.4, z - 2.4), RUST, 1, .22) + box((x - 3.2, y - 1, z - 6.6), (x + 3.8, y + 1.1, z - 1), RUST, 1, -.18))


def repair(out, spec):
    """A small nano tank across the top of the unit's back."""
    b = spec["back"]
    y, z, l, piece = b["high"] + .9, b["z"] - .9, b["half"] * .92, b["piece"]
    out.body(piece, "rep", wedge((-l * .6, y - 3.2, z - 1.6), (l * .6, y - 1, z + 1.6), GUN, .4, .4) + tube((-l, y, z), (-l * .52, y, z), 1.7, 2.25, TEAM)
             + tube((l, y, z), (l * .52, y, z), 1.7, 2.25, TEAM) + tube((-l * .52, y, z), (l * .52, y, z), 1.95, 1.95, NANO))
    out.band(piece, "rep", lambda t: tube((l * .42, y, z), (l * .6, y, z), 2.4, 2.4, t) + tube((-l * .42, y, z), (-l * .6, y, z), 2.4, 2.4, t))


def building(out, spec):
    """A nano emitter at each side of a builder. `emitters` are like guns. Scrap: one bent."""
    for k, g in enumerate(spec["emitters"]):
        (x, y, z), r, piece = g["at"], g.get("r", 1.8), g["piece"]
        out.body(piece, "bld", wedge((x - 2, y - 2.2, z + 3), (x + 2, y + 2.4, z + 9.5), TEAM, .5, .5, .6, .6) + tube((x, y, z + 3.4), (x, y, z - 1), r * .95, r * .95, GUN)
                 + tube((x, y, z - 2.2), (x, y, z - 6), r * 1.15, r * .6, NANO))
        out.band(piece, "bld", lambda t: tube((x, y, z - 1), (x, y, z - 2.2), r * 1.35, r * 1.35, t))
        if k == 0:
            out.broken(piece, "bld", tube((x, y, z + 7), (x, y - .4, z + 1), r * 1.2, r * 1.1, RUST, 6) + tube((x, y - .4, z + 1), (x + 1.6, y - 3.4, z - 3.6), r * .8, r * .7, RUST, 6))


MAKERS = {"dmg": damage, "rate": rate, "arm": armour, "spd": speed, "rep": repair, "bld": building}


def _shrunk(q, k):
    """A spec with its places and sizes divided by k."""
    if isinstance(q, dict):
        return {n: v if n in ("way", "side", "makers", "crest", "size_of_parts") else _shrunk(v, k) for n, v in q.items()}
    if isinstance(q, (list, tuple)) and not (q and isinstance(q[0], str)):
        return type(q)(_shrunk(v, k) for v in q)
    return q / k if isinstance(q, (int, float)) and not isinstance(q, bool) else q


def build(spec, mods):
    """All of a unit's parts, as Parts. `size_of_parts` makes these ones larger or smaller than a Peewee's. A unit's own `makers` stand in
    for them, by modifier: each is called with (out, spec), and works in the model's own units."""
    out, k = Parts(), spec.get("size_of_parts", 1)
    small = _shrunk(spec, k)
    for m in mods:
        if m in spec.get("makers", {}):
            spec["makers"][m](out, spec)
            continue
        some = Parts()
        MAKERS[m](some, small)
        for (piece, mod, tiers), faces in some.of.items():
            for points, _ in faces:
                points *= k
            out._add(piece, mod, tiers, faces)
    if "crest" in spec:  # Legendary's own mark where there are no plates to stand it on
        spec["crest"](out, spec)
    return out
