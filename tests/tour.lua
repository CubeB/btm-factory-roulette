-- For whichever factory the player has: rolls for a quick one of its first unit, builds it beside the plain one, and times both. Then a quick
-- and a slow construction unit: the time each takes over the same building. Says each part as it goes.
local f, lab, heard, now, wait, stage = 0, nil, {}, nil, 0, 1
local FACTORY, FIRST, BUILDER, UNITS_OF
local types = {} for i = 1, 65535 do local d = UnitDefs[i] if not d then break end types[d.unitname:upper()] = i end
local FACS = {ARMLAB = {"ARMPW", "ARMCK"}, ARMVP = {"ARMFAV", "ARMCV"}, ARMAP = {"ARMFIG", "ARMCA"}, ARMSY = {"ARMPT", "ARMCS"}, CORLAB = {"CORAK", "CORCK"}, CORVP = {"CORFAV", "CORCV"}, CORAP = {"CORVENG", "CORCA"}, CORSY = {"CORPT", "CORCS"}, ARMALAB = {"ARMZEUS", "ARMACK"}, ARMAVP = {"ARMCROC", "ARMACV"}, ARMAAP = {"ARMBRAWL", "ARMACA"}, ARMASY = {"ARMSUBK", "ARMACSUB"}, CORALAB = {"CORPYRO", "CORACK"}, CORAVP = {"CORSEAL", "CORACV"}, CORAAP = {"CORAPE", "CORACA"}, CORASY = {"CORSHARK", "CORACSUB"}}
local LOW, HIGH = {[0] = 20, 0, 8, 15, 28, 45}, {[0] = 40, 0, 20, 32, 50, 80}
local function has(v, kind) local t = v >> 4 & 7 for m = 0, 2 do local b = v >> (7 + 8 * m) & 255 if b & 7 == kind then local p = LOW[t] + (HIGH[t] - LOW[t]) * (b >> 3) // 31 return t == 0 and -p or p end end return 0 end
local function text(v) return ("kind %d tier %d dmg%+d arm%+d rate%+d spd%+d rep%+d bld%+d"):format(v & 15, v >> 4 & 7, has(v, 1), has(v, 2), has(v, 3), has(v, 4), has(v, 5), has(v, 6)) end
local want = {
  {"quick one", function(v) return v & 15 == 0 and has(v, 4) >= 20 end, 2},
  {"fast builder", function(v) return v & 15 == 15 and has(v, 6) >= 10 end, 6},
  {"slow builder", function(v) return v & 15 == 15 and has(v, 6) <= -12 end, 6}}
