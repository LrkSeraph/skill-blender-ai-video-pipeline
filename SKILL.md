---
description: A reproducible and incremental AI-assisted video production
  pipeline using Blender for deterministic scene control, optional AI
  video generation, and FFmpeg with ASS subtitles for media processing
  and composition. Companion references are routed by INDEX.md.
name: blender-ai-video-pipeline
version: 1.0.1
---

# Blender AI Video Pipeline

## 1. Overview

Structured workflow for AI-assisted video: deterministic spatial control, reproducible scene construction, incremental updates.

Principles: semantic flexibility (scripts, storyboards, shots revise independently); deterministic spatial control (Blender owns geometry, cameras, motion); reproducible rendering (configs, versions, settings recorded); decoupled media (visuals, audio, subtitles, composition separate); incremental updates (only affected stages and dependents invalidate).

Not every shot needs AI video: choose the production method per visual goal. This is a framework, not a mandate to use every tool — Blender when spatial control, 3D structure, layered 2D composition, or procedural animation helps; otherwise existing footage, locally rendered graphics, AI media, or direct FFmpeg composition. Use the simplest path meeting visual and timing requirements.

Truths: semantic (intent), design (visible/where/when), source (editable sources/data), build (versioned scenes/generated media), delivery (validated encoded output). A derived artifact must never silently become authoritative for its own inputs; each needs an owner, stable identity, provenance, and validation status.

---

## 2. Architecture

### 2.1 Semantic Planning Layer

Owns intent: assets, references, script and review, sections and shots, visual objectives. Tools: LLM, Python.

### 2.2 Scene Control Layer

Owns deterministic scenes: geometry, cameras, lighting, animation, previews, final frames, control maps (depth, normal, segmentation). Tool: Blender.

Builders must be configuration-driven and idempotent — unchanged reruns yield identical structure with no duplicate objects, collections, materials, or image datablocks — and generated content must be distinguishable from user-authored content via ownership metadata.

### 2.3 Visual Generation Layer

Owns model-driven appearance/motion: image-to-video, first/last-frame conditioning, transformation, local regeneration, candidate selection. Integration: AI Video Adapter.

AI output is less deterministic than Blender: retain versioned assets and never assume a seed reproduces them. Optional: `blender`, `ffmpeg`, `footage` shots need no AI generation.

### 2.4 Media Processing and Composition Layer

Owns final output: encoding, concatenation, ASS, subtitle burn/mux, audio mixing, filters. Tools: FFmpeg, FFprobe, libass, TTS.

FFmpeg is the sole composition engine; ASS is the subtitle source rendered by libass.

### 2.5 Quality and Delivery Layer

Owns validation and delivery: structure, frame ranges, encoding specs, quality/continuity, sync, QA records, versioned deliverables. Tools: Python, FFprobe, FFmpeg, human review.

---

### 2.6 Configuration and derived truth

`project.json` is the sole authority for output-affecting configuration (fps, resolution, duration, codecs, audio format, delivery profiles). No stage may hardcode a numeric output spec such as `1920`, `1080`, `30`, or a subtitle size derived from one; derive dependents at runtime.

Human-authored status fields are forbidden where a validator can derive them: manifest validity, counts, and documentation totals must come from artifacts; a hand-copied derived value is not truth.

A design freeze is a first-class artifact: approved 2D layout, timing model, and target-resolution keyframes bind to a `layout_revision`; any input change creates a revision invalidating downstream renders and approvals.

With multiple delivery profiles, name and record the profile; subtitle sizes, margins, safe areas, samples, and keyframe reviews must use its actual resolution, not undocumented reference scaling.

A worker, compositor, or stage must not silently override a value saved in an authoritative artifact — for example render color-management/exposure saved in the `.blend`, or a resolution/fps resolved from `project.json`. When a stage must set an effective value, record the effective value and its source in that stage's report; an override that makes a saved setting ineffective is a defect, not a convenience. Render-worker specifics are in `3D-SCENE-GUIDELINES.md` §3.

---

## 3. Workflow

13 stages:

| Stage | Required | Description |
|---|---|---|
| `inventory` | Yes | Enumerate and analyze source assets |
| `plan` | Yes | Generate the narrative plan |
| `review` | Yes | Review and approve the script |
| `storyboard` | Yes | Define the global shot timeline |
| `design` | Yes | Define shot-level production strategies |
| `build` | Conditional | Construct Blender scenes |
| `blockout` | Conditional | Preview and validate scene composition |
| `render` | Conditional | Render Blender frames and control maps |
| `generate` | Optional | Execute AI video generation |
| `encode` | Yes | Normalize and encode shot videos |
| `audio` | Yes | Generate and prepare audio |
| `compose` | Yes | Produce the final audiovisual output |
| `verify` | Yes | Validate the deliverable |

### 3.1 Execution model

Stages execute per dependencies, not listed order; the workflow is a DAG.

`encode` and `audio` are independent and may run in parallel; `generate` is optional and applies only to `ai_video`/`blender_ai` shots; `build`, `blockout`, `render` apply only when the production mode requires them; `compose` converges visual, audio, and subtitle branches; `verify` runs after composition. A stage must not start until its inputs are valid.

``` text
blender:    build -> blockout -> render -> encode
ai_video:   generate -> encode
blender_ai: build -> blockout -> render -> generate -> encode
footage:    inventory -> encode
ffmpeg:     prepare inputs -> encode
```

The execution plan derives from `shot_design.json`.

### 3.2 Stage: inventory

Index source materials. In: user assets, references, project brief, style references.

Tasks: enumerate files under the input directory; detect types and media metadata; compute SHA-256 hashes; extract dimensions, duration, frame rate, audio properties; generate descriptions and tags; flag duplicate/unusable assets; record usage restrictions.

Out: `planning/assets.json`; `input/assets_index.json`.

Gate: all relevant assets indexed; unreadable/unsupported assets reported; important assets described sufficiently for planning.

### 3.3 Stage: plan

Initial narrative plan. In: `project.json`, `planning/assets.json`, project brief, style guide.

Tasks: central message; audience and narrative approach; narration; sections; duration estimates; associate source assets; record claims needing verification.

Out: `planning/script.json`. The script is semantic only — no Blender-specific implementation details.

### 3.4 Stage: review

Review the script before storyboarding.

Dimensions: factual accuracy, logical consistency, narrative coherence, redundancy, readability/language quality, audience suitability, estimated duration, brief consistency.

Tasks: review each section; identify unsupported claims and logical gaps; check narration duration; propose revisions; produce the reviewed version.

Out: `planning/script_review.json`; updated `planning/script.json`. Distinguish verified facts, assumptions, and claims needing external verification.

Gate: critical factual/logical issues resolved before storyboarding.

