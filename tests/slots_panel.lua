-- Fills the slots of a Kbot Lab one at a time, an open one included, and keeps it selected for pictures. For --realtime runs with tests/lab.txt or tests/rich.txt.
local f, lab, ty = 0
for i = 1, 65535 do local d = UnitDefs[i] if not d then break end if d.unitname:upper() == "ARMPW" then ty = i end end
local at = {[40] = {8, 1}, [50] = {10, 1}, [80] = {7, 1}, [90] = {10, 1}, [120] = {8, 1}, [130] = {9, 2}, [140] = {7, 1}, [150] = {9, 3}, [180] = {8, 1}, [190] = {9, 4}, [200] = {8, 1}, [210] = {9, 5}}
Client.on("frame", function()
  f = f + 1
  if f == 5 then UI.camera(500, 270) end
  local u = View.units({"id", "type", "own"})
  for i = 1, u.n do if u.own[i] and UnitDefs[u.type[i]].unitname:upper() == "ARMLAB" then lab = u.id[i] end end
  if f == 20 or f == 30 or f == 60 or f == 160 or f == 220 then UI.select({lab}) end
  if at[f] then Order.produce(lab, ty, at[f][1] << 6 | at[f][2]) end
end)
