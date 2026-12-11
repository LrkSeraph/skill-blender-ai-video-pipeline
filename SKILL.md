---
description: A reproducible and incremental AI-assisted video production
  pipeline using Blender for deterministic scene control, optional AI
  video generation, and FFmpeg with ASS subtitles for media processing
  and composition. Companion references are routed by INDEX.md.
name: blender-ai-video-pipeline
version: 1.0.3
---

# Blender AI Video Pipeline

## 0. Reading contract

This skill is split for context economy, not optional reading. `SKILL.md`
owns the workflow, stage list, execution model, review checkpoints, and the
gate summary. The normative detail lives in the companions and is binding.
`SKILL.md` depends on every companion; the table below routes the common
tasks, and `DEPENDENCIES.md` holds the complete graph and file list.

Before acting, load the owning document:

| Task | Must read |
|---|---|
| Executing any stage | `STAGES.md` §3.N for that stage |
| `plan`, `review`, `storyboard` | `PLANNING-MARKDOWN.md` §5–§8 |
| Authoring or validating a JSON artifact | `DATA-CONTRACTS.md` §5.N and its schema |
| Creating, moving, or checking paths | `PROJECT-LAYOUT.md` §4 |
| Any rerun or invalidation decision | `INCREMENTAL.md` §6 |
| 2D text, card, diagram, or chart shot | `2D-TEXT-SCENE-GUIDELINES.md` |
| 3D/Blender scene or keyframe | `3D-SCENE-GUIDELINES.md`; `BLENDER-MCP-BRIDGE.md` when GUI Blender builds or renders |
| Matrix, selection states, samples, or proxy review | `SCENARIO-PLAYBOOKS.md` |
| GUI Blender build or render | `BLENDER-MCP-BRIDGE.md` |
| Workstation-specific symptom | `OPERATIONS-MISC.md` |

A stage executed without its `STAGES.md` section is not complete, even if the
output looks correct. §8 is a summary, never a substitute. If a companion
cannot be loaded, stop and report; do not infer its rules from the summary.
Record the specification applied in the stage report (`spec: <file> §N`).
`DEPENDENCIES.md` holds the full document graph and task routing.

## 1. Overview

Structured workflow for AI-assisted video: deterministic spatial control, reproducible scene construction, incremental updates.

Principles: semantic flexibility (scripts, storyboards, shots revise independently); deterministic spatial control (Blender owns geometry, cameras, motion); reproducible rendering (configs, versions, settings recorded); decoupled media (visuals, audio, subtitles, composition separate); incremental updates (only affected stages and dependents invalidate).

Not every shot needs AI video: choose the production method per visual goal. This is a framework, not a mandate to use every tool — Blender when spatial control, 3D structure, layered 2D composition, or procedural animation helps; otherwise existing footage, locally rendered graphics, AI media, or direct FFmpeg composition. Use the simplest path meeting visual and timing requirements.

Truths: semantic (intent), design (visible/where/when), source (editable sources/data), build (versioned scenes/generated media), delivery (validated encoded output). A derived artifact must never silently become authoritative for its own inputs; each needs an owner, stable identity, provenance, and validation status.

---

## 2. Architecture

### 2.1 Semantic Planning Layer

Owns intent: assets, references, script and review, sections and shots, visual objectives. The script and storyboard are Markdown artifacts (`PLANNING-MARKDOWN.md`); later stages read them directly rather than through a JSON projection. Tools: LLM, Python.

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

