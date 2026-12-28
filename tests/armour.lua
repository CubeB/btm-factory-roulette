-- One of each walks up to an A.K. of its own; what each A.K. laser hit takes from them is logged.
local f, p, hp, steps = 0, {}, {}, {{}, {}}
local function own(name) local u, o = View.units({"id", "type", "own", "building"}), {} for i = 1, u.n do if u.own[i] and not u.building[i] and UnitDefs[u.type[i]].unitname:upper() == name then o[#o + 1] = u.id[i] end end table.sort(o) return o end
Client.on("frame", function()
  f = f + 1
  if f == 5 then UI.camera(500, 330) end
  if f == 20 then UI.select(own("ARMLAB")) end
  if f == 1300 then p = own("ARMPW") Client.log("peewees " .. #p) Order.give({p[1]}, 2, 340, 0, 380, nil, false) Order.give({p[2]}, 2, 690, 0, 380, nil, false) end
  if f > 1300 then
    local u = View.units({"id", "health"})
    for i = 1, u.n do for k = 1, 2 do if u.id[i] == p[k] then
      local d = (hp[k] or u.health[i]) - u.health[i]
      if d > 0 then steps[k][#steps[k] + 1] = d end
      hp[k] = u.health[i]
    end end end
  end
  if f == 2190 then Client.log("plain lost " .. table.concat(steps[1], " ")) Client.log("vicious lost " .. table.concat(steps[2], " ")) end
end)
