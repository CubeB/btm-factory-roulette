#!/bin/sh
# Puts the Christmas mod, fitted to this one, in btm's mod store and prints its digest. It is loaded after this mod: --mod-set ROULETTE,CHRISTMAS.
# Run build.sh first. XMAS is the btm-xmas checkout, BTM the btm checkout, STORE the mod store.
set -eu
cd "$(dirname "$0")"
uv run -q --no-project python christmas.py "${XMAS:-../btm-xmas}" dist/christmas
uv run -q --no-project python -I "${BTM:-../btm}/tools/mod_store.py" --fix "${STORE:-$HOME/.local/share/btm/store}" dist/christmas
