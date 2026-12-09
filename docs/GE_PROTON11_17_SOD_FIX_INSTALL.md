# GE-Proton11-17-SoD-Fix Installation Receipt

Date: 2026-12-08. This record describes an installed Steam compatibility tool,
not a game launch or Steam-dropdown observation.

## Installed tool

- Base: `/home/reason/.local/share/Steam/compatibilitytools.d/Proton-GE Latest`
  (GE-Proton11-17).
- Installed derivative:
  `/home/reason/.local/share/Steam/compatibilitytools.d/GE-Proton11-17-SoD-Fix`.
- Steam internal identity and display name: `GE-Proton11-17-SoD-Fix`.
- Metadata retains `install_path` `.`, Windows-to-Linux OS mappings, and the
  original `toolmanifest.vdf` version, `/proton %verb%` command, Proton app ID,
  session setting, and compatibility-manager layer.

The derivative was made with `cp -a --reflink=always` on the shared `/home`
Btrfs filesystem, then atomically moved into `compatibilitytools.d`. The source
and derivative have distinct inodes for checked ordinary files; no hardlinks or
symlinks to the original distribution were introduced.

## DLL identity and preserved components

The only binary replacement is:

`files/lib/wine/dxvk/x86_64-windows/d3d11.dll`

Its installed SHA-256 is:

`86e43745ff10129b2292a3787ac8185455dc4949b559f0891054ff3eb647f600`

The retained derivative component hashes are:

- x86 DXVK `d3d11.dll`:
  `6e4c4fae83498f5d1f9b0b270b1244911e0613f9dffa5ef50da57c92f57f5642`
- x64 DXVK `dxgi.dll`:
  `65e326f27ec39996213428aee37fbf03a8e605cef26f8ea5e3fe50d700026d44`

An offline recursive comparison found exactly two content differences from the
base tool: `compatibilitytool.vdf` and the stated x64 `d3d11.dll`.

## Original-installation integrity

The base tree was not modified. Before and after installation, its canonical
layout aggregate was
`982ed62e68932f20365c7a8eed1356f7dc022c6101b3738d01bb1a619933c5cc`
and its complete regular-file content aggregate was
`100158c0ab8aa3dbf07b20be9d0208e4c99f1c8617bfda744b2d1926663e3369`.
Its original x64 DXVK `d3d11.dll` remains
`532a5aa9bd06641397767c47dd768eca5b45c99739641bcbd8acdbac56448971`.

## Steam discovery and use

Steam was not restarted, its compatibility-tool selection was not changed, and
the new entry was not observed in Steam's dropdown during this mission. Steam
may need a normal restart to rescan `compatibilitytools.d`; Reason should restart
Steam when convenient, then select `GE-Proton11-17-SoD-Fix` manually for Shape
of Dreams if desired.

Sol's runtime status separately reports temporary diagnostic launch options.
This installation did not alter them; Reason must restore them in Steam's UI
before a normal launch, as directed by that status record.

## Rollback

1. In Steam, select `Proton-GE Latest` for Shape of Dreams before removing the
   custom tool if it has ever been selected.
2. Fully exit Steam when convenient so it cannot retain discovery state.
3. Remove only
   `/home/reason/.local/share/Steam/compatibilitytools.d/GE-Proton11-17-SoD-Fix`.
4. Restart Steam and confirm `Proton-GE Latest` remains available. The untouched
   base distribution and its original x64 DLL hash above are the rollback
   reference.

No game prefix, game files, installed Proton files, Steam launch options, or
Hyprland settings were changed by this installation.

## Update 2026-12-09 — Sol consolidation (supersedes the DLL identity above)

Sol consolidated all five experimental Proton derivatives into this single
installation. The installed x86_64 DXVK pair is now the runtime-verified v2
pair, not the pair recorded above:

- `files/lib/wine/dxvk/x86_64-windows/d3d11.dll` SHA-256
  `6fa6031995b14cef9a2bd81960079f2555ee16d20dac7289530b61b9f82e97a7`
- `files/lib/wine/dxvk/x86_64-windows/dxgi.dll` SHA-256
  `88244f8bed665acc4845f3e161b1b90be9b7a7bb8a4b0fedfbbfe284bc1c4f6c`

Live re-hash on 2026-12-09 confirmed both values against the installed
tool. The v2 pair carries the unchanged verified XWayland base patch plus
the latency-safe minimized-early-return v2 gate. The four obsolete
experimental derivatives are archived under
`/home/reason/Projects/ChatGPTProjects/ShapeOfDreams-XWaylandFocus/.local/rollback/sod-proton-consolidation-20261209-204541/`
and are NOT part of the public release. The Rollback steps above are
unchanged.
