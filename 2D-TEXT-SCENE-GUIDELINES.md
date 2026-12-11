# 2D Text Scene Guidelines

Version: 1.0.3

Depends on: `STAGES.md` §3.6/§3.8; `DATA-CONTRACTS.md` §5.7; `SCENARIO-PLAYBOOKS.md`.
Required for: 2D layout design and blockout checks.

Normative composition and animation rules for text-heavy 2D scenes;
supplements `SKILL.md`, without replacing its workflow or data contracts.

## 1. Scope and terminology

Applies to shots with titles, explanatory text, diagrams, labels, callouts,
cards, charts, formulas, code, or other designed 2D graphics. Four
categories:

1.  **Captions**: spoken dialogue or narration synced to audio;
    `planning/captions.json` is their only source of truth.
2.  **On-screen text**: titles, headings, labels, explanations, values,
    formulas, and other designed text; define in
    `planning/shot_graphics.json` or a semantic source.
3.  **Graphic components**: panels, cards, diagrams, arrows, icons, charts,
    rules, backgrounds, and other visual objects; placement and animation in
    `planning/shot_graphics.json`.
4.  **Pre-rendered graphic assets**: locally generated SVG/PNG (or
    equivalent) illustrations, transparent where compositing requires;
    register source, export, bounds, layers, and style profile in
    `planning/graphic_assets.json`, referenced from `shot_graphics.json`.

Never duplicate caption text or timing in the graphics file. A title
repeating a spoken phrase is still on-screen text when independently
designed and animated.

## 2. Canvas and coordinate system

-   Design for final resolution and aspect ratio.
-   Normalized coordinates `0.0`-`1.0`, origin top-left; bounds are
    `[x, y, width, height]`.
-   Consistent safe margin: 5% left/right/top, 8% bottom to start; adapt to
    platform and title-safe rules.
-   Record the numeric safe lines at the delivery resolution (5% of 1920 =
    96 px) and compare measured component boxes against them; a box edge more
    than 1 px outside the line fails, and 0–1 px is a recorded warning.
-   Validate at the real output ratio; never assume 16:9 crops safely to
    9:16 or 1:1.
-   Multiple delivery ratios: a separate, validated layout per ratio; no
    automatic cropping.

## 3. Screen partitioning

Plan purposeful regions before placing elements; a region is a layout
responsibility, not necessarily visible.

-   **Primary visual**: illustration, footage, rendered object, diagram.
-   **Explanation**: supporting text, labels, definitions, short list.
-   **Title**: stable location for an optional heading.
-   **Evidence/data**: chart, formula, code, comparison, numeric evidence.
-   **Subtitle-safe**: clear for captions.
-   **Brand/metadata**: optional logo, source, chapter marker, metadata.

Do not force every shot into one fixed multi-column template; choose by purpose and density: single focal
visual with a compact explanatory rail; two-column comparison; central
diagram with peripheral callouts; full-width title, visual, short statement;
step-by-step process with a clear reading path; full-screen chart or formula
with minimal labels. Intentionally empty regions are allowed — negative
space establishes hierarchy.

## 4. Subtitle reservation and collision avoidance

-   Reserve the subtitle-safe region before placing components.
-   Default bottom reservation is a starting point, not a universal pixel
    value.
-   Keep critical labels, chart legends, equations, faces, and focal
    objects out of it.
-   Top-positioned or customized subtitles: update the reserved region.
-   Check the longest caption, two-line captions, and large-glyph
    languages.
-   Never shrink subtitles below the readability threshold.
-   Measure the rendered caption block box as `[x, y, width, height]` (state
    the axis order in the data), including the longest and two-line cases,
    against the bottom safe line. Overflow greater than 1 px fails; a 0–1 px
    overflow is a recorded warning. Record the box in the layout data.
-   Essential bottom content: redesign the composition, move captions, or
    shorten/reflow text; no accidental overlap.

The graphics validator should test component bounds against the reserved
region; intentional overlap must be explicitly declared and reviewed.

