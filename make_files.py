"""Makes the mod's files for one or more units from the player's own game files: the model with its hidden parts, its script, and its pictures.

    uv run --no-project --with numpy --with pillow make_files.py OUT [UNIT...]

A unit is described in units/NAME.py (SPEC, PICTURE and adjust); units/armpw.py is the one to look at first.
"""
import importlib.util, struct, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.modules.setdefault("make_files", sys.modules[__name__])  # the units that import this file get this one, also when it is run by itself
sys.path[:0] = [str(HERE), str(HERE / "art"), str(HERE.parent / "nanoslop/art")]
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import factories, look, parts, sharpen, sprites, view
from gui import gaf, im, pcx
from linnet import newell

ONE = 65536
game, PAL = sprites.lib.game, sprites.pal
SMALL, LARGE = 64, 128
# the player's colour is grey in the pictures, as in the game's own, and its blue steel is pale
GREY = {"32xlogos": "graynoise1", "32xgouraud": "graynoise2", "colorslt": "graynoise1", "colorsmd": "graynoise1", "colorsdk": "graynoise2", "colordk2": "graynoise4",
        "arm32lt": "graynoise1", "arm32dk": "graynoise2", "core32lt": "graynoise1", "core32dk": "graynoise2", "armlogogouraud": "graynoise2", "corelogogouraud": "graynoise2",
        "solgradb": "graynoise2", "solid1a": "graynoise1", "solid2a": "graynoise2", "solid3a": "graynoise3", "solid3b": "graynoise4",
        "metal1a": "metal3a", "metal1b": "metal3a", "metal1c": "metal3b", "graynoise2": "graynoise3", "graynoise3": "graynoise4"}


