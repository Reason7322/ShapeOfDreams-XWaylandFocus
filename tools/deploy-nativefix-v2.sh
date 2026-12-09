#!/usr/bin/env bash
# Deploys the v2 minimized-early-return DLL pair (latency-safe gate) into a
# NEW, separately named Steam compatibility tool derivative.
#
# Qwen's sandbox is read-only under ~/.local/share/Steam, so the owner must
# run this script. It is reversible: delete the derivative directory to roll
# back; GE-Proton11-17-SoD-Fix / -NativeDiag / -NativeFixTest are untouched.
#
# Usage: bash tools/deploy-nativefix-v2.sh
set -euo pipefail

WS=/home/reason/Projects/QwenProjects/ShapeOfDreams-XWaylandFocus
TOOLS="$HOME/.local/share/Steam/compatibilitytools.d"
BASE="$TOOLS/Proton-GE Latest"
NEW="$TOOLS/GE-Proton11-17-SoD-NativeFixV2"
SRC="$WS/.local/build/dxvk-fix2-src/out/dxvk-shapeofdreams-native-wayland-fix-v2/x64"

# 1. Verify build identity before touching anything.
EXPECTED_D3D11=$(awk '$2 ~ /(^|\/)d3d11\.dll$/ {print $1}' "$WS/.local/build/receipts/dxvk-fix-v2-SHA256SUMS")
EXPECTED_DXGI=$(awk '$2 ~ /(^|\/)dxgi\.dll$/ {print $1}' "$WS/.local/build/receipts/dxvk-fix-v2-SHA256SUMS")
[ -n "$EXPECTED_D3D11" ] && [ -n "$EXPECTED_DXGI" ] || { echo "could not read expected hashes from receipts"; exit 1; }
GOT_D3D11=$(sha256sum "$SRC/d3d11.dll" | awk '{print $1}')
GOT_DXGI=$(sha256sum "$SRC/dxgi.dll" | awk '{print $1}')
[ "$GOT_D3D11" = "$EXPECTED_D3D11" ] || { echo "d3d11.dll hash mismatch: $GOT_D3D11"; exit 1; }
[ "$GOT_DXGI" = "$EXPECTED_DXGI" ] || { echo "dxgi.dll hash mismatch: $GOT_DXGI"; exit 1; }
file "$SRC/d3d11.dll" "$SRC/dxgi.dll" | grep -q "PE32+" || { echo "not PE32+"; exit 1; }

# 2. Reflink-copy the pristine base distribution.
[ -e "$NEW" ] && { echo "$NEW already exists; remove it first or pick a new name."; exit 1; }
[ -d "$BASE" ] || { echo "base tool not found: $BASE"; exit 1; }
cp -a --reflink=auto "$BASE" "$NEW"

# 3. Replace only the x64 DXVK pair.
install -m 644 "$SRC/d3d11.dll" "$NEW/files/lib/wine/x86_64-windows/d3d11.dll"
install -m 644 "$SRC/dxgi.dll"  "$NEW/files/lib/wine/x86_64-windows/dxgi.dll"

# 4. Unique Steam identity.
cat > "$NEW/compatibilitytool.vdf" <<'VDF'
"compatibilitytools"
{
	"compat_tools"
	{
		"GE-Proton11-17-SoD-NativeFixV2" // Internal name of this tool
		{
			"install_path" "."
			"display_name" "GE-Proton11-17-SoD-NativeFixV2"
			"from_oslist"  "windows"
			"to_oslist"    "linux"
		}
	}
}
VDF

# 5. Post-install verification.
GOT_D3D11=$(sha256sum "$NEW/files/lib/wine/x86_64-windows/d3d11.dll" | awk '{print $1}')
GOT_DXGI=$(sha256sum "$NEW/files/lib/wine/x86_64-windows/dxgi.dll" | awk '{print $1}')
[ "$GOT_D3D11" = "$EXPECTED_D3D11" ] && [ "$GOT_DXGI" = "$EXPECTED_DXGI" ] \
  && echo "DEPLOYED OK: $NEW" \
  || { echo "post-install hash mismatch"; exit 1; }
echo "Rollback: rm -rf '$NEW' (after quitting Steam's tool usage), then select GE-Proton11-17-SoD-Fix."