ASS/libass: avoid reserved style names (`Default`/`default`); use an explicit
project style. `fontsdir` holds font files only. Inspect a rendered caption
sample's actual glyph box, effective size, baseline, and distance to nearby
borders; nominal style values prove nothing.

## 5. Visual hierarchy and typography

One dominant focal point, few supporting levels: main visual/primary
message; scene title/key takeaway; supporting explanation; labels and data
details; decorative metadata.

-   Semantic style roles: `title`, `heading`, `body`, `label`, `data`,
    `footnote`.
-   One small, consistent type system, not per-component fonts.
-   Short phrases; maximum line counts and box dimensions where practical.
-   Deliberate line breaks; no automatic wrapping into awkward fragments.
-   Sufficient contrast against the local background.
-   Never color-only meaning; add labels, shape, position, or iconography.
-   Readable at final playback size, not only full-resolution preview.
-   No excessive all-caps, overly condensed fonts, or long lines.
-   Required fonts available and licensed.
-   Validate every rendered codepoint against each resolved font's cmap
    before rendering; a missing glyph (a math symbol inside a CJK font is the
    common case) renders as tofu. Split the run across fallback fonts and
    record the font family and size per run.

Clear role and content source per text component; revalidate layout on text
change.

### 5.1 Optical centering and clearance

-   Card content (formula, matrix block, bracket pair, explanation) is
    centred on the card's optical midline; do not apply a fixed left inset
    and call it padding. A one-sided inset biases visual weight even when
    bounds validate. Measure the left/right padding delta and record it:
    ≤2% of card inner width is the advisory target in this revision, not a
    hard gate. Hard-fail only when content clips or overlaps, or when the
    project declares a stricter threshold.
-   Legends, ordered lists, and multi-column groups may stay left-aligned,
    but the group as a whole is centred on the card; record the exception.
-   Background 3D objects, decorative marks, and large shapes clear title
    text. Measure the gap at delivery resolution between the title box and
    the object box: target 60–80 px at 1920×1080 (scale by
    `active_height / 1080` for other profiles), unless the object is
    intentionally decorative and low-contrast. Record the measured gap; never
    estimate it from a thumbnail.
-   Centering and clearance claims are metrics, not adjectives: a review or
    report cites a measured field defined in `SCENARIO-PLAYBOOKS.md` §9.

## 6. Component layering

Define one stable layer order, back-to-front: background/ambient decoration; main visual or media;
structural panels and cards; diagram shapes, chart marks, connectors; labels
and explanatory text; emphasis overlays and focus indicators; captions when
composited in the same renderer (visual priority only; they may composite
later).

JSON array order is not the layer contract; use explicit `z_index` or an
equivalent renderer mapping. Avoid shadows, borders, and decorative layers
competing with the message.

### 6.1 Selection and emphasis states

Selection, focus, hover, and emphasis are states, not content: visibly
distinct from the base component, never a fill color close to the
background.

-   Prefer outline, ring, bracket, underline, or marker outside the text
    bounds; with a fill, verify contrast against the actual rendered
    background, not the nominal palette.
-   Indicator on a dedicated layer above the base component and below or
    outside the text; never obscuring glyphs, operators, or data marks.
-   Distinct semantic token per role (row vs column selection); color
    combined with a shape or position cue.
-   At most one active state per role; same-role windows must not overlap
    (trim, sequence, or declare a combined state).
-   Bind each window to the semantic event it explains (for example the
    result cell of a selected row and column), not an approximate narration
    timestamp.
-   Validate the state on the darkest and lightest backgrounds used in the
    project, at final playback size.

An invisible state in a rendered keyframe means the design is not approved;
remove the failed indicator rather than adding a redundant second one.

## 7. Pre-rendered graphic assets

### 7.1 When to pre-render

Do not rebuild every complex illustration from Blender primitives. Prefer a
pre-rendered asset when the graphic is complex but mostly static as a visual
object:

-   Complex geometric diagrams, technical illustrations, spatial
    constructions, visual proofs.
-   Coordinate planes, function curves, parametric plots, annotated charts.
-   Multi-part formulas, derivations, matrices, tables, code panels.
-   Detailed infographics, maps, schematics, layered explanatory
    illustrations.

