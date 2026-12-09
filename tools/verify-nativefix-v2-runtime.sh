#!/usr/bin/env bash
# READ-ONLY verification that the game's Wine prefix actually received the
# custom v2 DXVK pair. Run this AFTER launching Shape of Dreams with
# GE-Proton11-17-SoD-NativeFixV2B (Wine copies the DLLs into the prefix at
# startup). A correct copy into the Proton tool directory alone is NOT
# sufficient evidence; this checks the prefix that the running game uses.
#
# Usage: bash tools/verify-nativefix-v2-runtime.sh
#        SOD_PFX=/alternate/prefix bash tools/verify-nativefix-v2-runtime.sh
set -euo pipefail

PFX="${SOD_PFX:-$HOME/.local/share/Steam/steamapps/compatdata/2444750/pfx}"
EXP_D3D11=6fa6031995b14cef9a2bd81960079f2555ee16d20dac7289530b61b9f82e97a7
EXP_DXGI=88244f8bed665acc4845f3e161b1b90be9b7a7bb8a4b0fedfbbfe284bc1c4f6c

fail=0
check() {
  local name="$1" exp="$2"
  local path="$PFX/drive_c/windows/system32/$name"
  local got
  got=$(sha256sum "$path" 2>/dev/null | awk '{print $1}')
  if [ "$got" = "$exp" ]; then
    echo "OK   system32/$name  $got"
  else
    echo "FAIL system32/$name  got=${got:-<missing>}  expected=$exp"
    fail=1
  fi
}

[ -d "$PFX" ] || { echo "prefix not found: $PFX"; exit 2; }
check d3d11.dll "$EXP_D3D11"
check dxgi.dll "$EXP_DXGI"

if [ "$fail" -eq 0 ]; then
  echo "RUNTIME DEPLOYMENT CONFIRMED: the prefix will load the custom v2 pair."
else
  echo "RUNTIME DEPLOYMENT NOT CONFIRMED. If the game is running with a different"
  echo "compatibility tool, or was launched before deployment finished, quit the"
  echo "game, select GE-Proton11-17-SoD-NativeFixV2B, and relaunch."
  exit 1
fi
