local f, most, labs = 0, {}, 0
Client.on("frame", function() f = f + 1
  local u, n = View.units({"type", "own", "building"}), {}
  for i = 1, u.n do local d = UnitDefs[u.type[i]] if not u.own[i] and not u.building[i] then n[d.unitname] = (n[d.unitname] or 0) + 1 end end
  for k, c in pairs(n) do most[k] = math.max(most[k] or 0, c) end
  if f % 7000 == 6900 then local t = {} for k, c in pairs(most) do t[#t + 1] = k .. " " .. c end table.sort(t) Client.log(f .. ": the most the computer had at once: " .. table.concat(t, ", ")) end
end)
