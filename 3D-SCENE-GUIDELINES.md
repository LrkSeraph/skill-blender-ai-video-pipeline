# 3D Scene Guidelines

Version: 1.0.3

Depends on: `STAGES.md` §3.7/§3.9; `BLENDER-MCP-BRIDGE.md`; `SCENARIO-PLAYBOOKS.md`.
Required for: 3D build, blockout, and render acceptance.

Normative 3D-scene companion to `SKILL.md` and `SCENARIO-PLAYBOOKS.md`:
camera-relative orientation, warm-white lighting and exposure, render-device
evidence, and 2D-over-3D text registration. It supplements the `build`,
`blockout`, and `render` stages without adding a stage, gate, or mandatory
artifact.

Read it when a shot uses Blender geometry, an EEVEE scene, 3D slabs/cards, or
target-resolution keyframes. 2D-only composition rules stay in
`2D-TEXT-SCENE-GUIDELINES.md`; measured acceptance fields are defined once in
`SCENARIO-PLAYBOOKS.md` §9 and are not restated here.

## 1. Camera-relative orientation

A panel, card, slab, grid, or diagram intended to face the camera must have
its world-space normal pointing at the camera. A default +Z normal points up;
with a camera on −Y it lies flat and a "front face" reads as a ground grid
seen near edge-on. This produces scenes that are geometrically valid and
visually wrong.

1. Build the surface in its local XY plane (local normal +Z) unless the
   builder documents a different basis.
2. Establish the facing transform explicitly. For a camera on −Y, a base
   rotation of `R_x(+90°)` turns the local +Z normal toward −Y; add styling
   angles only after that base orientation.
3. Verify numerically before lighting or acceptance renders: the panel's
   world normal and the camera-to-panel direction must face each other
   (for example normalized dot product > 0.85), and the intended component
   (cell grid, card rows) must project with the expected orientation rather
   than as a thin degenerate quad.
4. Verify visually on a cheap blockout frame: a correctly oriented 3×3 grid
   shows nine cells with readable row/column structure; a "ground grid"
   appearance means the basis is wrong, not the lens.
5. Record the intended normal, camera position, and base rotation in the
   build summary when a reviewer may need to debug framing.
6. After data-API construction, force evaluation (`frame_set`,
   `view_layer.update()`, depsgraph update) and read the evaluated object
   matrices before orientation checks. A freshly built object's
   `matrix_world` can still be stale, which makes every dot product look wrong.

This convention is easiest to get wrong for matrix/equation slabs. That
layout pattern remains owned by `SCENARIO-PLAYBOOKS.md` §1; this section only
fixes the 3D basis that carries it.

## 2. Warm-white paper lighting model

The target look is soft warm-white paper that is still contrasty. Treat the
World and the direct lights as two separate controls; do not use one to fix
the other. The numeric values below are verified reference values from one
tested environment, not universal constants; re-measure and record deviations.

- **World drives the paper base.** In EEVEE Next the World color/strength
  participates in diffuse lighting and is nearly position-independent, so a
  warm World (verified reference value: strength 1.16–1.20) gives the paper
  a soft even base without a hotspot.
- **Direct lights shape, not expose.** Use one large soft key (verified
  reference value: a 16 m disc at tens of watts), a very low cool fill, and
  low top/rim contributions. Direct-light-dominated paper creates a
  near-field hotspot: warm white has high R and G and lower B, so R/G reach
  255 first while luma stays under threshold.
- **Keep props readable.** Objects need lower albedo than the paper; the
  contrast comes from material values, not from raising the World or adding
  self-emission to the props. Self-emission used to "even out" paper makes
  objects grey.
- **Ground floating objects with contact shadow.** World-dominant lighting can
  wash out shadows. Enable the renderer's fast-GI/AO option if available
  (record which branch ran) so props regain contact, then re-measure the paper
  because AO darkens it.