| Stage | Required | Description | Read first |
|---|---|---|---|
| `inventory` | Yes | Enumerate and analyze source assets | `STAGES.md` §3.2 |
| `plan` | Yes | Generate the narrative plan | `STAGES.md` §3.3 + `PLANNING-MARKDOWN.md` §5 |
| `review` | Yes | Review and approve the script | `STAGES.md` §3.4 + `PLANNING-MARKDOWN.md` §8.2 |
| `storyboard` | Yes | Define the global shot timeline | `STAGES.md` §3.5 + `PLANNING-MARKDOWN.md` §6, §8.3 |
| `design` | Yes | Define shot-level production strategies | `STAGES.md` §3.6 + `DATA-CONTRACTS.md` §5.5–§5.7 + `2D-TEXT-SCENE-GUIDELINES.md` for 2D shots, `3D-SCENE-GUIDELINES.md` for 3D keyframes |
| `build` | Conditional | Construct Blender scenes | `STAGES.md` §3.7 |
| `blockout` | Conditional | Preview and validate scene composition | `STAGES.md` §3.8 |
| `render` | Conditional | Render Blender frames and control maps | `STAGES.md` §3.9 |
| `generate` | Optional | Execute AI video generation | `STAGES.md` §3.10 |
| `encode` | Yes | Normalize and encode shot videos | `STAGES.md` §3.11 |
| `audio` | Yes | Generate and prepare audio | `STAGES.md` §3.12 + `DATA-CONTRACTS.md` §5.9 |
| `compose` | Yes | Produce the final audiovisual output | `STAGES.md` §3.13 + `DATA-CONTRACTS.md` §5.8 |
| `verify` | Yes | Validate the deliverable | `STAGES.md` §3.14 + `INCREMENTAL.md` §6.1 |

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

### 3.2 Stage detail

Per-stage inputs, tasks, outputs, and stage-specific gates for `inventory`
through `verify` are in `STAGES.md` §3.2–§3.14. Read the matching section when
executing a stage. `SKILL.md` owns the stage list, execution model, and the
gate summary in §8.

---

## 4. Project Structure

The recommended tree, path conventions, and revision layout are in
`PROJECT-LAYOUT.md`. Planning source is `planning/script.md` and
`planning/storyboard.md`; `project.json` is the sole output-configuration
authority.

---

## 5. Data Contracts

JSON is the contract for structural and timing-dense artifacts; the script and
storyboard are Markdown. Per-contract detail is in `DATA-CONTRACTS.md` §5; the
Markdown planning conventions and review checks are in `PLANNING-MARKDOWN.md`; approval
records are in §7; the manifest is in `INCREMENTAL.md`.

---

## 6. Incremental Update System

Incremental execution is required: a change invalidates only dependents.
`manifest.json` records provenance, and the dependency graph, invalidation
table, and revision policy are in `INCREMENTAL.md`.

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

Approval is recorded in `planning/approval.json` as one record per decision. Non-interactive workflows must record skipped checkpoints and must not falsely claim human approval.

---

### User-Facing Review and Approval

Human-readable review uses the planning artifacts themselves. For Markdown-authored planning, present `planning/script.md` and `planning/storyboard.md` directly; do not generate a second preview. Machine-readable artifacts stay authoritative, and reviews never become independent sources.

The Markdown may carry extra prose, notes, comments, tables, and labels beyond the required constructs. Present it as the author wrote it; do not require the example's exact layout or punctuation, and do not treat extra human material as a defect.

#### Script Approval

After review, before storyboard: present `planning/script.md` with title, central message, audience, narrative approach, estimated duration, section purposes, and unresolved assumptions; distinguish confirmed facts, assumptions, and unresolved claims; ask for approval or revisions. Record the summary in the `review` object of the script record in `planning/approval.json`.

Do not begin storyboarding until approval is recorded, unless non-interactive.

#### Storyboard Approval

After validation, before detailed design or expensive production: present `planning/storyboard.md` directly; it lists every shot chronologically with ID, section, timeline position, duration, narration, visual objective, main elements, camera/motion intent, transition, and special requirements. Highlight complex graphics, pre-rendered assets, uncertain interpretations, and risks; summarize total duration, shot count, pacing, and section distribution; ask for approval or revisions. Record the storyboard summary in the approval record.

Do not begin design, scene construction, asset pre-rendering, TTS, or AI generation until approval is recorded, unless explicitly authorized.

#### Design Freeze Approval

After target-resolution keyframes or a short sample, before a full-range render: present keyframes for every high-variance 2D scene (first beat, a hold, each selection/emphasis state, exit) at actual delivery resolution and caption styling, not a proxy; record `layout_revision`, delivery profile, and fit policy; ask for approval.

