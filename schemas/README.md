# JSON Contract Schemas

Structural JSON Schemas for the data contracts in `SKILL.md` §5.

- Each file is a JSON Schema (draft 2020-12) whose `examples[0]` is the canonical example for that contract.
- The schema carries field names, nesting, and value types. Semantic rules, required relationships, and validation policy remain in `SKILL.md`; the schema does not replace them.
- `required` is deliberately limited to `schema_version`, and `additionalProperties` is `true`, so the schema does not invent constraints that the skill does not state.
- Load only the schema for the document being authored or validated.

| Contract | Schema |
|---|---|
| `project.json` | `project.schema.json` |
| `assets.json` | `assets.schema.json` |
| `script.json` | `script.schema.json` |
| `script_review.json` | `script_review.schema.json` |
| `shots.json` | `shots.schema.json` |
| `shot_design.json` | `shot_design.schema.json` |
| `shot_graphics.json` | `shot_graphics.schema.json` |
| `graphic_assets.json` | `graphic_assets.schema.json` |
| `captions.json` | `captions.schema.json` |
| `narration_timing.json` | `narration_timing.schema.json` |
| `approval.json` | `approval.schema.json` |
| `manifest.json` | `manifest.schema.json` |
