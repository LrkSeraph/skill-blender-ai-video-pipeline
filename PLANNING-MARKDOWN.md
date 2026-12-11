# Markdown Planning Sources

Version: 1.0.2

Depends on: `SKILL.md` (workflow and gates).
Required for: `plan`, `review`, `storyboard`; any stage that reads shot timing or narration.

Normative companion for `planning/script.md` and `planning/storyboard.md`.
These two files are the planning artifacts themselves. There is no JSON
projection, no JSON Schema, and no Markdown-to-JSON compiler.

`SKILL.md` is the authority for the workflow and stage gates;
`DATA-CONTRACTS.md` owns the remaining JSON contracts. This file is normative
for the Markdown syntax and for how later stages read these files. If this
file and `SKILL.md` disagree, `SKILL.md` wins and this file is corrected.

---

## 1. Scope

In scope, and Markdown-only:

- `planning/script.md` — the semantic narrative, section plan, narration, and
  fact claims.
- `planning/storyboard.md` — the shot timeline and shot intent.

Out of scope and still JSON:

- `project.json`, `assets.json`, `shot_design.json`, `shot_graphics.json`,
  `graphic_assets.json`, `captions.json`, `narration_timing.json`,
  `approval.json`, `manifest.json`.

The split follows the content. Script and storyboard are prose and repeated
short fields that a human rewrites constantly; a second JSON copy of them is
the paperwork this version removes. Layout geometry, frame-accurate subtitle
events, measured narration timing, and approval records are structural or
timing-dense and keep their machine contracts.

### What was removed

v1.0.2 removes:

- `planning/script.json`
- `planning/shots.json`
- `planning/script_review.json`
- `schemas/script.schema.json`
- `schemas/shots.schema.json`
- `schemas/script_review.schema.json`

Nothing regenerates them. A project must not keep a JSON copy "for the
tools"; that would restore the duplicate source of truth this amendment
removes.

### Trade-off

With no compiler, the timeline and reference checks that a tool could compute
are performed by the review and recorded in `approval.json`. The skill accepts
this cost to remove a whole artifact, a schema set, and a conversion step. The
existing blockout, encode, compose, and verify checks still compare produced
media against the storyboard's timings, so a missed gap or a wrong duration
does not silently reach delivery. A project may add its own local checking
script; the skill does not ship one and does not require one.

---

## 2. One source, no projection

``` text
planning/script.md ── review/approval ──> planning/script.md (final bytes)
                                          planning/approval.json (decision + review record)

planning/storyboard.md ── review/approval ──> planning/storyboard.md
                                              planning/approval.json

design/build/audio/compose/verify read the Markdown directly.
```

Rules:

- **S1 — One artifact.** The Markdown file is the only source for the script
  or storyboard. There is no derived JSON and no shadow copy.
- **S2 — The Markdown is the review document.** Reviewers read
  `script.md`/`storyboard.md`; no `*_preview.md` is generated.
- **S3 — Downstream reads it directly.** A stage that needs shot order,
  start/duration, mode, section, or narration references reads the storyboard
  (and, for narration text, the script). It does not wait for a compiled
  artifact.
- **S4 — Hashes and approvals use the Markdown.** `manifest.json` and
  `approval.json` hash the `.md` bytes.
- **S5 — The grammar is the contract.** The schema files are gone; this
  document defines the fields and relationships.
- **S6 — Review carries the checks.** The review checklist in §8 replaces the
  checks that a schema and compiler used to perform, and records its result in
  the approval record.

---

## 3. File roles

| File | Authored by | Authority | Read by |
|---|---|---|---|
| `planning/script.md` | writer / LLM | Narrative, sections, narration, facts | review, storyboard, design, audio/TTS, captions, compose |
| `planning/storyboard.md` | writer / LLM | Shot timeline and intent | review, design, build, blockout, audio timing, encode, compose, verify |
| `planning/approval.json` | reviewer / human | Approval and review record (sole decision source) | every gate |
| `planning/shot_design.json` | design / LLM | Per-shot implementation | build, blockout, render, generate |
| `planning/captions.json` | subtitle stage | Subtitle text and timing | ASS generation, compose |
| `planning/narration_timing.json` | audio stage | Measured narration timing | captions, compose |

