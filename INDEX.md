# Skill Index: When to Read What

Index version: 1.0.3 · covers skill 1.0.3

`SKILL.md` is the entry point and the authority for the workflow, stage list,
execution model, review, and gate summary. Stage detail is in `STAGES.md`;
the Markdown planning contract is in `PLANNING-MARKDOWN.md`; JSON contracts
are in `DATA-CONTRACTS.md`. Read the owning companion for the task; read only
the owners the task needs, never unrelated ones. `DEPENDENCIES.md` is the
document reference graph and task routing.

## Files and roles

| File | Role | Read when | Authority |
|---|---|---|---|
| `SKILL.md` | Core workflow, 13-stage table, execution model, review/approval, gate summary; stage and contract detail split into companions | Always, first | Workflow, stage list, execution model, checkpoints; within a companion's scope, the companion controls |
| `DEPENDENCIES.md` | Document reference graph and task routing | Selecting which owner to load | Map only; no rule |
| `PLANNING-MARKDOWN.md` | Markdown planning conventions for `planning/script.md` and `planning/storyboard.md`: required constructs, tolerated extras, the user-language rule, downstream reading rules, review checks | Planning, review, storyboard, or any stage that needs shot timing or narration references | Normative for the Markdown planning artifacts; adds no new stage, and defines the existing planning and storyboard gates |
| `STAGES.md` | Per-stage inputs, tasks, outputs, and stage-specific gates (§3.2–§3.14) | Executing a workflow stage | Normative for stage detail; `SKILL.md` owns the stage list, execution model, and gate summary |
| `DATA-CONTRACTS.md` | JSON contracts: project, assets, shot design/graphics, graphic registry, captions, narration timing (§5.1–§5.9) | Authoring or validating a JSON contract | Normative for JSON contract semantics; `SKILL.md` §5 indexes it |
| `PROJECT-LAYOUT.md` | Project tree, path conventions, revision layout | Initializing a project or checking where an artifact belongs | Normative for layout |
| `INCREMENTAL.md` | Manifest provenance, dependency graph, invalidation table, revision policy | Deciding what to rerun after a change | Normative for incremental execution |
| `2D-TEXT-SCENE-GUIDELINES.md` | 2D composition, typography, layering, animation, blockout checklist | A shot has titles, cards, diagrams, labels, charts, formulas, code, or other designed text/graphics | Normative for 2D scenes |
| `3D-SCENE-GUIDELINES.md` | Camera-relative orientation, warm-white lighting/exposure, render-device evidence fields, 2D-over-3D text registration | A shot uses Blender geometry, EEVEE scenes, 3D slabs/cards, or rendered keyframes | Normative for 3D scenes; adds no stage |
| `BLENDER-MCP-BRIDGE.md` | Blender MCP TCP protocol, clients, preflight, build-script execution, GUI-child render launch, device evidence, bridge troubleshooting | A build or render uses the running GUI Blender; a bridge/GPU/device symptom appears | Normative for bridge mechanics; adds no stage, gate, or artifact |
| `SCENARIO-PLAYBOOKS.md` | High-variance recipes: matrix/equation layout, selection states, multi-resolution, frame sequences/samples, narration allocation, derived documents, design-freeze measurement contract (§9), review samples/proxies/head sample (§10) | A task matches a listed scenario | Normative for those scenarios |
| `OPERATIONS-MISC.md` | Environment-specific operations: no-git backup/diff, browser/print fallback, multi-agent writers, retrospectives, shell GPU-namespace symptom | The environment matches an entry (this Linux workstation, no VCS, local Chromium, concurrent agents, shell-launched render too slow) | Environment notes; adapts the environment and never relaxes a gate |
| `schemas/README.md` + `schemas/*.schema.json` | Machine-readable field structure and canonical examples for the remaining JSON contracts; script and storyboard have no schema | Authoring or validating one specific JSON contract | Structural only; semantics stay in `DATA-CONTRACTS.md` |
| `scripts/README.md` + `scripts/*.py` | Runnable bridge/render tooling: client, preflight, build wrapper, GUI-child launch, evidence capture, scene inspection | Executing a bridge request, preflight, GUI build, GUI-child render, or evidence capture | Implements `BLENDER-MCP-BRIDGE.md`; code never relaxes a rule |

The Blender MCP bridge is a native part of the skill: `BLENDER-MCP-BRIDGE.md`
documents the contract and `scripts/` provides the clients. Read it when the
GUI Blender is the build/render host; planning and non-Blender work do not
need it.

