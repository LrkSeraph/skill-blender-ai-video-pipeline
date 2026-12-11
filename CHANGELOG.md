# Changelog

All notable changes to this skill are recorded here. The version applies to
the skill release and to the documents it packages (`VERSION`, git tags, and
each document's `Version:` line).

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
