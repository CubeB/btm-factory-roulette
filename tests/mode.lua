-- Says the order mode and the factory's queue as they change.
local f, last = 0, ""
Client.on("frame", function() f = f + 1
  if f == 5 then UI.camera(500, 270) end
  local u, lab = View.units({"id", "type", "own"}) for i = 1, u.n do if u.own[i] and UnitDefs[u.type[i]].unitname:upper() == "ARMLAB" then lab = u.id[i] end end
  if not lab then return end
  if f == 20 then UI.select({lab}) end
  local o, n = View.orders(lab, {"kind"}), 0 for i = 1, o.n do if o.kind[i] == 12 then n = n + 1 end end
  local s = "mode " .. UI.state().mode .. ", selected " .. #UI.selection() .. ", queued " .. n
  if s ~= last then Client.log(f .. ": " .. s) last = s end
end)
