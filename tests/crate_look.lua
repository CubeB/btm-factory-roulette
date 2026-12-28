-- Queues crates and says what the factory is at, for finding out why one isn't begun. Needs --realtime for its pictures.
local f, lab, ty = 0
for i = 1, 65535 do local d = UnitDefs[i] if not d then Client.log(i - 1 .. " types") break end if d.unitname:upper() == "ARMPW" then ty = i end if d.unitname:sub(1, 2) == "RL" then Client.log(i .. " " .. d.unitname .. " " .. d.metal) end end
Client.on("frame", function()
  f = f + 1
  local u = View.units({"id", "type", "own", "x", "y", "z", "building"})
  if f == 5 then UI.camera(500, 270) end
  for i = 1, u.n do local k = UnitDefs[u.type[i]].unitname:upper() if u.own[i] then if k == (FACTORY or "ARMLAB") then lab = lab or u.id[i] end if f % 100 == 0 then Client.log(f .. ": " .. k .. " at " .. u.x[i] .. " " .. u.z[i] .. (u.building[i] and " unfinished" or "")) end end end
  if f == 20 then UI.select({lab}) end
  if f == 40 then Order.produce(lab, ty, 7 << 6 | 3) end
  if f > 40 and f % 100 == 0 and lab then local o, t = View.orders(lab, {"kind", "type", "target", "x", "z"}), {} for i = 1, o.n do t[#t + 1] = o.kind[i] .. "/" .. o.type[i] .. "/" .. o.target[i] end Client.log(table.concat(t, " ")) end
end)
