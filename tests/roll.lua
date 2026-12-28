-- Says what the lab's orders and the purse are as they change.
local f, last = 0, ""
Client.on("frame", function()
  f = f + 1
  if f == 5 then UI.camera(500, 270) end
  local u = View.units({"id", "type", "own"})
  local lab
  for i = 1, u.n do if u.own[i] and UnitDefs[u.type[i]].unitname:upper() == "ARMLAB" then lab = u.id[i] end end
  if not lab then return end
  if f == 20 then UI.select({lab}) end
  local o, n = View.orders(lab, {"kind"}), {}
  for i = 1, o.n do n[o.kind[i]] = (n[o.kind[i]] or 0) + 1 end
  local p = View.players({"index", "metal", "energy"})
  local s = "wait " .. (n[66] or 0) .. " build " .. (n[12] or 0)
  if s ~= last then Client.log(f .. ": " .. s .. "  M " .. p.metal[1] .. " E " .. p.energy[1]) last = s end
end)