Prefer editable SVG for vector diagrams; use transparent PNG for raster
illustrations, textures, glows, effects; use deterministic generators (e.g.
SVG script, Matplotlib, LaTeX, or another reproducible renderer) for exact
mathematics and data. Generative image models are never the
authority for equations, numeric labels, axes, plotted data, or geometric
correctness.

Blender-native geometry when parts need 3D interaction, procedural
deformation, perspective integration, or independent animation that layers
cannot represent. Hybrid shots are valid: pre-render the diagram, animate
pointer, highlight, label, or camera separately.

### 7.2 Transparency and export contract

-   Real alpha channel when composited over footage, a Blender scene, or
    another layer; never fake transparency with a flat background color.
-   Prefer SVG for scalable line art and PNG for raster; avoid lossy formats
    for thin lines, math symbols, or text.
-   Export at sufficient resolution for the largest intended on-screen size
    plus planned zoom; record pixel dimensions and intended display bounds in
    `graphic_assets.json`.
-   Consistent color space (normally sRGB), recorded; correct alpha, no
    opaque fringes or matte halos at transparent edges.
-   Required fonts available locally. SVG interchange: package/reference
    licensed fonts, or convert text to paths while keeping an editable
    source; never silent font substitution between preview and export.
-   Trim transparent padding only when content bounds are recorded;
    otherwise keep a consistent artboard for alignment.
-   Keep editable sources and generator scripts; renders are build outputs,
    not the only copy.
-   Byte-stable export: pin the color profile file (no timestamped generated
    ICC), pin encoder settings, and compare two independent runs
    byte-for-byte. A differing profile chunk is a determinism defect even when
    pixels match; hash the whole file, not just the pixel buffer.
-   Independently animated parts as separate layers/assets with stable IDs
    and explicit stacking order; never flatten them.

### 7.3 Shared style profile

Every pre-rendered asset in one video uses one shared style profile
registered in `planning/graphic_assets.json` (`DATA-CONTRACTS.md` §5.7); tokens
defined once, not per image. Minimum contents:

-   Font families and exact files/weights, with fallback for required
    scripts and math glyphs.
-   Semantic type roles (title, heading, body, label, annotation, data,
    footnote) with sizes, weights, line heights relative to the reference
    canvas.
-   Named palette: fixed values with roles — text, primary, secondary,
    accent, positive, warning, negative, neutral, background, grid/axis.
-   Stroke widths, dash patterns, arrowheads, corner radii, icon/marker
    sizes.
-   Spacing scale and minimum clear-space rules for labels, symbols,
    callouts, cards, diagram parts.
-   Contrast requirements; redundant color with shape, line style, or
    labels.

Deliberate exceptions (warning color, highlighted math term) need a named
token and a semantic reason; no arbitrary one-off colors or font sizes.

The renderer applies the profile; metadata alone is insufficient. Related
assets share font files/weights, type sizes, palette tokens, stroke widths,
line styles, spacing units, export settings. A changed reference canvas or
delivery resolution requires recalculated effective sizes and full
revalidation; a font-size token alone is insufficient — confirm glyph
readability at final on-screen size.

### 7.4 Internal layout, spacing, and overlap validation

Layout and check every asset before acceptance; source or sidecar metadata
exposes named elements and bounding boxes in one coordinate system.

-   No unintended element-to-element overlap: text/curves, arrows/labels,
    labels/symbols, adjacent cards or panels.
-   Minimum spacing between unrelated elements; consistent padding within
    groups and cards.
-   Text boxes fit allocated regions: no clipping, unexpected wrapping, or
    glyph substitution.
-   Arrows, leaders, axes, callouts never obscure labels or data marks.
-   All visible content inside the artboard with adequate edge padding.
-   Repeated elements (axes, angle arcs, nodes, labels, comparison panels)
    share size, stroke, and spacing tokens.
-   Intentional overlap marked in metadata with element IDs and a reason; no
    global suppression of collision warnings.

Bounding boxes are the baseline; for complex paths add geometry-aware checks
where practical (path intersection, text-path collision, raster alpha-mask).
Overlapping boxes are not automatically errors — distinguish declared
containment from unintended collision — and an obvious visual collision is not
acceptable merely because boxes do not overlap.

