-- Made from factories.py: don't change it here.
local FACTORIES = {
  {name = "ARMLAB", builder = "ARMCK", units = {"ARMPW", "ARMFLEA", "ARMROCK", "ARMHAM", "ARMJETH", "ARMWAR"}, level = 1},
  {name = "ARMVP", builder = "ARMCV", units = {"ARMFAV", "ARMFLASH", "ARMSTUMP", "ARMSAM", "ARMMLV"}, level = 1},
  {name = "ARMAP", builder = "ARMCA", units = {"ARMFIG", "ARMPEEP", "ARMTHUND", "ARMATLAS"}, level = 1},
  {name = "ARMSY", builder = "ARMCS", units = {"ARMPT", "ARMROY", "ARMSUB", "ARMTSHIP"}, level = 1},
  {name = "CORLAB", builder = "CORCK", units = {"CORAK", "CORSTORM", "CORTHUD", "CORCRASH"}, level = 1},
  {name = "CORVP", builder = "CORCV", units = {"CORFAV", "CORGATOR", "CORRAID", "CORMIST", "CORLEVLR", "CORMLV"}, level = 1},
  {name = "CORAP", builder = "CORCA", units = {"CORVENG", "CORFINK", "CORSHAD", "CORVALK"}, level = 1},
  {name = "CORSY", builder = "CORCS", units = {"CORPT", "CORROY", "CORSUB", "CORTSHIP"}, level = 1},
  {name = "ARMALAB", builder = "ARMACK", units = {"ARMZEUS", "ARMFAST", "ARMFIDO", "ARMMAV", "ARMSNIPE", "ARMAMPH", "ARMVADER", "ARMASER", "ARMMARK", "ARMSPY", "ARMFARK", "ARMDECOM"}, level = 2},
  {name = "ARMAVP", builder = "ARMACV", units = {"ARMCROC", "ARMBULL", "ARMLATNK", "ARMMART", "ARMMERL", "ARMSPID", "ARMYORK", "ARMMANNI", "ARMSCAB", "ARMJAM", "ARMSEER"}, level = 2},
  {name = "ARMAAP", builder = "ARMACA", units = {"ARMBRAWL", "ARMPNIX", "ARMLANCE", "ARMHAWK", "ARMAWAC"}, level = 2},
  {name = "ARMASY", builder = "ARMACSUB", units = {"ARMSUBK", "ARMCRUS", "ARMMSHIP", "ARMBATS", "ARMAAS", "ARMCARRY", "ARMSCRAM", "ARMSJAM"}, level = 2},
  {name = "CORALAB", builder = "CORACK", units = {"CORPYRO", "CORCAN", "CORFAST", "CORSUMO", "CORHRK", "CORMORT", "CORAMPH", "CORROACH", "CORSPEC", "CORVOYR", "CORSPY", "CORNECRO", "CORDECOM"}, level = 2},
  {name = "CORAVP", builder = "CORACV", units = {"CORSEAL", "CORREAP", "CORGOL", "CORMART", "CORVROC", "CORSENT", "CORMABM", "CORETER", "CORVRAD"}, level = 2},
  {name = "CORAAP", builder = "CORACA", units = {"CORAPE", "CORHURC", "CORTITAN", "CORVAMP", "CORAWAC"}, level = 2},
  {name = "CORASY", builder = "CORACSUB", units = {"CORSHARK", "CORCRUS", "CORMSHIP", "CORBATS", "CORARCH", "CORSSUB", "CORCARRY", "CORSJAM"}, level = 2},
}
local LOOKS = {
  {[10] = 0, [64] = 1, [130] = 2, [136] = 3, [144] = 4, [202] = 5, [210] = 6, [216] = 7, [282] = 8, [346] = 9},
  {[34] = 0, [40] = 1, [10] = 2, [64] = 3, [160] = 4, [130] = 5, [136] = 6, [144] = 7, [226] = 8, [232] = 9, [240] = 10, [202] = 11, [210] = 12, [216] = 13, [298] = 14, [306] = 15, [312] = 16, [282] = 17, [362] = 18, [370] = 19, [376] = 20, [346] = 21},
  {[3] = 0, [5] = 1, [9] = 2, [6] = 3, [10] = 4, [12] = 5, [64] = 6, [129] = 7, [130] = 8, [132] = 9, [136] = 10, [144] = 11, [195] = 12, [197] = 13, [201] = 14, [209] = 15, [198] = 16, [202] = 17, [210] = 18, [204] = 19, [212] = 20, [216] = 21, [263] = 22, [267] = 23, [275] = 24, [269] = 25, [277] = 26, [281] = 27, [270] = 28, [278] = 29, [282] = 30, [284] = 31, [327] = 32, [331] = 33, [339] = 34, [333] = 35, [341] = 36, [345] = 37, [334] = 38, [342] = 39, [346] = 40, [348] = 41},
}
local LOOKS_OF = {ARMCK = 2, ARMPW = 3, ARMFLEA = 3, ARMROCK = 3, ARMHAM = 3, ARMJETH = 3, ARMWAR = 3, ARMCV = 2, ARMFAV = 3, ARMFLASH = 3, ARMSTUMP = 3, ARMSAM = 3, ARMMLV = 2, ARMCA = 2, ARMFIG = 3, ARMPEEP = 1, ARMTHUND = 3, ARMATLAS = 1, ARMCS = 2, ARMPT = 3, ARMROY = 3, ARMSUB = 3, ARMTSHIP = 1, CORCK = 2, CORAK = 3, CORSTORM = 3, CORTHUD = 3, CORCRASH = 3, CORCV = 2, CORFAV = 3, CORGATOR = 3, CORRAID = 3, CORMIST = 3, CORLEVLR = 3, CORMLV = 2, CORCA = 2, CORVENG = 3, CORFINK = 1, CORSHAD = 3, CORVALK = 1, CORCS = 2, CORPT = 3, CORROY = 3, CORSUB = 3, CORTSHIP = 1, ARMACK = 2, ARMZEUS = 3, ARMFAST = 3, ARMFIDO = 3, ARMMAV = 3, ARMSNIPE = 3, ARMAMPH = 3, ARMVADER = 1, ARMASER = 1, ARMMARK = 1, ARMSPY = 1, ARMFARK = 2, ARMDECOM = 3, ARMACV = 2, ARMCROC = 3, ARMBULL = 3, ARMLATNK = 3, ARMMART = 3, ARMMERL = 3, ARMSPID = 3, ARMYORK = 3, ARMMANNI = 3, ARMSCAB = 3, ARMJAM = 1, ARMSEER = 1, ARMACA = 2, ARMBRAWL = 3, ARMPNIX = 3, ARMLANCE = 3, ARMHAWK = 3, ARMAWAC = 1, ARMACSUB = 2, ARMSUBK = 3, ARMCRUS = 3, ARMMSHIP = 3, ARMBATS = 3, ARMAAS = 3, ARMCARRY = 1, ARMSCRAM = 1, ARMSJAM = 1, CORACK = 2, CORPYRO = 3, CORCAN = 3, CORFAST = 3, CORSUMO = 3, CORHRK = 3, CORMORT = 3, CORAMPH = 3, CORROACH = 1, CORSPEC = 1, CORVOYR = 1, CORSPY = 1, CORNECRO = 2, CORDECOM = 3, CORACV = 2, CORSEAL = 3, CORREAP = 3, CORGOL = 3, CORMART = 3, CORVROC = 3, CORSENT = 3, CORMABM = 3, CORETER = 1, CORVRAD = 1, CORACA = 2, CORAPE = 3, CORHURC = 3, CORTITAN = 3, CORVAMP = 3, CORAWAC = 1, CORACSUB = 2, CORSHARK = 3, CORCRUS = 3, CORMSHIP = 3, CORBATS = 3, CORARCH = 3, CORSSUB = 3, CORCARRY = 1, CORSJAM = 1}