`approval.json` holds the review results; the script and storyboard do not
carry their own status fields. A review note is not a second approval
authority.

---

## 4. Common grammar

### 4.1 Encoding and structure

- UTF-8, no BOM. LF preferred; CRLF accepted.
- The first non-empty line is `---` (front matter), closed by another `---`.
- `#` is the document title; `##` is a section; `###` is a shot (storyboard
  only).
- No HTML beyond whole-line comments, no includes, no templating, no YAML
  nesting.

### 4.2 Front matter

A flat `key: value` block:

``` markdown
---
title: Example Video
target_duration: 2:00
language: en
---
```

- One key per line, first `:` separates key and value.
- Keys are `[a-z][a-z0-9_]*`. No nesting, lists, or multi-line values; a list
  belongs in a table.
- Values are trimmed strings; matching quotes are removed.
- Blank lines and lines starting with `#` are ignored.
- There is no `kind` or `schema_version` field: the filename identifies the
  artifact, and there is no schema version to declare.
- Unknown keys are ignored. They are not evidence and no stage may depend on
  them.

### 4.3 Comments

A line that is entirely `<!-- ... -->` is a writer comment. A multi-line
comment block works the same way. Comments are for humans; no stage reads
them.

``` markdown
<!-- Client asked about a close-up opening; answered in the review. -->
```

An inline `<!-- ... -->` inside a narration line is literal text.

### 4.4 Identifiers

- Section, shot, narration, caption, and continuity IDs match
  `[A-Za-z0-9][A-Za-z0-9_.-]*`. IDs are case-sensitive: `S001` and `s001` are
  different IDs. A v1.0.1 ID outside this set must be normalized during
  migration, with every reference updated.
- IDs are stable across edits. Renaming an ID is a new identity and
  invalidates references and approvals.
- Section, shot, and narration IDs are unique within the project.
- IDs are authored, never derived from position or title.

### 4.5 Time

| Form | Example | Meaning |
|---|---|---|
| `mm:ss` / `mm:ss.f` | `0:06`, `2:00`, `0:00.5` | minutes, seconds, optional fraction (1–3 digits) |
| `hh:mm:ss` / `hh:mm:ss.f` | `1:02:03`, `1:02:03.5` | hours, minutes, seconds, optional fraction (1–3 digits) |
| `N.NNs` | `12.5s` | seconds with optional decimals |
| `Nf` | `144f` | exact frames |

`1:30` is 90 seconds, not 1 hour 30 minutes.
Zero-padding is optional (`0:6` and `0:06` are equivalent). `Nf` is a
non-negative integer frame count.

Times are read at `project.json` `target.fps`
(`numerator / denominator`). Choose times that land on a whole frame at that
rate:

``` text
at 24/1 fps:  0:06 = 144f   0:12 = 288f   0:00.5 = 12f   2:00 = 2880f
at 24/1 fps:  0:00.1 = 2.4f  -> invalid; resolve in the storyboard (for example 3f or 0:00.125)
```

A time that does not land on a whole frame is a storyboard defect. Fix the
time; never change the project frame rate to make a time fit.

### 4.6 Lists

Inline lists split on an ASCII comma, a full-width comma, or an ideographic
comma (`、`). Items are whitespace-trimmed and empty items are dropped. This
applies to `Assets` and `Elements`.

Identifier lists (`Narration`, `Captions`) use the same separators but each
item is an identifier only.

### 4.7 CJK

Narration is UTF-8 prose. A wrapped narration continuation is joined to the
previous line with a space, except when the previous line ends with a CJK
character or the continuation starts with one, in which case no space is
inserted. Do not insert a manual space between CJK characters.

### 4.8 Prose is not machine-read

There is no parser in the skill. The grammar is deliberately regular so a
human, an LLM, or a project-local helper can read it. That is also why the
grammar is strict: a malformed line is visible in review, rather than being
silently dropped by a tool.

