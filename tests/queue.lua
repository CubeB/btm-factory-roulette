local f, last = 0, ""
Client.on("frame", function()
  f = f + 1
  if f == 5 then UI.camera(500, 270) end
  local u = View.units({"id", "type", "own", "building"})
  local lab, n = nil, 0
  for i = 1, u.n do if u.own[i] then local k = UnitDefs[u.type[i]].unitname:upper() if k == "ARMLAB" then lab = u.id[i] end if k == "ARMPW" and not u.building[i] then n = n + 1 end end end
  if f == 20 then UI.select({lab}) end
  if not lab then return end
  local o = View.orders(lab, {"kind", "type", "x", "z"})
  local t = {}
  for i = 1, o.n do t[i] = o.z[i] == 31000 and tostring(o.x[i] // 64) or (o.kind[i] == 12 and "building" or "k" .. o.kind[i]) end
  local s = table.concat(t, " ")
  if s ~= last then Client.log(f .. ": [" .. s .. "] out " .. n) last = s end
end)