The script and storyboard are Markdown: `PLANNING-MARKDOWN.md`
documents the required constructs, tolerated extras, and review checks. They have no JSON copy and no schema;
later stages read the Markdown directly.

## Reading order by task

- **Planning only** (inventory → review → storyboard): `SKILL.md` §3 +
  `STAGES.md` §3.2–§3.5 + `PLANNING-MARKDOWN.md`.
- **Design with 2D graphics**: `STAGES.md` §3.6 + `2D-TEXT-SCENE-GUIDELINES.md`
  + `SCENARIO-PLAYBOOKS.md` §1–§2 for matrix/equation and selection states.
- **Design freeze / keyframe acceptance**: `STAGES.md` §3.6 +
  `SCENARIO-PLAYBOOKS.md` §9 (metric dictionary) +
  `3D-SCENE-GUIDELINES.md` §1–§6 when the frame is rendered from Blender +
  `2D-TEXT-SCENE-GUIDELINES.md` §5 and §13 for composition checklist items.
- **3D build**: `STAGES.md` §3.7, §3.9 + `3D-SCENE-GUIDELINES.md` +
  `BLENDER-MCP-BRIDGE.md` §1–§6, §12 + `scripts/README.md` for the client and
  build wrapper. Read `OPERATIONS-MISC.md` §4 only when the shell-launched
  render is unexpectedly slow or the GPU is idle.
- **3D render**: `STAGES.md` §3.9 + `BLENDER-MCP-BRIDGE.md` §4, §7, §12–§13 +
  `3D-SCENE-GUIDELINES.md` §4–§5 + `scripts/README.md` for preflight,
  GUI-child launch, and evidence capture.
- **Bridge or GPU failure**: `BLENDER-MCP-BRIDGE.md` §10 first, then §2 for
  setup and §7.4 for device evidence; `OPERATIONS-MISC.md` §4 only for the
  workstation-specific namespace symptom.
- **Approval recording or review record**: `SKILL.md` §7 +
  `SCENARIO-PLAYBOOKS.md` §6; planning review checks are in
  `PLANNING-MARKDOWN.md` §8.
- **Review sample, low-res proxy, or head sample**: `SKILL.md` §7 +
  `SCENARIO-PLAYBOOKS.md` §10; rendered-frame checks also read
  `3D-SCENE-GUIDELINES.md` §5.
- **Environment failure** (no git, browser/PDF, shell GPU namespace):
  `OPERATIONS-MISC.md` first, then the owning file for the contract.
- **Multi-agent production**: `OPERATIONS-MISC.md` §2 + `SKILL.md` §7, §12.6.
- **Schema authoring**: `schemas/README.md`, then `DATA-CONTRACTS.md`, then
  only the schema for the document being authored.

## Precedence and exceptions

1. `SKILL.md` owns the workflow, stage list, execution model, and review
   checkpoints. Within its declared scope, the owning companion is normative;
   where §8 summarizes, the companion controls. Record any deliberate
   exception.
2. `2D-TEXT-SCENE-GUIDELINES.md`, `3D-SCENE-GUIDELINES.md`,
   `BLENDER-MCP-BRIDGE.md`, `PLANNING-MARKDOWN.md`, `STAGES.md`,
   `DATA-CONTRACTS.md`, `PROJECT-LAYOUT.md`, `INCREMENTAL.md`, and
   `SCENARIO-PLAYBOOKS.md` are normative within their scope. A deliberate
   exception needs its reason, the affected artifact revision (or
   `layout_revision` for visual layout), and validation evidence.
3. `OPERATIONS-MISC.md` describes this environment, not the contract. Never
   cite it to relax a gate; record the deviation where the owning artifact
   records decisions.
4. Do not copy a rule into a second file. Link to the owning file and change
   the rule once. Bridge mechanics are owned by `BLENDER-MCP-BRIDGE.md`; 3D
   acceptance metrics are owned by `3D-SCENE-GUIDELINES.md` and
   `SCENARIO-PLAYBOOKS.md` §9; Markdown planning conventions are owned by
   `PLANNING-MARKDOWN.md`; stage detail by `STAGES.md`; JSON contract
   semantics by `DATA-CONTRACTS.md`; layout by `PROJECT-LAYOUT.md`; and
   invalidation by `INCREMENTAL.md`. If two files state the same threshold,
   one of them is wrong; find and fix it.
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