### 4.9 Language of the artifacts

The script and storyboard are written in the language the user reviews in:
the language of the brief and the review conversation, not necessarily
English.

- `script.md` declares `language` (BCP 47) in front matter; it is required.
- `storyboard.md` declares the same `language`; a mismatch is a review defect.
- All human-facing prose is in that language: title, section titles,
  narration, facts, visual/camera/motion intent, notes, and review feedback.
- Structural tokens stay canonical: IDs, timecodes, production-mode values,
  and label keys. The CJK label, header, and fact-status aliases in this
  document are allowed; use one form consistently within a document.
- Do not default to English when the user writes another language. A document
  the user cannot comfortably review is not reviewable.

---

## 5. script.md

### 5.1 Skeleton

``` markdown
---
title: Example Video
central_message: One-sentence core message.
audience: Target audience.
narrative_approach: How the narrative is built.
target_duration: 2:00
language: en
narrator: narrator
---

# Example Video

## Outline

| Section | Duration | Purpose | Assets |
|---|---|---|---|
| sec001 | 0:12 | Purpose of this section. | asset_example_01 |

## sec001 · Section One Title

> [n001] First narration line.
> [n002] Second narration line.

**Facts**

- [confirmed] A verified claim. (source: Source reference)
- [assumption] An assumption recorded as such.
```

### 5.2 Front matter keys

| Key | Required | Meaning |
|---|---|---|
| `title` | yes (front matter wins; H1 is a fallback) | Project title |
| `central_message` | no | The one idea the video leaves behind |
| `audience` | no | Who this is for |
| `narrative_approach` | no | How the argument is built |
| `target_duration` | no | Planning target; the storyboard must hit it |
| `language` | yes | BCP 47 tag for all prose, review, TTS, and subtitles |
| `narrator` | no | Default speaker ID |
| `default_speaker` | no | Alias of `narrator`; use one |

`target_duration` is a planning target, not a measured narration duration.
The storyboard's actual duration is checked against it in review.

### 5.3 Outline table

Exactly one `## Outline` section, before the first content section. `outline`
is therefore a reserved section ID.

``` markdown
| Section | Duration | Purpose | Assets |
|---|---|---|---|
| sec001 | 0:12 | Purpose of this section. | asset_example_01, asset_example_02 |
```

- Four columns, in this order. `## 大纲` and the header
  `| 章节 | 时长 | 目的 | 素材 |` are accepted equivalents.
- Every content section has exactly one row; every row has a section.
- `Duration` is a planning estimate, not a measured narration duration.
- `Purpose` is required and reviewed.
- `Assets` names inventory IDs, not filenames.
- Row order is authoring order; section order in the body is the narrative
  order.

### 5.4 Sections

``` markdown
## <section_id> · <title>
```

- `·` is U+00B7 with one space on each side; the title is the rest of the
  line and may contain a second middle dot.
- A section ends at the next `##` heading or end of file.
- Section order is the narrative order.

### 5.5 Narration

``` markdown
> [n001] First narration line.
> [n002 | host] Second narration line,
> continued on a second line.
```

- Each unit starts with `[narration_id]`; `| speaker_id` optionally overrides
  the section or document speaker.
- A following `>` line without an ID continues the unit.
- A blank line or a line without `>` ends the block.
- IDs are globally unique.
- Keep narration to spoken text: no subtitle styling, render notes, or camera
  directions.
- Speaker resolution: unit `| speaker` → section `Speaker`/`讲述人` → front
  matter `narrator`/`default_speaker` → `narrator`.
- Subtitle text is not authored here. `captions.json` remains the sole
  subtitle source.
- Per-narration duration estimates are intentionally not authored. The section
  duration is the planning estimate; measured duration arrives in
  `narration_timing.json`. A per-line note belongs in `**Notes**`, not in a
  machine field.

### 5.6 Facts

``` markdown
- [confirmed] A verified claim. (source: Source reference)
- [assumption] An assumption recorded as such.
- [needs_verification] A claim still to verify. (source: Pending source)
```