class Unit:
    """All there is to know about a unit: its definition, its file here, and its model with the parts on it."""

    def __init__(self, name):
        self.name = name
        at = importlib.util.spec_from_file_location(name, HERE / "units" / f"{name}.py")
        own = importlib.util.module_from_spec(at)
        at.loader.exec_module(own)
        self.spec, self.pose, self.adjust = own.SPEC, own.PICTURE, getattr(own, "adjust", lambda mods, tier: {})
        self.info = look.tdf(look.rd(f"units/{name}.fbi"))["unitinfo"]
        self.object = self.info["objectname"].lower()
        self.pool = factories.pool(any(self.info.get(f"weapon{i}") for i in (1, 2, 3)), self.info.get("builder") == "1" and name not in factories.NOT_BUILDERS)
        self.model, self.added = self._model()

    def _model(self):
        """The model's file, and its new pieces: (name, (rarities, modifier or None)). SetParts(bits, rarity) shows them."""
        pieces = sharpen.read(game.read(f"objects3d/{self.object}.3do"))
        names, at = {}, []
        for i, p in enumerate(pieces):
            up = at[p["parent"]] if p["parent"] >= 0 else (0, 0, 0)
            at.append(tuple(a + b for a, b in zip(p["at"], up)))
            names.setdefault(p["name"].lower(), i)
        added = []
        for k, ((piece, mod, tiers), faces) in enumerate(parts.build(self.spec, self.pool).of.items()):
            if piece.lower() not in names:
                raise SystemExit(f"{self.name}: the model has no piece {piece}; it has {', '.join(names)}")
            origin, out = np.array(at[names[piece.lower()]]) / ONE, []
            for points, tex in faces:
                q = [tuple(round(float(c) * ONE) for c in np.array(v) - origin) for v in points]
                if sum(a * b for a, b in zip(newell([list(map(float, v)) for v in points]), parts.ways[id(points)])) < 0:
                    q = q[::-1]
                out.append((q, paint(tex), 1))
            name = f"fr{k}"
            pieces.append(dict(name=name, parent=names[piece.lower()], at=(0, 0, 0), sel=-1, faces=out))
            added.append((name, (tiers, mod)))
        return sharpen.write(pieces), added

    def shown(self, mods, tier):
        return {name for name, (tiers, mod) in self.added if tier in tiers and (mod is None or mod in mods)}

    def triangles(self, mods, tier, stance=None, team=None):
        """The unit with the parts of a roll on it, as triangles for view.raster. `stance` leans pieces, by name: degrees down, or
        (pitch, turn, roll). `team` is a player's colour, None for the grey of the build pictures."""
        on, new = self.shown(mods, tier), {n for n, _ in self.added}
        hide = {h.lower() for h in self.pose.get("hide", ())}
        grey = {**GREY, **self.pose.get("paint", {})}
        place, out = [], []
        for p in sprites.serve.model(self.model):
            turn, move = place[p["parent"]] if p["parent"] >= 0 else (np.eye(3), np.zeros(3))
            move = move + turn @ np.array(p["at"], float)
            lean = (stance or {}).get(p["name"], 0)
            turn = turn @ rotation(*(lean if isinstance(lean, (tuple, list)) else (lean, 0, 0)))
            place.append((turn, move))
            if p["name"] in hide or (p["name"] in new and p["name"] not in on):
                continue
            for f in p["f"]:
                if FLASH.search(f["t"]):
                    continue
                v = np.array([turn @ np.array(p["v"][i]) + move for i in f["i"]])
                t = sprites.tex(grey.get(f["t"], f["t"]) if team is None else f["t"], team or 0) if f["t"] else None
                uv = [(0, 0), (1, 0), (1, 1), (0, 1)] if len(v) == 4 else [(0, 0)] * len(v)
                for i in range(1, len(v) - 1):
                    out.append((v[[0, i, i + 1]], [uv[0], uv[i], uv[i + 1]], t, PAL[f["c"]] if t is None else None))
        return out

    # ---- the pictures

    def button(self):
        """The game's own build button of the unit."""
        for file, entry in [(f"anims/{fac}{page}.gaf", self.name.upper()) for fac in factories.FACTORIES for page in (1, 2)] + [(f"anims/{self.name}_gadget.gaf", self.name.upper())]:
            if game.exists(file):
                for name, frames in gaf(file).items():
                    if name.upper() == entry and frames[0][0]:
                        return im(*frames[0]).convert("RGB")
        raise SystemExit(f"{self.name}: no build button")

    def scene(self, size):
        """The original build picture's place with nobody in it: its horizon kept, and its ground sown again from the columns with only
        ground in them. A unit's PICTURE can have a `scene` of its own, called with (unit, size)."""
        if "scene" in self.pose:
            return self.pose["scene"](self, size)
        p = np.array(pcx(f"unitpics/{self.name}.pcx") if size > SMALL else self.button()).astype(float)
        full, k = p.shape[0], p.shape[0] / 96
        c0, c1 = (max(1, round(c * k)) for c in self.pose["clear"])
        top, r = round(self.pose.get("top", 16) * k) if size > SMALL else self.pose.get("top_small", 3), np.random.default_rng(4)
        edge = round(top * size / full)
        o = np.zeros((size, size, 3))
        if edge:
            o[:edge] = np.array(Image.fromarray(p[:top].astype(np.uint8)).resize((size, edge), Image.LANCZOS))
        for y in range(edge, size):
            x = 0
            while x < size:
                w = min(int(r.integers(3, 7)), size - x, c1 - c0 - 1)
                row = min(full - 2, max(top, round(y * full / size) + int(r.integers(-1, 2))))
                at = int(r.integers(c0, c1 - w))
                o[y, x:x + w] = p[row, at:at + w]
                x += w
        return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))

    def picture(self, mods, tier, size):
        """A build picture of a roll, as the original has the unit."""
        q = {**self.pose, **self.adjust(mods, tier)}
        k = size / 64
        if size > SMALL and "large" in q:  # its own framing, still in the button's pixels; adjust's smaller scale counts here too
            q = {**q, "large_x": 0, **q["large"], "scale": q["large"].get("scale", self.pose["scale"]) * q["scale"] / self.pose["scale"]}
        foot = (q["foot"][0] * k + (q.get("large_x", 3) if size > SMALL else 0) * k, q["foot"][1] * k)
        i = view.raster(self.triangles(mods, tier, q.get("stance")), q["yaw"], q["scale"] * k, el=q["el"], far=q.get("far"))
        fx, fy = i.info["foot"]
        a = np.array(i).astype(float)
        dark, gain, light = q.get("light", (80, 1.45, 108))  # the originals' hard light
        a[..., :3] = np.clip((a[..., :3] - dark) * gain + light, 0, 255)
        i = Image.fromarray(a.astype(np.uint8), "RGBA")
        b = self.scene(size).convert("RGB")
        if q.get("shadow", True):
            sh = Image.new("L", (size, size))
            shape = q["shadow"] if isinstance(q.get("shadow"), (list, tuple)) else ((-6, 1), (8, -9), (34, -32), (40, -28), (40, -8), (14, 1))
            ImageDraw.Draw(sh).polygon([(foot[0] + x * k, foot[1] + y * k) for x, y in shape], fill=150)
            b = Image.composite(Image.new("RGB", (size, size), (26, 26, 28)), b, sh.filter(ImageFilter.GaussianBlur(2.2 * k)))
        b.paste(i, (round(foot[0] - fx), round(foot[1] - fy)), i)
        if size == SMALL:
            rim = self.button()
            for box in ((0, 0, 1, 64), (63, 0, 64, 64), (0, 0, 64, 1), (0, 63, 64, 64)):
                b.paste(rim.crop(box), box[:2])
        return b

    def pictures(self):
        """All of them as one GAF: entry "small" is by the order of factories.looks, and "large" too. Standard's small one is the game's own."""
        out = {"small": [], "large": []}
        for tier, mods in factories.looks(self.pool):
            out["small"].append(indexed(self.button() if tier == 1 else self.picture(mods, tier, SMALL)))
            out["large"].append(indexed(self.picture(mods, tier, LARGE)))
        return write_gaf(out)

    # ---- the script

    def script(self):
        """The unit's own script with the new pieces: Create hides them first, and SetParts(bits, rarity) shows the right ones.
        A Scrap unit's Killed leaves no wreck, as one is worth more metal than the unit cost."""
        d = game.read(f"scripts/{self.name}.cob")
        version, scripts, pieces, code, statics, zero, at_index, at_names, at_pieces, at_code, _ = struct.unpack_from("<11I", d)
        text = lambda o: d[o:d.index(0, o)]
        index = list(struct.unpack_from(f"<{scripts}I", d, at_index))
        names = [text(o) for o in struct.unpack_from(f"<{scripts}I", d, at_names)]
        piece = [text(o) for o in struct.unpack_from(f"<{pieces}I", d, at_pieces)]
        words = list(struct.unpack_from(f"<{code}I", d, at_code))
        number = {}
        for name, _ in self.added:
            number[name] = len(piece)
            piece.append(name.encode())
        HIDE, SHOW, PUSH, LOCAL, ARG, AND, EQUAL, JZ, JUMP, RETURN = 0x10006000, 0x10005000, 0x10021001, 0x10022000, 0x10021002, 0x10035000, 0x10055000, 0x10066000, 0x10064000, 0x10065000
        PUSH_STATIC, POP_LOCAL, POP_STATIC = 0x10021004, 0x10023002, 0x10023004
        create = [n.lower() for n in names].index(b"create")
        entry = len(words)
        for name, _ in self.added:
            words += [HIDE, number[name]]
        words += [JUMP, index[create]]
        index[create] = entry
        names.append(b"SetParts")
        index.append(len(words))
        words += [LOCAL, LOCAL]

        def when(test, body):
            """`test` leaves a number, and `body` runs when it isn't 0."""
            words.extend(test + [JZ, 0])
            hole = len(words) - 1
            body()
            words[hole] = len(words)

        def show(some):
            for n in some:
                words.extend([SHOW, number[n]])

        for tier in range(6):
            def of_tier(tier=tier):
                if tier == factories.SCRAP:
                    words.extend([PUSH, 1, POP_STATIC, statics])
                show([n for n, (tiers, mod) in self.added if mod is None and tier in tiers])
                for mod in self.pool:
                    mine = [n for n, (tiers, m) in self.added if m == mod and tier in tiers]
                    if mine:
                        when([ARG, 0, PUSH, 1 << (factories.MODS[mod] - 1), AND], lambda mine=mine: show(mine))
            when([ARG, 1, PUSH, tier, EQUAL], of_tier)
        words += [PUSH, 0, RETURN]

        # each place where Killed says which wreck to leave goes by way of a test of the new static
        killed = next((i for i, n in enumerate(names) if n.lower() == b"killed"), None)
        self.wrecks = 0
        if killed is not None:
            start = index[killed]
            end = min([i for i in index if i > start])
            for at in range(start, end - 3):
                if words[at] == PUSH and words[at + 2:at + 4] == [POP_LOCAL, 1]:
                    kind, new = words[at + 1], len(words)
                    words += [PUSH_STATIC, statics, JZ, new + 10, PUSH, 0, POP_LOCAL, 1, JUMP, at + 4, PUSH, kind, POP_LOCAL, 1, JUMP, at + 4]
                    words[at:at + 2] = [JUMP, new]
                    self.wrecks += 1
            assert self.wrecks == sum(words[i:i + 2] == [POP_LOCAL, 1] for i in range(start, end - 1)), f"{self.name}: a wreck that is not a plain number"

        out = bytearray(44)

        def put(blob):
            out.extend(bytes(-len(out) % 4))
            at = len(out)
            out.extend(blob)
            return at
        at_code = put(struct.pack(f"<{len(words)}I", *words))
        at_index = put(struct.pack(f"<{len(index)}I", *index))
        at_names, at_pieces = put(bytes(4 * len(names))), put(bytes(4 * len(piece)))
        first = len(out)
        for table, items in ((at_names, names), (at_pieces, piece)):
            for i, n in enumerate(items):
                struct.pack_into("<I", out, table + 4 * i, len(out))
                out.extend(n + b"\0")
        struct.pack_into("<11I", out, 0, version, len(names), len(piece), len(words), statics + 1, zero, at_index, at_names, at_pieces, at_code, first)
        return bytes(out)


