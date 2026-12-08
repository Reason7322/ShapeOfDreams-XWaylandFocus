# ShapeOfDreams-XWaylandFocus - Project Status

## Current milestone

Prepare a source-only DXVK diagnostic for the XWayland focus-triggered
presentation runaway. No game, build, installation, or live configuration was
changed.

## Last known-good state

GE-Proton11-17's installed DXVK payload is pinned to
`ac01fcec0d7d0ecd526694bcf6bbe1dd51f4e7b6` (v3.2-24). Static inspection
shows that its D3D11 swapchain flushes prior rendering before image acquisition;
an unavailable surface is mapped to `VK_NOT_READY`, then
`DXGI_STATUS_OCCLUDED`, before the presenter worker can apply present pacing.

## Current owner

Forge.

## Next action

Reason may review and authorize the one-run diagnostic procedure in
`docs/DXVK_PRESENT_OCCLUSION_DIAGNOSTIC.md`. Build, prefix replacement, launch,
and runtime collection remain unapproved.

## Important constraints

- Forge owns /home/reason/Projects/ForgeProjects/ShapeOfDreams-XWaylandFocus.
- Exchange committed work through handoff.
- Mirror every meaningful checkpoint to the GitHub remote named github.
- A complete checkpoint requires local HEAD, handoff, and github to have the same full SHA.
- Preserve meaningful work with commits/checkpoints before switching agents.
