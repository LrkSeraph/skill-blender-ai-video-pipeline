# Project Layout

Version: 1.0.3

Depends on: `SKILL.md` (artifact names and workflow).
Required for: project initialization; path and artifact placement checks.

Recommended project tree and path conventions for `SKILL.md` §4. This
file owns the layout; workflow and gates stay in `SKILL.md`.

---

## 4. Project Structure

Recommended layout:

``` text
project/
├── SKILL.md
├── 2D-TEXT-SCENE-GUIDELINES.md
├── SCENARIO-PLAYBOOKS.md
├── INDEX.md
├── 3D-SCENE-GUIDELINES.md
├── OPERATIONS-MISC.md
├── PLANNING-MARKDOWN.md
├── STAGES.md
├── DATA-CONTRACTS.md
├── PROJECT-LAYOUT.md
├── INCREMENTAL.md
├── DEPENDENCIES.md
├── project.json
├── manifest.json
├── schemas/                    # Canonical JSON contract schemas
│
├── input/
│   ├── assets/
│   ├── references/
│   └── assets_index.json
│
├── graphics/
│   ├── source/                 # Editable SVG or other deterministic sources
│   ├── prerendered/            # Transparent PNG/SVG exports
│   └── previews/               # Contact sheets and validation previews
│
├── planning/
│   ├── assets.json
│   ├── script.md               # Authored source and review document
│   ├── storyboard.md           # Authored shot timeline
│   ├── shot_design.json
│   ├── shot_graphics.json
│   ├── graphic_assets.json
│   ├── captions.json
│   └── approval.json           # Approval file; one record per decision
│
├── scenes/
│   └── s001.blend
│
├── scripts/
│   ├── build_shot_*.py
│   ├── generate_ass.py
│   ├── encode_shots.sh
│   ├── compose.sh
│   └── verify.py
│
├── controls/
│   └── s001/
│       └── rev_001/
│           ├── depth/
│           ├── normal/
│           ├── segmentation/
│           ├── pose/
│           └── mask/
│
├── previews/
│   └── s001/
│
├── generated/
│   └── s001/
│       ├── candidates/
│       └── selected/
│
├── frames/
│   └── s001/
│       └── rev_001/
│
├── video/
│   ├── shots/
│   └── final/
│
├── audio/
│   ├── narration/
│   ├── narration_timing.json
│   ├── music/
│   ├── sfx/
│   └── mix/
│
├── composition/
│   ├── captions/
│   │   └── captions.ass
│   └── config/
│       └── fonts/
│
├── reports/
│   ├── inventory_report.json
│   ├── blockout_report.json
│   ├── design_freeze_report.json
│   └── verify_report.json
│
├── retros/                     # Per-agent retrospectives; distilled into the main session
│
└── cache/
```

Paths in project metadata are relative to the project root unless an external path is explicitly required. Outputs are organized by shot and revision; previous revisions must remain available.

The layout above describes the project workspace; the skill documents listed at
the top are the packaged references. The skill package also ships reusable
bridge and render tooling in its own `scripts/` directory; that directory is
not a project artifact directory. Copy or reference it as needed and read
`BLENDER-MCP-BRIDGE.md` §3 and `scripts/README.md`.

`planning/captions.json` is the authoritative subtitle source; `composition/captions/captions.ass` is derived and must never become the source of truth.

---