### 3.5 Stage: storyboard

Visual timeline from the approved script. In: `planning/script.json`, `planning/assets.json`, `project.json`.

Tasks: sections into shots; unique shot IDs; duration and timeline position; narration segments per shot; subtitle event references; continuity and transitions; total timeline matches target duration.

Out: `planning/shots.json`; `planning/captions.json` if subtitles are generated here.

Requirements: clear narrative purpose per shot; boundaries aligned with narration/visual rhythm; consecutive shots maintain reasonable visual continuity; explicit transitions; no unexplained gaps or overlaps; no visual implementation descriptions in `shots.json`; exactly one authoritative source for subtitle timing and text.

### 3.6 Stage: design

The design stage must define 2D screen composition whenever a shot has titles, labels, diagrams, charts, cards, callouts, or other graphics, using `planning/shot_graphics.json` for layout/animation and `2D-TEXT-SCENE-GUIDELINES.md` for composition rules.

In: `planning/shots.json`, `planning/assets.json`, style guide. Tasks: per-shot visual goal; production method; composition and subject relations; camera; motion; AI generation and control maps; 2D regions, components, subtitle-safe areas, layer order, entrance/exit animation; pre-render complex diagrams as transparent assets; validate typography, palette, spacing, bounds, and internal overlap per pre-rendered asset under a shared style profile; record output specs.

Out: `planning/shot_design.json`; `planning/shot_graphics.json` when any shot has designed 2D graphics or on-screen text; `planning/graphic_assets.json` whenever pre-rendered 2D assets are used, also when a shared style profile spans generated graphics.

Pre-rendered assets: the registry is a required build contract. Builders resolve graphics via `asset_id`, never by filename or directory scan. The registry identifies the rendered file, source, style profile, dimensions, alpha/color space, content bounds, and provenance; its validation report tied to the current registry hash must pass before scene construction.

Every shot must explicitly select a `production_mode`:

| Mode | Use case |
|---|---|
| `blender` | Deterministic 3D scenes, product animation, geometric motion |
| `ai_video` | Generation primarily driven by an AI video model |
| `blender_ai` | Blender scenes or control maps plus AI generation |
| `footage` | Existing footage, editing, post-processing |
| `ffmpeg` | Filters, compositing, transitions, FFmpeg graphics |

Do not route every shot through AI video by default.

ASS handles subtitles and restrained text effects, not complex 2D motion graphics, and not every graphic must be built in Blender. For complex static illustrations (diagrams, plots, annotated expressions), prefer pre-rendered SVG or transparent PNG, then place/scale/crop/reveal/animate them as layers in Blender or FFmpeg. Use Blender geometry when parts need 3D manipulation or procedural animation; separate layers when only parts move. Keep subtitles separate from designed text; never substitute subtitle events for titles, labels, diagrams, or data graphics.

#### 2D composition and text-scene design

The design output must describe: a reference canvas matching resolution and aspect; regions and purpose; component bounds, alignment, size, hierarchy, z-order; text or semantic-source reference, typography role, max line count; static vs animated vs footage/3D elements; entrance, emphasis, hold, exit intervals in project frames; entrance dependencies; collision constraints protecting subtitles and subjects; pre-rendered asset references (source, transparency, bounds, layer role, atomic or split); a shared style profile (fonts, semantic sizes, palette tokens, stroke widths, corner radii, spacing scale, export rules). No local styles without explicit exception.

Bounds use normalized coordinates (`0.0`–`1.0`); timing uses rational FPS and left-closed, right-open intervals. Rules live in `2D-TEXT-SCENE-GUIDELINES.md`; per-shot data must not duplicate subtitle text or timing.

#### Design freeze and layout revision

A shot's 2D design is not approved merely because `shot_graphics.json` validates. Before full rendering, produce target-resolution keyframes or a short sample exercising the full layout, entrance, emphasis, and exit states; the user approves that state.

Record `layout_revision` bound to the shot_graphics content hash, style profile hash, and delivery profile; approvals cite the revision, not just the shot ID.

Any change to bounds, z-order, text or typography, bracket/operator arrangement, selection geometry, timing contract, or delivery profile creates a new `layout_revision` and makes referencing renders and approvals stale and unpromotable. Iterate on target-resolution stills or a short range, never the full shot; blockout must not accept a low-res proxy as proof of typography, spacing, or selection-state contrast. Matrix and equation layouts: use the frozen pattern in `SCENARIO-PLAYBOOKS.md` §1 unless a deliberate exception is recorded.

Design-freeze acceptance is measured, not asserted. Record the measured fields and their definitions for every target-resolution keyframe — background hex, per-channel clip percentages in the raw render and in the final composite, ink/paper contrast, title-to-background clearance, card content centering, rendered caption box, and glyph coverage — using the single metric dictionary in `SCENARIO-PLAYBOOKS.md` §9. A phrase such as "centred", "no clipping", or "clear gap" is not evidence, and a value quoted on a review page must come from the current report (`report.generated_at`).

When a frame combines 3D geometry with designed text, decide and record whether the text is composited in 2D after rendering or baked into the 3D scene; that choice is part of the `layout_revision` and cannot be changed silently after approval (`3D-SCENE-GUIDELINES.md` §6 for projection registration).

#### Timing contract and fit policy

Intervals must state a time base. Default `shot_relative`: `start_frame` offsets from the shot start, first visible frame `0`; global artifacts (`captions.json`, `shots.json`, `narration_timing.json`) stay absolute.

When fitting choreography to a different duration, never multiply timestamps by `target_duration / designed_duration`; anchor the first beat, preserve declared minimum holds, distribute slack across gaps, record `fit_policy` (`anchor_first`, `preserve_holds`, `manual`), and report the resulting intervals. Check fitted intervals against narration and the next shot boundary; an unexplained invisible interval longer than the approved lead-in is a blockout failure.

### 3.7 Stage: build

Construct Blender scenes. In: `planning/shot_design.json`, `planning/shots.json`, source assets.

Tasks: generate/update scene config; with pre-rendered graphics, render changed sources, update the registry, and run the graphics validator before scene construction; build with tested builder scripts; configure objects, materials, lighting, cameras, animation, frame ranges; save `.blend`; validate settings and dependencies.

Out: `scenes/*.blend`; `scripts/build_shot_*.py`.

Implementation: prefer structured scene configuration over large LLM-generated Python; use tested Blender Builder scripts; keep parameters separate from builder code; avoid machine-specific absolute paths; record Blender version and render settings.

#### Scene build integrity

