# Blender AI Video Pipeline — Agent Skill

A reproducible, incremental pipeline for AI-assisted video production with
Blender, FFmpeg, and optional AI video generation. It defines 13 stages, their
gates, Markdown planning artifacts, and JSON contracts where structure or
timing must be machine-checkable, so a long video can be planned, built,
rendered, composed, and revised without redoing unrelated work.

**Skill version:** `v1.0.4` (see `VERSION`, the release tag, and `CHANGELOG.md`).
Every packaged document that declares a version is `1.0.4`.

## What it covers

- **Workflow**: `inventory → plan → review → storyboard → design → build →
  blockout → render → generate (optional) → encode → audio → compose → verify`.
- **Markdown planning**: `planning/script.md` and `planning/storyboard.md` are
  the authored planning artifacts, written in the user's review language, with
  no JSON copy and no converter. Required lines are read; additional prose,
  headings, comments, and labels are welcome.
- **2D composition**: typography, cards, diagrams, formula layouts, layers,
  selection states, subtitle-safe areas, pre-rendered asset registers.
- **3D scenes**: camera-relative orientation, warm-white lighting and
  exposure discipline, render-device evidence, 2D-over-3D registration.
- **Blender MCP bridge**: TCP protocol, reusable client and preflight,
  build-script execution, GUI-child render launch, device evidence, and
  troubleshooting as a native capability.
- **Production contracts**: design freeze with measured acceptance, layout
  revisions, approval integrity, manifest/derived-document rules, incremental
  invalidation.
- **Operations**: no-VCS workspaces, multi-agent writers, browser/print review
  pages, shell GPU-namespace symptoms.

## Contents

| File | Role |
|---|---|
| `SKILL.md` | Entry point; workflow, 13-stage table, execution model, review/approval, gate summary |
| `INDEX.md` | When to read which companion; precedence rules |
| `DEPENDENCIES.md` | Document reference graph and task routing |
| `PLANNING-MARKDOWN.md` | Markdown planning conventions for the script and storyboard: required constructs, tolerated extras, language rule, downstream reading rules, review checks |
| `STAGES.md` | Per-stage inputs, tasks, outputs, and stage-specific gates |
| `DATA-CONTRACTS.md` | JSON data contracts for the structural and timing artifacts |
| `PROJECT-LAYOUT.md` | Project tree and path conventions |
| `INCREMENTAL.md` | Manifest, dependency graph, invalidation, and revision policy |
| `2D-TEXT-SCENE-GUIDELINES.md` | 2D composition, typography, animation, asset exports |
| `3D-SCENE-GUIDELINES.md` | 3D orientation, lighting/exposure, device evidence, build traps |
| `BLENDER-MCP-BRIDGE.md` | Bridge protocol, clients, preflight, build/render execution, GUI-child launch, troubleshooting |
| `SCENARIO-PLAYBOOKS.md` | Matrix/equation layouts, selection states, samples, measurement dictionary, review samples |
| `OPERATIONS-MISC.md` | Environment-specific operations and tool-version traps |
| `schemas/` | JSON Schema contracts + canonical examples (`schemas/README.md`) |
| `scripts/` | Reusable bridge/render tooling + command reference (`scripts/README.md`) |
| `examples/markdown-planning/` | English placeholder script/storyboard examples |

## Use with an agent

Copy (or symlink) this directory into a skills root your agent scans. DeepSeek
Harness scans `<project>/.dsh/skills/`, `<project>/.agents/skills/`,
`~/.dsh/skills/`, and `~/.agents/skills/`. For a project workspace:

```bash
mkdir -p .dsh/skills
cp -R blender-ai-video-pipeline .dsh/skills/
```

Then start with `SKILL.md`; `INDEX.md` routes to the companion that matches the
task. The pipeline does not require every stage: shots select a
`production_mode` (`blender`, `ai_video`, `blender_ai`, `footage`, `ffmpeg`).
Planning starts from `planning/script.md`; see
`examples/markdown-planning/` for one arrangement. The examples are
illustrations, not templates: extra prose, headings, comments, and labels are
allowed.

The Blender MCP bridge is included as `BLENDER-MCP-BRIDGE.md` and `scripts/`.
It is optional: use it when a running GUI Blender is the build/render host.
Projects that never use a GUI Blender can ignore the bridge files and scripts.