Evaluate declarations before collisions: containment groups and declared
overlaps are checked before an overlap is reported. Group-level overlap may hide
a background path under labels, but text-to-text overlap is never suppressed.

Raster assets need a sidecar with semantic bounds, roles, tokens, and
intentional overlaps; pixels alone cannot judge a curve-label intersection.

### 7.5 Asset registry and shot references

`graphic_assets.json` is the shared registry and style authority;
`shot_graphics.json` is the per-shot layout and animation authority. Asset
entries should include at least: `asset_id`, editable `source`, rendered `path`, `format`, `width`,
`height`, `has_alpha`, `color_space`, `style_profile_id`; `content_bounds`
and optional `elements` (IDs, roles, bounds, z-order); `layers` for
separately compositable pieces; source/generator revision with `source_hash`
and rendered `sha256` when hashable (a missing hash is an explicit exception,
never silently assumed unchanged); `atomic`, `layer_set_id` where applicable,
intended `target_bounds`; `effective_font_px` (or equivalent measured
text-size metadata) for baked text.

An editable layout source is authoritative once it exists: generator defaults
are only a fallback, and changing only the defaults silently produces stale
assets. Record the edit path. Render review previews at delivery size (for
example 1920×1080), not at the native asset resolution, so legibility is judged
at playback size.

An `image_asset` component in `planning/shot_graphics.json` references
`asset_id` and defines its own screen bounds, z-index, crop/fit, and animation schedule. Keep asset-internal
coordinates separate from screen-normalized ones. Baked text follows the
shared font profile and is revalidated at final size.

``` json
{
  "component_id": "layered_diagram_component",
  "type": "image_asset",
  "asset_id": "layered_diagram_asset",
  "bounds": [0.08, 0.16, 0.62, 0.62],
  "fit": "contain",
  "z_index": 10,
  "animation": {
    "enter": {"type": "fade", "start_frame": 12, "end_frame": 24},
    "hold": {"start_frame": 24, "end_frame": 180}
  },
  "depends_on": ["scene_title"]
}
```

Values are illustrative; choose per project resolution, style, and narration
timing.

Whole-asset animation (fade, move, scale, wipe/mask) runs in Blender or
FFmpeg; part-by-part animation uses separate layers/assets sequenced by
component IDs and `depends_on`. Never bake timing into the image; the shot
timeline controls visibility.

#### Binding and trigger semantics

An `image_asset` binding: `asset_id` resolves the source; component ID and
animation schedule control visibility. A pre-rendered layer trigger is
timing metadata only — never instantiating native geometry that reproduces
the content. Extra native objects over the image (pointer, highlight) are
distinct components with their own IDs and roles.

Require: one valid `asset_id` resolving to exactly one registry entry;
explicit `fit`/crop and `target_bounds`; explicit layer/z-order and animation
interval; declared `atomic`/layered relationship, with `layer_set_id` in a
shared set; path and rendered hash from the registry, never from the asset ID
or basename.

#### Canonical path and Blender datablock integrity

Resolve registry paths against the project root and canonicalize before
loading. Never reuse `bpy.data.images` by basename alone; a datablock
resolving to a different path is a conflict, not a silent reuse. Load with
explicit path identity, then verify the datablock filepath.

Generated collections/objects carry stable ownership tags; rebuilds
recursively remove only builder-owned content, then recreate idempotently.
Animation and render code use explicit references from the build result, not
name-only lookups.

#### Shared artboards and layer registration

Aligned layers share canvas dimensions, origin, scale, and coordinate
system; no independent cropping unless the registration transform is
preserved. Cross-layer overlap is declared with element/layer IDs and a
reason. Validation catches duplicate content and gaps from inconsistent
export bounds.

## 8. Entrance order and animation choreography

Per component define enter (when/how visible), emphasis (highlight,
enlargement, recolor, underline), hold (readable interval), exit (leave or
de-emphasize). Use project frames and `[start_frame, end_frame)`.