- Resolve images to canonical absolute paths before loading; never reuse an image datablock by basename, and treat a differing resolved path as a conflict.
- Use explicit builder-returned references; never name-only lookups.
- Tag generated collections/objects with ownership metadata (project, shot, builder, role).
- Rebuild only builder-owned content: remove collection trees recursively, unlink objects, clean unused generated datablocks where safe, never delete unowned or user-authored content.
- Keep builds idempotent: unchanged reruns create no suffixed duplicates, duplicate objects, or stale animation targets.
- A pre-rendered layer's visibility component is timing/binding only; it must not create native geometry for the same content — one representation per element unless an intentional overlay is declared.
- Camera-relative orientation is part of the build contract: a panel, card, slab, or grid intended to face the camera must have its world normal pointing at the camera, not a default +Z. Verify the intended normal and the projected component structure before lighting or acceptance rendering (`3D-SCENE-GUIDELINES.md` §1).
- Validate that every `image_asset` resolves to exactly one registry entry whose path matches the loaded image.
- Scope environment variables to the launched tool via allowlist or tool-specific prefixes; no GUI/MCP/build-session leakage into render subprocesses.
- Scripts must implement documented behavior: clear input/output contracts, a non-destructive dry-run where practical, and a structured report.

### 3.8 Stage: blockout

Validate composition and motion before expensive rendering or AI generation.

Tasks: low-res previews; camera framing; subject positions/proportions; animation timing; transitions and continuity; whether the shot conveys its intended meaning.

Out: `previews/<shot_id>/`; blockout review report.

Gate:

- Significant composition or motion problems fixed before final rendering.
- Inspect representative keyframes and temporal boundaries (first/last frame, animation entrance/exit, transitions, section boundaries, frames before/during/after visibility changes).
- Only intended content visible at each sampled time; no stale collection, previous shot, or unrelated layer.
- No duplicate representations (native object plus pre-rendered layer), missing components, wrong layer order, or wrong asset bindings.
- Edge padding, spacing, subtitle clearance, clipping, and unintended empty intervals checked; intentional empties reviewed as pacing.
- Approved target-resolution keyframes match the current `layout_revision`; a low-res proxy cannot approve typography, selection-state contrast, or subtitle clearance.
- Sample uses the same delivery profile, caption style scale, and frame-numbering convention as the full render.
- First visible component appears at the intended cut offset; reject samples whose lead-in came from proportional scaling.
- Validate a small representative sample; a successful sample gate is required before full-range rendering.
- The first blockout review includes a sample that starts at the film head and covers the opening and
  title beat. When only a mid-film segment is ready, label it with shot IDs and timeline range and
  never present it as "the sample" (`SCENARIO-PLAYBOOKS.md` §10.3). A motion-only low-resolution proxy
  is allowed under §10.2 but never replaces the target-resolution keyframe review.

### 3.9 Stage: render

Deterministic Blender outputs and AI control materials.

Tasks: render Blender-controlled shots; export RGB/alpha where required; depth where supported; normal and segmentation maps where required; other model-specific materials; validate frame count and resolution.

Out: `frames/<shot_id>/<revision>/`; `controls/<shot_id>/<revision>/`.

#### Render host preflight

Bridge/GUI session alive and executing commands; output directory writable with space for expected frames; Blender version and engine match recorded config. Device visibility and launch path are render-child evidence: record them after the child starts per `BLENDER-MCP-BRIDGE.md` §7.4/§7.6; this preflight is not GPU proof.

If the bridge is unavailable, stop and report the exact prerequisite; never launch an unrelated background Blender process assuming the same GPU/device namespace.

Record host, device, Blender version, and launch path in the render report. Control maps and frames from the same configuration share revision identity; never overwrite previous control-map revisions.

For 3D/EEVEE renders, device proof is render-child evidence, not a host preflight check: after the child starts, record the device name and backend, `nvidia-smi` output captured from inside the render process, per-frame render seconds, and the effective color-management/exposure values the worker actually used. Bridge mechanics, preflight, clients, and the GUI-child recipe belong to `BLENDER-MCP-BRIDGE.md` §4 and §7; the pipeline-side requirements are in `3D-SCENE-GUIDELINES.md` §4–§5.

### 3.10 Stage: generate

AI video generation; applies only to `ai_video` and `blender_ai` shots.

Tasks: read generation config; prepare inputs and control materials; submit; poll to completion/failure; download candidates; validate duration, resolution, encoding; evaluate quality; select and record the approved result.

Out: `generated/<shot_id>/candidates/`; `generated/<shot_id>/selected/`.

#### AI Video Adapter

All providers behind one interface with `submit`, `poll`, `download`, `cancel`.

Record per request: provider; model/version; generation mode; prompt and negative prompt if supported; seed if supported; input and control asset hashes; model parameters; provider task ID; submission time; output paths; status.

#### Failure and quality fallback

When every candidate fails validation or visual QA: promote nothing to `selected`; check for a valid Blender-only fallback; use the approved Blender render if one exists; otherwise allow bounded regenerations after reviewing prompt, source images, and control maps; if still failing, mark the shot blocked and request design or blockout review.

Record in `manifest.json`: original mode; failed attempt IDs; failure reason; selected fallback artifact; human approval status if applicable.

A `blender_ai` to `blender` fallback must trigger review of the visual objective and production design and must not silently change the intended result.

A seed does not guarantee identical output across model/provider/server changes; the generated file is authoritative.

### 3.11 Stage: encode

Convert rendered/generated outputs into standardized videos. In: Blender renders, AI videos, existing footage.

Tasks: normalize frame rate, resolution, pixel format, codec/container, audio streams; validate duration and frame count.

Out: `video/shots/<shot_id>.mp4`. Recommended baseline: MP4, H.264, `yuv420p`, project frame rate and resolution; exact parameters configurable in `project.json`.

#### Frame sequence contract

Discovery and encoding sort by numeric index, never lexicographic filename — `frame_10000.png` sorts before `frame_1000.png` in string order, and projects routinely exceed 9,999 frames.

The encoder parses numeric suffixes; rejects duplicate indices and mixed padding; verifies the exact `[start, end)` range with no out-of-range frame; reports first missing and first unexpected index; uses numeric sort for concat lists and sequences. A successful encode reports frame count and duration from the actual sequence, not an assumed range.

#### Sample and preview derivation

A shortened deliverable is a new timeline interval, not a stream copy. Derive it with an explicit `[sample_start, sample_end)` range, re-encode the exact frame count, and generate sample-scoped audio/ASS inputs.

Do not stream-copy trim when keyframes can move the first retained frame or the count must be exact; verify frame count, duration, first/last frame, and subtitle range. A sample reusing full-project timed streams is a verification failure.

Stream-copy concatenation requires compatible codec parameters, time bases, dimensions, and stream properties; otherwise re-encode to a common specification.