| Status | Chinese alias | Meaning |
|---|---|---|
| `confirmed` | `已证实` | Verified against a named source |
| `assumption` | `假设` | Stated as an assumption; not a factual claim |
| `needs_verification` | `待核实` | Unresolved; review must resolve or remove it |

The optional trailing `(source: ...)` records the source. A `confirmed` fact
without a source is a review defect. `review` owns factual verification; the
writer does not mark something confirmed without evidence.

The facts block ends at the next label, heading, narration block, or
non-bullet line. A bullet after that point is prose and must be moved into the
block or into a comment.

### 5.7 Notes and speaker

`**Notes**: ...` (or `**备注**`) records production intent that is not
narration. `**Speaker**: id` (or `**讲述人**`) sets the section's default
speaker.

### 5.8 Strict body

Inside a section, only these constructs are recognized:

1. a narration blockquote;
2. a `**Facts**`/`**事实**` block;
3. `**Speaker**`, `**Notes**`, `**Facts**` labels and their CJK aliases;
4. blank lines and whole-line comments.

Write commentary in whole-line HTML comments. A stray paragraph is almost
always narration that lost its `>`.

### 5.9 What does not belong here

- Camera, lighting, materials, Blender geometry, AI prompts — those are
  `shot_design.json`.
- Subtitle text or timing — that is `captions.json`.
- Render paths, frame numbers, or output specs.
- A review status or approval field — that is `approval.json`.

---

## 6. storyboard.md

### 6.1 Skeleton

``` markdown
---
title: Example Video
language: en
---

# Example Video — Storyboard

## sec001 · Section One Title

### s001 · 0:00 · 0:06 · footage

**Visual**: Visual description placeholder.
**Elements**: element A, element B
**Camera**: Camera intent placeholder.
**Motion**: Motion intent placeholder.
**Transition**: dissolve 0:00.5
**Narration**: n001
**Continuity**: group_01
**Notes**: Optional production note.
```

### 6.2 Front matter

| Key | Required | Meaning |
|---|---|---|
| `title` | yes (front matter wins; H1 is a fallback) | Project title |
| `language` | yes | Must match `script.md`; all prose is in this language |

`fps`, resolution, and total duration are never authored here. The frame rate
and resolution come from `project.json`; the total duration is the last shot's
end.

### 6.3 Sections

``` markdown
## <section_id> · <title>
```

Every section ID exists in `script.md`. Every script section appears in the
storyboard; a missing one is a review defect. A storyboard section may contain
no shots, but that must be explained in review.

### 6.4 Shots

``` markdown
### <shot_id> · <start> · <duration> · <production_mode>
```

- `<start>` and `<duration>` follow §4.5.
- `<production_mode>` is `blender`, `ai_video`, `blender_ai`, `footage`, or
  `ffmpeg`.
- Shots appear in timeline order; the first starts at frame `0`.
- The timeline is contiguous: each shot's start equals the previous shot's
  end. A gap or overlap is a storyboard defect; author a shot if a deliberate
  empty beat is wanted.
- A shot belongs to the most recent `##` section.

### 6.5 Shot labels

`**Name**: value` or `**Name**：value` (full-width colon accepted). English is
canonical; CJK aliases are accepted.

| Label | CJK alias | Required | Meaning |
|---|---|---|---|
| `Visual` | `画面` | yes | One-line visual objective |
| `Elements` | `元素` | no | Main elements |
| `Camera` | `运镜` | no | Camera/framing intent |
| `Motion` | `运动` | no | Subject/component motion intent |
| `Transition` | `转场` | no | `cut` or `<type> <duration>` |
| `Narration` | `旁白` | no | Narration IDs from `script.md` |
| `Captions` | `字幕` | no | Caption event IDs from `captions.json` |
| `Continuity` | `连续性` | no | Continuity group ID |
| `Notes` | `备注` | no | Production note |

- Do not repeat a label in one shot.
- `Visual` is semantic intent, not an implementation. Coordinates, lighting
  values, animation curves, and AI prompts belong to `shot_design.json`.
