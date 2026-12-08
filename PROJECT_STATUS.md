# ShapeOfDreams-XWaylandFocus - Project Status

## Current milestone

Install the owner-approved, runtime-verified DXVK backpressure binary as an
independent selectable Steam compatibility tool. The custom tool is installed;
Steam selection and runtime use remain owner-controlled.

## Last known-good state

Sol's December 8 controlled runtime test verified the Forge backpressure patch
in-game: approximately 19 occluded presents/flushes per second and 44--50 W
hidden GPU power, with 171--172 successful foreground presents/sec on refocus.
The verified binary SHA-256 is
`86e43745ff10129b2292a3787ac8185455dc4949b559f0891054ff3eb647f600`.

Forge installed a separate Btrfs-reflinked derivative at
`/home/reason/.local/share/Steam/compatibilitytools.d/GE-Proton11-17-SoD-Fix`.
Its unique internal and display identity is `GE-Proton11-17-SoD-Fix`; only its
x64 DXVK `d3d11.dll` and `compatibilitytool.vdf` differ from the original
GE-Proton11-17 distribution. Offline integrity and metadata validation passed.
See `docs/GE_PROTON11_17_SOD_FIX_INSTALL.md`.

## Current owner

Forge.

## Next action

Reason may restart Steam when convenient so it can discover the new tool, then
select `GE-Proton11-17-SoD-Fix` manually if desired. Steam was not restarted,
the selection and launch options were not changed, and no post-install game run
occurred.

## Important constraints

- Forge owns /home/reason/Projects/ForgeProjects/ShapeOfDreams-XWaylandFocus.
- Exchange committed work through handoff.
- Mirror every meaningful checkpoint to the GitHub remote named github.
- A complete checkpoint requires local HEAD, handoff, and github to have the same full SHA.
- Preserve meaningful work with commits/checkpoints before switching agents.
