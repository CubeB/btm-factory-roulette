-- What a Scrap unit costs against a plain one of its kind, and what each leaves when it is shot. Run with tests/shared.txt.
local f, lab, now, heard, stage, wait, ty, m0, f0, kind, base = 0, nil, nil, {}, 0, 0, 0, 0, 0, nil, 0
local LOW, HIGH = {[0] = 20}, {[0] = 40}
for i = 1, 65535 do local d = UnitDefs[i] if not d then break end if d.unitname:upper() == "ARMPW" then ty = i end end
local function purse() local p = View.players({"index", "metal"}) for i = 1, p.n do if p.index[i] == View.player() then return p.metal[i] end end end
local function say(w, n, t) Order.produce(lab, ty, w << 6 | n) wait = t or 14 end
local function settle(what, k) say(what, k | (now[0] >> 7 & 7) << 3) end
local function spots() return View.features({"type"}).n end
local seen, made = {}, {}
Client.on("frame", function()
  f = f + 1
  local u, alive = View.units({"id", "type", "own", "building", "x", "z"}), {}
  for i = 1, u.n do
    if u.own[i] and UnitDefs[u.type[i]].unitname:upper() == "ARMLAB" then lab = lab or u.id[i] end
    if u.own[i] and not u.building[i] and UnitDefs[u.type[i]].speed ~= 0 then
      alive[u.id[i]] = {u.x[i], u.z[i]}
      if stage > 1 and not seen[u.id[i]] then made[#made + 1] = u.id[i] end
      seen[u.id[i]] = true
    end
  end
  if not lab then return end
  local o, n = View.orders(lab, {"kind", "x", "y", "z"}), 0
  for i = 1, o.n do local x = o.x[i] & 0xffff if o.kind[i] == 12 then n = n + 1 end if o.kind[i] == 66 and x >> 12 == 7 then local t = x >> 4 & 255
    local h = heard[t] or {n = 0} heard[t] = h heard[(t - 20) & 255] = nil
    if not h[x & 15] then h[x & 15] = o.y[i] & 0xffff | (o.z[i] & 0xffff) << 16 h.n = h.n + 1 if h.n == 8 then now = h end end end end
  wait = wait - 1
  if wait > 0 or f < 30 then return end
  if stage == 0 then if not now then say(11, 1) else say(8, 1) stage = 1 end
  elseif stage == 1 then
    local v = now[6]
    if v ~= 0 and v & 15 == 0 and v >> 4 & 7 == 0 then
      Client.log(("scrap %s: faults of %d%% and %d%%"):format(UnitDefs[ty].name, 20 + 20 * (v >> 10 & 31) // 31, 20 + 20 * (v >> 18 & 31) // 31))
      settle(9, 2) stage = 2 wait = 60
    elseif v ~= 0 then settle(10, 1) elseif n == 0 then say(7, 1) end
  elseif stage == 2 or stage == 4 then m0, f0 = purse(), f say(stage == 2 and 1 or 2, 1, 30) stage = stage + 1
  elseif stage == 3 or stage == 5 then
    if #made == (stage - 1) // 2 and n == 0 then
      Client.log(("%s: %.1f metal gone, of %d"):format(stage == 3 and "plain" or "scrap", m0 - purse() + (f - f0) / 30, UnitDefs[ty].metal))
      stage = stage + 1 wait = 30
    end
  elseif stage == 6 then say(1, 5, 30) stage = 7
  elseif stage == 7 then if #made >= 7 then base = spots() stage = 8 wait = 60 end
  elseif stage == 8 or stage == 10 then
    local target, g = made[stage == 8 and 2 or 1], {}
    for i = 3, 7 do g[#g + 1] = made[i] end
    if alive[target] then for _, id in ipairs(g) do Order.give({id}, 3, alive[target][1], 0, alive[target][2], target, false) end wait = 200
    else Client.log(("%s shot: %d wrecks more"):format(stage == 8 and "scrap" or "plain", spots() - base)) base = spots() stage = stage + 2 wait = 60 end
  end
end)
