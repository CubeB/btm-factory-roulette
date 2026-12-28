-- What a cancelled unit costs: a plain Peewee, then a Scrap unit rolled for slot 2. Run with tests/shared.txt.
local f, lab, now, heard, stage, wait, ty, m0, f0 = 0, nil, nil, {}, 0, 0
for i = 1, 65535 do local d = UnitDefs[i] if not d then break end if d.unitname:upper() == "ARMPW" then ty = i end end
local function purse() local p = View.players({"index", "metal"}) for i = 1, p.n do if p.index[i] == View.player() then return p.metal[i] end end end
local function say(w, n, t) Order.produce(lab, ty, w << 6 | n) wait = t or 14 end
local function settle(what, k) say(what, k | (now[0] >> 7 & 7) << 3) end
Client.on("frame", function()
  f = f + 1
  local u = View.units({"id", "type", "own"})
  for i = 1, u.n do if u.own[i] and UnitDefs[u.type[i]].unitname:upper() == "ARMLAB" then lab = lab or u.id[i] end end
  if not lab then return end
  local o, n = View.orders(lab, {"kind", "x", "y", "z"}), 0
  for i = 1, o.n do local x = o.x[i] & 0xffff if o.kind[i] == 12 then n = n + 1 end if o.kind[i] == 66 and x >> 12 == 7 then local t = x >> 4 & 255
    local h = heard[t] or {n = 0} heard[t] = h heard[(t - 20) & 255] = nil
    if not h[x & 15] then h[x & 15] = o.y[i] & 0xffff | (o.z[i] & 0xffff) << 16 h.n = h.n + 1 if h.n == 8 then now = h end end end end
  wait = wait - 1
  if wait > 0 or f < 30 then return end
  local slot = stage < 10 and 1 or 2
  local s = (stage < 3 or stage > 9) and stage % 10 or 9
  if stage == 0 and not now then say(11, 1)
  elseif s == 0 then m0, f0 = purse(), f say(slot, 1, 200) stage = stage + 1
  elseif s == 1 then Client.log(("slot %d: building, %.1f gone"):format(slot, m0 - purse() + (f - f0) / 30)) say(slot, 33, 120) stage = stage + 1
  elseif s == 2 then Client.log(("slot %d: cancelled, %.1f gone"):format(slot, m0 - purse() + (f - f0) / 30)) stage = stage == 2 and 5 or 19
  elseif stage == 5 then say(8, 1) stage = 6
  elseif stage == 6 and n == 0 then
    local v = now[6]
    if v ~= 0 and v & 15 ~= 15 and v >> 4 & 7 == 0 then settle(9, 2) stage = 7 elseif v ~= 0 then settle(10, 1) else say(7, 5) end
  elseif stage == 7 then if now[6] ~= 0 then settle(10, 1) else stage = 10 wait = 60 end end
end)
