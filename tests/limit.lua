-- The player who has a Kbot Lab and too little metal buys a slot, which the lab builds as a crate, puts what was rolled in it and builds one.
-- Says each change of the units it has. For unit numbers above the stock limit: tests/three_players.sh.
local types, f, last, lab, step, at = {}, 0, "", nil, 0, 0
for i = 1, 65535 do local d = UnitDefs[i] if not d then break end types[d.unitname:upper()] = i end
local function say(what, n) Order.produce(lab, types.ARMPW, what << 6 | n) end
Client.on("frame", function()
  f = f + 1
  local u, out, crate, done = View.units({"id", "type", "own", "building"}), {}, false, 0
  lab = nil
  for i = 1, u.n do if u.own[i] then
    local n = UnitDefs[u.type[i]].unitname:upper()
    if n == "ARMLAB" then lab = u.id[i] end
    if n:sub(1, 2) == "RL" then crate = true end
    if n ~= "ARMCOM" and n ~= "CORCOM" and n ~= "ARMMAKR" and n ~= "ARMSOLAR" then out[#out + 1] = n .. " " .. u.id[i] .. (u.building[i] and " building" or "") end
  end end
  if not lab then return end
  local t = Client.tick()
  if step == 0 and t > 40 then step = 1 say(8, 1) Client.log("buys") end
  if step == 1 and crate then step = 2 end
  if step == 2 and not crate then step = 3 at = t Client.log("tick " .. t .. ": the crate is gone") end
  if step == 3 and t > at + 30 then step = 4 at = t say(9, 2) end
  if step == 4 and t > at + 30 then step = 5 say(2, 1) end
  local o, k = View.orders(lab, {"kind", "x", "z"}), {}
  for i = 1, o.n do if o.kind[i] == 12 then k[#k + 1] = o.z[i] == 31000 and o.x[i] // 64 or "begun" end end
  out[#out + 1] = "queue [" .. table.concat(k, " ") .. "]"
  local s = table.concat(out, ", ")
  if s ~= last then last = s Client.log("tick " .. t .. ": " .. s .. ", metal " .. View.players({"metal"}).metal[3] // 1) end
end)
