# Workflow Stages

Version: 1.0.4

Depends on: `SKILL.md` (workflow, stage list, gates); `PLANNING-MARKDOWN.md`, `DATA-CONTRACTS.md`, `INCREMENTAL.md` (stage inputs); `2D-TEXT-SCENE-GUIDELINES.md`, `3D-SCENE-GUIDELINES.md`, `BLENDER-MCP-BRIDGE.md`, `SCENARIO-PLAYBOOKS.md` (specialized gates).
Required for: executing any of the 13 stages.

Normative detail for the stages in `SKILL.md` §3. `SKILL.md` owns the
stage list, execution model, and gate summary; this file owns the
per-stage inputs, tasks, outputs, and stage-specific gates. Section
numbers match the workflow (§3.2–§3.14).

---

## 3. Workflow

### 3.2 Stage: inventory

Index source materials. In: user assets, references, project brief, style references.

Tasks: enumerate files under the input directory; detect types and media metadata; compute SHA-256 hashes; extract dimensions, duration, frame rate, audio properties; generate descriptions and tags; flag duplicate/unusable assets; record usage restrictions.

Out: `planning/assets.json`; `input/assets_index.json`.

Gate: all relevant assets indexed; unreadable/unsupported assets reported; important assets described sufficiently for planning.

### 3.3 Stage: plan

Initial narrative plan. In: `project.json`, `planning/assets.json`, project brief, style guide.

Tasks: central message; audience and narrative approach; narration; sections; section duration estimates; associate source assets; record claims needing verification. Per-narration duration estimates are not authored; measured timing belongs to `narration_timing.json`.

Out: `planning/script.md`, written in the user's review language (`language` in front matter or a `**Language**` line). The script is semantic only — no Blender-specific implementation details. Extra prose, notes, comments, and labels are allowed; only the constructs documented in `PLANNING-MARKDOWN.md` are read.

### 3.4 Stage: review

Review the script before storyboarding.

Dimensions: factual accuracy, logical consistency, narrative coherence, redundancy, readability/language quality, audience suitability, estimated duration, brief consistency.

Tasks: review each section in the declared language; identify unsupported claims and logical gaps; check narration duration; propose revisions; produce the reviewed version; record findings in `review.notes`, with only `language` and `facts` as statuses.

Out: updated `planning/script.md`; review findings in `review.notes` and the `language`/`facts` statuses in the `review` object of the script record in `planning/approval.json`. No `script_review.json`. Distinguish verified facts, assumptions, and claims needing external verification.

Gate: critical factual/logical issues resolved and `language`/`facts` recorded in `approval.json` before storyboarding.

### 3.5 Stage: storyboard

Visual timeline from the approved script. In: `planning/script.md`, `planning/assets.json`, `project.json`.

Tasks: sections into shots; unique shot IDs; duration and timeline position; narration segments per shot; subtitle event references; continuity and transitions; total timeline matches target duration.

Out: `planning/storyboard.md`, written in the same `language` as the script; `planning/captions.json` if subtitles are generated here.

Requirements: clear narrative purpose per shot; boundaries aligned with narration/visual rhythm; consecutive shots maintain reasonable visual continuity; an omitted `Transition` means `cut`; no gaps or overlaps — represent a deliberate empty beat as a shot; no visual implementation descriptions in `storyboard.md`; exactly one authoritative source for subtitle timing and text. Extra context is allowed; keep it out of the machine-read labels when it belongs to design rather than the board.

### 3.6 Stage: design

The design stage must define 2D screen composition whenever a shot has titles, labels, diagrams, charts, cards, callouts, or other graphics, using `planning/shot_graphics.json` for layout/animation and `2D-TEXT-SCENE-GUIDELINES.md` for composition rules.

In: `planning/storyboard.md`, `planning/assets.json`, style guide. Tasks: per-shot visual goal; production method; composition and subject relations; camera; motion; AI generation and control maps; 2D regions, components, subtitle-safe areas, layer order, entrance/exit animation; pre-render complex diagrams as transparent assets; validate typography, palette, spacing, bounds, and internal overlap per pre-rendered asset under a shared style profile; record output specs.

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

Intervals must state a time base. Default `shot_relative`: `start_frame` offsets from the shot start, first visible frame `0`; global artifacts (`captions.json`, `storyboard.md`, `narration_timing.json`) stay absolute.

When fitting choreography to a different duration, never multiply timestamps by `target_duration / designed_duration`; anchor the first beat, preserve declared minimum holds, distribute slack across gaps, record `fit_policy` (`anchor_first`, `preserve_holds`, `manual`), and report the resulting intervals. Check fitted intervals against narration and the next shot boundary; an unexplained invisible interval longer than the approved lead-in is a blockout failure.

### 3.7 Stage: build

Construct Blender scenes. In: `planning/shot_design.json`, `planning/storyboard.md`, source assets.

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

Section and shot durations are planning budgets, not per-narration audio durations. Before TTS, narration-derived caption/visual timing is marked estimated/pending (e.g. `pending_tts`), never measured; after TTS, measure audio and reconcile narration, shot, caption, and animation intervals, promoting to `measured` only from actual audio or alignment metadata.

Then measure each segment, compare to the section/shot budget, update metadata, check fit, and reconcile on misfit. Reconciliation may adjust pauses, shot boundaries, time allocation, narration text, or the storyboard.

Never stretch or truncate narration to fit the budget; if total narration exceeds the target, request a script/storyboard revision before composition. Actual TTS duration inputs reconciliation and must not silently overwrite storyboard decisions. For word/phrase alignment use a supported tool or provider metadata; a waveform alone cannot identify spoken text.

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
