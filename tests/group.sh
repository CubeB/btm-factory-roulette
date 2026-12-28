#!/bin/sh
# Photographs every unit of a factory, rolled and built in a real match: group.sh FACTORY FROM. The picture is work/gFACTORY_FROM/.
# The scenarios are work/tour_FACTORY.txt. The match ends itself soon after the last unit is in its place.
cd "$(dirname "$0")/.."
sed "s/^local FROM = 0/local FROM = $2/" tests/group.lua > "tests/group$2.lua"
frames=${FRAMES:-15000}
LIMIT=${LIMIT:-400} SIZE=800x600 DIRECTOR=group$2 SCENARIO=work/tour_$1.txt tests/run.sh "g$1_$2" "$frames" "1 mouse move 460 300\n$((frames - 10)) shot\n" | tail -1 | cut -c1-150