-- Factory roulette, the player's half: draws the slots that all of the player's factories of a type share, the Buy and Roll buttons and the window for what was rolled, and sends what the player
-- clicks. The match half (slots.c) rolls and decides everything; the two share the numbers below and say how they talk.
-- FACTORIES, LOOKS and LOOKS_OF come from factories.py, which build.sh puts above this.
local SLOTS, BUILDER_SLOT, TAKE = 5, 6, 32
local ROLL_SLOT, BUY_SLOT = 7, 8  -- the crates that a factory builds for a Roll and a Buy
local SAY_KEEP, SAY_DISCARD, SAY_ASK, SAY_DOORS = 9, 10, 11, 12
local SCRAP_OFF = 30  -- the percent that Scrap costs less
local MARK_X, MARK_Z = 64, 31000
local WORDS, WORD_MARK = 1 + SLOTS + 2, 7
local SLOT_METAL, ROLL_METAL, ENERGY_FOR_METAL = {{0, 150, 200, 275, 350}, {0, 300, 400, 550, 700}}, {100, 250}, 3  -- by the factory's level
local SCRAP, STANDARD, LEGENDARY = 0, 1, 5
local DAMAGE, ARMOUR, RATE, SPEED, REPAIR, BUILDING = 1, 2, 3, 4, 5, 6
local BUILDER, PLAIN_BUILDER = 15, 1 << 4 | 15
local LOW, HIGH = {[0] = 12, 0, 8, 15, 28, 45}, {[0] = 28, 0, 20, 32, 50, 80}

local BUILDING_BUILD, WAIT = 12, 66
local LEFT, RIGHT = 1, 2
local GRID_X, GRID_Y, CELL = 0, 155, 64  -- the build squares of the factories' pages, two in a row; the first is the construction unit's