import re
FLASH = re.compile("flame|fire|flash|flare|blast", re.I)


def rotation(pitch, turn, roll):
    """Pitch leans what points ahead down, turn swings it to the unit's left, roll tips its left side down. In degrees."""
    a, b, c = np.radians([pitch, turn, roll])
    x = np.array([[1, 0, 0], [0, np.cos(a), np.sin(a)], [0, -np.sin(a), np.cos(a)]])
    y = np.array([[np.cos(b), 0, -np.sin(b)], [0, 1, 0], [np.sin(b), 0, np.cos(b)]])
    z = np.array([[np.cos(c), np.sin(c), 0], [-np.sin(c), np.cos(c), 0], [0, 0, 1]])
    return y @ x @ z


def nearest(rgb, rust=False):
    """The palette's colour nearest to one. Rust keeps to its browns: the nearest to a mid brown is a pink."""
    far = ((PAL - np.array(rgb, float)) ** 2).sum(1)
    if rust:
        far = far + np.where((PAL[:, 0] > PAL[:, 1] * 1.15) & (PAL[:, 1] >= PAL[:, 2] * 1.1) & (PAL[:, 2] > PAL[:, 1] * .5), 0, 1e6)
    return int(far[1:].argmin()) + 1


def paint(tex):
    """A texture of the game's by name, or a palette colour for the few that parts.py makes up."""
    if tex[:5] == "paint" or tex[:4] in ("nano", "rust") or tex == "heat":
        return nearest(parts.skin(tex).reshape(-1, 3).mean(0), tex[:4] == "rust")
    return tex


