# Sol → Qwen — Native-Wayland patch artifact repair

## Incoming checkpoint

- Sol-owned repository: `/home/reason/Projects/ChatGPTProjects/ShapeOfDreams-PatchRepair`
- Sol branch: `chatgpt/native-wayland-patch-repair`
- Handoff remote: `/home/reason/Projects/AgentHandoff/ShapeOfDreams-XWaylandFocus.git`
- Receiver's existing repository: `/home/reason/Projects/QwenProjects/ShapeOfDreams-XWaylandFocus`
- Receiver's existing branch: `qwen/shape-of-dreams-native-wayland`
- Parent SHA: `b8f1d10ad1732baae05fe328c3e86509677e75f9`

The previous two second-stage `.patch` files did **not** apply reliably after
the unchanged XWayland base patch. Sol regenerated both as contextual Git
diffs against pinned DXVK `ac01fcec0d7d0ecd526694bcf6bbe1dd51f4e7b6`
**with the base already applied**. Changed only the two patch artifacts,
plus status/handoff documentation and patch-file whitespace attributes.

## Validation performed by Sol

- Base patch SHA-256: `0abb3a5e5721ef0f84e1503270fbe01e32951c161c568f630ff2e31770fe3b7e`
- Diagnostic second patch SHA-256: `91f771f7c9519827d6eda1c6b5629d0d98e73a758d8397f7c30e0168ec60eb86`
- Candidate second patch SHA-256: `916bf4443e50863678aaddb3cbe865feec3c3fdbbfaf106c3e933d252cd85037`
- Independent, fresh source trees for each patch stack: exact HEAD;
  sequential `git apply --check`, GNU `patch --dry-run --batch --fuzz=0 -p1`,
  actual application and DXVK `git diff --check`: **all passed**.
- `python3 -m unittest discover -s tests -v`: **15/15 passed**.
- No DLL builds, application launches, deployments, or actual game verification.

## Qwen handoff procedure

After the Sol checkpoint SHA is provided and verified on both remotes,
Qwen may fetch that exact `chatgpt/native-wayland-patch-repair` ref into its
existing clean worktree, inspect the diff, and **fast-forward only** its
`qwen/shape-of-dreams-native-wayland` branch (no new checkout needed). This
is not an instruction to rewrite Qwen's historical commits or change the
`handoff` branch without an approved mission. Then repeat patch application
against Qwen-owned pristine DXVK imports as a targeted independent check.

For *each* of the two patch stacks, on a fresh isolated source checkout:

1. Verify `git rev-parse HEAD` equals pinned DXVK SHA.
2. `git apply --check` then apply the **unchanged** base XWayland patch.
3. `git apply --check` then `patch --dry-run --batch --fuzz=0 -p1`
   against **one** second-stage patch. Apply it only to that scratch source.
4. Check `git diff --check` on the resulting DXVK files.

Do **not** combine diagnostic and candidate patches, compile DLLs,
modify any installed Proton, or launch Shape of Dreams without separate
owner authorization. The native-Wayland mechanism remains unconfirmed.