Before composition, FFprobe every video/audio/subtitle stream; compare stream duration, container duration, frame count, time base, and expected range; report streams beyond the intended range; short samples use sample-scoped inputs. Container duration is not proof of alignment.

### 3.12 Stage: audio

Audio generation and preparation, independent of visual rendering. Components: narration, music, sound effects, ambient.

Tasks: narration from approved segments; record TTS provider/model/voice/settings; record actual duration and output metadata per segment; align to the timeline; music; SFX; loudness normalization; mix and validate; final mix and timing metadata.

Out: `audio/narration/`, `audio/music/`, `audio/sfx/`, `audio/mix/final_mix.wav`, `audio/narration_timing.json`.

#### Narration allocation units

A unit is a semantic sentence or breath group, not a section or shot. Before synthesis: globally unique `narration_id`, exactly one shot per unit; sections spanning shots split into per-shot units before TTS, never reusing one section-level clip; the allocation table records text, shot, planned range, ordering.

After synthesis: every narrated shot has at least one measured segment; every segment resolves to exactly one shot; no unexplained silence exceeds the approved pause budget. A silent shot from mismatched allocation is a failure, not a mixing choice.

Entries include `narration_id`, `shot_id`, `audio_path`, `duration_ms`, `start_frame`, `end_frame`, `timing_source`, `alignment_status`.

#### TTS timing policy

Script estimates are planning estimates, not audio durations. Before TTS, narration-derived caption/visual timing is marked estimated/pending (e.g. `pending_tts`), never measured; after TTS, measure audio and reconcile narration, shot, caption, and animation intervals, promoting to `measured` only from actual audio or alignment metadata.

Then measure each segment, compare to the estimate, update metadata, check fit, and reconcile on misfit. Reconciliation may adjust pauses, shot boundaries, time allocation, narration text, or the storyboard.

Never stretch or truncate narration to fit the estimate; if total narration exceeds the target, request a script/storyboard revision before composition. Actual TTS duration inputs reconciliation and must not silently overwrite storyboard decisions. For word/phrase alignment use a supported tool or provider metadata; a waveform alone cannot identify spoken text.

#### Audio requirements

Narration timing matches the approved timeline; music never obscures narration; transitions avoid abrupt cuts; audio duration aligns with video; mixing avoids clipping. Use loudness normalization and/or limiting rather than assuming volume reduction suffices.

### 3.13 Stage: compose

Final video via FFmpeg. In: `video/shots/*.mp4`, `audio/mix/final_mix.wav`, `planning/captions.json`, project config.

Tasks: validate the shot sequence; concatenate/transition; generate ASS; burn or mux subtitles; combine video and audio; final encoding; FFprobe validation.

Out: `video/final/final.mp4`; `composition/captions/captions.ass`.

#### Subtitle workflow

`captions.json` is the single source of truth for content, timing, and style. The generator reads it and the declared frame rate; validates event ranges and style references; converts frames to ASS timestamps; escapes text; emits headers/styles/events; validates the file.

ASS uses centisecond precision (`h:mm:ss.cc`): compute timestamps from frames, never decimal seconds; arbitrary frame boundaries cannot always be exact at high or non-integer rates. Rounding: convert each boundary via rational fps, round to the nearest centisecond independently per start/end, record the policy in the generation report, and report conversions moving a boundary beyond the configured tolerance. At 24 FPS a frame is ~41.67 ms; if exact frame-level timing is mandatory, constrain frame rates or use frame-based rendering.

#### ASS safety and correctness

- Escape user text so it is never interpreted as override tags (braces included); use the proper ASS line-break form.
- Validate style names and references; never use reserved `Default`/`default`; every event references an existing project style.
- Generate sample-scoped ASS by filtering the sample interval, with no out-of-range events.
- Keep `fontsdir` to actual font files only; bundle or configure fonts where licensing permits and verify libass support.
- Ensure each ASS style's `font_name` exactly matches the font's internal family name.
- Render a test frame/short sample and inspect the real text box, glyph size, baseline, and bottom margin — keeping subtitles clear of designed borders and composition boundaries, not merely inside the frame — rather than trusting nominal values.

ASS does styling, positioning, movement, fades, transforms, and karaoke — not general-purpose graphics or compositing.

#### FFmpeg subtitle rendering

``` bash
ffmpeg -i input.mp4 \
  -vf "ass=composition/captions/captions.ass:fontsdir=composition/config/fonts" \
  -an \
  -c:v libx264 -crf 18 -preset medium \
  -pix_fmt yuv420p \
  output.mp4
```

`-an` disables audio because the input may be a silent Blender render; preserve audio explicitly when present, and never use `-c:a copy` when no input audio exists. The `ass` filter needs libass and an available fonts directory with only supported fonts; use a sample-only ASS file for samples, since a full-project one can extend container duration. Escape special-character paths for filter syntax.

#### Audio and video composition

``` bash
ffmpeg \
  -i input.mp4 \
  -i audio/narration.wav \
  -i audio/music.wav \
  -filter_complex "
    [0:v]ass=composition/captions/captions.ass:fontsdir=composition/config/fonts[v];
    [1:a]volume=1.0[narration];
    [2:a]volume=0.15[music];
    [narration][music]amix=inputs=2:duration=longest:normalize=0,
      alimiter=limit=0.95[a]
  " \
  -map "[v]" \
  -map "[a]" \
  -t 60 \
  -c:v libx264 \
  -crf 18 \
  -pix_fmt yuv420p \
  -c:a aac \
  -b:a 192k \
  output.mp4
```

Illustrative: derive target duration from project configuration, never hardcode it. Handle audio duration explicitly — `amix=duration=longest` can exceed video — via `atrim`, `apad`, `-t`, or `-shortest`.

Mux an ASS track when optional subtitles are required; burned-in subtitles are permanent. Keep intermediate shots free of burned-in subtitles so subtitle revisions need no visual re-encode.

### 3.14 Stage: verify

Four categories.

#### A. File validation

All expected outputs exist; none empty/truncated; hashes and metadata recorded; no stray temporary files.

#### B. Timeline validation

Valid shot ranges; no unintended gaps/overlaps; total duration matches target; narration and subtitle events within the timeline; no unexpected black frames or audio gaps.

#### C. Media validation

FFprobe checks resolution, frame rate, frame count/duration, video codec, pixel format, audio codec, sample rate, channel layout, subtitle streams.

#### D. Visual and audio QA

Black-frame detection; frozen-frame detection where appropriate; audio silence; peak and loudness; subtitle timing/style; 2D layout bounds, safe area, overlap, and layer order where `shot_graphics.json` exists; entrance/exit ordering, animation intervals, subtitle collisions; pre-rendered asset integrity (alpha, dimensions, content bounds, fonts, palette, spacing, overlap, clipping, source/export consistency); asset-to-layout collisions with intentional overlaps whitelisted; shot-boundary checks; subtitle/narration alignment where metadata exists.