local TIERS = {
  [0] = {name = "Scrap", rgb = {216, 116, 60}}, {name = "Standard", rgb = {246, 245, 236}}, {name = "Refined", rgb = {98, 216, 76}},
  {name = "Advanced", rgb = {60, 215, 255}}, {name = "Prototype", rgb = {196, 108, 255}}, {name = "Legendary", rgb = {255, 190, 30}},
}
local MODS = {
  {what = "damage", words = {[0] = "Feeble", "", "Keen", "Vicious", "Brutal", "Merciless"}},
  {what = "armour", words = {[0] = "Flimsy", "", "Sturdy", "Armoured", "Ironclad", "Unbreakable"}},
  {what = "fire rate", words = {[0] = "Jammed", "", "Snappy", "Rapid", "Relentless", "Unceasing"}},
  {what = "speed", words = {[0] = "Limping", "", "Brisk", "Swift", "Blistering", "Lightning"}},
  {what = "repair", words = {[0] = "", "", "Mending", "Healing", "Undying", "Immortal"}},
  {what = "build speed", words = {[0] = "Clumsy", "", "Handy", "Skilled", "Masterful", "Tireless"}},
}

-- ---- the game's own types, colours, pictures and letters

local types = {}
for i = 1, 65535 do
  local d = UnitDefs[i]
  if not d then break end
  types[d.unitname:upper()] = i
end
local LABS = {}  -- by a factory's type: the types it makes, by the number a rolled unit has
for _, f in ipairs(FACTORIES) do
  local units = {[BUILDER] = types[f.builder], level = f.level}
  for i, name in ipairs(f.units) do units[i - 1] = types[name] end
  if types[f.name] then LABS[types[f.name]] = units end
end

local palette = Client.file("palettes/palette.pal")
local function nearest(rgb)
  local best, found = math.huge, 255
  for i = 1, 255 do
    local r, g, b = palette:byte(4 * i + 1, 4 * i + 3)
    local d = (r - rgb[1]) ^ 2 + (g - rgb[2]) ^ 2 + (b - rgb[3]) ^ 2
    if d < best then best, found = d, i end
  end
  return found
end
for t = 0, LEGENDARY do TIERS[t].color = nearest(TIERS[t].rgb) end
local GREY, WHITE, GOOD, BAD = 83, 255, nearest({83, 223, 79}), nearest({255, 71, 0})

-- The panel font, which Draw.text writes in.
local console = Client.file("fonts/console.fnt")
local function consoleWidth(text)
  local w = 0
  for i = 1, #text do
    local at = string.unpack("<I2", console, 5 + 2 * text:byte(i))
    w = w + (at > 0 and console:byte(at + 1) or 0)
  end
  return w
end

-- The game's shaded letters are pictures. A letter hangs from the top of the I, as the game's windows have it.
local function pictureFont(path)
  local file, letters = Client.file(path), {}
  local entry = string.unpack("<I4", file, 13)
  local function frame(c)
    local at = string.unpack("<I4", file, entry + 41 + 8 * c)
    local w, h, _, y = string.unpack("<I2I2i2i2", file, at + 1)
    return w, h, y
  end
  local _, tall, top = frame(73)
  return function(c)
    local l = letters[c]
    if not l then
      local w, _, y = frame(c)
      l = {w = w, y = top - y, image = c ~= 32 and Image.gaf(path, "Haettenschweiler (120)", c) or nil}
      letters[c] = l
    end
    return l
  end, tall
end
local TITLE, LABEL = pictureFont("anims/hattfont12.gaf"), pictureFont("anims/hattfont11.gaf")
local function write(font, x, y, text, middle)
  if middle then
    local w = 0
    for i = 1, #text do w = w + font(text:byte(i)).w end
    x = x - w // 2
  end
  for i = 1, #text do
    local l = font(text:byte(i))
    if l.image then Draw.image(l.image, x, y + l.y) end
    x = x + l.w
  end
end

local images = {}
local function picture(name, clear)
  if images[name] == nil then images[name] = Image.pcx("roulette/" .. name .. ".pcx", clear) or false end
  return images[name] or nil
end
local gui = "anims/commongui.gaf"
local blank = Image.gaf(gui, "igpatch", 0)
local bars = {ARM = Image.gaf("anims/armint.gaf", "PANELBOT", 0), COR = Image.gaf("anims/corint.gaf", "PANELBOT", 0)}
local bar = bars.ARM  -- the player's side's, once it is known
local button = {Image.gaf(gui, "BUTTONS0", 20), Image.gaf(gui, "BUTTONS0", 21)}
local tiles = {}
for i = 0, 8 do tiles[i] = Image.gaf(gui, "BackTile", i) end

-- ---- what a rolled unit's number says (slots.c has how it is packed)

-- A rolled unit is kept here with its factory's type above its 32 bits, as the number of a unit is only the factory's own.
local function typeOf(v) return LABS[v >> 32][v & 15] end
local function tierOf(v) return v >> 4 & 7 end