def indexed(image):
    """A picture in the game's palette, without its first and last few, which it uses for itself."""
    a = np.array(image.convert("RGB")).astype(int)
    keys = (a[..., 0] >> 2) << 12 | (a[..., 1] >> 2) << 6 | (a[..., 2] >> 2)
    some, back = np.unique(keys, return_inverse=True)
    rgb = np.stack([(some >> 12 & 63) * 4 + 2, (some >> 6 & 63) * 4 + 2, (some & 63) * 4 + 2], 1).astype(float)
    return (((rgb[:, None] - PAL[None, 10:246]) ** 2).sum(2).argmin(1) + 10).astype(np.uint8)[back].reshape(a.shape[:2])


def write_gaf(entries, key=9):
    """A GAF of entries, each a list of palette pictures."""
    out = bytearray(struct.pack("<3I", 0x00010100, len(entries), 0)) + bytes(4 * len(entries))
    for n, (name, frames) in enumerate(entries.items()):
        out.extend(bytes(-len(out) % 4))
        at = len(out)
        struct.pack_into("<I", out, 12 + 4 * n, at)
        out += struct.pack("<HHI32s", len(frames), 1, 0, name.encode()) + bytes(8 * len(frames))
        for i, ix in enumerate(frames):
            struct.pack_into("<II", out, at + 40 + 8 * i, len(out), 10)
            h, w = ix.shape
            out += struct.pack("<HHhhBBHIII", w, h, 0, 0, key, 0, 0, 0, len(out) + 24, 0) + ix.tobytes()
            out.extend(bytes(-len(out) % 4))
    return bytes(out)


