local f=0
Client.on("frame",function() f=f+1
 if f==5 or f==20 then UI.camera(500,270) end
 if f==20 then local u=View.units({"id","type","own"}) for i=1,u.n do if UnitDefs[u.type[i]].unitname:upper()=="ARMLAB" then UI.select({u.id[i]}) end end end end)
