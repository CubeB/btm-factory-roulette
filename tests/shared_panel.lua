-- Selects the first of two Kbot Labs, and at frame 260 the second: what was placed in one shows in the other's squares. Needs tests/shared.txt and --realtime.
local f = 0
Client.on("frame", function()
  f = f + 1
  if f == 5 then UI.camera(560, 270) end
  if f ~= 20 and f ~= 260 then return end
  local labs, u = {}, View.units({"id", "type", "own"})
  for i = 1, u.n do if u.own[i] and UnitDefs[u.type[i]].unitname:upper() == "ARMLAB" then labs[#labs + 1] = u.id[i] end end
  table.sort(labs)
  UI.select({labs[f == 20 and 1 or 2]})
end)