def doors(size=128):
    """The shutters over the battle room's Start button, made as tall as they are wide: nine pictures, 0 where one sees through."""
    from gui import gaf
    out = []
    for (w, h, px), key in gaf("anims/lounge2.gaf")["battlestart"]:
        src = np.frombuffer(bytes(px), np.uint8).reshape(h, w).copy()
        src[src == 0] = 1
        src[src == key] = 0
        big = np.zeros((size, w), np.uint8)
        half, mid = h // 2, (size - h) // 2
        roller = 17
        for y in range(size):
            # the ribs go on above and below the latch, which stays in the middle; the rollers are drawn out from their smooth middles
            near = y - mid
            body = near if 7 <= near < h - 7 else (0 if y == 0 else h - 1 if y == size - 1 else 1 + (y - 1) % 4 + (0 if y < size // 2 else h - 6))
            end = y if y < half - 2 else h - (size - y) if y >= size - half + 2 else half - 3
            big[y] = src[body]
            big[y, :roller] = src[end, :roller]
            big[y, -roller:] = src[end, -roller:]
        out.append(big)
    return out


def raw_pcx(ix):
    """A PCX of palette numbers as they are."""
    h, w = ix.shape
    out = bytearray(struct.pack("<BBBBHHHHHH", 10, 5, 1, 8, 0, 0, w - 1, h - 1, 72, 72) + bytes(48) + struct.pack("<BBHH", 0, 1, w, 1) + bytes(58))
    for row in ix:
        x = 0
        while x < w:
            n = 1
            while x + n < w and n < 63 and row[x + n] == row[x]:
                n += 1
            out += bytes([0xC0 | n, row[x]]) if n > 1 or row[x] >= 0xC0 else bytes([row[x]])
            x += n
    return bytes(out) + b"\x0c" + PAL.astype(np.uint8).tobytes()


def cut_out(image):
    """A picture with colour 0 where it is see-through."""
    ix = indexed(image.convert("RGB"))
    return np.where(np.array(image)[..., 3] > 0, np.where(ix == 0, 1, ix), 0).astype(np.uint8)


def panel(to):
    """The shutters, the cross for buying a slot, the Roll button and the dice."""
    import plates
    for i, door in enumerate(doors()):
        (to / f"door{i}.pcx").write_bytes(raw_pcx(door))
    for k in range(3):
        (to / f"buy{k}.pcx").write_bytes(raw_pcx(cut_out(plates.add(k))))
        (to / f"roll{k}.pcx").write_bytes(raw_pcx(indexed(plates.wide(k))))
    for i, die in enumerate(plates.dice()):
        (to / f"dice{i}.pcx").write_bytes(raw_pcx(cut_out(die)))


def make(job):
    to, name = job
    u = Unit(name)
    for ending, blob in (("3do", u.model), ("cob", u.script()), ("gaf", u.pictures())):
        (to / f"{name}.{ending}").write_bytes(blob)
    (to / f"{name}.object").write_text(u.object)
    return f"{name}: {len(u.added)} pieces added, {len(factories.looks(u.pool))} looks"


def described():
    return sorted(p.stem for p in (HERE / "units").glob("*.py"))


if __name__ == "__main__":
    from multiprocessing import Pool
    if sys.argv[1] == "--panel":
        panel(Path(sys.argv[2]))
        raise SystemExit
    to = Path(sys.argv[1])
    to.mkdir(parents=True, exist_ok=True)
    with Pool() as pool:
        for line in pool.imap_unordered(make, [(to, n) for n in sys.argv[2:] or described()]):
            print(line)