`scripts/` in this package is skill tooling. A project still keeps its own
`scripts/` for `build_shot_*.py`, ASS generation, encoding, and composition;
copy the tools you need or call them by path.

## Requirements

- Blender 5.x for `blender` / `blender_ai` shots. Current bridge validation is
  Blender 5.3.0 (live GUI + headless); 5.2.2 LTS is the earlier reference.
- The official MCP add-on (`bl_ext.lab_blender_org.mcp`) enabled in GUI mode
  when the bridge is used; installation and the preflight gate are in
  `BLENDER-MCP-BRIDGE.md` §2.2.1, and runtime source inspection is in §2.4.
- FFmpeg and FFprobe with libass for subtitles and composition.
- Python 3.12+ for validators and generators; the bridge scripts need 3.10+.
- Fonts you are licensed to bundle; the pipeline never assumes a specific font
  is redistributable.
- An AI video provider only when `ai_video` / `blender_ai` modes are used.

## Design principles

1. **Semantic, design, source, build, delivery are separate truths.** A derived
   artifact never silently becomes authoritative for its inputs.
2. **Measure, don't assert.** Design-freeze and keyframe acceptance use defined
   metrics with thresholds, not adjectives.
3. **One owner per rule.** Companions link to the owning file; no duplicated
   thresholds. Bridge mechanics live in `BLENDER-MCP-BRIDGE.md`; 3D acceptance
   metrics live in `3D-SCENE-GUIDELINES.md` and `SCENARIO-PLAYBOOKS.md` §9;
   stage detail lives in `STAGES.md` and JSON semantics in
   `DATA-CONTRACTS.md`.
4. **Incremental by default.** Changing one input invalidates only dependents.
5. **Human review at boundaries.** Approvals are byte snapshots with one record
   per decision (`approvals[]` when several); a changed byte or a changed
   decision needs a new record.
6. **Markdown is the planning source.** Script and storyboard are edited where
   they are reviewed; there is no derived JSON copy to keep in sync.
7. **Lightweight process.** Reading a companion is a routing decision, not a new
   stage.
8. **Scripts implement, documents govern.** A tool that disagrees with its
   owning reference is a defect; running a command never relaxes a gate.

## Roadmap

Prioritize a reliable end-to-end pipeline over broad feature coverage.

1. **Core data and validation.** JSON schemas for the remaining structural
   contracts; project directory initialization; asset inventory; Markdown
   review and timeline checks; manifest and content hashing; dependency
   tracking.
2. **Blender integration.** Scene configuration format; tested Blender Builder
   scripts; automated blockout rendering; final frame rendering; revisioned
   control-map generation.
3. **Media pipeline.** Shot encoding; shot concatenation; audio mixing; TTS
   adapter; narration timing metadata; ASS generation; FFmpeg composition;
   FFprobe validation.
4. **AI video integration.** Common AI Video Adapter; provider task management;
   candidate management; control-map integration; quality fallback; failure
   recovery.
5. **Incremental orchestration.** Dependency tracking; cache validation; stage
   invalidation; revision management; automated verification reports.

The first milestone is a complete video from Blender-rendered shots, narration,
ASS subtitles, and FFmpeg composition. AI video generation is then added as an
optional stage, not a mandatory dependency.

## Versioning

- `VERSION` / git tags use `MAJOR.MINOR.PATCH` and identify the skill release;
  this release is `1.0.4`.
- Each document keeps its own `Version:` line; in this release all are
  `1.0.4`, and `INDEX.md` states the `SKILL.md` revision it covers.
- Schema changes are versioned deliberately; all JSON documents carry
  `schema_version`. `script.md` and `storyboard.md` are Markdown and have no
  schema.

## License

MIT — see `LICENSE`.

## Contributing

Keep one rule in one owning file, do not add a stage for a new note, and when a
rule changes update the owning file plus `INDEX.md` routing if the trigger
changed. Bridge changes also update `BLENDER-MCP-BRIDGE.md` and the relevant
script in `scripts/` together. Run the validation commands in
`scripts/README.md` and verify `VERSION`/`INDEX.md` consistency before opening
a PR.
