-- Every factory in the match gets a Buy and a Roll, and says how many crates it finished. For any of the try_*.txt scenarios.
local f, seen, got = 0, {}, {}
local first = {} for _, x in ipairs(FACTORIES) do first[x.name] = x.units[1] end
local types = {} for i = 1, 65535 do local d = UnitDefs[i] if not d then break end types[d.unitname:upper()] = i end
Client.on("frame", function()
  f = f + 1
  local u, t = View.units({"id", "type", "own"}), {}
  for i = 1, u.n do local k = UnitDefs[u.type[i]].unitname:upper() if u.own[i] and first[k] then
    if f == 40 then Order.produce(u.id[i], types[first[k]], 8 << 6 | 1) elseif f == 50 then Order.produce(u.id[i], types[first[k]], 7 << 6 | 1) end
    local o = View.orders(u.id[i], {"kind", "x", "y", "z"})
    for j = 1, o.n do local x = o.x[j] & 0xffff if o.kind[j] == 66 and x >> 12 == 7 and x & 15 == 0 then got[k] = ("bought %d, waiting %d"):format(o.y[j] & 7, (o.y[j] >> 3 & 15) + 1) end end
    t[#t + 1] = k .. " " .. (got[k] or "?")
  end end
  if f == 900 then Client.log(table.concat(t, "; ")) end
end)
