# Building the fixed DXVK pair

Most users should simply download the release archive (see README.md). This
document is for audit and reproducibility: it describes how the verified
binaries were produced and how to rebuild them.

## What to build

Only the x86_64 DXVK pair inside the Proton tool differs from stock
GE-Proton11-17:

```text
files/lib/wine/dxvk/x86_64-windows/d3d11.dll
files/lib/wine/dxvk/x86_64-windows/dxgi.dll
```

## Source pin

DXVK as shipped in GE-Proton11-17 (`RELEASE` file version `3.2`), pinned to
commit `ac01fcec0d7d0ecd526694bcf6bbe1dd51f4e7b6`. The patch artifacts in
`patches/` apply to exactly this source state; every patch was verified
against fresh checkouts at this commit.

## Patch stack (in order)

1. `patches/dxvk-v3.2-24-d3d11-occluded-present-backpressure.patch`
   SHA-256 `0abb3a5e5721ef0f84e1503270fbe01e32951c161c568f630ff2e31770fe3b7e`
   — the verified XWayland backpressure fix; the required base for
   everything else.
2. `patches/dxvk-v3.2-24-dxgi-minimized-early-return-v2.patch`
   SHA-256 `935a2de13d5df02d51ed8d6f199085cbe28a0812bfeccad63ee4773166f48fb9`
   — the latency-safe native-Wayland minimized-early-return gate.

Do NOT use `dxvk-v3.2-24-dxgi-minimized-early-return.patch` (v1, SHA-256
`29b742a14bdd18bd3ac9e9d6a26e6bd49a596ace1d164943fa352a07760d3e27`): it
freezes the game on flip-model swapchains (analysis in
`docs/DXVK_MINIMIZED_EARLY_RETURN_V2.md`). The diagnostic patch
(`a89f4fa8...`) and the outer-occlusion candidate patch (`916bf444...`) are
investigation artifacts, are not part of this build, and are mutually
exclusive — never stack them together.

Apply each patch in order, verifying first. Either method works:

```sh
git apply --check <patch> && git apply <patch>
# or
patch --dry-run --batch --fuzz=0 -p1 < <patch> && patch --forward --batch -p1 < <patch>
```

## Toolchain used for the verified binaries

- mingw-w64 gcc 16.2.1 (`x86_64-w64-mingw32-gcc`)
- meson 1.12.1 + ninja
- release buildtype, unstripped output

The verified build ran offline on the owner's machine with a stubbed
`libgcc_eh.a` (fakelibs) workaround; standard systems normally do not need
it. Hashes are toolchain-dependent: rebuilding with a different compiler
version yields different bytes. The hashes below identify the verified
binaries, not a universal rebuild target.

## Build

Following DXVK's own cross-build instructions (`build-win64.txt` in the
source tree):

```sh
meson setup --cross-file build-win64.txt --buildtype release \
  --prefix "$PWD/out/dxvk-sod-fix" build.w64
cd build.w64 && ninja install
```

The install tree places the DLLs under `x64/`.

## Verified binary identities

| File | SHA-256 | Size |
|---|---|---|
| `d3d11.dll` | `6fa6031995b14cef9a2bd81960079f2555ee16d20dac7289530b61b9f82e97a7` | 23,286,539 bytes |
| `dxgi.dll` | `88244f8bed665acc4845f3e161b1b90be9b7a7bb8a4b0fedfbbfe284bc1c4f6c` | 19,378,190 bytes |

Both are PE32+ x86-64. The unstripped size (23 MB) versus GE's stripped
`d3d11.dll` (6.8 MB) is a symbol-table difference, not a content
difference. Note: the verified pair's `d3d11.dll` carries bounded `SODDIAG`
diagnostic records inherited from the diagnostic build tree; they emit
nothing unless DXVK logging is explicitly enabled (`DXVK_LOG_LEVEL=info`).

Sanity checks after building: PE32+ x86-64 machine type, export surfaces
matching stock GE-Proton11-17's `d3d11.dll`/`dxgi.dll`, and the structural
test suite:

```sh
python3 -m unittest discover -s tests
```

## Deployment

Never modify the stock `Proton-GE Latest` installation in place. Either:

- use the release archive (recommended): extract
  `GE-Proton11-17-SoD-Fix-v1.0.0.tar.gz` into `compatibilitytools.d/`; or
- copy the two DLLs into a separately named derivative of GE-Proton11-17
  with a unique `compatibilitytool.vdf` identity — the workflow encoded in
  `tools/deploy-nativefix-v2.sh`, which verifies parent hashes before and
  after copying.

The GE-Proton `proton` script loads the DXVK pair from
`files/lib/wine/dxvk/<arch>/`, not `files/lib/wine/x86_64-windows/` — an
earlier deployment to the wrong directory was silently ineffective.

A copy into the tool directory alone is not sufficient evidence of effect:
Wine copies the DLLs into the game prefix at startup, and a prefix that
already holds DLLs from another tool can retain them. After switching
tools, verify the prefix's `drive_c/windows/system32/` actually received
the intended pair (`tools/verify-nativefix-v2-runtime.sh` encodes the
read-only check used during development).