- **Transparent vs shadow-casting materials.** A frosted/translucent look
  needs a blended surface and alpha; a true shadow needs an opaque caster.
  When both are required, split the object into a transparent base and an
  opaque card instead of trading one away silently.
- **The compositor is insurance, not the fix.** A highlight shoulder or grain
  may cover single-pixel spikes; it must not be the mechanism that makes a
  raw channel-clipped render acceptable.

- **World-dominant light removes shading, not depth.** A reveal that only
  translates or lifts a surface can read as flat because world lighting
  produces almost no light/shade gradient. Change the camera angle (leave the
  top-down view) so silhouette, parallax, and contour displacement carry the
  depth; verify that a sampled mid-reveal frame is visibly different from the
  flat state, and record the speed cost of the faster tilt.

Do not tune lighting by eye alone. Sample the declared background patches and
the per-channel maxima after each change; three probes (far paper, near
paper, object body) on the render are cheaper than another full re-light.

## 3. Exposure and color-management authority

The saved `.blend` is the authoritative source for render settings: view
transform, look, exposure, gamma, resolution, and frame range.

- A render worker must not hardcode and silently override a saved setting.
  Setting `scene.view_settings.exposure = 0.0` in a worker makes later
  exposure tuning appear inverted — "dimmer" renders get brighter — because
  the saved value never takes effect and the remaining change comes from
  World/highlight slope and channel saturation.
- If a worker must set an effective value, record the before value, the after
  value, and the reason in the render report. When no override is required,
  change nothing.
- Record the effective color-management values actually used in the report
  (`view_transform`, `look`, `exposure`, `gamma`) per render, not just the
  build-script intent.
- Diagnose clipping per channel, not by luma. See
  `SCENARIO-PLAYBOOKS.md` §9 for the `raw_max_channel`,
  `pct_any_channel_ge_254`, and raw-vs-final definitions. A render can pass
  luma while failing channel clipping.

## 4. Render-device and launch-path evidence

The render host is a build dependency. "GPU enabled" is not evidence.

- On a Linux workstation it is possible for a background Blender launched
  from a shell to be unable to see `/dev/nvidia*` and to silently fall back
  to software rasterization, while a child launched from the running GUI
  Blender inherits the GUI process's device namespace.
- Verify inside the render process, not only from the shell: run `nvidia-smi`
  from the same process that renders, and read the GPU backend/device API (for
  example `gpu.platform.backend_type_get()`), then record the device name,
  backend, per-frame render seconds, and launch path in the render report.
- A GUI-child launch requires the bridge preflight to confirm
  `bpy.app.background == false`; a headless answer is a different process and
  does not prove the GUI device namespace.
- If the intended device is not visible, record a deliberate CPU fallback
  with its measured cost. Never describe a silent CPU render as GPU.
- Bridge mechanics, the client, preflight, and the GUI-child spawn recipe live
  in `BLENDER-MCP-BRIDGE.md` §3–§7 and `scripts/`; this section owns only what
  the pipeline must record.

## 5. Measured acceptance for rendered keyframes

Keyframe acceptance is measured, not asserted. The metric dictionary and pass
rules are single-sourced in `SCENARIO-PLAYBOOKS.md` §9; record those fields
for every target-resolution keyframe:

- background hex from the declared patches, sampled in the final composite
  (and from the raw render when the report claims raw quality);
- raw and final per-channel maxima and percentages at/above 254;
- measured ink/paper contrast ratio;
- title/background clearance in pixels at the delivery resolution;
- card content centering delta (a claim of "optically centred" needs the
  measured value, not the adjective);
- rendered caption block box against the bottom safe line, with the axis
  order declared;
- font cmap coverage for every rendered codepoint;
- pixel-difference reproducibility between repeated renders of the same
  configuration.

Additional 3D-specific acceptance:

- The intended panel faces the camera and the projected component count is
  correct (nine cells for a 3×3 grid, not a degenerate row).
- The reported device evidence is present and matches the launch path.
- The effective exposure/view-transform values in the report match the saved
  scene values or the documented override.

