# Blender AI Video Pipeline — Agent Skill

A reproducible, incremental pipeline for AI-assisted video production with
Blender, FFmpeg, and optional AI video generation. It defines 13 stages, their
gates, and machine-readable data contracts so a long video can be planned,
built, rendered, composed, and revised without redoing unrelated work.

**Skill version:** `v1.0.1` (see `VERSION`, the `v1.0.1` tag, and `CHANGELOG.md`).
All skill documents in this release carry `Version: 1.0.1`.

## What it covers

- **Workflow**: `inventory → plan → review → storyboard → design → build →
  blockout → render → generate (optional) → encode → audio → compose → verify`.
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
| `SKILL.md` | Entry point; workflow, 13 stages, gates, data contracts, approval integrity |
| `INDEX.md` | When to read which companion; precedence rules |
| `2D-TEXT-SCENE-GUIDELINES.md` | 2D composition, typography, animation, asset exports |
| `3D-SCENE-GUIDELINES.md` | 3D orientation, lighting/exposure, device evidence, build traps |
| `BLENDER-MCP-BRIDGE.md` | Bridge protocol, clients, preflight, build/render execution, GUI-child launch, troubleshooting |
| `SCENARIO-PLAYBOOKS.md` | Matrix/equation layouts, selection states, samples, measurement dictionary, review samples |
| `OPERATIONS-MISC.md` | Environment-specific operations and tool-version traps |
| `schemas/` | JSON Schema contracts + canonical examples (`schemas/README.md`) |
| `scripts/` | Reusable bridge/render tooling + command reference (`scripts/README.md`) |

## Use with an agent

Copy (or symlink) this directory into your agent's skills directory. For a
workspace that loads skills from `.skills/`:

```bash
mkdir -p .skills
cp -R blender-ai-video-pipeline .skills/
```

Then start with `SKILL.md`; `INDEX.md` routes to the companion that matches the
task. The pipeline does not require every stage: shots select a
`production_mode` (`blender`, `ai_video`, `blender_ai`, `footage`, `ffmpeg`).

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
   metrics live in `3D-SCENE-GUIDELINES.md` and `SCENARIO-PLAYBOOKS.md` §9.
4. **Incremental by default.** Changing one input invalidates only dependents.
5. **Human review at boundaries.** Approvals are byte snapshots in one record;
   a changed byte or a changed decision needs a new record.
6. **Lightweight process.** Reading a companion is a routing decision, not a new
   stage.
7. **Scripts implement, documents govern.** A tool that disagrees with its
   owning reference is a defect; running a command never relaxes a gate.

## Versioning

- `VERSION` / git tags use `MAJOR.MINOR.PATCH` and identify the skill release;
  this release is `1.0.1`.
- Each document keeps its own `Version:` line; in this release all are
  `1.0.1`, and `INDEX.md` states the `SKILL.md` revision it covers.
- Schema changes are versioned deliberately; all JSON documents carry
  `schema_version`.

## License

MIT — see `LICENSE`.

## Contributing

Keep one rule in one owning file, do not add a stage for a new note, and when a
rule changes update the owning file plus `INDEX.md` routing if the trigger
changed. Bridge changes also update `BLENDER-MCP-BRIDGE.md` and the relevant
script in `scripts/` together. Run the validation commands in
`scripts/README.md` and verify `VERSION`/`INDEX.md` consistency before opening
a PR.