- A non-`cut` transition needs a duration; an omitted transition is `cut`.
- A transition may not be longer than its shot.
- `Narration` IDs reference `script.md`. Each narration unit is bound to
  exactly one shot, in the section the unit belongs to.
- `Captions` is optional at storyboard time; the subtitle stage owns the final
  IDs.
- `Continuity` groups shots; it is not a timing constraint.

### 6.6 Timeline example at 24 fps

| Markdown | Frames |
|---|---|
| `### s001 · 0:00 · 0:06 · footage` | `[0, 144)` |
| `### s002 · 0:06 · 0:06 · blender` | `[144, 288)` |
| `### s003 · 0:12 · 0:18 · ai_video` | `[288, 720)` |

Intervals are left-closed, right-open. The last `end_frame` is the film
duration.

### 6.7 Target duration

The film duration is the last shot's end. It must equal
`project.json.target.duration_frames`. If a deliberate deviation is needed
(for example a review cut-down), record the exception in the approval
record's review notes; do not silently drift.

### 6.8 What does not belong here

- Subtitle text or timing — `captions.json`.
- Camera coordinates, lighting, materials, geometry, prompts — `shot_design.json`.
- `fps`, resolution, or total duration.
- Review status or approval — `approval.json`.

---

## 7. How downstream stages read these files

A stage that needs the timeline reads `storyboard.md` with these rules:

1. Read sections and shots in document order.
2. A shot's section is the nearest preceding `##` heading.
3. Convert `<start>` and `<duration>` at `project.json` `target.fps`; compute
   `end = start + duration`.
4. Read labels by their canonical names; apply the CJK aliases from §6.5.
5. Resolve `Narration` IDs against `script.md`; resolve `Captions` IDs against
   `captions.json`.
6. Treat the last shot's `end` as the film duration.

A stage that needs narration text reads the matching `[id]` unit from
`script.md`; it does not retype or paraphrase narration into another artifact.

There is no shared parser. A project-local reader is a few lines of regex or a
direct LLM read; it must implement this section, not invent a second grammar.
The design stage may record the shot timing it used in its own report, but the
storyboard remains the authority.

---

## 8. Review and gates

### 8.1 What the review records

The review is a small structured summary plus free-form notes, not a
twenty-key survey. The structured fields are the ones a later reader can act
on; human judgement lives in `notes`.

`planning/approval.json` stores one record per decision; once the script and
storyboard decisions both exist they live under `approvals[]`:

``` json
{
  "schema_version": "1.0.0",
  "approvals": [
    {
      "approval_id": "apr_script_001",
      "approved_by": "user",
      "approved_at": "2026-12-11T10:00:00Z",
      "decision": "approved",
      "status": "approved",
      "scope": ["script"],
      "artifact_hashes": {
        "planning/script.md": "sha256:..."
      },
      "review": {
        "language": "passed",
        "facts": "passed",
        "notes": "Readability, redundancy, audience fit, and brief consistency reviewed."
      },
      "feedback": ""
    },
    {
      "approval_id": "apr_storyboard_001",
      "approved_by": "user",
      "approved_at": "2026-12-11T12:00:00Z",
      "decision": "approved",
      "status": "approved",
      "scope": ["storyboard"],
      "artifact_hashes": {
        "planning/script.md": "sha256:...",
        "planning/storyboard.md": "sha256:..."
      },
      "review": {
        "language": "passed",
        "structure": "passed",
        "notes": "Timeline, coverage, narration binding, frames, modes, transitions, and semantic-only checks passed."
      },
      "feedback": ""
    }
  ]
}
```

- `language` (script): `script.md` declares the review language and all its
  prose is in it.
- `facts` (script): every `confirmed` fact has a source, and every
  `needs_verification` claim is resolved or named in `notes`.
- `language` (storyboard): `script.md` and `storyboard.md` declare the same
  `language`, and the storyboard prose is in it.
