#!/usr/bin/env bash
set -euo pipefail

here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
game="$here/../../../companions-loop/build/Release/companions_loop.exe"
kit=${1:-relay}
case "$kit" in
    relay|dash_teleport|dash_spark|teleport_spark) ;;
    *) echo "Choose relay, dash_teleport, dash_spark or teleport_spark." >&2; exit 2 ;;
esac
if [[ ! -f "$game" ]]; then
    echo "Missing game executable at $game" >&2
    exit 1
fi

node "$here/gate/build.js"
args=(--assets-dir "$here/gate/assets" --level "$kit")
if [[ $# -eq 3 && $2 == --keys ]]; then
    exec "$game" "${args[@]}" --quiet --keys "$3"
fi
# Mintty needs a Windows console for the game's keyboard input.
if [[ -t 0 && -t 1 && $(tty) == /dev/pty* ]] && command -v winpty >/dev/null; then
    exec winpty "$game" "${args[@]}"
fi
exec "$game" "${args[@]}"