Fitting to another duration uses the documented `fit_policy` from
`shot_graphics.json`; proportional scaling from time zero is forbidden. Anchor
the first designed beat, distribute slack across gaps, keep declared holds
where the policy requires (`STAGES.md` §3.6).

Recommended sequencing: main visual or context before detailed labels; heading
before its content; process steps in logical order; node before the arrow
whose meaning depends on it; axes and units before series emphasis; formula
before term highlights; short consistent stagger; few simultaneous entrances;
enough hold to read each important element; not every component animated
(static elements stabilize); explicit exits where the next shot or state would
clutter.

`depends_on` (or equivalent) states dependencies; the graph is acyclic; array
order never implies animation order.

## 9. Motion design

Use motion to communicate hierarchy, causality, grouping, and change; suitable
patterns include: fade; short translation; sparing scale; mask/wipe reveal;
connector growth; highlight sweep or color change; position/size interpolation
between related states.

Avoid: bounce, elastic motion, rotation, overshoot in dense scenes;
continuous motion on readable text; unmotivated movement; conflicting
directions; flashing or rapid high-contrast changes; motion crossing text or
key subjects.

Duration follows role and pace — no universal fixed values; judge legibility
and hold length in the blockout preview.

## 10. Layout patterns for common text scenes

### 10.1 Title and key takeaway

-   One clear title.
-   Short supporting statement only when it adds information.
-   Never the title over a visually busy focal subject.
-   Animate title and supporting statement in a deliberate hierarchy.

### 10.2 Diagram and callouts

-   Diagram before detailed callouts.
-   Labels close enough to targets to be unambiguous.
-   Consistent connector styles.
-   Avoid crossing connector lines where possible.
-   Arrows clear of labels and important shapes.
-   Connectors in causal or reading order.

### 10.3 Comparison

-   Consistent dimensions and alignment for compared items.
-   Explicit comparison criterion.
-   Aligned corresponding values and labels.
-   No implied equivalence across differing scales or units.
-   Balanced reveal unless the narrative intentionally contrasts.

### 10.4 Chart and data

-   Title, units, and necessary axis context.
-   Direct labels where a legend would be hard to follow.
-   No animation implying a false trend or changing meaning.
-   Legible, collision-free data labels.
-   Validate the final static frame as well as the animation.

### 10.5 Formula, code, and technical explanation

-   Space for the complete expression or code fragment.
-   Line breaks and grouping that preserve semantic structure.
-   One term or line highlighted at a time when explaining sequentially.
-   Freeze the matrix/equation arrangement before blockout: operand order,
    operator placement, brackets, cell grid, and result position; reflow
    after approval is a new layout revision.
-   No decorative motion that makes symbols hard to track.
-   Correct subscripts, superscripts, punctuation, and non-Latin glyphs.

### 10.6 Dense explanatory text

-   Split across shots before shrinking type.
-   Short headings, concise bullets.
-   Reveal content in meaningful groups.
-   Each state readable long enough for the intended audience.
-   If unreadable at normal playback speed, simplify or divide it.

## 11. Timing and narration coordination

-   Reveals follow the relevant narration idea, not merely the shot start.
-   Use measured TTS timing after audio generation when precise
    synchronization is required.
-   Never assume estimated duration is exact.
-   No key term revealed long before its explanation unless intentional.
-   No removal before the narration finishes referring to it.
-   Captions stay independently timed in `captions.json`.
-   A title echoing a spoken phrase: intentional animation sync, no
    duplicate caption event.

A changed TTS duration re-evaluates affected intervals in timeline
reconciliation.

## 12. Renderer responsibilities

Choose the renderer according to the visual requirement:

-   **Blender**: preferred for precise spatial layout, layered 2D scenes,
    orthographic cameras, complex component animation, 3D integration;
    composites transparent assets as planes/image layers.
-   **FFmpeg**: suitable for simpler overlays, fades, scaling, compositing,
    transitions as filtergraphs; composites assets without rebuilding
    geometry.
-   **ASS/libass**: captions and restrained text effects; not the general
    layout engine for complex explanatory graphics.

