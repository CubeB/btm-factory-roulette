-- Builds one of each and lines them up beside each other, facing the camera.
local f = 0
local function mine(name) local u, o = View.units({"id", "type", "own", "building"}), {} for i = 1, u.n do if u.own[i] and not u.building[i] and UnitDefs[u.type[i]].unitname:upper() == name then o[#o + 1] = u.id[i] end end table.sort(o) return o end
Client.on("frame", function()
  f = f + 1
  if f == 5 then UI.camera(500, 270) end
  if f == 20 then UI.select(mine("ARMLAB")) end
  if f == 1700 then UI.camera(470, 380) end
  if f == 1300 then local p = mine("ARMPW") Client.log("peewees " .. #p) for i, id in ipairs(p) do Order.give({id}, 2, 380 + 60 * i, 0, 380, nil, false) end end
end)