local function modsOf(v)
  local t, list = tierOf(v), {}
  for i = 0, 2 do
    local m = v >> (7 + 8 * i) & 255
    local kind = m & 7
    if kind > 0 and MODS[kind] then
      local p = LOW[t] + (HIGH[t] - LOW[t]) * (m >> 3) // 31
      list[#list + 1] = {kind = kind, percent = t == SCRAP and -p or p}
    end
  end
  table.sort(list, function(a, b)
    if a.percent ~= b.percent then return math.abs(a.percent) > math.abs(b.percent) end
    return a.kind < b.kind
  end)
  return list
end

local function defOf(v) return UnitDefs[typeOf(v)] end

local function priceOf(v)
  local d, part = defOf(v), tierOf(v) == SCRAP and 100 - SCRAP_OFF or 100
  return ("M:%d E:%d"):format(d.metal * part // 100, d.energy * part // 100)
end

local function nameOf(v)
  local mods = modsOf(v)
  local word = mods[1] and MODS[mods[1].kind].words[tierOf(v)] or ""
  return word, defOf(v).name, (word ~= "" and word .. " " or "") .. defOf(v).name
end

local function linesOf(v)
  local out = {}
  for _, m in ipairs(modsOf(v)) do
    local text
    if m.kind == REPAIR then
      text = ("+%d repair/s"):format(math.max(m.percent * defOf(v).health // 4500, 1))
    else
      local p = m.percent
      -- a faster weapon goes by steps of 6% of its reload
      if m.kind == RATE and p > 0 then p = 10000 // (100 - 6 * ((100 - 10000 // (100 + p) + 3) // 6)) - 100 end
      text = ("%+d%% %s"):format(p, MODS[m.kind].what)
    end
    out[#out + 1] = {text = text, color = m.percent > 0 and GOOD or BAD}
  end
  if #out == 0 then out[1] = {text = "No modifiers", color = GREY} end
  return out
end

-- A rolled unit's picture, "small" as a build button or "large".
local function pictureOf(v, size)
  local bits, name = tierOf(v) << 6, defOf(v).unitname:upper()
  for _, m in ipairs(modsOf(v)) do bits = bits | 1 << (m.kind - 1) end
  local key = size .. name .. bits
  if images[key] == nil then images[key] = Image.gaf("roulette/" .. name:lower() .. ".gaf", size, LOOKS[LOOKS_OF[name]][bits] or 0) or false end
  return images[key] or blank
end

-- ---- hearing and saying

local built = {}  -- by unit number, how many units a builder of the player's has been seen to finish
local outbox, sentTick = {}, -1
local state, fresh = {}, {}  -- by factory type: what the player's factories of it hold, and true when what was rolled hasn't been seen
local heard, asked = {}, {}  -- by factory: the words being heard, the tick it was last asked
local kinds = {}  -- by factory, its type
local lines, from = {}, {}  -- by factory, its queue's slots in order, as last seen; by unit number, what was rolled for it

local function holds(factory) return state[kinds[factory]] end
local function say(factory, what, n) outbox[#outbox + 1] = {factory, what << 6 | n} end

local function listen(factory, o)
  for i = 1, o.n do
    local x = o.x[i] & 0xffff
    if o.kind[i] == WAIT and x >> 12 == WORD_MARK then
      local turn, h = x >> 4 & 255, heard[factory]
      if not h or h.turn ~= turn then
        h = {turn = turn, n = 0}
        heard[factory] = h
      end
      if not h[x & 15] then
        h[x & 15] = o.y[i] & 0xffff | (o.z[i] & 0xffff) << 16
        h.n = h.n + 1
        if h.n == WORDS then
          local type, version = kinds[factory], h[0] >> 16
          local lab, was = type << 32, state[type]
          -- each of the factories says it: words that are older than what is known are left
          if was and (version - was.version) & 0xffff >= 0x8000 then return end
          local function unit(w) return w ~= 0 and w | lab or nil end
          local s = {bought = h[0] & 7, waits = h[0] >> 3 & 15, taken = h[0] >> 7 & 255, version = version, slot = {}, rolled = unit(h[SLOTS + 1])}
          for k = 1, SLOTS do s.slot[k] = unit(h[k]) end
          s.slot[BUILDER_SLOT] = unit(h[SLOTS + 2]) or PLAIN_BUILDER | lab
          if s.rolled and was and (not was.rolled or was.taken ~= s.taken) then fresh[type] = true end
          state[type] = s
        end
      end
    end
  end
end

-- The slots of a factory's queue, in order. Once the factory starts an order its place no longer says the slot, and that is only
-- ever the first one: what was seen before, moved up by what has been finished since, still knows it.
local function follow(factory)
  local o, now, was = View.orders(factory, {"kind", "type", "target", "x", "y", "z"}), {}, lines[factory] or {}
  listen(factory, o)
  local built
  for i = 1, o.n do
    if o.kind[i] == BUILDING_BUILD then
      now[#now + 1] = o.z[i] == MARK_Z and o.x[i] // MARK_X or 0
      if #now == 1 and o.target[i] > 0 then built = o.target[i] end
    end
  end
  if now[1] == 0 then
    local function fits(done)
      if not was[1 + done] then return false end
      for i = 2, #now do
        if was[i + done] and was[i + done] ~= now[i] then return false end
      end
      return true
    end
    local done = math.max(#was - #now, 0)
    if not fits(done) then
      done = 0
      while done < #was and not fits(done) do done = done + 1 end
    end
    now[1] = was[1 + done] or 0
  end
  lines[factory] = now
  local s = holds(factory)
  if built and s and s.slot[now[1]] and not from[built] then from[built] = s.slot[now[1]] end
end

local function queued(factory)
  local n = {}
  for _, slot in ipairs(lines[factory] or {}) do n[slot] = (n[slot] or 0) + 1 end
  return n
end

-- How many of a slot are queued in all of the player's factories of a type.
local function queuedIn(type, slot)
  local n = 0
  for id, list in pairs(lines) do
    if kinds[id] == type then
      for _, at in ipairs(list) do if at == slot then n = n + 1 end end
    end
  end
  return n
end

-- Places or discards what was rolled. It says which roll it means, as another may be behind it.
local function settle(factory, what, k) say(factory, what, k | (holds(factory).taken & 7) << 3) end

-- The factory whose squares show, or nil.
local function lab()
  local list = UI.selection()
  return #list == 1 and lines[list[1]] and list[1] or nil
end

Client.on("frame", function()
  local tick = Client.tick()
  if outbox[1] and tick ~= sentTick then  -- one in a tick, as two would add up to another message
    local m = table.remove(outbox, 1)
    if kinds[m[1]] and not Order.produce(m[1], LABS[kinds[m[1]] or 0][0], m[2]) then Client.log("the factory took no message") end
    sentTick = tick
  end
  local u, here = View.units({"id", "type", "own", "building"}), {}
  for i = 1, u.n do
    if u.own[i] then
      here[u.id[i]] = true
      bar = bars[UnitDefs[u.type[i]].unitname:upper():sub(1, 3)] or bar
      if LABS[u.type[i]] and not u.building[i] then
        kinds[u.id[i]] = u.type[i]
        follow(u.id[i])
        if not (heard[u.id[i]] and heard[u.id[i]].n == WORDS) and tick - (asked[u.id[i]] or -60) >= 60 then
          asked[u.id[i]] = tick
          say(u.id[i], SAY_ASK, 1)
        end
      end
    end
  end
  for _, known in ipairs({from, heard, asked, lines, kinds, built}) do
    for id in pairs(known) do
      if not here[id] then known[id] = nil end
    end
  end
end)

-- ---- the screen

local hot, held = {}, nil  -- the places that take a click, as last drawn, and the one that is held down
local function place(x, y, w, h, click, about) hot[#hot + 1] = {x = x, y = y, w = w, h = h, click = click, about = about} end
local function over(x, y)
  for i = #hot, 1, -1 do
    local p = hot[i]
    if x >= p.x and y >= p.y and x < p.x + p.w and y < p.y + p.h then return p end
  end
end

Client.on("input", function(e)
  if e.type == "up" then held = nil end
  if e.type ~= "down" or (e.button ~= LEFT and e.button ~= RIGHT) then return end
  local p = over(e.screenX or e.x, e.screenY or e.y)
  if not p then return end
  held = p.x << 16 | p.y
  if p.click then p.click(e.button == RIGHT, e.shift) end
  return true
end)

local function frame(x, y, w, h)
  for row = 0, 2 do
    local top, tall = row == 0 and y or row == 1 and y + 64 or y + h - 64, row == 1 and h - 128 or 64
    for column = 0, 2 do
      local left, wide = column == 0 and x or column == 1 and x + 64 or x + w - 64, column == 1 and w - 128 or 64
      if tall > 0 and wide > 0 then
        Draw.clip(left, top, left + wide, top + tall)
        for down = top, top + tall - 1, 64 do
          for at = left, left + wide - 1, 64 do Draw.image(tiles[row * 3 + column], at, down) end
        end
      end
    end
  end
  Draw.clip()
end

local function edge(x, y, w, h, color, inside)
  Draw.rect(x, y, x + w, y + h, color)
  if inside then Draw.rect(x + 1, y + 1, x + w - 1, y + h - 1, inside) end
end

local function steel(x, y, text, click)
  local down = held == x << 16 | y
  Draw.image(button[down and 2 or 1], x, y)
  write(TITLE, x + 40, y + 3, text, true)
  place(x, y, 80, 20, click)
end

-- The two lines of each third of the bar at the bottom, where the game writes them.
local function bottom(screenH, thirds)
  local y = screenH - 32
  for i, lines in ipairs(thirds) do
    local x = ({129, 301, 471})[i]
    Draw.clip(x + 1, y, x + 168, screenH)
    Draw.image(bar, 129, y)
    Draw.clip()
    for k = 1, 2 do
      local l = lines[k]
      if l then Draw.text(x + 3 + (i > 1 and 3 or 0), y + 4 + 13 * (k - 1), type(l) == "table" and l.text or l, type(l) == "table" and l.color or GREY) end
    end
  end
end

local function aboutUnit(v)
  local l = linesOf(v)
  local _, _, name = nameOf(v)
  return {{name, priceOf(v)}, {l[1], l[2]}, {l[3], TIERS[tierOf(v)].name}}
end

local function cost(metal) return ("M:%d E:%d"):format(metal, metal * ENERGY_FOR_METAL) end

local ROLL_Y, DICE, DICE_MS = 445, 16, 60

local function drawSlots(factory, s)
  -- A Buy or a Roll that can't be paid for at once is queued as a unit is, and a right click takes it out again. There is one at a time.
  local n, type = queued(factory), kinds[factory]
  local level, buys = LABS[type].level, queuedIn(type, BUY_SLOT)
  local rolls = queuedIn(type, ROLL_SLOT)
  local free = buys + rolls + s.waits == 0 and not s.rolled
  local function click(slot) return function(right, shift) say(factory, slot, (right and TAKE or 0) | (shift and 5 or 1)) end end
  for k = 1, BUILDER_SLOT do
    local at = k % BUILDER_SLOT
    local x, y = GRID_X + at % 2 * CELL, GRID_Y + at // 2 * CELL
    local v = s.slot[k]
    if v then
      Draw.image(pictureOf(v, "small"), x, y)
      if tierOf(v) ~= STANDARD then edge(x, y, CELL, CELL, TIERS[tierOf(v)].color, 0) end
      local word = nameOf(v)
      if word ~= "" then write(LABEL, x + 32, y + 50, word, true) end
      if n[k] then write(TITLE, x + 5, y + 4, "+" .. n[k]) end
      place(x, y, CELL, CELL, click(k), aboutUnit(v))
    elseif k <= s.bought then
      Draw.image(blank, x, y)
      write(LABEL, x + 32, y + 27, "Open", true)
      place(x, y, CELL, CELL, nil, {{"Open slot", "Roll to fill it"}, {}, {}})
    else
      -- one that isn't bought. They are bought in their order, so only the next one takes a click
      local queued = k <= s.bought + buys
      local coming = k == s.bought + buys + 1
      local able = coming and free
      local down = able and held == x << 16 | y
      Draw.image(blank, x, y)
      Draw.image(picture("buy" .. (able and (down and 1 or 0) or 2), 0), x + (down and 21 or 20), y + (down and 14 or 13))
      write(LABEL, x + 32, y + 45, queued and "Queued" or ("M:%d"):format(SLOT_METAL[level][k]), true)
      place(x, y, CELL, CELL, (queued or coming) and click(BUY_SLOT) or nil, {queued and {"Slot " .. k .. " is queued", "Right click to take it out"} or not free and {"Slot " .. k, "One roll at a time"}
        or not coming and {("Slot %d  %s"):format(k, cost(SLOT_METAL[level][k])), "Buy the one before it first"}
        or {("Slot %d  %s"):format(k, cost(SLOT_METAL[level][k])), "Comes with a roll"}, {}, {}})
    end
  end
  -- the page arrows would change what is under the slots
  place(0, 350, 128, 17)

  -- Roll has the row of Attack and D-Gun, which no factory can use. Its dice turns while a roll is built.
  local x, y = 5, ROLL_Y
  local down = free and held == x << 16 | y
  Draw.image(picture("roll" .. (free and (down and 1 or 0) or 2)), x, y)
  local turning = (lines[factory] or {})[1] == ROLL_SLOT
  local die = ("dice%d"):format(turning and Client.time() // DICE_MS % DICE or 0)
  Draw.image(picture(die, 0), x + (down and 86 or 85), y + (down and 3 or 2))
  write(LABEL, x + 65, y + 16, ("M:%d"):format(ROLL_METAL[level]), true)
  if n[ROLL_SLOT] then write(TITLE, x + 65, y + 2, "+" .. n[ROLL_SLOT], true) end
  place(x, y, 112, 30, click(ROLL_SLOT), {{"Roll  " .. cost(ROLL_METAL[level]), rolls > 0 and "Right click to take it out" or not free and "One roll at a time" or "A random unit for a slot"}, {}, {}})
end

-- The window for what was rolled, in the middle of the view: the unit, and the factory's slots to put it in with one click. While it is
-- open the factory isn't selected, as the pointer over the window would be the factory's order cursor; it is again after. Selecting anything else
-- puts the window away until the factory is selected again.
local PICTURE, GAP = 128, 8
local open, letGo = nil, false  -- the factory whose window is open, and whether its selection has been let go yet

-- The shutters over what was rolled: the game's own, from over the battle room's Start button, and at its pace. The match half makes their sounds.
local DOORS, DOOR_MS, BLINK_MS = 9, 100, 90
local ADVANCED = 3
local doors = {}
for i = 1, DOORS do doors[i] = Image.pcx(("roulette/door%d.pcx"):format(i - 1), 0) end
local opened = nil  -- when the doors began to open

local function follow_window(factory)
  local s = open and holds(open)
  if open and not (s and s.rolled) then
    if s and #UI.selection() == 0 then UI.select({open}) end
    open = nil
  elseif open then
    if #UI.selection() == 0 then letGo = true elseif letGo then open = nil end
  end
  if not open and factory and holds(factory) and holds(factory).rolled then
    open, letGo = factory, false
    opened = nil
    UI.select({})
  end
  -- only a new roll is behind doors, not one that was put away and is looked at again
  if open and fresh[kinds[open]] then
    opened, fresh[kinds[open]] = Client.time(), nil
    say(open, SAY_DOORS, 1)
  end
end

local function drawWindow(ui)
  local s, factory = holds(open), open
  local v = s.rolled
  local w, h = 2 * 18 + SLOTS * CELL + (SLOTS - 1) * GAP, 284
  local x, y = ui.viewX + (ui.viewW - w) // 2, ui.viewY + (ui.viewH - h) // 2
  frame(x, y, w, h)
  place(x, y, w, h)
  local tier, _, _, name = TIERS[tierOf(v)], nameOf(v)
  local px, py = x + 20, y + 18
  local since = opened and Client.time() - opened or math.huge
  local shut = since < DOORS * DOOR_MS
  Draw.image(pictureOf(v, "large"), px, py)
  if shut then
    Draw.image(doors[since // DOOR_MS + 1], px, py)
    edge(px - 1, py - 1, PICTURE + 2, PICTURE + 2, GREY, GREY)
  else
    -- a good one blinks as it is revealed
    local lit = tierOf(v) >= ADVANCED and since < (DOORS * DOOR_MS + 6 * BLINK_MS) and (since - DOORS * DOOR_MS) // BLINK_MS % 2 == 0
    edge(px - 1, py - 1, PICTURE + 2, PICTURE + 2, lit and WHITE or tier.color, lit and WHITE or tier.color)
  end
  edge(px - 3, py - 3, PICTURE + 6, PICTURE + 6, 0)
  if not shut then
    local tx = px + PICTURE + 16
    write(TITLE, tx, py, name)
    Draw.text(tx, py + 19, tierOf(v) == LEGENDARY and tier.name .. ", ranks up fast" or tier.name, tier.color)
    for i, l in ipairs(linesOf(v)) do Draw.text(tx, py + 26 + 14 * i, l.text, l.color) end
    Draw.text(tx, py + 90, priceOf(v) .. " to build", tierOf(v) == SCRAP and GOOD or GREY)
    steel(tx, py + PICTURE - 20, "Discard", function() settle(factory, SAY_DISCARD, 1) end)
  end

  local sy, builder = py + PICTURE + 34, v & 15 == BUILDER
  if not shut then write(LABEL, x + w // 2, sy - 19, builder and "Click it to replace your " .. defOf(v).name:lower() or "Click a slot to put it there", true) end
  for k = builder and BUILDER_SLOT or 1, builder and BUILDER_SLOT or SLOTS do
    local cx, there = builder and x + (w - CELL) // 2 or x + 18 + (CELL + GAP) * (k - 1), s.slot[k]
    if there then
      Draw.image(pictureOf(there, "small"), cx, sy)
      edge(cx, sy, CELL, CELL, TIERS[tierOf(there)].color, 0)
      local word, base = nameOf(there)
      write(LABEL, cx + 32, sy + CELL + 5, word ~= "" and word or base, true)
    else
      Draw.image(blank, cx, sy)
      if k <= s.bought then write(LABEL, cx + 32, sy + 27, "Open", true) end
    end
    if (builder or k <= s.bought) and not shut then
      local at = {x = ui.screenX or ui.pointerX, y = ui.screenY or ui.pointerY}
      if at.x >= cx and at.y >= sy and at.x < cx + CELL and at.y < sy + CELL then edge(cx, sy, CELL, CELL, WHITE, WHITE) end
      if not there then edge(cx, sy, CELL, CELL, GREY) end
      place(cx, sy, CELL, CELL, function() settle(factory, SAY_KEEP, builder and 1 or k) end,
        there and {{"Replace " .. select(3, nameOf(there)), "with " .. name}, {linesOf(there)[1], linesOf(there)[2]}, {linesOf(there)[3], TIERS[tierOf(there)].name}} or {{"Open slot", "Put " .. name .. " here"}, {}, {}})
    end
  end
end

-- ---- veterans: chevrons over a unit for its kills, or for what it has built (slots.c has the same numbers)

local KILLS_FOR, BUILT_FOR, RANKS = {3, 8, 15}, {5, 12, 25}, {"Veteran", "Elite", "Heroic"}
local CREAM, DARK = nearest({232, 226, 176}), nearest({20, 22, 14})
local working = {}  -- by builder, what it was building when last seen

local function rankOf(id, kills)
  local v, need = from[id], KILLS_FOR
  if v and v & 15 == BUILDER then kills, need = built[id] or 0, BUILT_FOR end
  local n, rank = v and tierOf(v) == LEGENDARY and kills * 2 or kills, 0
  while need[rank + 1] and n >= need[rank + 1] do rank = rank + 1 end
  return rank, kills, need == BUILT_FOR
end

-- What the player's own builders finish is seen by looking: what one was at is no longer being built.
local function watch_builders(u)
  local building = {}
  for i = 1, u.n do building[u.id[i]] = u.building[i] end
  for id, v in pairs(from) do
    if v & 15 == BUILDER and building[id] == false then
      local o = View.orders(id, {"target"})
      local now = o.n > 0 and o.target[1] or 0
      local was = working[id]
      if was and building[was] == false then built[id], working[id], was = (built[id] or 0) + 1, nil, nil end
      if building[now] then working[id] = now elseif was and was ~= now then working[id] = nil end
    end
  end
end

local function chevrons(x, y, rank)
  for r = 0, rank - 1 do
    local top = y - r * 4
    for i = 0, 4 do
      for _, at in ipairs({x - 1 - i, x + i}) do Draw.rect(at, top + i - 1, at + 1, top + i + 3, DARK) end
    end
    for i = 0, 3 do
      for _, at in ipairs({x - 1 - i, x + i}) do Draw.rect(at, top + i, at + 1, top + i + 2, CREAM) end
    end
  end
end

-- The name of the unit under the pointer, over the one the game wrote, and what was rolled for it.
local function drawHover(state, v)
  local y, l = state.screenH - 32, linesOf(v)
  local _, _, name = nameOf(v)
  Draw.clip(156, y + 3, 299, y + 15)
  Draw.image(bar, 129, y)
  Draw.clip()
  Draw.text(245 - consoleWidth(name) // 2, y + 4, name, GREY)
  Draw.clip(472, y, 639, state.screenH)
  Draw.image(bar, 129, y)
  Draw.clip()
  for i = 1, math.min(#l, 3) do Draw.text(477, y + 11 * i - 9, l[i].text, l[i].color) end
end

local function size_of(type) return UnitDefs[type].footprintX, UnitDefs[type].footprintZ end

Client.on("drawground", function()
  local s = UI.state()
  local v = s.hover and from[s.hover]
  if not v or tierOf(v) == STANDARD then return end
  local u = View.units({"id", "type", "x", "y", "z"})
  for i = 1, u.n do
    if u.id[i] == s.hover then
      local x, y = UI.toScreen(u.x[i], u.y[i], u.z[i])
      Draw.circle(x, y, 8 * math.max(size_of(u.type[i])) + 4, TIERS[tierOf(v)].color)
    end
  end
end)

-- Over the units, at the corner of the ground each stands on. A factory says when a roll is done and waits to be looked at.
Client.on("draw", function()
  local u = View.units({"id", "type", "x", "y", "z", "kills", "building"})
  watch_builders(u)
  for i = 1, u.n do
    local s = holds(u.id[i])
    if s and s.rolled and not (open and kinds[open] == kinds[u.id[i]]) then
      local x, y = UI.toScreen(u.x[i], u.y[i], u.z[i])
      if x then write(TITLE, math.floor(x), math.floor(y) - 6, "Roll ready", true) end
    end
    local rank = u.building[i] and 0 or rankOf(u.id[i], u.kills[i])
    if rank > 0 then
      local x, y = UI.toScreen(u.x[i], u.y[i], u.z[i])
      local w, h = size_of(u.type[i])
      if x then chevrons(math.floor(x) + 8 * w, math.floor(y) - 8 * h, rank) end
    end
  end
end)

-- The rank of the unit under the pointer, at the right end of the bar: over the words that the game or drawHover has there.
local function drawRank(state)
  local u = View.units({"id", "kills", "building"})
  for i = 1, u.n do
    if u.id[i] == state.hover and not u.building[i] then
      local rank, n, builds = rankOf(u.id[i], u.kills[i])
      if rank == 0 then return false end
      local y, words = state.screenH - 32, {RANKS[rank], ("%d %s"):format(n, builds and "built" or "kills")}
      Draw.clip(578, y + 1, 640, state.screenH)
      Draw.image(bar, 129, y)
      Draw.clip()
      for k, text in ipairs(words) do Draw.text(636 - consoleWidth(text), y + 4 + 13 * (k - 1), text, k == 1 and CREAM or GREY) end
      return true
    end
  end
  return false
end

local named = false  -- whether the bar at the bottom had words of ours in the last frame

Client.on("drawscreen", function()
  hot = {}
  local before = named
  named = false
  local ui, factory = UI.state(), lab()
  local px, py = ui.screenX or ui.pointerX, ui.screenY or ui.pointerY
  local s = factory and holds(factory)
  follow_window(factory)
  if s then
    drawSlots(factory, s)
  end
  if open then drawWindow(ui) end
  if s or open then
    local at = over(px, py)
    if at then
      if at.about then
        bottom(ui.screenH, at.about)
        named = true
      elseif before and px >= 128 then
        bottom(ui.screenH, {{}, {}, {}})
      else
        named = before
      end
      return
    end
  end
  if ui.hover and kinds[ui.hover] and holds(ui.hover) and px >= 128 then
    -- an idle factory has an order of the mod's to wait: the game would say so
    local o, y = View.orders(ui.hover, {"kind"}), ui.screenH - 32
    if o.kind[1] == WAIT then
      Draw.clip(340, y, 430, y + 11)
      Draw.image(bar, 129, y)
      Draw.clip()
      Draw.text(384 - consoleWidth("Ready") // 2, y, "Ready", GREY)
    end
  end
  local v = ui.hover and from[ui.hover]
  if v and px >= 128 then
    drawHover(ui, v)
    drawRank(ui)
    named = true
  elseif ui.hover and px >= 128 and drawRank(ui) then
    named = true
  elseif before and not ui.hover and px >= 128 then
    -- the unit walked away from under the pointer: the game wiped its own words before ours were drawn a last time
    bottom(ui.screenH, {{}, {}, {}})
  elseif before then
    -- over the panel or a unit, where the game may have words of its own: ours are wiped once the pointer leaves it
    named = true
  end
end)
