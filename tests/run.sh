#!/bin/sh
# Plays a script in a real match with no window: run.sh NAME FRAMES "SCRIPT" [more btm-playtest arguments]. Pictures go to work/NAME.
set -eu
cd "$(dirname "$0")/.."
BTM=${BTM:-../btm}; STORE=${STORE:-$HOME/.local/share/btm/store}; name=$1 frames=$2; printf "$3" > "work/$name.txt"; shift 3
mkdir -p work/sel "work/$name"; rm -f "work/$name"/*.png; cp tests/${DIRECTOR:-select}.lua work/sel/$name.lua
mkdir -p work/dir-$name; cp work/sel/$name.lua work/dir-$name/director.lua
printf '{"format":1,"name":"Director","version":"1","requires":{"client_lua":1},"parts":[{"kind":"lua","digest":"","name":"director.lua","synced":false}]}' > work/dir-$name/mod.json
dir=$(uv run -q --no-project python -I "$BTM/tools/mod_store.py" --fix "$STORE" work/dir-$name)
mod=${MODS:-$(cat work/digest)}
timeout ${LIMIT:-55} "$BTM/playtest/target/release/btm-playtest" --game "${GAME:-$HOME/.rwe/Data}" --size ${SIZE:-640x480} --scenario ${SCENARIO:-tests/lab.txt} --headless --script "work/$name.txt" \
  --shots "work/$name" --frames "$frames" --mod-store "$STORE" --mod-set "$mod" --client-mod "$dir" "$@" 2>&1 | grep -vE "^frame|shot of|frames in|^status: \(none\)|closed the match" || true
