# Skill Index: When to Read What

Index version: 1.0.0 · covers skill 1.0.0

`SKILL.md` is the entry point and the authority for the workflow, stage
gates, and data contracts. It is readable on its own for planning-only work
and for stages with no designed 2D or 3D content. Read one companion when a
task matches its trigger; do not read every file by default.

## Files and roles

| File | Role | Read when | Authority |
|---|---|---|---|
| `SKILL.md` | Core workflow, 13 stages, gates, data contracts, approval integrity | Always, first | Authoritative; conflicts resolve here |
| `2D-TEXT-SCENE-GUIDELINES.md` | 2D composition, typography, layering, animation, blockout checklist | A shot has titles, cards, diagrams, labels, charts, formulas, code, or other designed text/graphics | Normative for 2D scenes |
| `3D-SCENE-GUIDELINES.md` | Camera-relative orientation, warm-white lighting/exposure, render-device evidence, 2D-over-3D text registration | A shot uses Blender geometry, EEVEE scenes, 3D slabs/cards, or rendered keyframes | Normative for 3D scenes; adds no stage |
| `SCENARIO-PLAYBOOKS.md` | High-variance recipes: matrix/equation layout, selection states, multi-resolution, frame sequences/samples, narration allocation, derived documents, design-freeze measurement contract (§9), **review samples/proxies/head sample (§10)** | A task matches a listed scenario | Normative for those scenarios |
| `OPERATIONS-MISC.md` | Environment-specific operations: no-git backup/diff, browser/print fallback, MCP bridge bootstrap, GPU namespace, multi-agent writers, retrospectives | The environment matches an entry (this Linux workstation, no VCS, local Chromium, GUI Blender bridge, concurrent agents) | Environment notes; adapts the environment and never relaxes a gate |
| `schemas/README.md` + `schemas/*.schema.json` | Machine-readable field structure and canonical examples | Authoring or validating one specific JSON contract | Structural only; semantics stay in `SKILL.md` |

The `blender-mcp` skill (separate skill directory) owns the Blender MCP bridge
protocol, the GUI-child render recipe, and bridge troubleshooting. This
pipeline skill references it for bridge mechanics; it does not duplicate
them.

## Reading order by task

- **Planning only** (inventory → review → storyboard): `SKILL.md` §3.2–§3.5,
  §5, §8.
- **Design with 2D graphics**: `SKILL.md` §3.6 + `2D-TEXT-SCENE-GUIDELINES.md`
  + `SCENARIO-PLAYBOOKS.md` §1–§2 for matrix/equation and selection states.
- **Design freeze / keyframe acceptance**: `SKILL.md` §3.6 +
  `SCENARIO-PLAYBOOKS.md` §9 (metric dictionary) +
  `3D-SCENE-GUIDELINES.md` §1–§6 when the frame is rendered from Blender +
  `2D-TEXT-SCENE-GUIDELINES.md` §5 and §13 for composition checklist items.
- **3D build or render**: `SKILL.md` §3.7, §3.9 + `3D-SCENE-GUIDELINES.md` +
  `OPERATIONS-MISC.md` §3–§4 (bridge, GPU) + the `blender-mcp` skill.
- **Approval recording or review page**: `SKILL.md` §7 +
  `SCENARIO-PLAYBOOKS.md` §6.
- **Review sample, low-res proxy, or head sample**: `SKILL.md` §7 +
  `SCENARIO-PLAYBOOKS.md` §10; rendered-frame checks also read
  `3D-SCENE-GUIDELINES.md` §5.
- **Environment failure** (no git, browser/PDF, bridge, GPU namespace):
  `OPERATIONS-MISC.md` first, then the owning skill for the contract.
- **Multi-agent production**: `OPERATIONS-MISC.md` §2 + `SKILL.md` §7, §12.6.
- **Schema authoring**: `schemas/README.md`, then only the schema for the
  document being authored.

## Precedence and exceptions

1. `SKILL.md` wins over every companion when they conflict; record the
   conflict and the chosen exception.
2. `2D-TEXT-SCENE-GUIDELINES.md`, `3D-SCENE-GUIDELINES.md`, and
   `SCENARIO-PLAYBOOKS.md` are normative within their scope. A deliberate
   exception needs its reason, the affected `layout_revision`, and validation
   evidence.
3. `OPERATIONS-MISC.md` describes this environment, not the contract. Never
   cite it to relax a gate; record the deviation where the owning artifact
   records decisions.
4. Do not copy a rule into a second file. Link to the owning file and change
   the rule once. If two files state the same threshold, one of them is
   wrong; find and fix it.
5. A generated or derived document (review page, summary, README status,
   manifest counts) is a view of an authoritative artifact. When they
   disagree, the authoritative artifact wins and the view is regenerated.

## What this index does not contain

- No rules, thresholds, or commands; those live in the owning file.
- No per-shot or per-project state; that belongs in `planning/`,
  `reports/`, and `manifest.json`.
- No new mandatory stage or artifact. Reading a companion is a task-time
  routing decision, not a workflow step.
