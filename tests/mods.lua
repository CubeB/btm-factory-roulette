-- Rolls until it has a fast shooter, a slow one, a quick one and one that repairs itself, builds them with a plain one, and measures.
local f, lab, heard, now, wait, stage = 0, nil, {}, nil, 0, 1
local ty for i = 1, 600 do local d = UnitDefs[i] if not d then break end if d.unitname:upper() == "ARMPW" then ty = i end end
local LOW, HIGH = {[0] = 20, 0, 8, 15, 28, 45}, {[0] = 40, 0, 20, 32, 50, 80}
local function has(v, kind) local t = v >> 4 & 7 for m = 0, 2 do local b = v >> (7 + 8 * m) & 255 if b & 7 == kind then local p = LOW[t] + (HIGH[t] - LOW[t]) * (b >> 3) // 31 return t == 0 and -p or p end end return 0 end
local function text(v) return ("tier %d dmg%+d arm%+d rate%+d spd%+d rep%+d"):format(v >> 4 & 7, has(v, 1), has(v, 2), has(v, 3), has(v, 4), has(v, 5)) end
local want = {
  {"fast shooter", function(v) return has(v, 3) >= 25 end}, {"slow shooter", function(v) return has(v, 3) <= -20 end},
  {"quick one", function(v) return has(v, 4) >= 25 end}, {"self-repairer", function(v) return has(v, 5) >= 15 end}}
local trail
local kept, built, units, t0, x0, hp, hits, healed = {}, false, nil, nil, {}, {}, {}, {}
local function say(w, n) Order.produce(lab, ty, w << 6 | n) wait = 14 end
local function rows() local u, r = View.units({"id", "type", "own", "building", "health", "x", "z"}), {} for i = 1, u.n do r[u.id[i]] = {n = UnitDefs[u.type[i]].unitname:upper(), own = u.own[i], b = u.building[i], hp = u.health[i], x = u.x[i], z = u.z[i]} end return r end
Client.on("frame", function()
  f = f + 1
  local r = rows()
  for id, u in pairs(r) do if u.own and u.n == "ARMLAB" then lab = id end end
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
  if stage <= 4 and wait <= 0 then
    if not now then return say(11, 1) end
    local bought = now[0] & 7
    if now[6] == 0 then return say(bought < stage + 1 and 8 or 7, 1) end
    local v = now[6]
    if v & 15 == 0 and want[stage][2](v) then Client.log("slot " .. stage + 1 .. " " .. want[stage][1] .. ": " .. text(v)) stage = stage + 1 return say(9, stage | (now[0] >> 7 & 7) << 3) end
    return say(10, 1 | (now[0] >> 7 & 7) << 3)
  end
  if stage == 5 and wait <= 0 then
    if not built then built = 1 end
    if built <= 5 then say(built, 1) built = built + 1 return end
    local done = {}
    for id, u in pairs(r) do if u.own and u.n == "ARMPW" and not u.b then done[#done + 1] = id end end
    table.sort(done)
    if #done == 5 then
      units, stage, t0 = done, 6, f
      for i, id in ipairs(units) do Order.give({id}, 2, 200 + 20 * i, 0, 250 + 30 * i, nil, false) end
    end
  end
  if stage == 6 then
    -- the best 30 ticks of each, wherever they are
    trail = trail or {}
    for i, id in ipairs(units) do
      local q = trail[i] or {best = 0} trail[i] = q
      if r[id] then
        q[f] = {r[id].x, r[id].z}
        local w = q[f - 30]
        if w then q.best = math.max(q.best, (math.abs(q[f][2] - w[2]) < 3 and math.abs(q[f][1] - w[1]) or 0)) end
      end
    end
    if f == t0 + 300 then for i, id in ipairs(units) do Order.give({id}, 2, 640, 0, 230 + 35 * i, nil, false) end end
    if f == t0 + 800 then
      for i, id in ipairs(units) do Client.log(("speed of %s: %.1f pixels in 30 ticks, %+.0f%%"):format(i == 1 and "plain" or want[i - 1][1], trail[i].best, 100 * trail[i].best / trail[1].best - 100)) end
      local s = {} for id, u in pairs(r) do if u.n == "CORFUS" then s[#s + 1] = id end end table.sort(s, function(a, b) return r[a].x < r[b].x end)
      for i = 1, 3 do Order.give({units[i]}, 3, r[s[i]].x, 0, r[s[i]].z, s[i], false) end
      hits = {s = s} Order.give({units[5]}, 2, 330, 0, 790, nil, false)
    end
    if f == t0 + 1150 or f == t0 + 1450 then
      for i = 1, 3 do local u = r[hits.s[i]] if not u then Client.log('target ' .. i .. ' is gone') hits[i] = -1 hp[i] = 0 elseif f == t0 + 1150 then hp[i] = u.hp else hits[i] = hp[i] - u.hp end end
      if f == t0 + 1450 then for i = 1, 3 do Client.log(("health taken in 300 ticks by %s: %d"):format(i == 1 and "plain" or want[i - 1][1], hits[i])) end end
    end
    local u = r[units[5]]
    if u and f > t0 + 800 then
      if hp.r and u.hp < hp.r and not hp.back then hp.back = true Order.give({units[5]}, 2, 420, 0, 330, nil, false) Client.log("self-repairer hit, down to " .. u.hp) end
      if hp.r and u.hp > hp.r then healed[#healed + 1] = u.hp - hp.r hp.t = hp.t or f hp.e = f end
      hp.r = u.hp
    end
    if f == t0 + 3000 then Client.log("self-repair steps: " .. table.concat(healed, " ") .. "  over " .. ((hp.e or 0) - (hp.t or 0)) .. " ticks, health now " .. (u and u.hp or 0)) end
  end
end)
