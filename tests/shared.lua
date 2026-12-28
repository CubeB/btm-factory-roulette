-- Two Kbot Labs and a vehicle plant: a roll in one lab is in the other and not in the plant, a slot given another unit changes it in every
-- queue, and a lab built after both were destroyed has the same slots. Needs tests/shared.txt.
local f, stage, wait, labs, plant, com, now, heard, made, seen, SLOT, was, site = 0, 1, 0, {}, nil, nil, {}, {}, {}, {}, 2, nil, nil
local types = {} for i = 1, 65535 do local d = UnitDefs[i] if not d then break end types[d.unitname:upper()] = i end
local POOL = {[0] = "ARMPW", "ARMFLEA", "ARMROCK", "ARMHAM", "ARMJETH", "ARMWAR", [15] = "ARMCK"}
local function log(...) Client.log(f .. ": " .. string.format(...)) end
local function say(id, w, n) Order.produce(id, types[id == plant and "ARMFAV" or "ARMPW"], w << 6 | n) wait = 14 end
local function words(id) local t = {} for i = 0, 7 do t[#t + 1] = i == 0 and now[id][0] & 7 or ("%x"):format(now[id][i]) end return table.concat(t, " ") end
local function slots(id) local t = {} for i = 1, 5 do t[i] = ("%x"):format(now[id][i]) end return table.concat(t, " ") end
local function queue(id)
  local o, t = View.orders(id, {"kind", "type", "x", "z"}), {}
  for i = 1, o.n do if o.kind[i] == 12 then t[#t + 1] = (o.z[i] == 31000 and o.x[i] // 64 or "*") .. ":" .. UnitDefs[o.type[i]].unitname end end
  return #t > 0 and table.concat(t, " ") or "empty"
end
local function get(id, good)  -- rolls until it has a good one, and puts it in the slot
  local v, turn = now[id][6], (now[id][0] >> 7 & 7) << 3
  if v == 0 then if queue(id):find("RL") then return end return say(id, now[id][0] & 7 < 2 and 8 or 7, 1) end
  if v & 15 ~= 15 and good(v) then say(id, 9, SLOT | turn) return true end
  say(id, 10, 1 | turn)
end
Client.on("frame", function()
  f = f + 1
  local u, here = View.units({"id", "type", "own", "building", "x", "z"}), {}
  labs = {}
  for i = 1, u.n do local k = UnitDefs[u.type[i]].unitname:upper() if u.own[i] then
    here[u.id[i]] = k
    if k == "ARMLAB" and not u.building[i] then labs[#labs + 1] = u.id[i] elseif k == "ARMVP" then plant = u.id[i] elseif k == "ARMCOM" then com = {u.id[i], u.x[i], u.z[i]}
    elseif not u.building[i] and not made[u.id[i]] and k ~= "ARMLAB" then made[u.id[i]] = k if f > 5 then log("built %s", k) end end end end
  table.sort(labs)
  if f == 5 then UI.camera(600, 270) end
  for id in pairs(here) do if here[id] == "ARMLAB" or here[id] == "ARMVP" then
    local o = View.orders(id, {"kind", "x", "y", "z"})
    heard[id] = heard[id] or {}
    for i = 1, o.n do local x = o.x[i] & 0xffff if o.kind[i] == 66 and x >> 12 == 7 then local t = x >> 4 & 255
      local h = heard[id][t] or {n = 0} heard[id][t] = h heard[id][(t - 20) & 255] = nil
      if not h[x & 15] then h[x & 15] = o.y[i] & 0xffff | (o.z[i] & 0xffff) << 16 h.n = h.n + 1 if h.n == 8 then now[id] = h end end end end end end
  wait = wait - 1
  if wait > 0 or f < 30 then return end
  local a, b = labs[1], labs[2]
  if stage == 1 then
    if not (now[a] and now[b] and now[plant]) then return end
    if get(a, function(v) return v & 15 == 2 end) then stage = 2 end
  elseif stage == 2 then
    log("after a buy in A: A %s | B %s | plant %s", words(a), words(b), words(plant))
    log(words(a) == words(b) and now[plant][0] & 7 == 1 and "SAME, plant apart" or "WRONG")
    say(b, 2, 3) stage = 3
  elseif stage == 3 then say(b, 1, 2) stage = 4
  elseif stage == 4 then if get(a, function(v) return v & 15 == 0 and v >> 4 & 7 > 1 end) then stage = 5 end
  elseif stage == 5 then
    log("slot 2 swapped from A: B's queue %s | %s", queue(b), words(a) == words(b) and "SAME" or "WRONG") was = slots(a) say(b, 2, 32 + 1) stage = 6
  elseif stage == 6 then log("one taken out of slot 2: %s", queue(b)) stage = 7
  elseif stage == 7 then
    if queue(b) == "empty" and queue(a) == "empty" then stage = 8 UI.select({a, b}) wait = 20 log("queue done, destroying both labs") end
  elseif stage == 8 and #labs == 0 then
    log("both labs gone") stage = 9
    for dz = 8, 30 do for dx = -12, 12, 2 do local x, z = com[2] // 16 + dx, com[3] // 16 + dz
      if Order.build({com[1]}, types.ARMLAB, x, z, false) then return log("building a new lab") end end end
    log("no site")
  elseif stage == 9 and a then if not now[a] then return end
    log("new lab: %s | %s", words(a), slots(a) == was and "SAME AS BEFORE" or "WRONG, was " .. was) stage = 10 end
end)