Sync: prefer TTS timing or forced alignment; compare subtitle and narration intervals; report differences beyond tolerance; use audio-energy analysis near boundaries only as a supplement, never failing a project solely for low energy. The 50 ms default warning threshold applies when metadata supports that precision and does not guarantee perceptual sync.

Human review: narrative clarity, visual quality, motion artifacts, continuity, subtitle readability, narration sync, music/SFX balance, final experience.

Out: `reports/verify_report.json`. A successful encode is not delivery readiness.

#### Cross-stage integrity checks

With pre-rendered graphics: registry validation exists, passed, and cites current hashes; every `image_asset` resolves to one registered asset with matching canonical path; generated objects/collections carry ownership metadata with no stale or orphaned duplicate in the active scene; timing triggers add no second geometric representation; shared-artboard layers keep registration and z-order; sample and full-project streams stay scoped; ASS styles avoid reserved defaults, fonts resolve, and a rendered sample confirms effective size and safe margins.

Statuses: `passed`, `warning`, `failed`, `not_applicable`; an omitted optional subsystem must not be reported as passed.

---

## 4. Project Structure

Recommended layout:

``` text
project/
├── SKILL.md
├── 2D-TEXT-SCENE-GUIDELINES.md
├── SCENARIO-PLAYBOOKS.md
├── INDEX.md
├── 3D-SCENE-GUIDELINES.md
├── OPERATIONS-MISC.md
├── project.json
├── manifest.json
├── schemas/                    # Canonical JSON contract schemas
│
├── input/
│   ├── assets/
│   ├── references/
│   └── assets_index.json
│
├── graphics/
│   ├── source/                 # Editable SVG or other deterministic sources
│   ├── prerendered/            # Transparent PNG/SVG exports
│   └── previews/               # Contact sheets and validation previews
│
├── planning/
│   ├── assets.json
│   ├── script.json
│   ├── script_review.json
│   ├── shots.json
│   ├── shot_design.json
│   ├── shot_graphics.json
│   ├── graphic_assets.json
│   ├── captions.json
│   └── approval.json           # Sole human-approval record when used
│
├── scenes/
│   └── s001.blend
│
├── scripts/
│   ├── build_shot_*.py
│   ├── generate_ass.py
│   ├── encode_shots.sh
│   ├── compose.sh
│   └── verify.py
│
├── controls/
│   └── s001/
│       └── rev_001/
│           ├── depth/
│           ├── normal/
│           ├── segmentation/
│           ├── pose/
│           └── mask/
│
├── previews/
│   └── s001/
│
├── generated/
│   └── s001/
│       ├── candidates/
│       └── selected/
│
├── frames/
│   └── s001/
│       └── rev_001/
│
├── video/
│   ├── shots/
│   └── final/
│
├── audio/
│   ├── narration/
│   ├── narration_timing.json
│   ├── music/
│   ├── sfx/
│   └── mix/
│
├── composition/
│   ├── captions/
│   │   └── captions.ass
│   └── config/
│       └── fonts/
│
├── reports/
│   ├── inventory_report.json
│   ├── blockout_report.json
│   ├── design_freeze_report.json
│   └── verify_report.json
│
├── retros/                     # Per-agent retrospectives; distilled into the main session
│
└── cache/
```

Paths in project metadata are relative to the project root unless an external path is explicitly required. Outputs are organized by shot and revision; previous revisions must remain available.

The layout above describes the project workspace; the skill documents listed at
the top are the packaged references. The skill package also ships reusable
bridge and render tooling in its own `scripts/` directory; that directory is
not a project artifact directory. Copy or reference it as needed and read
`BLENDER-MCP-BRIDGE.md` §3 and `scripts/README.md`.

`planning/captions.json` is the authoritative subtitle source; `composition/captions/captions.ass` is derived and must never become the source of truth.

---

## 5. Data Contracts

All structured planning data uses JSON. Every JSON document must include a `schema_version` field; schema changes must be versioned deliberately. Canonical contracts live in `schemas/`; load the relevant schema when authoring or validating. The prose states semantic rules; schemas carry field structure and canonical examples.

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

### 5.3 script.json

The semantic narrative.

Schema: `schemas/script.schema.json` (canonical field structure and example).

The script must not contain render paths, camera coordinates, or other implementation details.

### 5.4 script_review.json

Review results.

Schema: `schemas/script_review.schema.json` (canonical field structure and example).

`approved` must not be used while critical issues remain unresolved.

### 5.5 shots.json

The global video timeline and shot sequence.

Schema: `schemas/shots.schema.json` (canonical field structure and example).

Timeline/orchestration only: no scene descriptions, camera coordinates, lighting configs, animation details, AI prompts, subtitle text, or duplicate subtitle timing.

`caption_ids` reference `captions.json` events and do not define timing; text, style, and range belong to the event. `production_mode` is routing; detail lives in `shot_design.json`.

#### Timeline convention

All intervals are left-closed, right-open:

``` text
[start_frame, end_frame)
duration_frames = end_frame - start_frame
```

The timeline starts at frame `0`; at 24 FPS `[0, 144) = 144 frames = 6 seconds`. The first frame is included, the end frame excluded; all shot and caption boundaries follow this.

#### Frame rate consistency

`shots.json.fps` must exactly equal `project.json.target.fps`; mismatches are rejected before downstream stages. Frame rate is authoritative: changing it invalidates frame-based timing and affected media.

### 5.6 shot_design.json

Production implementation per shot.

Schema: `schemas/shot_design.schema.json` (canonical field structure and example).

Fields irrelevant to a mode may be omitted; `production_mode` must match `shots.json`.

### 5.7 shot_graphics.json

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

### 5.8 graphic_assets.json

Shared visual system and registry for pre-rendered 2D assets; `shot_graphics.json` references them by `asset_id` instead of duplicating paths/styles.

The registry is the sole lookup for scene builders; every asset needs a stable `asset_id`; filename-only references are invalid.

Schema: `schemas/graphic_assets.schema.json` (canonical field structure and example).

The manifest must define: a project-wide style profile (fonts, semantic roles/sizes, palette tokens, stroke widths, line styles, corner radii, spacing scale); per asset stable ID, editable source, rendered path, format, pixel dimensions, alpha, color space, style profile ID, content bounds; intended canvas bounds and named internal regions/sub-elements (each with its own bounds, ID, and semantic role); atomic vs layered with stable layer IDs and stacking order; provenance (`source_hash`, rendered `sha256`; missing hashes are an explicit exception); `atomic` (single indivisible unit or not), `layer_set_id` (shared-artboard group, where applicable), `target_bounds` (intended display region); `effective_font_px` (or equivalent measured text-size metadata) for baked text, measured at the declared reference output size; per element ID, role, bounds, style tokens, overlap declarations.

