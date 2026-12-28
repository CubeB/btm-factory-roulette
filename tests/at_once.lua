-- Buy and Roll are done at once when they can be paid for, and queued when they can't, and there is one at a time. Run with tests/lab.txt, and with tests/poor.txt (60 metal, and metal makers).
local f, lab, now, heard, ty, m0, e0 = 0, nil, nil, {}
for i = 1, 65535 do local d = UnitDefs[i] if not d then break end if d.unitname:upper() == "ARMPW" then ty = i end end
local function purse() local p = View.players({"index", "metal", "energy"}) for i = 1, p.n do if p.index[i] == View.player() then return p.metal[i], p.energy[i] end end end
local function tell(what)
  local o, t, m, e = View.orders(lab, {"kind", "type"}), {}, purse()
  for i = 1, o.n do if o.kind[i] == 12 then t[#t + 1] = UnitDefs[o.type[i]].unitname end end
  local h = now and now[0] or 0
  Client.log(("%d %s: bought %d, rolled %s, waiting %d, queue [%s], spent %.0f metal %.0f energy"):format(f, what, h & 7, tostring(now and now[6] ~= 0), h >> 3 & 15, table.concat(t, " "), m0 - m, e0 - e))
end
Client.on("frame", function()
  f = f + 1
  local u = View.units({"id", "type", "own"})
  for i = 1, u.n do if u.own[i] and UnitDefs[u.type[i]].unitname:upper() == "ARMLAB" then lab = lab or u.id[i] end end
  if not lab then return end
  local o = View.orders(lab, {"kind", "x", "y", "z"})
  for i = 1, o.n do local x = o.x[i] & 0xffff if o.kind[i] == 66 and x >> 12 == 7 then local t = x >> 4 & 255
    local h = heard[t] or {n = 0} heard[t] = h heard[(t - 20) & 255] = nil
    if not h[x & 15] then h[x & 15] = o.y[i] & 0xffff | (o.z[i] & 0xffff) << 16 h.n = h.n + 1 if h.n == 8 then now = h end end end end
  local function say(w, n) m0, e0 = purse() Order.produce(lab, ty, w << 6 | n) end
  if f == 40 then say(8, 1) elseif f == 60 then tell("Buy") say(7, 1) elseif f == 80 then tell("Roll while one is there") say(7, 5) elseif f == 100 then tell("Roll x5")
  elseif f == 110 and now[6] == 0 then say(8, 33)
  elseif f == 130 then tell("taken out, if queued") if now[6] ~= 0 then Order.produce(lab, ty, 10 << 6 | 1 | (now[0] >> 7 & 7) << 3) end
  elseif f == 150 then say(7, 5) elseif f == 170 then tell("Roll x5 again") elseif f == 2900 then tell("later") end
end)