- `structure` (storyboard): the §8.3 structural checklist passed.
- `notes`: the reviewer's prose — readability, audience fit, redundancy,
  narrative coherence, brief fit, and any exception. A critical issue goes
  here, and `approved` is not used while it remains. `feedback` holds the
  user's verbatim rejection or revision reply; `review.notes` holds the
  reviewer's findings.
- Find the current decision for a `scope`: among the records whose `scope`
  contains that stage, the one with the latest `approved_at` is current; older
  records are historical. Do not select a record by matching hashes, because
  the storyboard record also hashes `planning/script.md` as an input and a
  revised artifact legitimately has several records in one scope. Validate the
  current record's `artifact_hashes` against the current bytes: the script
  record requires `planning/script.md`; the storyboard record requires
  `planning/script.md` and `planning/storyboard.md`, and includes
  `planning/captions.json` when caption references were checked. A missing
  required entry or a differing byte is a mismatch; extra entries are inputs
  the record also snapshotted, not lookup keys. If the current record's status
  is not `approved`, or its hash set mismatches, the artifact is not approved.
- A planning record's `review` carries `language` plus `facts` (script) or
  `structure` (storyboard). The schema rejects an empty object, but a non-empty
  object that omits those fields is still not a passed review; the prose gate
  applies.
- Record `passed` for `language`, `facts`, or `structure` when the condition
  holds; otherwise record `failed` and name the issue in `notes`.
- `approval_id` is unique within the file and `approved_at` is a full ISO-8601
  timestamp. The schema annotates the timestamp format but cannot enforce
  cross-record id uniqueness; a duplicate id is a review defect.

The script record stays readable after the storyboard record is written; a
later record never overwrites an earlier one. A single-decision project may
keep one top-level record; a file is either one top-level record or
`{schema_version, approvals[]}`, never both. `approval.json` is the sole
decision file.

The 15 structural checks remain in §8.3 as a review aid, but the record is one
`structure` status. Human dimensions are prose, not mandatory keys that create
exception branches for wording or judgement.

### 8.2 Script review aid

Review the script against these dimensions; record the outcome in `language`,
`facts`, and `notes`, not as a per-dimension status table:

| Dimension | What to check |
|---|---|
| Language | All prose is in the declared review language |
| Factual accuracy | Every `confirmed` fact has a source; `needs_verification` resolved or named |
| Logical consistency | Sections support the central message without contradiction |
| Narrative coherence | Section order and transitions make sense |
| Redundancy | No section repeats another's job without adding value |
| Readability | Narration reads aloud naturally in the target language |
| Audience fit | Vocabulary and pacing match the declared audience |
| Duration | Section estimates are plausible for the target |
| Brief consistency | Script matches the project brief and style |

A critical issue in any dimension blocks approval and belongs in `notes`.
Per-check issue lists and revision notes are prose lines in `notes`; there is
no separate structured-issues field.

### 8.3 Storyboard structural checks

These are the structural checks behind `review.structure`. Check them all;
record `passed` only when every one holds, otherwise record `failed` and name
the failure in `notes`.

| Check | Pass condition |
|---|---|
| Language | Both files declare the same `language`; all prose is in it |
| Unique IDs | Shot, section, and narration IDs unique and stable |
| First shot at zero | The timeline starts at frame `0` |
| Timeline contiguous | No gap or overlap; every start equals the previous end |
| Section coverage | Every script section has a storyboard section, and every storyboard section exists in the script |
| Outline duration | For each section, outline `Duration` equals the sum of that section's shot durations; the total also equals the target, or a recorded exception |
| Narration binding | Every narration unit is bound to exactly one shot, in its own section; no dangling narration IDs |
| Caption references | Every `Captions` ID resolves in `captions.json` |
| Subtitle timing | No two caption events occupy the same range, and caption timing is not duplicated |
| Target duration | Last shot end equals `project.json.target.duration_frames`, or a recorded exception |
| Whole frames | Every timecode lands on a whole frame at the project FPS |
| Production modes | Every shot names one of the five modes |
| Visual present | Every shot has a non-empty `Visual` line |
| Transition valid | A non-`cut` transition has a duration and is no longer than its shot; an omitted transition is `cut` |
| Semantic only | No coordinates, lighting, prompts, or subtitle text |

