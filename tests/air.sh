#!/bin/sh
# Counts speed modifiers at both Level 2 aircraft plants, which must have none past Scrap, and at a Level 1 one, which must have some.
cd "$(dirname "$0")/.."
one() {
  sed "s/@FACTORY@/$1/; s/@UNIT@/$2/" tests/air.lua > tests/air_$1.lua
  sed "s/^spawn.*ARMLAB.*/spawn 5 0 $1 470 185/; s/player0.side.*/player0.side $3/; /CORFUS/d; /CORAK/d" tests/mods.txt > work/map_$1.txt
  DIRECTOR=air_$1 SCENARIO=work/map_$1.txt tests/run.sh air_$1 38100 "1 mouse move 400 300\n" | cut -c1-200
  rm tests/air_$1.lua
}
one ARMAAP ARMBRAWL ARM & one CORAAP CORAPE CORE & one ARMAP ARMFIG ARM & wait
