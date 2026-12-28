-- One of each: the plain one shoots a solar collector, the Vicious one another; then the plain one shoots the Vicious one and back.
local f, p, hp = 0, {}, {}
local function rows(own, name) local u, o = View.units({"id", "type", "own", "building", "health", "x"}), {} for i = 1, u.n do if u.own[i] == own and not u.building[i] and UnitDefs[u.type[i]].unitname:upper() == name then o[#o + 1] = {id = u.id[i], hp = u.health[i], x = u.x[i]} end end return o end
local function ids(l) local o = {} for i, r in ipairs(l) do o[i] = r.id end table.sort(o) return o end
local steps = {}
local function watch(tag, id)
  local u = View.units({"id", "health"})
  for i = 1, u.n do if u.id[i] == id then
    if hp[tag] and u.health[i] < hp[tag] then local d = hp[tag] - u.health[i] steps[tag] = steps[tag] or {} steps[tag][d] = (steps[tag][d] or 0) + 1 end
    hp[tag] = u.health[i]
  end end
end
local function show(tag) local t, k = {}, {} for d in pairs(steps[tag] or {}) do k[#k + 1] = d end table.sort(k) for _, d in ipairs(k) do t[#t + 1] = d .. "x" .. steps[tag][d] end Client.log(tag .. " lost " .. table.concat(t, " ")) end
local solars
Client.on("frame", function()
  f = f + 1
  if f == 5 then UI.camera(500, 330) end
  if f == 20 then UI.select(ids(rows(true, "ARMLAB"))) end
  if f == 1300 then
    p = ids(rows(true, "ARMPW")) solars = rows(false, "CORSOLAR") table.sort(solars, function(a, b) return a.x < b.x end)
    Client.log("peewees " .. #p .. " solars " .. #solars)
    Order.give({p[1]}, 3, solars[1].x, 0, 420, solars[1].id, false) Order.give({p[2]}, 3, solars[2].x, 0, 420, solars[2].id, false)
  end
  if f > 1300 and f < 1900 then watch("solar shot by plain", solars[1].id) watch("solar shot by vicious", solars[2].id) end
  if f == 1900 then show("solar shot by plain") show("solar shot by vicious") Order.stop(p) Order.give({p[1]}, 3, 0, 0, 0, p[2], false) end
  if f > 1900 and f < 2300 then watch("vicious shot by plain", p[2]) end
  if f == 2300 then show("vicious shot by plain") Order.stop(p) Order.give({p[2]}, 3, 0, 0, 0, p[1], false) end
  if f > 2300 then watch("plain shot by vicious", p[1]) end
  if f == 2590 then show("plain shot by vicious") end
end)
