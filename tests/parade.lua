-- Rolls and keeps the first four cards that aren't Standard, builds all five and lines them up.
local f, lab, now, heard, wait, slot, built, units = 0, nil, nil, {}, 0, 2, 0, nil
local ty for i = 1, 600 do local d = UnitDefs[i] if not d then break end if d.unitname:upper() == "ARMPW" then ty = i end end
local tiers = {nil, 0, 2, 4, 5}
Client.on("frame", function()
  f = f + 1
  local u, done = View.units({"id", "type", "own", "building"}), {}
  for i = 1, u.n do if u.own[i] then local n = UnitDefs[u.type[i]].unitname:upper() if n == "ARMLAB" then lab = u.id[i] elseif n == "ARMPW" and not u.building[i] then done[#done + 1] = u.id[i] end end end
  if not lab or f < 30 then return end
  local o = View.orders(lab, {"kind", "x", "y", "z"})
  for i = 1, o.n do local x = o.x[i] & 0xffff if o.kind[i] == 66 and x >> 12 == 7 then local t = x >> 4 & 255 heard[t] = heard[t] or {n = 0} if not heard[t][x & 15] then heard[t][x & 15] = o.y[i] & 0xffff | (o.z[i] & 0xffff) << 16 heard[t].n = heard[t].n + 1 end if heard[t].n == 8 then now = heard[t] heard[(t - 20) & 255] = nil end end end
  wait = wait - 1
  if wait > 0 then return end
  local function say(w, n) Order.produce(lab, ty, w << 6 | n) wait = 14 end
  if not now then return say(10, 1) end
  if slot <= 5 then
    local bought = now[0] & 7
    if now[6] == 0 then return say(bought < slot and 8 or 7, 1) end
    if now[6] >> 3 & 7 == tiers[slot] then slot = slot + 1 return say(8, slot - 1) end
    return say(10, 1)
  end
  if built < 5 then built = built + 1 return say(built, 1) end
  table.sort(done)
  if #done == 5 and not units then
    units = f UI.camera(560, 420)
    for i, id in ipairs(done) do Order.give({id}, 2, 440 + 45 * i, 0, 440, nil, false) end
    Client.log("ready at " .. f)
  end
end)
