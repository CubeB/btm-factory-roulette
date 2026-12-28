-- Selects the player's factories one after another, 60 frames each, for a picture of each panel; the camera goes along.
local f, list = 0, nil
Client.on("frame", function() f = f + 1
  local u = View.units({"id", "type", "own", "x", "z"})
  if f == 10 then list = {} for i = 1, u.n do local n = UnitDefs[u.type[i]].unitname:upper() if u.own[i] and (n:find("LAB") or n:find("VP$") or n:find("AP$") or n:find("SY$")) then list[#list + 1] = {u.id[i], u.x[i], u.z[i], n} end end Client.log(#list .. " factories") end
  if list and f % 60 == 20 then local q = list[f // 60 + 1] if q then UI.camera(q[2] + 60, q[3] + 60) UI.select({q[1]}) Client.log(f .. " " .. q[4]) end end
end)
