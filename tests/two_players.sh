#!/bin/sh
# Two copies of btm play each other with no window: the host builds from both slots. Says whether they stayed in step.
set -eu
cd "$(dirname "$0")/.."
BTM=${BTM:-../btm}; STORE=${STORE:-$HOME/.local/share/btm/store}; play="$BTM/playtest/target/release/btm-playtest"; mod=${MODS:-$(cat work/digest)}
dir=$(uv run -q --no-project python -I "$BTM/tools/mod_store.py" --fix "$STORE" ${DIR:-work/dir-queue})
n=$(mktemp -d work/net-XXXX); mkdir "$n/a" "$n/b" "$n/sa" "$n/sb"
common="--game ${GAME:-$HOME/.rwe/Data} --size 640x480 --headless --realtime --frames ${FRAMES:-900} --mod-store $STORE"
timeout ${LIMIT:-48} "$play" $common --host --lan --players 2 --scenario ${SCENARIO:-tests/lab.txt} --auto-start --name A --net-out "$n/a" --script ${SCRIPT:-work/queue.txt} --shots "$n/sa" --mod-set "$mod" --client-mod "$dir" >"$n/a.log" 2>&1 </dev/null &
i=0; while [ ! -s "$n/a/invite.txt" ] && [ $i -lt 50 ]; do sleep .1; i=$((i + 1)); done
timeout ${LIMIT:-46} "$play" $common --join "$(tr -d ' \n' <"$n/a/invite.txt")" --name B --net-out "$n/b" --script work/first.txt --shots "$n/sb" --mod-set "$mod" >"$n/b.log" 2>&1 </dev/null || echo "B ended with $?"
wait || echo "A ended with $?"
for p in a b; do echo "== $p"; grep -vE "^frame|shot of" "$n/$p.log" | tail -n 14 | cut -c1-220; ls "$n/$p"; done
