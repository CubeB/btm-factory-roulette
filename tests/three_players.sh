#!/bin/sh
# Three copies of btm in one match at the highest unit limit, 3200 a player, so that the third's units are numbered from 6401: three_players.sh NAME MODS.
# UNITS is another limit. MODS are the digests of the match mods. Says what the third saw, and what the logs have on staying in step.
set -eu
cd "$(dirname "$0")/.."
BTM=${BTM:-../btm} play=${PLAY:-$HOME/.local/share/btm-lobby/versions/v0.5.1/btm-playtest} STORE=${STORE:-$HOME/.local/share/btm/store}
n=work/three-$1; rm -rf "$n"; mkdir -p "$n/a" "$n/b" "$n/c" "$n/limit" "$n/dir"
put() { uv run -q --no-project python -I "$BTM/tools/mod_store.py" --fix "$STORE" "$1" | tail -1; }
echo '{"format": 1, "name": "Unit limit", "version": "1.0", "requires": {"options": 1}, "parts": [], "options": {"sizes": {"max_units": '${UNITS:-3200}'}, "search_steps": 6665}}' > "$n/limit/mod.json"
cp "tests/${LUA:-limit}.lua" "$n/dir/main.lua"
printf '{"format":1,"name":"Test","version":"1","requires":{"client_lua":1},"parts":[{"kind":"lua","digest":"","name":"main.lua","synced":false}]}' > "$n/dir/mod.json"
mods=$(put "$n/limit"),$2 dir=$(put "$n/dir"); echo "1 shot" > "$n/s.txt"
common="--game ${GAME:-$HOME/.rwe/Data} --size 640x480 --headless --realtime --frames ${FRAMES:-1500} --mod-store $STORE --mod-set $mods --client-mod $dir --script $n/s.txt"
timeout 80 "$play" $common --host --lan --players 3 --scenario "tests/${SCENARIO:-limit}.txt" --auto-start --name A --net-out "$n/a" --shots "$n/a" > "$n/a.log" 2>&1 < /dev/null &
i=0; while [ ! -s "$n/a/invite.txt" ] && [ $i -lt 100 ]; do sleep .1; i=$((i + 1)); done
code=$(tr -d ' \n' < "$n/a/invite.txt")
timeout 80 "$play" $common --join "$code" --name B --net-out "$n/b" --shots "$n/b" > "$n/b.log" 2>&1 < /dev/null &
i=0; until grep -q 'joined as "B"' "$n/a.log" || [ $i -ge 100 ]; do sleep .1; i=$((i + 1)); done
timeout 80 "$play" $common --join "$code" --name C --net-out "$n/c" --shots "$n/c" > "$n/c.log" 2>&1 < /dev/null || true
wait
grep "Test:" "$n/c.log" "$n/a.log" "$n/b.log" | sed 's/.*Test: //' | cut -c1-160
grep -hiE "desync|differ|refus|error|dropped|unknown" "$n"/?.log | sort | uniq -c | cut -c1-200 || true
