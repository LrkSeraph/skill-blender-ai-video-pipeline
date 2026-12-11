# Skill Index: When to Read What

Index version: 1.0.1 · covers skill 1.0.1

`SKILL.md` is the entry point and the authority for the workflow, stage
gates, and data contracts. It is readable on its own for planning-only work
and for stages with no designed 2D or 3D content. Read one companion when a
task matches its trigger; do not read every file by default.

## Files and roles

| File | Role | Read when | Authority |
|---|---|---|---|
| `SKILL.md` | Core workflow, 13 stages, gates, data contracts, approval integrity | Always, first | Authoritative; conflicts resolve here |
| `2D-TEXT-SCENE-GUIDELINES.md` | 2D composition, typography, layering, animation, blockout checklist | A shot has titles, cards, diagrams, labels, charts, formulas, code, or other designed text/graphics | Normative for 2D scenes |
| `3D-SCENE-GUIDELINES.md` | Camera-relative orientation, warm-white lighting/exposure, render-device evidence fields, 2D-over-3D text registration | A shot uses Blender geometry, EEVEE scenes, 3D slabs/cards, or rendered keyframes | Normative for 3D scenes; adds no stage |
| `BLENDER-MCP-BRIDGE.md` | Blender MCP TCP protocol, clients, preflight, build-script execution, GUI-child render launch, device evidence, bridge troubleshooting | A build or render uses the running GUI Blender; a bridge/GPU/device symptom appears | Normative for bridge mechanics; adds no stage, gate, or artifact |
| `SCENARIO-PLAYBOOKS.md` | High-variance recipes: matrix/equation layout, selection states, multi-resolution, frame sequences/samples, narration allocation, derived documents, design-freeze measurement contract (§9), review samples/proxies/head sample (§10) | A task matches a listed scenario | Normative for those scenarios |
| `OPERATIONS-MISC.md` | Environment-specific operations: no-git backup/diff, browser/print fallback, multi-agent writers, retrospectives, shell GPU-namespace symptom | The environment matches an entry (this Linux workstation, no VCS, local Chromium, concurrent agents, shell-launched render too slow) | Environment notes; adapts the environment and never relaxes a gate |
| `schemas/README.md` + `schemas/*.schema.json` | Machine-readable field structure and canonical examples | Authoring or validating one specific JSON contract | Structural only; semantics stay in `SKILL.md` |
| `scripts/README.md` + `scripts/*.py` | Runnable bridge/render tooling: client, preflight, build wrapper, GUI-child launch, evidence capture, scene inspection | Executing a bridge request, preflight, GUI build, GUI-child render, or evidence capture | Implements `BLENDER-MCP-BRIDGE.md`; code never relaxes a rule |

The Blender MCP bridge is a native part of v1.0.1: `BLENDER-MCP-BRIDGE.md`
documents the contract and `scripts/` provides the clients. Read it when the
GUI Blender is the build/render host; planning and non-Blender work do not
need it.

## Reading order by task

- **Planning only** (inventory → review → storyboard): `SKILL.md` §3.2–§3.5,
  §5, §8.
- **Design with 2D graphics**: `SKILL.md` §3.6 + `2D-TEXT-SCENE-GUIDELINES.md`
  + `SCENARIO-PLAYBOOKS.md` §1–§2 for matrix/equation and selection states.
- **Design freeze / keyframe acceptance**: `SKILL.md` §3.6 +
  `SCENARIO-PLAYBOOKS.md` §9 (metric dictionary) +
  `3D-SCENE-GUIDELINES.md` §1–§6 when the frame is rendered from Blender +
  `2D-TEXT-SCENE-GUIDELINES.md` §5 and §13 for composition checklist items.
- **3D build**: `SKILL.md` §3.7, §3.9 + `3D-SCENE-GUIDELINES.md` +
  `BLENDER-MCP-BRIDGE.md` §1–§6, §12 + `scripts/README.md` for the client and
  build wrapper. Read `OPERATIONS-MISC.md` §4 only when the shell-launched
  render is unexpectedly slow or the GPU is idle.
- **3D render**: `SKILL.md` §3.9 + `BLENDER-MCP-BRIDGE.md` §4, §7, §12–§13 +
  `3D-SCENE-GUIDELINES.md` §4–§5 + `scripts/README.md` for preflight,
  GUI-child launch, and evidence capture.
- **Bridge or GPU failure**: `BLENDER-MCP-BRIDGE.md` §10 first, then §2 for
  setup and §7.4 for device evidence; `OPERATIONS-MISC.md` §4 only for the
  workstation-specific namespace symptom.
- **Approval recording or review page**: `SKILL.md` §7 +
  `SCENARIO-PLAYBOOKS.md` §6.
- **Review sample, low-res proxy, or head sample**: `SKILL.md` §7 +
  `SCENARIO-PLAYBOOKS.md` §10; rendered-frame checks also read
  `3D-SCENE-GUIDELINES.md` §5.
- **Environment failure** (no git, browser/PDF, shell GPU namespace):
  `OPERATIONS-MISC.md` first, then the owning file for the contract.
- **Multi-agent production**: `OPERATIONS-MISC.md` §2 + `SKILL.md` §7, §12.6.
- **Schema authoring**: `schemas/README.md`, then only the schema for the
  document being authored.

## Precedence and exceptions

1. `SKILL.md` wins over every companion when they conflict; record the
   conflict and the chosen exception.
2. `2D-TEXT-SCENE-GUIDELINES.md`, `3D-SCENE-GUIDELINES.md`,
   `BLENDER-MCP-BRIDGE.md`, and `SCENARIO-PLAYBOOKS.md` are normative within
   their scope. A deliberate exception needs its reason, the affected artifact
   revision (or `layout_revision` for visual layout), and validation evidence.
3. `OPERATIONS-MISC.md` describes this environment, not the contract. Never
   cite it to relax a gate; record the deviation where the owning artifact
   records decisions.
4. Do not copy a rule into a second file. Link to the owning file and change
   the rule once. Bridge mechanics are owned by `BLENDER-MCP-BRIDGE.md`; 3D
   acceptance metrics are owned by `3D-SCENE-GUIDELINES.md` and
   `SCENARIO-PLAYBOOKS.md` §9. If two files state the same threshold, one of
   them is wrong; find and fix it.
5. `scripts/` implements `BLENDER-MCP-BRIDGE.md`. A script that disagrees with
   the guide is a defect; the guide is the rule owner. A project may copy or
   adapt a script, but not fork the protocol.
6. A generated or derived document (review page, summary, README status,
   manifest counts) is a view of an authoritative artifact. When they
   disagree, the authoritative artifact wins and the view is regenerated.

## What this index does not contain

- No rules, thresholds, or commands; those live in the owning file.
- No per-shot or per-project state; that belongs in `planning/`,
  `reports/`, and `manifest.json`.
- No new mandatory stage or artifact. Reading a companion is a task-time
  routing decision, not a workflow step.
