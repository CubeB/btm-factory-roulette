-- Rolls again and again at the factory named below, and counts how many of each rarity have a speed modifier. tests/air.sh runs it for three.
local FACTORY, UNIT, UNARMED = "@FACTORY@", "@UNIT@", 4  -- the last is the radar plane's number at Level 2
local f, lab, now, heard, wait, rolls, all, quick, few, last = 0, nil, nil, {}, 0, 0, {}, {}, {}, nil
local ty for i = 1, 65535 do local d = UnitDefs[i] if not d then break end if d.unitname:upper() == UNIT then ty = i end end
local function add(t, k) t[k] = (t[k] or 0) + 1 end
local function show(t) local o = {} for i = 0, 5 do o[#o + 1] = t[i] or 0 end return table.concat(o, " ") end
Client.on("frame", function()
  f = f + 1
  local u = View.units({"id", "type", "own"})
  for i = 1, u.n do if u.own[i] and UnitDefs[u.type[i]].unitname:upper() == FACTORY then lab = lab or u.id[i] end end
  if not lab or f < 30 then return end
  local o = View.orders(lab, {"kind", "x", "y", "z"})
  for i = 1, o.n do local x = o.x[i] & 0xffff if o.kind[i] == 66 and x >> 12 == 7 then local t = x >> 4 & 255
    local h = heard[t] or {n = 0} heard[t] = h heard[(t - 20) & 255] = nil
    if not h[x & 15] then h[x & 15] = o.y[i] & 0xffff | (o.z[i] & 0xffff) << 16 h.n = h.n + 1 if h.n == 8 then now = h end end end end
  wait = wait - 1
  if wait <= 0 then
    wait = 8
    if not now then Order.produce(lab, ty, 11 << 6 | 1)
    elseif now[6] == 0 then last = nil Order.produce(lab, ty, 7 << 6 | 1)
    else
      local v = now[6]
      if v ~= last then
        last, rolls = v, rolls + 1
        local t, n = v >> 4 & 7, 0
        add(all, t)
        for m = 0, 2 do local k = v >> (7 + 8 * m) & 7 if k > 0 then n = n + 1 end if k == 4 then add(quick, t) end end
        if n < ({[0] = 2, 0, 1, 2, 3, 3})[t] then add(few, t) if v & 15 ~= UNARMED or n ~= 2 then Client.log(("WRONG: %x has %d modifiers"):format(v, n)) end end
      end
      Order.produce(lab, ty, 10 << 6 | 1 | (now[0] >> 7 & 7) << 3)
    end
  end
  if f % 38000 == 0 then Client.log(("%s: %d rolls %s, with speed %s, a modifier short %s"):format(FACTORY, rolls, show(all), show(quick), show(few))) end
end)
