# Data Contracts

Version: 1.0.4

Depends on: `SKILL.md` (workflow); `PLANNING-MARKDOWN.md` (script/storyboard pointers).
Required for: `design`, `build`, `audio`, `compose`; authoring or validating a JSON contract.

Normative detail for the JSON contracts indexed by `SKILL.md` §5. The
script and storyboard are Markdown; their contract is
`PLANNING-MARKDOWN.md`. This file owns the JSON contracts §5.1, §5.2, and
§5.5–§5.9; §5.3 and §5.4 are pointers to the Markdown contract.

---

## 5. Data Contracts

JSON remains the machine contract for structural and timing-dense artifacts: project configuration, assets, shot design and graphics, the graphic registry, captions, narration timing, approval, and the manifest. Every JSON document includes a `schema_version`; schema changes must be versioned deliberately. Canonical contracts live in `schemas/`; load the relevant schema when authoring or validating.

The script and storyboard are Markdown artifacts (`planning/script.md`, `planning/storyboard.md`): the authored source and the review document, with no JSON copy and no schema. `PLANNING-MARKDOWN.md` owns their required constructs, tolerated extras, language rule, and review checks. Later stages read them directly.

### 5.1 project.json

Global project configuration.

Schema: `schemas/project.schema.json` (canonical field structure and example).

The target frame rate is rational to avoid floating-point ambiguity.

`delivery_profiles` is optional when only the master resolution exists; if present, `master` must match `target.resolution`, and every derived-deliverable stage selects a named profile and reads its resolution — never hardcode a second resolution.

Canvas-tied style dimensions (subtitle size, outline, margins, safe areas) scale from master to active by `active_height / master_height` unless declared; revalidate at least one rendered keyframe at the active resolution, since nominal scaling is not proof of legibility.

`piper` is a recommended TTS default, not mandatory; others register via the TTS adapter.

### 5.2 assets.json

Source and generated asset metadata.

Schema: `schemas/assets.schema.json` (canonical field structure and example).

Optional metadata must be omitted or `null` when unavailable; never invent metadata.

### 5.3 script.md

The semantic narrative, section plan, narration, and fact claims. This is an authored Markdown artifact and the review document; there is no JSON projection.

Contract: `PLANNING-MARKDOWN.md` §5.

- `language` is required and names the language of all prose, review, TTS, and subtitles.
- Section and narration IDs are stable and unique across the project.
- The outline tables carry the per-section duration estimate, purpose, and assets.
- Per-narration duration estimates are not authored; the section duration is the planning estimate and measured duration comes from `narration_timing.json`.
- Facts carry `confirmed`, `assumption`, or `needs_verification`, with a source where one exists.
- No render paths, camera coordinates, prompts, subtitle text, or other implementation details.
- Review results live in `approval.json`, not in this file.

### 5.4 storyboard.md

The global video timeline and shot sequence. This is an authored Markdown artifact; there is no `shots.json`.

Contract: `PLANNING-MARKDOWN.md` §6.

- `language` is required when no `script.md` is available; when declared it must match, and when omitted it inherits the script's declared language.
- One `###` block per shot carries the shot ID, start, duration, and production mode.
- `Captions` lists `captions.json` event IDs and does not define timing; text, style, and range belong to the event.
- `production_mode` is routing; implementation detail lives in `shot_design.json`.
- The storyboard's machine-read labels carry semantic intent only: no coordinates, lighting, prompts, or subtitle text; implementation detail lives in `shot_design.json` and subtitle text in `captions.json`.

#### Timeline and frame rate

Intervals are left-closed, right-open; the timeline starts at frame `0` and is contiguous. Timecodes are read at `project.json.target.fps`; the storyboard does not declare a frame rate. The interval convention and timecode rules are owned by `PLANNING-MARKDOWN.md` §4.5 and §6.6. Frame rate is authoritative: changing it invalidates frame-based timing and affected media.

### 5.5 shot_design.json

Production implementation per shot.

Schema: `schemas/shot_design.schema.json` (canonical field structure and example).

Fields irrelevant to a mode may be omitted; `production_mode` must match the storyboard.

### 5.6 shot_graphics.json

Per-shot 2D composition and component animation; required only for shots with designed 2D graphics or on-screen text.

Machine-readable truth for layout geometry, component identity, hierarchy, and animation — not subtitle content/timing, which stay in `captions.json`.

Schema: `schemas/shot_graphics.schema.json` (canonical field structure and example).

Contract rules:

- `layout_revision` identifies the approved state; it changes with layout, typography, selection geometry, timing contract, or delivery profile and invalidates downstream media/approvals.
- `time_base` is mandatory: `shot_relative` offsets `start_frame`/`end_frame` from the shot start (first frame `0`); `project_absolute` only for documented cross-shot effects.
- `fit_policy`: `anchor_first` keeps the first beat and spreads slack; `preserve_holds` protects declared holds; `manual` needs an explicit interval table.
- Lead-ins must be explicit, never produced by multiplying intervals by a duration ratio.
- `bounds` is `[x, y, width, height]` normalized from top-left, within the canvas unless an explicitly defined off-screen animation state is renderer-supported.
- `region_id` is optional for canvas-positioned components; `z_index` is layer order, not temporal sequencing.
- Intervals use `[start_frame, end_frame)` and stay within the shot unless a transition spans shots.
- `depends_on` lists components that must be visible/stateful before entry; define richer conditions explicitly, never infer from array order.
- Stable IDs enable revisions and invalidation; text uses semantic references and must not duplicate narration/subtitles.
- A subtitle-reserved region is a layout constraint, not a subtitle definition.
- Omit the shot entry when no designed 2D elements exist.

### 5.7 graphic_assets.json

Shared visual system and registry for pre-rendered 2D assets; `shot_graphics.json` references them by `asset_id` instead of duplicating paths/styles.

The registry is the sole lookup for scene builders; every asset needs a stable `asset_id`; filename-only references are invalid.

Schema: `schemas/graphic_assets.schema.json` (canonical field structure and example).

The manifest must define: a project-wide style profile (fonts, semantic roles/sizes, palette tokens, stroke widths, line styles, corner radii, spacing scale); per asset stable ID, editable source, rendered path, format, pixel dimensions, alpha, color space, style profile ID, content bounds; intended canvas bounds and named internal regions/sub-elements (each with its own bounds, ID, and semantic role); atomic vs layered with stable layer IDs and stacking order; provenance (`source_hash`, rendered `sha256`; missing hashes are an explicit exception); `atomic` (single indivisible unit or not), `layer_set_id` (shared-artboard group, where applicable), `target_bounds` (intended display region); `effective_font_px` (or equivalent measured text-size metadata) for baked text, measured at the declared reference output size; per element ID, role, bounds, style tokens, overlap declarations.

Prefer SVG for diagrams and transparent PNG for raster, with editable deterministic sources. Generate math/technical geometry, labels, equations, and plots from structured data or deterministic renderers (SVG, Matplotlib, LaTeX); never rely on image models for exact equations, labels, axes, or geometry.

Asset components set `type: image_asset` (or renderer equivalent) and reference `asset_id` while defining placement, scale/crop, `z_index`, animation, and `depends_on`; export separate layers for independent motion rather than animating flattened pixels.

All assets share one style profile unless a change is declared. Validation checks dimensions/alpha, font/palette tokens, declared internal bounds, minimum spacing, accidental overlaps, clipping, and profile consistency. Raster assets need machine-readable layout metadata; intentional overlaps are declared and justified.

Layered illustrations share one artboard and coordinate system; never trim/resize in ways that change registration. Declare cross-layer overlap so the validator distinguishes intentional layering from duplication/collision. After content, layout, typography, palette, or generator changes, regenerate affected exports and rerun validation; never update the registry alone while stale files remain.

### 5.8 captions.json

Subtitle content, timing, and appearance — the single source of truth for subtitle generation.

Schema: `schemas/captions.schema.json` (canonical field structure and example).

`captions.json.fps` must equal `project.json.target.fps`; a mismatch is rejected. Timing is in frames; the ASS generator converts it.

`timing_status` is `estimated` or `measured`; measured events reference at least one `narration_id`, derive from measured timing rather than script estimates, and rebuilding after TTS must not preserve stale estimates. `timing_source` records the measured input. `narration_ids` are required when measured, optional when estimated, and serve sync checks without replacing timing.

Design coordinates default to 1920x1080. The generator sets `PlayResX`/`PlayResY` from configured resolution with consistent style scaling. For non-master profiles, scale font size, outline, shadow, and vertical margins by `active_height / master_height` unless declared, recompute PlayRes, render a representative frame, and measure the glyph box and bottom margin; a 1080p style in a 720p build is a defect even if structurally valid.

Colors use `&HAABBGGRR`, not CSS/RGBA; alpha is inverse transparency (`00` opaque, `FF` transparent). Subtitle text is plain by default; override tags come only from a validated effect schema, never from untrusted text.

### 5.9 narration_timing.json

Actual generated narration timing.

Schema: `schemas/narration_timing.schema.json` (canonical field structure and example).

`narration_id` is globally unique; a section split across shots gives each unit its own ID, never reused across files or shots. `shot_id` must resolve to a shot declaring the narration. `duration_ms` is measured, not copied from estimates. `start_frame`/`end_frame` are the approved assignment after reconciliation.

If audio does not fit the plan, `reconciliation.status` must not be `approved` until resolved.

---