Prefer SVG for diagrams and transparent PNG for raster, with editable deterministic sources. Generate math/technical geometry, labels, equations, and plots from structured data or deterministic renderers (SVG, Matplotlib, LaTeX); never rely on image models for exact equations, labels, axes, or geometry.

Asset components set `type: image_asset` (or renderer equivalent) and reference `asset_id` while defining placement, scale/crop, `z_index`, animation, and `depends_on`; export separate layers for independent motion rather than animating flattened pixels.

All assets share one style profile unless a change is declared. Validation checks dimensions/alpha, font/palette tokens, declared internal bounds, minimum spacing, accidental overlaps, clipping, and profile consistency. Raster assets need machine-readable layout metadata; intentional overlaps are declared and justified.

Layered illustrations share one artboard and coordinate system; never trim/resize in ways that change registration. Declare cross-layer overlap so the validator distinguishes intentional layering from duplication/collision. After content, layout, typography, palette, or generator changes, regenerate affected exports and rerun validation; never update the registry alone while stale files remain.

### 5.9 captions.json

Subtitle content, timing, and appearance — the single source of truth for subtitle generation.

Schema: `schemas/captions.schema.json` (canonical field structure and example).

`captions.json.fps` must equal `project.json.target.fps` and `shots.json.fps`; mismatches are rejected. Timing is in frames; the ASS generator converts it.

`timing_status` is `estimated` or `measured`; measured events reference at least one `narration_id`, derive from measured timing rather than script estimates, and rebuilding after TTS must not preserve stale estimates. `timing_source` records the measured input. `narration_ids` are required when measured, optional when estimated, and serve sync checks without replacing timing.

Design coordinates default to 1920x1080. The generator sets `PlayResX`/`PlayResY` from configured resolution with consistent style scaling. For non-master profiles, scale font size, outline, shadow, and vertical margins by `active_height / master_height` unless declared, recompute PlayRes, render a representative frame, and measure the glyph box and bottom margin; a 1080p style in a 720p build is a defect even if structurally valid.

Colors use `&HAABBGGRR`, not CSS/RGBA; alpha is inverse transparency (`00` opaque, `FF` transparent). Subtitle text is plain by default; override tags come only from a validated effect schema, never from untrusted text.

### 5.10 narration_timing.json

Actual generated narration timing.

Schema: `schemas/narration_timing.schema.json` (canonical field structure and example).

`narration_id` is globally unique; a section split across shots gives each unit its own ID, never reused across files or shots. `shot_id` must resolve to a shot declaring the narration. `duration_ms` is measured, not copied from estimates. `start_frame`/`end_frame` are the approved assignment after reconciliation.

If audio does not fit the plan, `reconciliation.status` must not be `approved` until resolved.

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

`assets -> inventory -> plan -> review -> storyboard` branches into three paths:
`design -> build -> blockout -> render -> generate (conditional) -> encode`,
`audio -> narration_timing`, and `captions.json -> generate_ass.py ->
captions.ass`. `encode`, audio timing, and captions converge at `compose`;
`verify` follows. A pure Blender shot may not require AI generation.

### 6.3 Invalidation rules

| Changed input | Stages to rerun |
|---|---|
| Source asset content | Inventory + downstream |
| Asset description/classification | Planning stages using it |
| Script text | Review, storyboard, design, audio/TTS, downstream |
| Script factual corrections | Review + downstream |
| Shot duration/ordering | Storyboard, shot production, audio timing, subtitles, composition |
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
| Project frame rate | All frame-dependent stages |

A subtitle-only change must not trigger Blender rendering or AI generation; an audio-only change must not trigger visual rendering. One shot's change must not invalidate unrelated shots unless a dependency actually changed.

### 6.4 Revision policy

Never overwrite the only copy of a previous valid output; keep prior revisions until authorized. Record why a revision was created and which upstream artifacts changed. Promote candidates only after validation or review. Reuse valid selected AI outputs instead of regenerating. Keep control maps versioned with their rendered frames and preserve the exact hashes used per generation request.

---

## 7. Human Review Checkpoints

Human approval must be supported at important boundaries.

Recommended checkpoints:

| Checkpoint | Purpose |
|---|---|
| After inventory | Confirm source assets and reference interpretation |
| After review | Approve narrative and factual quality |
| After storyboard | Approve visual sequence and timing |
| After design freeze | Approve target-resolution layout, states, timing contract |
| After blockout | Approve scene composition and motion |
| After generate | Approve AI-generated visual candidates |
| Before final delivery | Approve the complete video |

Approval should be recorded in a review report or manifest entry. Non-interactive workflows must record skipped checkpoints and must not falsely claim human approval.

---

### User-Facing Review and Approval

Generate human-readable review documents at major semantic planning boundaries; machine-readable artifacts stay authoritative and reviews never become independent sources.

#### Script Approval

After review, before storyboard: generate `planning/previews/script_preview.md` from validated `script.json`/`script_review.json`; present narration by section with title, central message, audience, narrative approach, estimated duration, section purposes, and unresolved assumptions; distinguish confirmed facts, assumptions, and unresolved claims; ask for approval or revisions.

Do not begin storyboarding until approval is recorded, unless non-interactive.

#### Storyboard Approval

After validation, before detailed design or expensive production: generate `planning/previews/storyboard_preview.md` from `shots.json`, `script.json`, and planning artifacts; present every shot chronologically with ID, section, timeline position, duration, narration, visual objective, main elements, camera/motion intent, transition, and special requirements; highlight complex graphics, pre-rendered assets, uncertain interpretations, and risks; summarize total duration, shot count, pacing, and section distribution; ask for approval or revisions.

Do not begin design, scene construction, asset pre-rendering, TTS, or AI generation until approval is recorded, unless explicitly authorized.

#### Design Freeze Approval

After target-resolution keyframes or a short sample, before a full-range render: present keyframes for every high-variance 2D scene (first beat, a hold, each selection/emphasis state, exit) at actual delivery resolution and caption styling, not a proxy; record `layout_revision`, delivery profile, and fit policy; ask for approval.

Component-level changes afterwards require a new revision and must never be described as the same design.

#### Review Interaction

Support approving the current revision, whole-artifact or targeted changes, added constraints, and rejecting the direction. On revisions: record feedback; identify affected artifacts and dependencies; revise only affected content; rerun validators and reviews; regenerate the preview; request approval.

Review deliverables follow `SCENARIO-PLAYBOOKS.md` §10: every sample or contact sheet carries a slate
with project, shot IDs, absolute timeline range, stage/revision, and a "not final" marker, and a
low-resolution proxy declares what it cannot approve. A sample is not an approval.

