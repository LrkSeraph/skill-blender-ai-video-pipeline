# JSON Contract Schemas

Structural JSON Schemas for the remaining JSON contracts:
`DATA-CONTRACTS.md` §5 owns project/assets/shot design/graphics/registry/
captions/narration timing, `INCREMENTAL.md` §6.1 owns the manifest, and
`SKILL.md` §7 plus `PLANNING-MARKDOWN.md` §8 own approval. The script and
storyboard are Markdown and have no schema.

- Each file is a JSON Schema (draft 2020-12) whose `examples[0]` is the canonical example for that contract.
- The schema carries field names, nesting, and value types. Semantic rules stay with the owner: `DATA-CONTRACTS.md` §5, `INCREMENTAL.md` §6.1, and `SKILL.md` §7 plus `PLANNING-MARKDOWN.md` §8; the schema does not replace them.
- Most schemas keep `required` limited to `schema_version` and set
  `additionalProperties` to `true`. The approval file is stricter: it is
  either one top-level record, requiring `approval_id`, `scope`, `status`, and
  `artifact_hashes`, or `{schema_version, approvals[]}`; mixing the two forms
  is invalid, and an empty `review` object or an empty `approvals[]` is
  rejected. Cross-record `approval_id` uniqueness and a real timestamp in
  `approved_at` remain semantic rules stated in `PLANNING-MARKDOWN.md` §8.1;
  JSON Schema cannot enforce them, and `format` is annotated.
- Load only the schema for the document being authored or validated.
- The approval file may carry an `approvals[]` collection; each planning
  record carries a typed `review` summary and free-form notes.

| Contract | Schema |
|---|---|
| `project.json` | `project.schema.json` |
| `assets.json` | `assets.schema.json` |
| `shot_design.json` | `shot_design.schema.json` |
| `shot_graphics.json` | `shot_graphics.schema.json` |
| `graphic_assets.json` | `graphic_assets.schema.json` |
| `captions.json` | `captions.schema.json` |
| `narration_timing.json` | `narration_timing.schema.json` |
| `approval.json` | `approval.schema.json` |
| `manifest.json` | `manifest.schema.json` |