A failure blocks approval. An empty section is allowed only when its reason is
in `notes`.

### 8.4 What still catches mistakes later

The media gates remain the safety net:

- `blockout` renders the first/last frames and boundaries; a gap becomes
  visible as missing or duplicated content.
- `encode` reports actual frame counts and durations.
- `compose` and `verify` compare the final duration and shot order against the
  storyboard.
- `audio` checks narration allocation against the script.

The review is the planning-time check; the media stages are the delivery-time
check.

---

## 9. Invalidation and approval

| Change | Effect |
|---|---|
| Narration text or facts in `script.md` | Re-review; invalidate storyboard, design, captions, TTS, compose |
| Section duration or order in `script.md` | Re-review; invalidate storyboard and downstream timing |
| `storyboard.md` visual/camera/motion text | Invalidate design, build, blockout, render, generate (if used), encode, compose |
| `storyboard.md` timing or order | Invalidate design timing, captions, audio timing, encode, compose |
| `project.json` fps/resolution/duration | Revalidate storyboard timecodes and all frame-dependent media |
| Review notes in `approval.json` | No media invalidation; add a new approval record, never edit the old one |
| A JSON copy reappears | Defect: delete it and regenerate nothing; the Markdown is the source |

An approval is a byte snapshot of the Markdown. Any edit to the approved bytes
needs a new record; a record whose hash does not match the current file is a
hard failure. Review notes live in `approval.json`, so editing a note does not
touch the script bytes.

`manifest.json` records the Markdown path and hash, plus the hashes of the
structural artifacts. No derived script/storyboard artifact is tracked because
none exists.

---

## 10. Migration from v1.0.1

v1.0.2 removes the three planning JSON documents and their schemas. An
existing project must migrate before using this version.

**Archive rule.** Copy the three JSON documents to a location outside the
project (for example `../v1.0.2-pre-migration/`) before deleting the
in-project copies. The archive is an audit/rollback snapshot; the pipeline
never reads it. A copy under `planning/` is forbidden because it would become
a second source.

### 10.1 Script field map

| v1.0.1 `script.json` | v1.0.2 `script.md` |
|---|---|
| `title` | front matter `title` (or H1) |
| `central_message`, `audience`, `narrative_approach`, `language`, `narrator`, `target_duration` when present | same front matter key |
| `sections[].section_id`, `title` | `## <id> · <title>` |
| `sections[].purpose` | Outline `Purpose` |
| `sections[].estimated_frames` | Outline `Duration`, converted at project FPS or written as `Nf` |
| `sections[].source_assets` | Outline `Assets` |
| `sections[].facts[].claim`, `status`, `source` | `- [status] claim (source: ...)`; status aliases allowed |
| `narration[].id`, `section_id`, `speaker_id`, `text` | blockquote `[id \| speaker] text` under that section; omit the speaker when it is the default |
| `narration[].estimated_duration_frames` | not carried; the section duration is the planning estimate (a per-line estimate may be recorded in `Notes`) |

Set `language` to the user's review language. If a required field is absent
(`title`, `language`, `Purpose`, `Duration`), author it; never drop it.
Preserve IDs that match §4.4; normalize an ID outside that set and update
every reference. Normalization creates a new identity: record the old→new
mapping and create **new** approval records. Never edit an old approval to
match the new ID.

### 10.2 Storyboard field map

