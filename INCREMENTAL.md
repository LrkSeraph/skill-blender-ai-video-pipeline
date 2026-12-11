# Incremental Update System

Version: 1.0.3

Depends on: `SKILL.md` (approval and workflow).
Required for: rerun and invalidation decisions; manifest maintenance.

Normative detail for manifest provenance, dependency tracking,
invalidation, and revisions (`SKILL.md` §6). This file owns the
invalidation table and revision policy.

---

## 6. Incremental Update System

Incremental execution is required: a change invalidates only dependent artifacts.

### 6.1 Manifest

`manifest.json` records artifact provenance and dependencies.

Schema: `schemas/manifest.schema.json` (canonical field structure and example).

Record configuration hashes and tool versions alongside content hashes.

`status` is validator-derived from hashes, inputs, config, and validation result; never hand-edited, and a parallel `fixed_status`, maintained count, or prose total is forbidden. The check command recomputes status and counts and exits non-zero when anything is missing, stale, or invalid.

Human-readable counts and tables render from the manifest or registries, never copied by hand.

Visual artifacts record their source `layout_revision`; a revision differing from the current approved revision is stale even with an unchanged hash. AI outputs also record hashes of every input control map and reference asset.

Reusable only if input hashes and configuration are unchanged, the tool version is compatible, and the file exists and passes validation.

`manifest.json` has one writer at a time. In a shared or multi-agent workspace, serialize the final build/validate write and never let a failing validation overwrite a newer manifest; a validator that writes `status: invalid` on failure is not a safe concurrent writer (`OPERATIONS-MISC.md` §2).

### 6.2 Dependency graph

`assets -> inventory -> plan -> review -> storyboard` produces
`planning/script.md`, the script record in `planning/approval.json`, and
`planning/storyboard.md`, then branches into three paths:
`design -> build -> blockout -> render -> generate (conditional) -> encode`,
`audio -> narration_timing`, and `captions.json -> generate_ass.py ->
captions.ass`. `design` and `build` read `storyboard.md` directly for shot
order and timing. `encode`, audio timing, and captions converge at `compose`;
`verify` follows. A pure Blender shot may not require AI generation.

### 6.3 Invalidation rules

| Changed input | Stages to rerun |
|---|---|
| Source asset content | Inventory + downstream |
| Asset description/classification | Planning stages using it |
| Script text (`planning/script.md`) | Review, storyboard, design, audio/TTS, downstream |
| Script factual corrections (`planning/script.md`) | Review + downstream |
| Storyboard visual/camera/motion text (`planning/storyboard.md`) | Design, build, blockout, render, generate (if used), encode, compose |
| Storyboard timing/ordering (`planning/storyboard.md`) | Shot production, audio timing, subtitles, encode, composition |
| Review findings in `planning/approval.json` | No media invalidation; append a new record under `approvals[]`; never edit or replace an existing record |
| Shot visual design | Build, blockout, render, generate (if used), encode, compose |
| 2D layout or z-order | 2D layout validation, affected build/render or overlay, compose |
| 2D animation timing | 2D animation/render or overlay, compose |
| Layout revision change | Design validation, prior visual approvals, keyframes/tests, build, blockout, render, compose |
| Graphic asset source/style change | Pre-render, validation, affected shot graphics and renders |
| Graphic asset bounds/layers change | Asset validation, collision checks, affected renders, compose, visual QA |
| Graphic registry/source hash change | Revalidate registry; rerender affected exports; rebuild shots binding changed assets |
| Blender scene parameters | Build + downstream visual |
| Blender render settings | Render + downstream visual |
| AI prompt/parameters | Generate + downstream visual |
| AI model version | Generate + downstream, per policy |
| Subtitle text/style/fonts | Generate ASS + compose |
| Subtitle timing | Generate ASS, sync checks, compose |
| Narration text | Review, TTS, timing, mix, compose |
| TTS model/voice | TTS, timing, mix, compose |
| TTS output duration | Reconciliation + timing-dependent stages |
| Music/SFX | Audio mix + compose |
| Encoding settings | Encode or compose |
| Delivery profile/resolution | Revalidate layout/subtitle scale, keyframes, renders, samples, encodes, composition |
| Project frame rate | Revalidate storyboard timecodes, captions, and all frame-dependent stages |

A subtitle-only change must not trigger Blender rendering or AI generation; an audio-only change must not trigger visual rendering. One shot's change must not invalidate unrelated shots unless a dependency actually changed.

### 6.4 Revision policy

Never overwrite the only copy of a previous valid output; keep prior revisions until authorized. Record why a revision was created and which upstream artifacts changed. Promote candidates only after validation or review. Reuse valid selected AI outputs instead of regenerating. Keep control maps versioned with their rendered frames and preserve the exact hashes used per generation request.

---