Component-level changes afterwards require a new revision and must never be described as the same design.

#### Review Interaction

Support approving the current revision, whole-artifact or targeted changes, added constraints, and rejecting the direction. On revisions: record feedback; identify affected artifacts and dependencies; revise only affected content; rerun the applicable validators and the review; re-present the Markdown; request approval.

Review deliverables follow `SCENARIO-PLAYBOOKS.md` §10: every sample or contact sheet carries a slate
with project, shot IDs, absolute timeline range, stage/revision, and a "not final" marker, and a
low-resolution proxy declares what it cannot approve. A sample is not an approval.

Never treat silence, a preview, or automated validation as approval.

#### Approval Integrity

Record each approval in the project's single approval file (for example `planning/approval.json`) with artifact identity/revision, `scope`, content hash, `layout_revision` and delivery profile for visual artifacts, status, timestamp, and feedback; `manifest.json` and review documents reference that record instead of restating a status, hash, or timestamp. The file holds one record per decision; once both the script and storyboard decisions exist, records live under `approvals[]`, and a later decision never overwrites an earlier one. Upstream changes invalidate affected downstream approvals; layout revision changes invalidate visual approvals even while schema-valid; unaffected approvals persist. Non-interactive skips require explicit policy and are recorded `skipped`, never `approved`.

Approval record contract:

- One record per decision is the sole approval source. A single record may sit at the file's top level; a file with more than one decision stores them under `approvals[]`, and a file never carries both forms. A human-readable page or manifest entry is a view; when they disagree, the record wins and the view is regenerated.
- Every record carries a `scope` array naming what it covers; this is the lookup key. Planning uses `["script"]` or `["storyboard"]`; blockout, sample, and design records use `["blockout", "<shot_id>"]`, `["sample", "<shot_id>"]`, or `["design", "<shot_id>"]`.
- `approved` requires both a real record and a matching content hash. A missing record, a hash mismatch, or a record whose `artifact_hashes` disagree with the current bytes is a validator hard failure — never a warning, and never inferred from schema validity.
- Look up a decision by `scope`, then take the record with the latest `approved_at` as current; older records are historical. Do not select by matching `artifact_hashes`: the storyboard record also hashes its input script, and a revised artifact legitimately has several records in one scope. Validate the current record's hash set against the current bytes; a missing required path or a differing byte is a mismatch.
- Record the status vocabulary once (`pending_user_approval`, `approved`, `rejected`, `revision_requested`, `skipped`) and derive every human-readable status banner from the record; do not hard-maintain the same sentence in several generators.
- An approval is a byte snapshot: any legal revision needs a new approval record. Never edit an existing record to match new bytes, and never write a truncated display timestamp back into the record.
- For `script.md` and `storyboard.md`, the approval record carries the summary `review` object from `PLANNING-MARKDOWN.md` §8: `language` plus `facts` (script) or `structure` (storyboard), with human judgement in `notes`. A missing summary or a critical issue left in `notes` means the gate is not passed.
- A field locked by an approval hash (for example an internal `status: draft_for_user_approval` in an approved artifact) is preserved as history; express the current approval in the derived record/manifest rather than rewriting the locked field.
- Approval-facing pages use the state wording owned by `SCENARIO-PLAYBOOKS.md` §6.4 and never imply approval the record does not contain.
- Blockout and sample decisions are approval records too: cite the blockout report hash, reviewed
  keyframe and motion hashes, `layout_revision`, and the explicit decisions (for example a contour
  representation choice or a pacing exception). Editing reviewed bytes needs a new record; a decision
  changed after review is a new record, never an edit.

## 8. Quality Gates (summary)

A stage is complete only when its output passes the relevant gate. The
complete gate for each stage is in `STAGES.md` §3.N; this section is a
convenience index and is non-normative where they differ. A summary sentence
is not evidence.

### Inventory

Relevant files indexed; metadata errors reported; hashes computed; duplicates flagged.