GPU raster renders may leave small grey-level nondeterminism. Two renders of
the same configuration may not be byte-identical; prove visual identity with a
pixel-difference metric, and do not claim PNG `sha256` identity for GPU
renders. Hashes still prove byte identity within one run or for exact-reuse
artifacts.

## 6. 2D text over a 3D render

When designed text shares a frame with 3D geometry, decide at design freeze
and record the choice: text composited in 2D after rendering, or baked into
3D geometry/materials. The choice is part of the `layout_revision`.

- Composited text is not lit or shadowed by the scene. Declare that as
  acceptable (often preferable for legibility) or bake it; do not let the
  review page imply the text receives 3D light.
- Register composited text from the exported camera projection, never by eye.
  Project element corners with `bpy_extras.object_utils.world_to_camera_view`,
  convert normalized camera coordinates to pixels with `x * width` and
  `(1 - y) * height` (the normalized y axis points up), and perspective-warp
  text per surface with a homography when it lies on a 3D plane. Record the
  projection source and the export path in the report.
- Baked text still passes glyph coverage and is rebuilt on any text change;
  iteration is slower and changes are more expensive.
- Do not switch between composited and baked text after approval; a switch is
  a layout/material change and creates a new revision. 2D-side composition
  rules remain in `2D-TEXT-SCENE-GUIDELINES.md` §12.1.

## 7. Build/render checklist

Before the first expensive render:

- [ ] Intended surfaces face the camera (normal/camera dot product checked).
- [ ] Projected structure has the expected component count and is not
      degenerate.
- [ ] Saved exposure/view transform/look recorded; no worker hardcoded
      override.
- [ ] World vs direct-light roles explicit; props use low albedo, not
      emission.
- [ ] Device evidence captured from inside the render process, or a
      deliberate CPU fallback recorded.
- [ ] Expected frame count and output directory known.

Before accepting a keyframe:

- [ ] Background hex sampled and inside the declared paper range.
- [ ] Per-channel raw and final clipping reported with definitions.
- [ ] Ink/paper contrast measured.
- [ ] Title/background clearance and card centering delta measured and
      recorded.
- [ ] Caption block measured against the bottom safe line.
- [ ] Glyph coverage checked.
- [ ] Repeated render pixel-diff within tolerance.
- [ ] Annotations and vectors anchored to a plate fit inside it (assert tip
      margins); when full-length components cannot fit, use one declared
      display scale and keep the identity exact.
- [ ] Report `generated_at` is current; review page numbers come from this
      report.

### 7.1 Build traps to verify, not assume

These are API-level traps seen in tested Blender versions; verify against the
evaluated scene instead of trusting the data-API write.

- Shape keys on `Curve` datablocks may not deform evaluated spline points.
  Prefer a mesh tube plus shape key when a curve must deform; keep a
  non-deforming curve only when it must match an approved frame.
- Material sockets and shape-key values need their own keyframe data paths;
  Blender 4.4+ layered actions need layers → strips → channelbags traversal
  for interpolation edits.
- Children built in local coordinates need the parent plate's transform
  applied explicitly; otherwise borders and labels drift off the plate.

## 8. What this file does not cover

- 2D layout, typography, layers, and animation → `2D-TEXT-SCENE-GUIDELINES.md`.
- Matrix/equation arrangement, selection states, multi-resolution, frame
  sequences, narration allocation, derived documents, and the metric
  dictionary → `SCENARIO-PLAYBOOKS.md`.
- Stage detail and gates → `STAGES.md`; JSON contracts → `DATA-CONTRACTS.md`;
  workflow and approval → `SKILL.md`; planning review → `PLANNING-MARKDOWN.md` §8.
- Bridge protocol, clients, preflight, GUI-child launch, and troubleshooting →
  `BLENDER-MCP-BRIDGE.md` and `scripts/`.
- No-git backup, browser/print, GPU namespace, multi-agent writers →
  `OPERATIONS-MISC.md`.
