# Document Dependencies

Version: 1.0.2

The dependency map for the packaged skill documents. It answers two questions:
which document must be read before a task, and which documents a rule depends
on. `SKILL.md` §0 is the entry-point contract; this file is the full graph.

A forward edge `A -> B` means **A depends on B**: A's rules cannot be executed
correctly without B. The `Required by` column is the reverse edge, derived
from the forward edges; it is a convenience, not a second source.

## Dependency matrix

| Document | Depends on | Required by |
|---|---|---|
| `SKILL.md` | `STAGES.md`, `PLANNING-MARKDOWN.md`, `DATA-CONTRACTS.md`, `PROJECT-LAYOUT.md`, `INCREMENTAL.md`, `2D-TEXT-SCENE-GUIDELINES.md`, `3D-SCENE-GUIDELINES.md`, `BLENDER-MCP-BRIDGE.md`, `SCENARIO-PLAYBOOKS.md`, `OPERATIONS-MISC.md` | `DATA-CONTRACTS.md`, `INCREMENTAL.md`, `PLANNING-MARKDOWN.md`, `PROJECT-LAYOUT.md`, `STAGES.md` |
| `STAGES.md` | `SKILL.md`, `PLANNING-MARKDOWN.md`, `DATA-CONTRACTS.md`, `INCREMENTAL.md`, `2D-TEXT-SCENE-GUIDELINES.md`, `3D-SCENE-GUIDELINES.md`, `BLENDER-MCP-BRIDGE.md`, `SCENARIO-PLAYBOOKS.md` | `2D-TEXT-SCENE-GUIDELINES.md`, `3D-SCENE-GUIDELINES.md`, `BLENDER-MCP-BRIDGE.md`, `SCENARIO-PLAYBOOKS.md`, `SKILL.md` |
| `PLANNING-MARKDOWN.md` | `SKILL.md` | `DATA-CONTRACTS.md`, `SKILL.md`, `STAGES.md` |
| `DATA-CONTRACTS.md` | `SKILL.md`, `PLANNING-MARKDOWN.md` | `2D-TEXT-SCENE-GUIDELINES.md`, `SKILL.md`, `STAGES.md` |
| `PROJECT-LAYOUT.md` | `SKILL.md` | `SKILL.md` |
| `INCREMENTAL.md` | `SKILL.md` | `SCENARIO-PLAYBOOKS.md`, `SKILL.md`, `STAGES.md` |
| `2D-TEXT-SCENE-GUIDELINES.md` | `STAGES.md`, `DATA-CONTRACTS.md`, `SCENARIO-PLAYBOOKS.md` | `SCENARIO-PLAYBOOKS.md`, `SKILL.md`, `STAGES.md` |
| `3D-SCENE-GUIDELINES.md` | `STAGES.md`, `BLENDER-MCP-BRIDGE.md`, `SCENARIO-PLAYBOOKS.md` | `BLENDER-MCP-BRIDGE.md`, `SCENARIO-PLAYBOOKS.md`, `SKILL.md`, `STAGES.md` |
| `BLENDER-MCP-BRIDGE.md` | `STAGES.md`, `3D-SCENE-GUIDELINES.md`, `SCENARIO-PLAYBOOKS.md`, `OPERATIONS-MISC.md` | `3D-SCENE-GUIDELINES.md`, `SCENARIO-PLAYBOOKS.md`, `SKILL.md`, `STAGES.md` |
| `SCENARIO-PLAYBOOKS.md` | `STAGES.md`, `2D-TEXT-SCENE-GUIDELINES.md`, `3D-SCENE-GUIDELINES.md`, `BLENDER-MCP-BRIDGE.md`, `INCREMENTAL.md` | `2D-TEXT-SCENE-GUIDELINES.md`, `3D-SCENE-GUIDELINES.md`, `BLENDER-MCP-BRIDGE.md`, `SKILL.md`, `STAGES.md` |
| `OPERATIONS-MISC.md` | — | `BLENDER-MCP-BRIDGE.md`, `SKILL.md` |

`INDEX.md`, `README.md`, and `CHANGELOG.md` are routing/release views, not
graph nodes. They may reference every document; they own no rule.

## Task routing

| Task | Must read |
|---|---|
| Executing any stage | `SKILL.md` §3 table + `STAGES.md` §3.N for that stage |
| `plan` | `STAGES.md` §3.3 + `PLANNING-MARKDOWN.md` §5 |
| `review` | `STAGES.md` §3.4 + `PLANNING-MARKDOWN.md` §8.2 |
| `storyboard` | `STAGES.md` §3.5 + `PLANNING-MARKDOWN.md` §6, §8.3 |
| `design` | `STAGES.md` §3.6 + `DATA-CONTRACTS.md` §5.5–§5.7 + `2D-TEXT-SCENE-GUIDELINES.md` for 2D shots; `3D-SCENE-GUIDELINES.md` for 3D keyframes |
| `build`, `blockout`, `render` | `STAGES.md` §3.7–§3.9 + `3D-SCENE-GUIDELINES.md`; `BLENDER-MCP-BRIDGE.md` for GUI paths |
| `generate` | `STAGES.md` §3.10 |
| `encode` | `STAGES.md` §3.11 |
| `audio` | `STAGES.md` §3.12 + `DATA-CONTRACTS.md` §5.9 |
| `compose` | `STAGES.md` §3.13 + `DATA-CONTRACTS.md` §5.8 |
| `verify` | `STAGES.md` §3.14 + `INCREMENTAL.md` §6.1 |
| Authoring/validating JSON | `DATA-CONTRACTS.md` §5.N + the matching schema |
| Path or artifact placement | `PROJECT-LAYOUT.md` §4 |
| Rerun/invalidation decision | `INCREMENTAL.md` §6 |
| Approval record | `SKILL.md` §7 + `PLANNING-MARKDOWN.md` §8 |
| 2D scene composition | `2D-TEXT-SCENE-GUIDELINES.md` + `SCENARIO-PLAYBOOKS.md` §1–§2 |
| High-variance scenario | `SCENARIO-PLAYBOOKS.md` |

## Reading rule

Load the owner for the task, and only the owners the task needs. A task that
touches a document's subject without opening that document is incomplete even
if the output looks plausible.

The graph is maintained from the explicit `FILE.md §N` references in the
documents and the task map above. When a document gains or loses a normative
dependency, update its `Depends on:` banner and this matrix together; the
reverse column is kept consistent with the forward edges.
