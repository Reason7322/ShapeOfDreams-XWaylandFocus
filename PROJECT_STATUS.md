# ShapeOfDreams-XWaylandFocus - Project Status

## Current milestone

Prepare a source-only DXVK correction for the XWayland focus-triggered
occluded-presentation runaway. No game, build, installation, or live
configuration was changed.

## Last known-good state

The December 8 owner-authorized diagnostic established approximately 410
`DXGI_STATUS_OCCLUDED` returns and matching pre-acquire flushes per second
during the 340 W runaway. GE-Proton11-17's pinned DXVK source is
`ac01fcec0d7d0ecd526694bcf6bbe1dd51f4e7b6` (v3.2-24). The prepared patch
uses a 50 ms blocking wait only after that swapchain's prior acquire returned
`VK_NOT_READY`, before the next explicit rendering flush, and probes for a
recovered surface before waiting.

## Current owner

Forge.

## Next action

Reason may review and authorize the controlled build and runtime procedure in
`docs/DXVK_OCCLUDED_PRESENT_BACKPRESSURE.md`. Build, prefix replacement,
launch, and runtime collection remain unapproved.

## Important constraints

- Forge owns /home/reason/Projects/ForgeProjects/ShapeOfDreams-XWaylandFocus.
- Exchange committed work through handoff.
- Mirror every meaningful checkpoint to the GitHub remote named github.
- A complete checkpoint requires local HEAD, handoff, and github to have the same full SHA.
- Preserve meaningful work with commits/checkpoints before switching agents.