Never treat silence, a preview, or automated validation as approval.

#### Approval Integrity

Record each approval in the project's single approval record (for example `planning/approval.json`) with artifact identity/revision, content hash, `layout_revision` and delivery profile for visual artifacts, status, timestamp, and feedback; `manifest.json` and review documents reference that record instead of restating a status, hash, or timestamp. Upstream changes invalidate affected downstream approvals; layout revision changes invalidate visual approvals even while schema-valid; unaffected approvals persist. Non-interactive skips require explicit policy and are recorded `skipped`, never `approved`.

Approval record contract:

- One record per decision is the sole approval source. A human-readable page or manifest entry is a view; when they disagree, the record wins and the view is regenerated.
- `approved` requires both a real record and a matching content hash. A missing record, a hash mismatch, or a record whose `artifact_hashes` disagree with the current bytes is a validator hard failure — never a warning, and never inferred from schema validity.
- Record the status vocabulary once (`pending_user_approval`, `approved`, `rejected`, `revision_requested`, `skipped`) and derive every human-readable status banner from the record; do not hard-maintain the same sentence in several generators.
- An approval is a byte snapshot: any legal revision needs a new approval record. Never edit an existing record to match new bytes, and never write a truncated display timestamp back into the record.
- A field locked by an approval hash (for example an internal `status: draft_for_user_approval` in an approved artifact) is preserved as history; express the current approval in the derived record/manifest rather than rewriting the locked field.
- Approval-facing pages use the state wording owned by `SCENARIO-PLAYBOOKS.md` §6.4 and never imply approval the record does not contain.
- Blockout and sample decisions are approval records too: cite the blockout report hash, reviewed
  keyframe and motion hashes, `layout_revision`, and the explicit decisions (for example a contour
  representation choice or a pacing exception). Editing reviewed bytes needs a new record; a decision
  changed after review is a new record, never an edit.

## 8. Quality Gates

A stage is complete only when its output passes the relevant gate.

### Inventory

Relevant files indexed; metadata errors reported; hashes computed; duplicates flagged.

### Planning

Valid script structure; factual review complete; reasonable duration; clear section purposes.

### Storyboard

Unique IDs; valid intervals and durations; `shots.json.fps` equals `project.json.target.fps`; valid coverage and narration links; caption references resolve; no duplicate subtitle timing.

### Design and Build

Valid canvas bounds and stable IDs; subtitle-safe area respected; valid acyclic animation with `time_base`/`fit_policy` and undisplaced first beat; current approved `layout_revision` recorded and its approval cites the same revision and delivery profile; resolution, fps, duration, and caption scale from `project.json`, with no stage script or document hardcoding a second output specification; every shot has a valid production mode, and modes agree between `shots.json` and `shot_design.json`; assets present, scenes openable, settings valid.

Design-freeze keyframes carry the measured acceptance fields from `SCENARIO-PLAYBOOKS.md` §9 with their definitions and pass/fail, and 3D keyframes carry the orientation and device-evidence checks from `3D-SCENE-GUIDELINES.md` §5 and §7; a quoted number without its definition and threshold is not a gate pass.

### Render and Generate

Valid resolution/fps; matching frame counts; preflight passed per `BLENDER-MCP-BRIDGE.md` §4 (bridge/session alive, output path checked), with render-child device and launch-path evidence per §7.4/§7.6; versioned hashed control maps; AI metadata recorded; selected outputs pass visual review; failed candidates not promoted.

### Audio

Measured segment per narrated shot; one shot per segment; silence within budget; measured captions from measured narration with narration units.

### Encode and Compose

Shot videos present; numeric-sorted sequences without duplicates or gaps, with the verified range matching the requested range; exact sample re-encode with scoped audio/subtitles; compatible streams; ASS valid and readable by libass; fonts available; aligned durations; rounding policy followed; spec-matching encode.

### Verify

Media and timeline checks pass; subtitle sync checked; manifest status/counts recomputed; review complete; report generated.

---

## 9. Tool Requirements

| Tool | Responsibility |
|---|---|
| `llm` | Planning, review, storyboard, design |
| `python` | Data validation, orchestration, metadata processing, helper scripts |
| `blender` | Scene construction, animation, rendering |
| `blender bridge` | GUI Blender control, build execution, GUI-child render launch (`BLENDER-MCP-BRIDGE.md`) |
| `ffmpeg` | Encoding, filtering, subtitle rendering, audio mixing, composition |
| `ffprobe` | Media inspection and validation |
| `ai_video` | AI video provider integration |
| `tts` | Narration generation |

Executable paths and provider implementations are environment-specific.

Each invocation gets a controlled environment, not ambient variables from interactive apps, GUI sessions, notebooks, MCP servers, or unrelated builds. Define passed variables, use tool-specific names to avoid collisions, and record effective non-secret configuration.

Environment-specific tool fallbacks and evidence — browser/print drivers, a no-VCS workspace, the shell GPU-namespace symptom — are recorded in `OPERATIONS-MISC.md`. Bridge setup, preflight, and render launch are in `BLENDER-MCP-BRIDGE.md`. They adapt the environment; they never relax a gate.

Verify required tools and capabilities before starting a stage:

- Blender is available when Blender production modes are used.
- FFmpeg and FFprobe are available, with libass support when ASS rendering is required.
- Required fonts are installed or bundled.
- AI provider credentials are available without exposing secrets.
- TTS service is available when narration generation is required.
- The Blender bridge is alive with a real execute request for GUI-launched paths; use `scripts/bridge_preflight.py`, not a listening port or TCP connect.
- The render child sees the intended GPU, or the deliberate CPU fallback is recorded.

### 9.1 TTS Adapter

TTS providers must be accessed through a common adapter interface. The adapter should expose `synthesize`, `get_metadata`, and `validate_output`.

Multiple engines and voices must be supported without changing script or audio composition stages. Recommended default: Piper for lightweight offline neural TTS; other engines are optional backends when quality or language coverage requires.

Every generated segment must record: engine; model/version if available; language; voice identifier; synthesis parameters; input text hash; output path; output hash; actual duration; sample rate; channel count.

Do not make a specific TTS engine a mandatory dependency.

---

## 10. Failure Recovery

Every stage must fail explicitly and preserve diagnostic information.

1. Do not treat a missing output as a successful stage.
2. Do not silently ignore malformed JSON.
3. Do not overwrite a previous valid artifact when a new attempt fails.
4. Preserve provider task IDs and error messages.
5. Retry transient failures with bounded retries.
6. Validate partial outputs before reuse.
7. Mark downstream artifacts stale when dependencies change.
8. Allow independent stage reruns when inputs remain valid.
9. Preserve failed AI generation candidates and diagnostics.
10. Do not silently change production modes on failure.