### Planning

Gate: `PLANNING-MARKDOWN.md` §8.2 checks; record fields in its §8.1.
`planning/script.md` is written in the declared language and
`review.language` passes; section purposes and duration estimates are present;
`review.facts` is passed with no critical issue left in `review.notes`; the
approval record hashes the script.

### Storyboard

Gate: `PLANNING-MARKDOWN.md` §8.3 checks; record fields in its §8.1.
`review.language` and `review.structure` pass, and the storyboard approval
hashes `planning/script.md` plus `planning/captions.json` when caption
references were checked.

### Blockout

Gate: `STAGES.md` §3.8. No shot proceeds to render without the composition and
motion check.

### Design and Build

Detail: `STAGES.md` §3.6 and §3.7.

Valid canvas bounds and stable IDs; subtitle-safe area respected; valid acyclic animation with `time_base`/`fit_policy` and undisplaced first beat; current approved `layout_revision` recorded and its approval cites the same revision and delivery profile; resolution, fps, duration, and caption scale from `project.json`, with no stage script or document hardcoding a second output specification; every shot has a valid production mode, and modes agree between `storyboard.md` and `shot_design.json`; assets present, scenes openable, settings valid.

Design-freeze keyframes carry the measured acceptance fields from `SCENARIO-PLAYBOOKS.md` §9 with their definitions and pass/fail, and 3D keyframes carry the orientation and device-evidence checks from `3D-SCENE-GUIDELINES.md` §5 and §7; a quoted number without its definition and threshold is not a gate pass.

### Render and Generate

Detail: `STAGES.md` §3.9 and §3.10.

Valid resolution/fps; matching frame counts; preflight passed per `BLENDER-MCP-BRIDGE.md` §4 (bridge/session alive, output path checked), with render-child device and launch-path evidence per §7.4/§7.6; versioned hashed control maps; AI metadata recorded; selected outputs pass visual review; failed candidates not promoted.

### Audio

Detail: `STAGES.md` §3.12.

Measured segment per narrated shot; one shot per segment; silence within budget; measured captions from measured narration with narration units.

### Encode and Compose

Detail: `STAGES.md` §3.11 and §3.13.

Shot videos present; numeric-sorted sequences without duplicates or gaps, with the verified range matching the requested range; exact sample re-encode with scoped audio/subtitles; compatible streams; ASS valid and readable by libass; fonts available; aligned durations; rounding policy followed; spec-matching encode.

### Verify

Detail: `STAGES.md` §3.14.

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

Scripts/adapters document inputs, outputs, side effects, and failure behavior; commands must not claim operations they do not perform; prefer dry-run for destructive or expensive work; every stage writes a machine-readable report (status, input hashes, output paths/hashes, tool versions, warnings, errors, and the specification applied as `spec: <file> §N`); downstream consumes the validated artifact/report pair, not just a file. A missing or wrong `spec` is a process defect.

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

JSON schemas for the remaining structural contracts; project directory initialization; asset inventory; Markdown review and timeline checks; manifest and content hashing; dependency tracking.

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

`STAGES.md` is normative for the per-stage inputs, tasks, outputs, and stage-specific gates; read the matching section when executing a stage. `SKILL.md` keeps the stage list, execution model, and gate summary.

`PROJECT-LAYOUT.md` owns the recommended project tree and path conventions.

`DATA-CONTRACTS.md` owns the JSON data contracts; `PLANNING-MARKDOWN.md` owns the Markdown script/storyboard contract.

`INCREMENTAL.md` owns manifest provenance, the dependency graph, the invalidation table, and the revision policy.

`DEPENDENCIES.md` is the document reference graph and task routing; read it when selecting which owner to load.

`INDEX.md` is the routing map; consult it when selecting a companion. Do not duplicate a rule across files — change the owning file once.

The policy distinguishes subtitles from designed on-screen text and graphics: subtitle content and timing remain exclusively in `captions.json`; designed 2D content and its layout/animation remain in `shot_graphics.json`.
