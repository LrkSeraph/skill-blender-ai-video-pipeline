# Changelog

All notable changes to this skill are recorded here. The version applies to
the skill release and to the documents it packages (`VERSION`, git tags, and
each document's `Version:` line).

## v1.0.4 — 2026-12-12

Aligns the package metadata with the Agent Skills specification: the
frontmatter carries only spec fields, `description` gains when-to-use
triggers, and skill version references are unified at `1.0.4`. README skill
roots and the bridge client docstring are corrected, and the roadmap moves
from `SKILL.md` §13. No workflow, stage, gate, JSON contract, or project
artifact changes.

Compatibility: no project migration; the Blender add-on, script tool, and
report schema versions are independent and unchanged.

## v1.0.3 — 2026-12-11

Relaxes the Markdown planning format so the script and storyboard read as
human documents rather than a second JSON schema. Required content is still
recognizable; extra material is welcome. No new artifact or stage, and no JSON
contract change.

Changed:

- `PLANNING-MARKDOWN.md` is now a document convention, not a strict body
  grammar. A section or shot may contain any Markdown; readers find the
  required lines and ignore the rest. Free prose, subheadings, tables, images,
  and comments are no longer defects.
- Front matter is optional. `title` falls back to the first H1, then the
  filename stem. `language` may be declared in front matter or a
  `**Language**` line; the storyboard may inherit the script's language.
- The outline accepts one or more tables, free column order, extra columns,
  rows in any order, and duplicate rows merged per column with the last
  non-empty cell winning.
- Section headings accept `·`, `|`, `｜`, plus dash/colon for known IDs. Shot
  headings accept `·`, `|`, `｜`, plus a dash when the next field is a start
  time. A heading outside those shapes is ordinary prose; a shot heading with
  an unambiguous separator but missing fields is malformed.
- Shot and section labels are matched case-insensitively, may repeat with the
  last non-empty value winning, and may be extended with unknown labels that
  readers ignore.
- Fact bullets are recognized anywhere in a section by their status marker; a
  `**Facts**` block boundary is no longer required. Bullets without a status
  are prose, not errors.
- The script review and storyboard structural checks review the required
  content, not the arrangement; format tolerance is explicitly not a defect.
- Downstream reading rules require tolerant field lookup and forbid a reader
  that rejects extra content or the example's exact punctuation.
- The English examples show allowed extras and two accepted separators; they
  are illustrations, not templates.
- `INDEX.md`, `README.md`, `SKILL.md`, `STAGES.md`, and `DATA-CONTRACTS.md`
  describe the planning format as conventions with tolerated extras.
- All packaged documents are at `1.0.3` (`VERSION`, `Version:` lines, and the
  `SKILL.md` front matter).

Compatibility:

- No project migration. Every v1.0.2 script and storyboard remains valid and
  readable, including the strict v1.0.2 layout. A formatting-only rewrite still
  changes approved bytes and needs a new approval.
- No required content was added; some requirements were relaxed. Approval
  records, JSON schemas, the stage list, and gate meanings are unchanged.

## v1.0.2 — 2026-12-11

Makes the script and storyboard Markdown-only planning artifacts. This is a
breaking planning-format change: `script.json`, `shots.json`, and
`script_review.json` and their schemas are removed, and no Markdown-to-JSON
compiler is added.

Added:

- `PLANNING-MARKDOWN.md` — normative grammar for `planning/script.md` and
  `planning/storyboard.md`: front matter, the user-language rule, the outline
  and shot blocks, downstream reading rules, review checks, and migration.
- `STAGES.md`, `DATA-CONTRACTS.md`, `PROJECT-LAYOUT.md`, and `INCREMENTAL.md`
  — the four specialized bodies moved out of `SKILL.md` §3–§6 so the entry
  point fits in one load and is read once.
- `DEPENDENCIES.md` — document reference graph and task routing; every
  companion carries `Depends on` / `Required for` banners.
- `SKILL.md` §0 reading contract, a `Read first` column in the stage table, and
  a `spec: <file> §N` field in stage reports, so a skipped companion is
  visible.
- `examples/markdown-planning/` — English placeholder script and storyboard
  examples; the structure is language-independent, and the CJK aliases remain
  available for projects reviewed in Chinese.

Changed:

- `plan` writes `planning/script.md` in the user's review language; `review`
  updates it and records findings in the `review` object of
  the script record in `planning/approval.json`; `storyboard` writes
  `planning/storyboard.md`.
- `approval.json` keeps one record per decision; when the script and
  storyboard decisions both exist they live under `approvals[]`, and the
  storyboard approval does not overwrite the script approval. A file is either
  one top-level record or `approvals[]`, never both; the schema rejects the
  mixed form. A decision is looked up by `scope`, because the storyboard
  record also hashes the script.
- The planning review record is a small summary (`language`, `facts` or
  `structure`, `notes`) plus free-form notes. The 24 per-dimension status keys
  from the first draft are gone; human judgement is prose, not a validation
  key. Old `checks.*.issues[]` and `revision_notes[]` become review notes.
- Per-narration `estimated_duration_frames` is no longer authored; the section
  duration is the planning estimate and measured duration comes from
  `narration_timing.json`.
- IDs outside the documented character set are normalized during migration,
  with a mapping table and new approval records; matching IDs are preserved.
- Script and storyboard approvals present the Markdown directly. The generated
  `script_preview.md` and `storyboard_preview.md` are no longer produced.
- Planning, storyboard, design/build, approval, and invalidation rules now
  reference the Markdown artifacts; timeline and coverage checks are recorded
  during review instead of being computed by a tool.
- The storyboard no longer declares `fps`: the `captions.json.fps` comparison
  to a storyboard rate is removed, and `shot_design.production_mode` joins to
  the storyboard instead of `shots.json`.
- `INDEX.md`, `README.md`, `schemas/README.md`, and the `approval`/`manifest`
  schema examples reference the Markdown paths.
- All packaged documents bumped to `Version: 1.0.2`; `VERSION` is `1.0.2`.

Removed:

- `planning/script.json`, `planning/shots.json`, and
  `planning/script_review.json` from the project contract.
- `schemas/script.schema.json`, `schemas/shots.schema.json`, and
  `schemas/script_review.schema.json`.

Compatibility:

- Breaking planning-format change. Existing projects must migrate; v1.0.1
  remains available for projects that stay on JSON planning.
- Remaining JSON contracts keep their constraints; the approval schema gains
  optional `approvals[]` and `review` properties, and the example paths change
  to `.md`.

## v1.0.1 — 2026-12-11

Adds native Blender MCP bridge support to the pipeline. No JSON schema or
stage/gate contract changes.

Added:

- `BLENDER-MCP-BRIDGE.md` — native bridge reference for the Blender MCP TCP
  bridge:
  wire protocol, environment, clients, preflight, code-execution rules, build
  recipes, managed/background and GUI-child render paths, device and
  color-management evidence, worker contract, troubleshooting, safety, stage
  integration, and a read/skip in-document index.
- `scripts/blender_bridge.py` — shared standard-library client (protocol,
  health probe, script wrapper, environment restoration).
- `scripts/mcp_exec.py` — client for inline code or a file, with `--health`,
  host/port/timeout, and quiet output.
- `scripts/bridge_preflight.py` — required real-execute preflight with
  GUI-session and output-directory checks and a JSON report.
- `scripts/run_in_blender.py` — controlled-namespace wrapper for workspace
  build scripts; injects `PROJECT_ROOT`, accepts `RESULT`/`result`, restores
  the process environment.
- `scripts/gui_child_render.py` — spawns a headless render child from the GUI
  Blender and returns PID/log/command without waiting.
- `scripts/capture_render_evidence.py` — read-only device, `nvidia-smi`, GPU
  backend, and color-management evidence captured inside the render process.
- `scripts/inspect_scene.py` — read-only scene/image/ownership summary.
- `scripts/README.md` — inventory, commands, exit codes, and validation.
- Validated-runtime markers: scripts expose `--version`, repeat the validated
  Blender version in `--help`, and direct protocol-level failures to the
  installed add-on source for in-place repair (`BLENDER-MCP-BRIDGE.md` §2.4).
- Add-on prerequisite gate: when the connection cannot be established,
  preflight checks exact extension/legacy paths and a headless Blender add-on
  list (two independent methods). Only when both fail does it print
  installation steps and exit `3`, stopping the workflow before build/render.
  A connection that opens but returns no complete response records
  `addon.status: unknown` and exits `2` without a scan. `--health` remains a
  diagnostic only; other clients return `2` and point to the preflight.

Changed:

- `bridge_preflight.py` and `gui_child_render.py` now honor
  `BLENDER_MCP_TIMEOUT` for their fallback defaults; the preflight wording for
  render-child device/launch-path evidence is aligned with §4.1, and duplicate
  worker/cleanup guidance now points to the 3D guide and §5.3.
- `INDEX.md` — routes bridge/build/render tasks to the bridge reference and
  `scripts/`; restates precedence for bridge mechanics versus 3D acceptance
  metrics.
- `SKILL.md` — bridge references now point at `BLENDER-MCP-BRIDGE.md` and the
  preflight script; documents that package `scripts/` is skill tooling, not the
  project artifact tree; adds the bridge tool row and companion entry.
- `3D-SCENE-GUIDELINES.md` — device/launch-path mechanics now link to the
  bridge reference; acceptance fields remain here.
- `SCENARIO-PLAYBOOKS.md` — §7 render-host preflight is now a pointer to the
  single-sourced checks plus the batch-evidence rule.
- `OPERATIONS-MISC.md` — §3/§4 retain only workstation-specific symptoms;
  bridge mechanics and spawn recipes moved to the bridge reference.
- `README.md` — bridge is included; requirements and contents updated.
- All packaged documents bumped to `Version: 1.0.1`; `VERSION` is `1.0.1`.

Removed:

- Duplicated bridge protocol, preflight, and GUI-child recipes from
  `OPERATIONS-MISC.md`, `SKILL.md`, `3D-SCENE-GUIDELINES.md`, and
  `SCENARIO-PLAYBOOKS.md`.

Compatibility:

- `scripts/mcp_exec.py` supports `-e`, file execution, `--host`, `--port`,
  `--timeout`, `--quiet`, and `--health`, with 0/1/2 exit codes; preflight adds
  `3` for a missing add-on.
- Existing bridge requests remain valid; the verified protocol and limits are
  unchanged.
- Schema files are untouched.

## v1.0.0 — 2026-12-10

Initial public release of the Blender AI video pipeline skill.

All skill documents and schemas in this release are version `1.0.0`.

Included:

- `SKILL.md` — 13-stage workflow, stage gates, data contracts,
  design-freeze and approval integrity, review-deliverable rules.
- `2D-TEXT-SCENE-GUIDELINES.md` — 2D composition, typography, layers,
  animation, pre-rendered assets, deterministic exports.
- `3D-SCENE-GUIDELINES.md` — camera-relative orientation, warm-white
  lighting/exposure discipline, render-device evidence, 2D-over-3D
  registration, build traps.
- `SCENARIO-PLAYBOOKS.md` — matrix/equation layouts, selection states,
  multi-resolution delivery, frame sequences and samples, narration
  allocation, derived documents, design-freeze measurement dictionary, review
  samples/proxies/head sample.
- `OPERATIONS-MISC.md` — no-VCS workspaces, multi-agent writers, Blender MCP
  bridge, GPU namespaces, browser/print review pages, tool-version traps.
- `INDEX.md` — routing and precedence for the companion documents.
- `schemas/` — JSON Schema contracts and canonical examples for project,
  assets, script, review, shots, shot design/graphics, graphic assets,
  captions, narration timing, manifest, and approvals.

Repository-level files: `README.md`, `LICENSE` (MIT), `VERSION`, `.gitignore`.
