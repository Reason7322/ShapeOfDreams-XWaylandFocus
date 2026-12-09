#!/usr/bin/env bash
# Deploys the v2 minimized-early-return DLL pair (latency-safe gate) into a
# NEW, separately named Steam compatibility tool derivative.
#
# 2026-12-09 CORRECTED DEPLOYMENT: the previous version of this script
# installed into files/lib/wine/x86_64-windows/, but GE-Proton11-17's
# proton script loads the DXVK pair from files/lib/wine/dxvk/<arch>/
# (arch_pe_dir("wine/dxvk", ...) at proton-script lines 789-790 and
# 1550-1553; same path documented in the SoD-Fix install receipt). The
# earlier "NativeFixV2" runtime test therefore exercised STOCK DXVK, not
# the custom pair. This version installs into the correct dxvk path and
# uses the verified GE-Proton11-17-SoD-Fix derivative as parent, so its
# Wine baseline and all other functionality are preserved.
#
# Qwen's sandbox is read-only under ~/.local/share/Steam, so the owner
# must run this script. It is reversible: delete the new derivative
# directory to roll back. All existing derivatives (including the
# mis-placed GE-Proton11-17-SoD-NativeFixV2) are left untouched.
#
# Usage: bash tools/deploy-nativefix-v2.sh
set -euo pipefail

WS=/home/reason/Projects/QwenProjects/ShapeOfDreams-XWaylandFocus
TOOLS="${SOD_TOOLS:-$HOME/.local/share/Steam/compatibilitytools.d}"
PARENT="$TOOLS/GE-Proton11-17-SoD-Fix"
NEW="$TOOLS/GE-Proton11-17-SoD-NativeFixV2B"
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

# 1b. Verify the parent derivative is the verified XWayland-fix baseline
# (SoD-Fix install receipt identities). Abort rather than build on an
# unexpected parent.
PARENT_D3D11=$(sha256sum "$PARENT/files/lib/wine/dxvk/x86_64-windows/d3d11.dll" | awk '{print $1}')
[ "$PARENT_D3D11" = "86e43745ff10129b2292a3787ac8185455dc4949b559f0891054ff3eb647f600" ] \
  || { echo "parent d3d11.dll is not the verified SoD-Fix pair: $PARENT_D3D11"; exit 1; }
PARENT_DXGI=$(sha256sum "$PARENT/files/lib/wine/dxvk/x86_64-windows/dxgi.dll" | awk '{print $1}')
[ "$PARENT_DXGI" = "65e326f27ec39996213428aee37fbf03a8e605cef26f8ea5e3fe50d700026d44" ] \
  || { echo "parent dxgi.dll is not the expected SoD-Fix pair: $PARENT_DXGI"; exit 1; }

# 2. Reflink-copy the verified derivative (reversible: whole directory).
[ -e "$NEW" ] && { echo "$NEW already exists; remove it first or pick a new name."; exit 1; }
cp -a --reflink=auto "$PARENT" "$NEW"

# 3. Replace only the x64 DXVK pair, at the path proton actually loads.
DXVK_DIR="$NEW/files/lib/wine/dxvk/x86_64-windows"
install -m 644 "$SRC/d3d11.dll" "$DXVK_DIR/d3d11.dll"
install -m 644 "$SRC/dxgi.dll"  "$DXVK_DIR/dxgi.dll"

# 4. Unique Steam identity.
cat > "$NEW/compatibilitytool.vdf" <<'VDF'
"compatibilitytools"
{
	"compat_tools"
	{
		"GE-Proton11-17-SoD-NativeFixV2B" // Internal name of this tool
		{
			"install_path" "."
			"display_name" "GE-Proton11-17-SoD-NativeFixV2B"
			"from_oslist"  "windows"
			"to_oslist"    "linux"
		}
	}
}
VDF

# 5. Post-install verification at the CORRECT location.
GOT_D3D11=$(sha256sum "$DXVK_DIR/d3d11.dll" | awk '{print $1}')
GOT_DXGI=$(sha256sum "$DXVK_DIR/dxgi.dll" | awk '{print $1}')
[ "$GOT_D3D11" = "$EXPECTED_D3D11" ] && [ "$GOT_DXGI" = "$EXPECTED_DXGI" ] \
  && echo "DEPLOYED OK: $NEW" \
  || { echo "post-install hash mismatch"; exit 1; }
echo "Next: select GE-Proton11-17-SoD-NativeFixV2B for Shape of Dreams in Steam, launch into gameplay,"
echo "then verify the prefix received the pair: bash tools/verify-nativefix-v2-runtime.sh"
echo "Rollback: rm -rf '$NEW' (after quitting Steam's tool usage), then select GE-Proton11-17-SoD-Fix."
