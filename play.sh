#!/bin/sh
# Builds the mod and starts btm with it. Everything else goes to btm-playtest:
#
#     ./play.sh --fullscreen           # the game's own menus: start a skirmish as Arm
#     ./play.sh --test --fullscreen    # straight into a match with three factories, some targets, and plenty to spend
#     ./play.sh --core --fullscreen    # the same as Core
#     ./play.sh --sea --fullscreen     # two shipyards
#     ./play.sh --arm2, --core2 or --sea2 for the Level 2 factories
#     ./play.sh --vets --test --fullscreen    # any of these with the Veterans mod too (../btm-veterans)
#     ./play.sh --xmas --test --fullscreen    # any of these with the Christmas mod too; --xmas comes first, then --vets
#
# btm takes a ready-made match only between two people, so these start a second copy with no window as the other player. It gives
# no orders, and it is closed with the game.
# GAME is the game directory, BTM the btm checkout, XMAS the btm-xmas checkout.
set -eu
cd "$(dirname "$0")"
export BTM="${BTM:-../btm}"
game=${GAME:-$HOME/.rwe/Data} btm=$BTM/playtest/target/release/btm-playtest
mod=$(./build.sh | tail -1)
if [ "${1:-}" = --xmas ]; then
  shift
  mod=$mod,$(./christmas.sh | tail -1)
fi
if [ "${1:-}" = --vets ]; then
  shift
  mod=$mod,$(../btm-veterans/build.sh | tail -1)
  btm=${PLAY:-$HOME/.local/share/btm-lobby/versions/v0.5.1/btm-playtest}  # Veterans needs btm 0.5.1
fi
case ${1:-} in
  --test) match=arm ;;
  --core) match=core ;;
  --sea) match=sea ;;
  --arm2) match=arm2 ;;
  --core2) match=core2 ;;
  --sea2) match=sea2 ;;
  *) exec "$btm" --game "$game" --mod-set "$mod" "$@" ;;
esac
shift
mkdir -p work
run=$(mktemp -d work/play-XXXXXX)
mkdir "$run/me" "$run/other"
printf '1 mouse move 400 440\n' > "$run/idle.txt"
(
  i=0
  while [ ! -s "$run/me/invite.txt" ] && [ $i -lt 300 ]; do sleep .1; i=$((i + 1)); done
  exec "$btm" --game "$game" --join "$(tr -d ' \n' < "$run/me/invite.txt")" --name Target --net-out "$run/other" --headless --realtime \
    --script "$run/idle.txt" --shots "$run/other" --frames 1000000 --mod-set "$mod"
) > "$run/other.log" 2>&1 < /dev/null &
other=$!
trap 'kill $other 2>/dev/null || true' EXIT INT TERM
"$btm" --game "$game" --host --lan --players 2 --auto-start --scenario tests/try_$match.txt --net-out "$run/me" --mod-set "$mod" --keep-running "$@"
