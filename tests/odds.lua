-- Rolls again and again by the panel's own messages, and counts what the cards are.
local f, lab, heard, seen, tiers, kinds, rolls, builds = 0, nil, {}, {}, {}, {}, 0, 0
local step, wait = 0, 0
local builders = {}  -- the construction units among them, by rarity
local ty for i = 1, 600 do local d = UnitDefs[i] if not d then break end if d.unitname:upper() == "ARMPW" then ty = i end end
Client.on("frame", function()
  f = f + 1
  local u, pw = View.units({"id", "type", "own"}), 0
  for i = 1, u.n do local n = UnitDefs[u.type[i]].unitname:upper() if u.own[i] and n == "ARMLAB" then lab = u.id[i] end if n == "ARMPW" then pw = pw + 1 end end
  if pw > builds then builds = pw Client.log("a Peewee was started: wrong") end
  if not lab or f < 60 then return end
  local o = View.orders(lab, {"kind", "x", "y", "z"})
  for i = 1, o.n do
    local x = o.x[i] & 0xffff
    if o.kind[i] == 66 and x >> 12 == 7 then
      local t = x >> 4 & 255
      heard[t] = heard[t] or {n = 0}
      if not heard[t][x & 15] then heard[t][x & 15] = o.y[i] & 0xffff | (o.z[i] & 0xffff) << 16 heard[t].n = heard[t].n + 1 end
      local h = heard[t]
      if h.n == 7 and not h.done then
        h.done = true
        heard[(t - 20) & 255] = nil
        if h[6] ~= 0 then
          rolls = rolls + 1
          for c = 6, 6 do
            local v = h[c] if v & 15 == 15 then builders[v >> 4 & 7] = (builders[v >> 4 & 7] or 0) + 1 end tiers[v >> 4 & 7] = (tiers[v >> 4 & 7] or 0) + 1
            for m = 0, 2 do local k = v >> (7 + 8 * m) & 7 if k > 0 then kinds[k] = (kinds[k] or 0) + 1 end end
          end
        end
      end
    end
  end
  wait = wait - 1
  if wait <= 0 then
    Order.produce(lab, ty, ({7 << 6 | 1, 10 << 6 | 1})[step % 2 + 1])
    step, wait = step + 1, 4
  end
  if f == 4990 then
    local t, k = {}, {}
    for i = 0, 5 do t[#t + 1] = i .. ":" .. (tiers[i] or 0) end
    for i = 1, 5 do k[#k + 1] = i .. ":" .. (kinds[i] or 0) end
    Client.log("rolls " .. rolls .. " tiers " .. table.concat(t, " ") .. " kinds " .. table.concat(k, " "))
    local b = {} for i = 0, 5 do b[#b + 1] = i .. ":" .. (builders[i] or 0) end Client.log("construction units " .. table.concat(b, " "))
  end
end)