| v1.0.1 `shots.json` | v1.0.2 `storyboard.md` |
|---|---|
| `title` (or the script title) | front matter `title`; an H1 is optional |
| `shots[].shot_id`, `start_frame`, `duration_frames`, `production_mode` | `### <id> · <start> · <duration> · <mode>`; convert frames to timecode or write `Nf` |
| `section_id` | enclosing `##` section; create the heading when absent |
| section `title` (or the script section title) | the heading title in `## <id> · <title>` |
| `narration_ids` | `**Narration**` |
| `caption_ids` | `**Captions**` |
| `continuity_group` | `**Continuity**` |
| `transition_out.type`, `duration_frames` | `**Transition** type duration`; `cut` may omit the duration |
| `visual_objective` | `**Visual**` — required; author one when absent |
| `elements` | `**Elements**` |
| `camera_intent` | `**Camera**` |
| `motion_intent` | `**Motion**` |
| `notes` | `**Notes**` |
| `fps`, `resolution` | not copied; `project.json` is the authority |
| `duration_frames` | not copied; the last shot's end is the film duration |
| `end_frame` | derived from `start` + `duration`; not copied |
| `schema_version` | not copied; the Markdown has no schema version |

Set the same `language` as `script.md`.

- A script section with zero shots still gets a `##` heading in the storyboard
  and an explanation in `review.notes`; never drop it.
- `outline` is a reserved section ID. A v1.0.1 section using it must be
  renamed during migration, and every reference and approval updated.
- Old implementations may use aliases such as `visual_goal`, `camera`,
  `description`, or `facts[].text`. Map them to `Visual`, `Camera`, `Notes`,
  and the fact bullet before discarding the JSON.

### 10.3 Review and approval

Carry `script_review.json` into an `approvals[]` record as prose, not as copied
objects:

- `status` → the record `status`; use `approved` only when the old review was
  approved and no critical issue remains.
- `checks.factual_accuracy.status` → `review.facts`; if the check is absent,
  author `passed` only after confirming it against §8.2.
- `review.language`: the v1.0.1 review has no language check, so there is
  nothing to copy. Author `language` as `passed` (or `failed`) after confirming
  that `script.md` declares the review language and all prose is in it (§4.9);
  fix the script first if it is not.
- Every other `checks.<dimension>.status`, each `checks.<dimension>.issues[]`,
  and `revision_notes[]` → a line in `review.notes`, prefixed with the
  dimension name. `checks.duration.estimated_frames` is planning data and is
  not copied into a machine field.

Do not map object-valued checks directly to string fields. Keep the script
record when the storyboard approval is added; do not overwrite it. A migrated
record is historical: until a new approval supplies `review.language` and the
matching `facts`, it does not pass the §8.1 gate. Record that approval; never
edit the migrated record to add the fields.

### 10.4 Remove and regenerate

Delete the in-project JSON files and their schemas; review both Markdown files
against §8 and record new approvals citing their hashes; regenerate
`manifest.json` so it tracks the Markdown.

There is no automated converter. The migration is a one-time transcription of
fields that already exist, and it is the point at which the duplicate
paperwork disappears. A project that needs to stay on the old format stays on
the v1.0.1 release.

This is a breaking planning-format change. It is shipped as v1.0.2 because
that is the version under review, and the changelog marks the break
explicitly.

---

## 11. Forbidden constructs

- A generated `script.json`, `shots.json`, or `script_review.json`.
- A Markdown-to-JSON compiler, exporter, or cache.
- Writing the script or storyboard in a language the user cannot review, or
  defaulting to English when the user writes another language.
- A `*_preview.md` for a Markdown-authored artifact.
- Subtitle text or timing in `storyboard.md`.
- Camera coordinates, lighting values, material parameters, or AI prompts in
  `storyboard.md`.
- Authoring `fps`, resolution, or total duration in `storyboard.md`.
- A second grammar in a build script that disagrees with this document.
- Free prose in a script section or storyboard shot body.
- Renumbering IDs as a formatting change.
- Editing an approval record to match new bytes.

---

## 12. Examples

| Example | Purpose |
|---|---|
| `examples/markdown-planning/script.md` | English, two sections, facts, wrapped narration |
| `examples/markdown-planning/storyboard.md` | English, six shots, all five production modes, 2:00 at 24 fps |

The examples assume 24 fps. There is no accompanying `project.json`; the
project supplies the frame rate, and the examples are format references, not a
compilable fixture.

Write your own in the user's language and declare it in `language`; the
examples are English because the file structure is language-independent, and
the CJK aliases remain available (§4.7, §5.6).