local seen, trail, made, order, site, rolls, kinds = {}, {}, {}, nil, nil, 0, {}
local function say(w, n) Order.produce(lab, types[FACS[FACTORY][1]], w << 6 | n) wait = 14 end
Client.on("frame", function()
  f = f + 1
  local u, r = View.units({"id", "type", "own", "building", "health", "x", "z"}), {}
  for i = 1, u.n do
    local n = UnitDefs[u.type[i]].unitname:upper()
    r[u.id[i]] = {n = n, own = u.own[i], b = u.building[i], hp = u.health[i], x = u.x[i], z = u.z[i]}
    if u.own[i] and FACS[n] then lab, FACTORY = u.id[i], n end
  end
  if not lab or f < 30 then return end
  local o = View.orders(lab, {"kind", "x", "y", "z", "target"})
  for i = 1, o.n do
    local x = o.x[i] & 0xffff
    if o.kind[i] == 66 and x >> 12 == 7 then
      local t = x >> 4 & 255
      heard[t] = heard[t] or {n = 0}
      if not heard[t][x & 15] then heard[t][x & 15] = o.y[i] & 0xffff | (o.z[i] & 0xffff) << 16 heard[t].n = heard[t].n + 1 end
      if heard[t].n == 8 then now = heard[t] heard[(t - 20) & 255] = nil end
    end
  end
  wait = wait - 1
  if wait > 0 then return end
  if not now then return say(11, 1) end
  local function get(i, build)  -- rolls for the i'th thing wanted, keeps it and builds it
    local w = want[i]
    if not w.done then
      local v = now[6]
      if v == 0 then if now[0] & 7 < 2 then say(8, 1) else say(7, 1) end return end
      rolls = rolls + 1 kinds[v & 15] = (kinds[v & 15] or 0) + 1
      if not w[2](v) then return say(10, 1) end
      Client.log(FACTORY .. " " .. w[1] .. " after " .. rolls .. ": " .. text(v))
      w.done = true say(9, w[3] == 6 and 1 or w[3]) return
    end
    return true
  end
  local function newest(n) local best for id, q in pairs(r) do if q.own and q.n == n and not q.b and not made[id] then best = id end end return best end
  if stage == 1 then say(1, 1) stage = 2
  elseif stage == 2 then local id = newest(FACS[FACTORY][1]) if id then made[id] = true trail.plain = {id = id, best = 0} stage = 3 end
  elseif stage == 3 then if get(1) then say(2, 1) stage = 4 end
  elseif stage == 4 then local id = newest(FACS[FACTORY][1]) if id then made[id] = true trail.quick = {id = id, best = 0} stage, order = 5, f
      for _, q in pairs(trail) do Order.give({q.id}, 2, r[q.id].x > 1500 and r[q.id].x - 1200 or r[q.id].x + 1200, 0, r[q.id].z + (q == trail.quick and 60 or 0), nil, false) end end
  elseif stage == 5 then
    for _, q in pairs(trail) do local p = r[q.id] if p then q[f] = {p.x, p.z} local w = q[f - 30] if w then q.best = math.max(q.best, ((p.x - w[1]) ^ 2 + (p.z - w[2]) ^ 2) ^ .5) end end end
    if f == order + 330 then Client.log(("%s speed: plain %.1f, quick %.1f, %+.0f%%"):format(FACTORY, trail.plain.best, trail.quick.best, 100 * trail.quick.best / math.max(trail.plain.best, .1) - 100)) stage = 12 end
  elseif stage == 6 or stage == 8 or stage == 10 then
    if stage == 6 or get(stage // 2 - 2) then say(6, 1) stage = stage + 1 end
  elseif stage == 7 or stage == 9 or stage == 11 then
    local id = newest(FACS[FACTORY][2])
    if id and not site then
      made[id] = true
      site = {id = id, f = f, at = nil}
      local side = FACTORY:sub(1, 3)
      local ship = FACTORY:sub(4) == "SY"
      local what = types[side .. (ship and "TIDE" or "SOLAR")]
      local cx, cz = r[id].x // 16, r[id].z // 16
      for ring = 6, 40, 2 do for _, d in ipairs({{1, 0}, {-1, 0}, {0, 1}, {0, -1}, {1, 1}, {-1, -1}, {1, -1}, {-1, 1}}) do
        if not site.at and Order.build({id}, what, cx + d[1] * ring, cz + d[2] * ring, false) then site.at = what end end end
      if not site.at then Client.log(FACTORY .. " found no site") stage, site = 99, nil end
    elseif site then
      for k, q in pairs(r) do if q.own and q.n == UnitDefs[site.at].unitname:upper() and not made[k] then
        if q.b and not site.s then site.s, site.hp = f, q.hp end
        if not q.b then Client.log(("%s %s builder took %d ticks over a %s, health at the end %d"):format(FACTORY, ({[7] = "plain", [9] = "fast", [11] = "slow"})[stage], f - (site.s or f), q.n, q.hp)) made[k] = true stage, site = stage + 1, nil return end
      end end
    end
  elseif stage == 12 then
    local s = {} for k, n in pairs(kinds) do s[#s + 1] = k .. ":" .. n end table.sort(s) Client.log(FACTORY .. " done, " .. rolls .. " rolls, kinds " .. table.concat(s, " ")) stage = 99
  end
end)