Layout data stays renderer-independent: `shot_graphics.json` says
what/where/when; renderer scripts decide how.

### 12.1 Designed text over a 3D render

When 3D geometry and designed text share a frame, decide at design freeze and
record the choice: text composited in 2D after the render, or baked into 3D
geometry/materials. The choice is part of the layout revision.

-   Composited text is not lit or shadowed by the 3D scene; declare that as
    acceptable or bake it.
-   Register composited text from the exported camera projection, not by eye:
    project element corners with `world_to_camera_view`, convert normalized
    coordinates to pixels with `(1 - y) * height`, and perspective-warp per
    surface (homography) when the text lies on a 3D plane. Record the
    projection source in the report.
-   Baked text still passes glyph coverage and is rebuilt on text change. Do
    not switch between composited and baked text after approval; it is a new
    layout revision.
-   The 3D-side contract is `3D-SCENE-GUIDELINES.md` §6.

## 13. Blockout and review checklist

Review every text-heavy shot at final aspect ratio and representative
playback size.

### Composition

-   Main message immediately identifiable; one clear focal point.
-   Regions purposeful and balanced; negative space preserved.
-   Important elements inside safe margins.
-   Title/background clearance measured (60–80 px at 1920 reference), not
    estimated.
-   Card content centering delta measured and recorded (≤2% of card inner
    width is the advisory target in this revision; hard-fail only on
    clipping/overlap or a project-declared stricter rule).

### Text

-   Every text element necessary; hierarchy clear.
-   Line breaks and wrapping intentional.
-   Smallest text readable at normal playback size; fonts and glyphs
    correct.
-   Every rendered codepoint covered by the resolved font (cmap check);
    fallback runs recorded with family and size.

### Subtitles

-   Subtitle-safe region reserved.
-   Longest captions avoid important content; two-line captions clear.
-   Overlaps intentional and reviewed.
-   Rendered caption box measured against the bottom safe line with the axis
    order declared; overflow >1 px fails, 0–1 px is a recorded warning.

### Animation

-   Entrance order understandable; dependencies respected; graph acyclic.
-   Selection and emphasis states visible against the actual background.
-   At most one active state per role, no overlapping windows.
-   Each window bound to the semantic event it explains.
-   Each important element visible long enough.
-   Motion restrained and purposeful; exit states and transitions clean.

### Pre-rendered assets

-   Every asset uses the approved shared style profile; font family, weight,
    semantic size, palette, line width, and spacing tokens consistent across
    the set.
-   Valid alpha channel where needed.
-   Editable sources and rendered exports both present.
-   Internal labels, symbols, curves, arrows, and panels free from
    unintended overlap and clipping.
-   Minimum gaps and group padding consistent.
-   Intentional overlaps declared with element IDs and reasons.
-   Independently animated parts exported as separate layers.
-   Asset legible at final on-screen size.

### Technical validation

-   All component bounds valid; all component IDs unique within the shot.
-   Animation intervals valid and within the shot; z-order explicit.
-   Text changes trigger layout revalidation.
-   Rendered result matches the approved blockout.
-   Design-freeze measured acceptance fields present and defined per
    `SCENARIO-PLAYBOOKS.md` §9.
-   Asset placements preserve aspect ratio, alpha, spacing, and visual style
    after scaling/compositing.

### Build and temporal integrity

-   Every pre-rendered image resolves through the asset registry; the loaded
    path matches the registry's canonical path.
-   Generated collections/objects tagged and rebuilt idempotently; no
    orphaned or stale collections/data blocks in the active scene.
-   A layer trigger controls only timing/visibility, never rebuilding the
    same content as Blender geometry.
-   Shared-artboard layers still registered after placement.
-   No duplicate circles, lines, arrows, shapes, or labels from two renderers
    producing the same item.
-   Only intended shot components visible at each sampled frame.

Sample first/last frames, entrance/exit and transition boundaries, and
keyframes; inspect before, during, and after visibility changes. Review a
small sample set before a full-range render; at section boundaries,
distinguish intentional pauses from accidental gaps.

A shot should not pass blockout merely because every component is present; it
must communicate clearly as a timed visual sequence.
