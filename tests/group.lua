-- For whichever factory the player has: gets a Refined or better roll of five of its units (tests/group.sh says from which one), builds them and a construction unit, lines
-- them up, and says when to look. tests/group.sh takes the pictures.
local f, lab, heard, now, wait, FACTORY = 0, nil, {}, nil, 0, nil
local types = {} for i = 1, 65535 do local d = UnitDefs[i] if not d then break end types[d.unitname:upper()] = i end
local FACS = {ARMLAB = {"ARMPW", "ARMFLEA", "ARMROCK", "ARMHAM", "ARMJETH", "ARMWAR"}, ARMVP = {"ARMFAV", "ARMFLASH", "ARMSTUMP", "ARMSAM", "ARMMLV"}, ARMAP = {"ARMFIG", "ARMPEEP", "ARMTHUND", "ARMATLAS"}, ARMSY = {"ARMPT", "ARMROY", "ARMSUB", "ARMTSHIP"}, CORLAB = {"CORAK", "CORSTORM", "CORTHUD", "CORCRASH"}, CORVP = {"CORFAV", "CORGATOR", "CORRAID", "CORMIST", "CORLEVLR", "CORMLV"}, CORAP = {"CORVENG", "CORFINK", "CORSHAD", "CORVALK"}, CORSY = {"CORPT", "CORROY", "CORSUB", "CORTSHIP"}, ARMALAB = {"ARMZEUS", "ARMFAST", "ARMFIDO", "ARMMAV", "ARMSNIPE", "ARMAMPH", "ARMVADER", "ARMASER", "ARMMARK", "ARMSPY", "ARMFARK", "ARMDECOM"}, ARMAVP = {"ARMCROC", "ARMBULL", "ARMLATNK", "ARMMART", "ARMMERL", "ARMSPID", "ARMYORK", "ARMMANNI", "ARMSCAB", "ARMJAM", "ARMSEER"}, ARMAAP = {"ARMBRAWL", "ARMPNIX", "ARMLANCE", "ARMHAWK", "ARMAWAC"}, ARMASY = {"ARMSUBK", "ARMCRUS", "ARMMSHIP", "ARMBATS", "ARMAAS", "ARMCARRY", "ARMSCRAM", "ARMSJAM"}, CORALAB = {"CORPYRO", "CORCAN", "CORFAST", "CORSUMO", "CORHRK", "CORMORT", "CORAMPH", "CORROACH", "CORSPEC", "CORVOYR", "CORSPY", "CORNECRO", "CORDECOM"}, CORAVP = {"CORSEAL", "CORREAP", "CORGOL", "CORMART", "CORVROC", "CORSENT", "CORMABM", "CORETER", "CORVRAD"}, CORAAP = {"CORAPE", "CORHURC", "CORTITAN", "CORVAMP", "CORAWAC"}, CORASY = {"CORSHARK", "CORCRUS", "CORMSHIP", "CORBATS", "CORARCH", "CORSSUB", "CORCARRY", "CORSJAM"}}
local FROM = 0
local got, n, order, sent, last = {}, 0, 0, nil, 0
local function say(w, k) Order.produce(lab, types[FACS[FACTORY][1]], w << 6 | k) wait = 14 end
Client.on("frame", function()
  f = f + 1
  local u, done = View.units({"id", "type", "own", "building", "x", "z"}), {}
  for i = 1, u.n do local k = UnitDefs[u.type[i]].unitname:upper() if u.own[i] then
    if FACS[k] then lab, FACTORY = u.id[i], k UI.camera(u.x[i] - 40, u.z[i] + 200) elseif not u.building[i] and k ~= "ARMCOM" and k ~= "CORCOM" then done[#done + 1] = {u.id[i], k} end end end
  if not lab or f < 20 then return end
  local o = View.orders(lab, {"kind", "x", "y", "z"})
  for i = 1, o.n do local x = o.x[i] & 0xffff if o.kind[i] == 66 and x >> 12 == 7 then local t = x >> 4 & 255
    heard[t] = heard[t] or {n = 0}
    if not heard[t][x & 15] then heard[t][x & 15] = o.y[i] & 0xffff | (o.z[i] & 0xffff) << 16 heard[t].n = heard[t].n + 1 end
    if heard[t].n == 8 then now = heard[t] heard[(t - 20) & 255] = nil end end end
  wait = wait - 1
  if wait > 0 then return end
  if not now then return say(11, 1) end
  local slots = math.min(#FACS[FACTORY] - FROM, 5)
  if n < slots then
    local v = now[6]
    if v == 0 then return say(now[0] & 7 < slots and 8 or 7, 1) end
    if v & 15 < 15 and v & 15 >= FROM and v >> 4 & 7 >= 2 and not got[v & 15] and n < slots and now[0] & 7 > n then got[v & 15] = true n = n + 1 return say(9, n) end
    return say(10, 1)
  end
  if order < slots + 1 then order = order + 1 return say(order > slots and 6 or order, 1) end
  if #done > last then last = #done
    for i, q in ipairs(done) do local px, pz for k = 1, u.n do if u.id[k] == lab then px, pz = u.x[k], u.z[k] end end
      Order.give({q[1]}, 2, px - 170 + (i - 1) % 3 * 130, 0, pz + 170 + (i - 1) // 3 * 110, nil, false) end end
  if #done >= slots + 1 and not sent then sent = f Client.log(FACTORY .. " all " .. #done .. " built at " .. f) end
end)