A failed stage should produce a structured error report: stage name; artifact or shot ID; error category; error message; input paths; tool and version; retryability; suggested recovery action.

---

## 11. Safety and Operational Constraints

### File safety

- Do not delete source assets.
- Do not overwrite the only valid version of an artifact.
- Do not write generated outputs outside the project directory without explicit authorization.
- Validate all paths before reading or writing.
- Prevent path traversal through untrusted metadata.
- Do not execute arbitrary scripts embedded in source assets.

### Credentials

- Never write API keys, tokens, or passwords into JSON artifacts.
- Use environment variables or approved secret-management mechanisms.
- Do not include credentials in logs or generated reports.

### External services

- Record the provider and model used.
- Respect provider usage limits and cost constraints.
- Do not submit private source assets to external services without authorization.
- Preserve the original source assets.

### Asset licensing

- Record known asset usage restrictions.
- Verify font licensing before bundling fonts.
- Verify that music, sound effects, footage, and generated assets are permitted for the intended distribution.

### Resource management

- Estimate render and generation costs before expensive stages.
- Prefer previews before final rendering.
- Use bounded concurrency for rendering and AI generation.
- Preserve intermediate artifacts that are expensive or difficult to reproduce.

---

## 12. Operational Contracts and Reproducibility

Applies across all stages.

### 12.1 Explicit ownership and references

Stable ID, owner stage, and explicit dependencies per artifact; builders consume declared IDs/paths from validated manifests and never infer identity from names or ordering; detect and report collisions, never binding silently to a different identity or path; tag generated scene content for safe update or removal without touching user-authored content.

### 12.2 Idempotence and cleanup

Unchanged reruns must not accumulate duplicates or mutate unrelated artifacts; cleanup is scoped to owned artifacts and recursive containers are traversed recursively (removing a parent link does not prove child removal); verify active references before promoting a rebuild.

### 12.3 Stage contracts and truthful reporting

Scripts/adapters document inputs, outputs, side effects, and failure behavior; commands must not claim operations they do not perform; prefer dry-run for destructive or expensive work; every stage writes a machine-readable report (status, input hashes, output paths/hashes, tool versions, warnings, errors); downstream consumes the validated artifact/report pair, not just a file.

### 12.4 Environment and process isolation

Pass subprocess env vars explicitly or via a documented allowlist with distinct prefixes; never mutate a long-lived GUI environment for an unrelated child; keep secrets out of reports while recording non-secret execution parameters.

### 12.5 Validation as a build dependency

Validation is a prerequisite for promotion, not a post-production report: assets, scene configs, media streams, and composition inputs pass gates before expensive work; failures block promotion and warnings require explicit policy or review.

### 12.6 Multi-agent execution and retrospectives

In a shared workspace, declare one writer per shared artifact and serialize the final build/validate; do not let one agent's failed validation or stale write overwrite another's result. Delegate contained leaf work to subagents, and require each subagent to record its problems, error-prone spots, and time sinks in a separate `retros/` directory; the main session consumes distilled themes (for example a proposal document), not the raw retro files, so its context stays focused on decisions and integration. Raw retros are evidence, never instructions. Operational details are in `OPERATIONS-MISC.md` §2.

---

## 13. Implementation Priorities

Prioritize a reliable end-to-end pipeline over broad feature coverage.

### Phase 1: Core data and validation

JSON schemas or equivalent validators; project directory initialization; asset inventory; timeline validation; manifest and content hashing; dependency tracking.

### Phase 2: Blender integration

Scene configuration format; tested Blender Builder scripts; automated blockout rendering; final frame rendering; revisioned control-map generation.

### Phase 3: Media pipeline

Shot encoding; shot concatenation; audio mixing; TTS adapter; narration timing metadata; ASS generation; FFmpeg composition; FFprobe validation.

### Phase 4: AI video integration

Common AI Video Adapter; provider task management; candidate management; control-map integration; quality fallback; failure recovery.

### Phase 5: Incremental orchestration

Dependency tracking; cache validation; stage invalidation; revision management; automated verification reports.

The first milestone is a complete video from Blender-rendered shots, narration, ASS subtitles, and FFmpeg composition. AI video generation is then added as an optional stage, not a mandatory dependency.

---

## 14. Definition of Done

A project is complete when:

1. All required source assets are indexed.
2. The script has passed review.
3. The storyboard covers the intended timeline.
4. Every shot has an approved production strategy.
5. All shots have their required production-mode outputs available.
6. All shot videos satisfy the target media specification.
7. Narration and other audio are mixed and synchronized.
8. ASS subtitles are generated and validated.
9. FFmpeg successfully produces the final video.
10. FFprobe confirms the final media specification.
11. Visual and audio QA is complete.
12. `reports/verify_report.json` records the result.
13. All relevant project artifacts and their provenance are retained.

The pipeline should produce a video that can be inspected, revised, and incrementally rebuilt without unnecessarily repeating expensive or unrelated work.

---

## 15. Reference Companions and 2D Text Scene Policy

`2D-TEXT-SCENE-GUIDELINES.md` is normative for text-heavy 2D scenes. It supplements this pipeline without adding a mandatory stage: `design` authors the layout and animation plan, `blockout` validates it, the selected renderer produces it, and `verify` checks the result.

`3D-SCENE-GUIDELINES.md` is normative for Blender 3D scene construction, warm-white lighting/exposure, render-device evidence, and 2D-over-3D text registration; read it when a shot uses 3D geometry. It adds no stage.

`SCENARIO-PLAYBOOKS.md` is normative for the high-variance scenarios it lists: matrix/equation layout, selection and emphasis states, multi-resolution delivery, long frame sequences and sample derivation, sentence-level narration allocation, derived manifest/document state, and the design-freeze metric dictionary (§9). Follow those recipes unless the project records a deliberate exception with its reason.

`OPERATIONS-MISC.md` records environment-specific operations (no-VCS backup/diff, browser/print fallback, shell GPU namespace, multi-agent writers, retrospectives); it adapts this environment and never relaxes a gate.

`BLENDER-MCP-BRIDGE.md` is normative for the Blender MCP TCP bridge: protocol, clients, preflight, build-script execution, GUI-child render launch, device evidence, and troubleshooting. Read it for any GUI Blender build or render, and use the runnable tools in `scripts/` (`scripts/README.md`). It adds no stage, gate, or artifact.

`INDEX.md` maps when to read each companion and states precedence. Start there when unsure, and do not duplicate a rule across files — change the owning file once.

The policy distinguishes subtitles from designed on-screen text and graphics: subtitle content and timing remain exclusively in `captions.json`; designed 2D content and its layout/animation remain in `shot_graphics.json`.
