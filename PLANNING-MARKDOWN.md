# Markdown Planning Sources

Version: 1.0.4

Depends on: `SKILL.md` (workflow and gates).
Required for: `plan`, `review`, `storyboard`; any stage that reads shot timing or narration.

Normative companion for `planning/script.md` and `planning/storyboard.md`.
These two files are the planning artifacts themselves. There is no JSON
projection, no JSON Schema, and no Markdown-to-JSON compiler.

This is a document convention, not a serialization schema. It names the small
set of lines a reader must find and how to find them. Everything else on the
page is ordinary Markdown: prose, headings, tables, comments, and extra labels
are allowed and are not errors.

`SKILL.md` is the authority for the workflow and stage gates;
`DATA-CONTRACTS.md` owns the remaining JSON contracts. This file is normative
for the Markdown conventions and for how later stages read these files. If this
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
short fields that a human rewrites constantly, so they are Markdown. Layout
geometry, frame-accurate subtitle events, measured narration timing, and
approval records are structural or timing-dense and keep their JSON contracts.

The format below is deliberately narrower than Markdown but wider than a
schema: the fields a stage needs are recognizable, and additional human
material is welcome on the page.

### Checks live in review

There is no compiler, so the timeline and reference checks are performed by
the review and recorded in `approval.json`. The blockout, encode, compose, and
verify checks still compare produced media against the storyboard's timings,
so a missed gap or a wrong duration does not silently reach delivery. A project
may add its own local checking script; the skill does not ship one and does not
require one.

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
- **S5 — Required content is recognizable.** There is no schema; this document
  names the lines a reader must find — the outline, section and shot headings,
  narration IDs, and labels — and how to read them. It does not restrict what
  else a section or shot may contain.
- **S6 — Review carries the checks.** The review checklist in §8 performs the
  timeline and reference checks and records its result in the approval record.
- **S7 — Extra content is allowed.** Prose, subheadings, tables, images,
  comments, extra labels, and extra front-matter keys are human context. A
  reader ignores them; a review does not reject them. Extra content is not
  evidence for a gate.
- **S8 — Examples are illustrations.** The examples show one arrangement, not
  a required template. Copy the required lines, not the layout; a different
  arrangement is valid when the required lines are present.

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

## 4. Common conventions

### 4.1 Encoding and structure

- UTF-8, no BOM. LF preferred; CRLF accepted. Blank lines may appear anywhere.
- Front matter is optional (§4.2). When used, it starts at the first non-empty
  line.
- `#` is the document title; later H1 headings are prose. `##` is a section
  only when it has the shape in §5.4/§6.3; otherwise it is an ordinary
  heading. `###` is a shot only when it has the shape in §6.4; otherwise it is
  an ordinary subheading.
- Extra heading levels, horizontal rules, lists, tables, images, links, and
  HTML comments are allowed anywhere they help a human reader.
- Fenced code blocks are human content; readers ignore their contents, so a
  heading or table shown inside one is not read as planning data.
- Raw HTML other than comments is not required by the format; do not rely on
  it for content a reader must see.
- The file is standalone: includes and templating are not read.

### 4.2 Front matter

Front matter is optional. When used it starts at the first non-empty line as a
`---` block:

``` markdown
---
title: Example Video
target_duration: 2:00
language: en
review_note: Optional extra key; readers ignore it.
---
```

- A missing front matter is not a defect. `title` falls back to the first H1,
  then to the filename stem.
- One key per line; the first `:` or `：` separates key and value. Recognized
  keys are matched case-insensitively; a line without a key and separator is
  ignored.
- Values are trimmed strings; matching quotes are removed. A list or
  multi-line value is not read; put a list in a table or in prose.
- Blank lines and lines starting with `#` inside the block are ignored.
- If the opening `---` is not closed before the first heading, it is not front
  matter; the file is read as ordinary Markdown and `language` must come from
  a `**Language**` line (§4.9).
- Unknown keys are allowed and ignored. They are not evidence and no stage may
  depend on them.
- There is no `kind` or `schema_version` field: the filename identifies the
  artifact, and there is no schema version to declare.

### 4.3 Comments

A line that is entirely `<!-- ... -->` is a writer comment. A multi-line
comment block works the same way. Comments may appear anywhere; no stage reads
them.

``` markdown
<!-- Client asked about a close-up opening; answered in the review. -->
```

An inline `<!-- ... -->` inside a narration line is literal text.

### 4.4 Identifiers

- Section, shot, narration, caption, and continuity IDs match
  `[A-Za-z0-9][A-Za-z0-9_.-]*`. IDs are case-sensitive: `S001` and `s001` are
  different IDs. An ID outside this set is invalid; normalize it and update
  every reference.
- IDs are stable across edits. Renaming an ID is a new identity and
  invalidates references and approvals.
- Section, shot, and narration IDs are unique within the project.
- IDs are authored, never derived from position or title.
- A `##` or `###` heading is a section or shot when the ID is followed by a
  separator; the only separator-free forms are the bare section ID (§5.4,
  §6.3). An H1 is never a section or shot. This keeps ordinary headings such
  as `## Background` out of the timeline.

### 4.5 Time

| Form | Example | Meaning |
|---|---|---|
| `mm:ss` / `mm:ss.f` | `0:06`, `2:00`, `0:00.5` | minutes, seconds, optional fraction (1–3 digits) |
| `hh:mm:ss` / `hh:mm:ss.f` | `1:02:03`, `1:02:03.5` | hours, minutes, seconds, optional fraction (1–3 digits) |
| `N.NNs` | `12.5s`, `12s` | seconds with optional decimals |
| `Nf` | `144f` | exact frames |

Surrounding whitespace is ignored. `1:30` is 90 seconds, not 1 hour 30
minutes. Zero-padding is optional (`0:6` and `0:06` are equivalent). `Nf` is a
non-negative integer frame count.

Times are read at `project.json` `target.fps` (`numerator / denominator`).
Choose times that land on a whole frame at that rate:

``` text
at 24/1 fps:  0:06 = 144f   0:12 = 288f   0:00.5 = 12f   2:00 = 2880f
at 24/1 fps:  0:00.1 = 2.4f  -> invalid; resolve in the storyboard (for example 3f or 0:00.125)
```

A time that does not land on a whole frame is a storyboard defect. Fix the
time; never change the project frame rate to make a time fit.

### 4.6 Lists

Inline lists split on an ASCII comma, a full-width comma, or an ideographic
comma (`、`). Items are whitespace-trimmed and empty items are dropped. This
applies to `Assets`, `Elements`, `Narration`, and `Captions`.

Identifier lists (`Narration`, `Captions`) use the same separators but each
item is an identifier only.

### 4.7 CJK

Narration is UTF-8 prose. A wrapped narration continuation is joined to the
previous line with a space, except when the previous line ends with a CJK
character or the continuation starts with one, in which case no space is
inserted. Do not insert a manual space between CJK characters.

### 4.8 A reader looks for required lines, not for violations

There is no parser in the skill. The required lines are regular enough for a
human, an LLM, or a project-local helper to find. That is the whole contract.

A reader scans for the constructs in §5–§6 and ignores everything else. A
sentence that does not look like a required line is prose, not a malformed
line. A required line that is present but unreadable — a shot-shaped heading
with an unreadable duration such as `### s001 · 0:00 · · footage`, or a
narration ID with no text — is a review defect. The difference matters: extra
material is welcome; missing required material is not.

Do not write a validator that rejects a document for extra prose, an extra
heading, an unknown label, or a separator variant accepted here. That would
make this document a schema.

### 4.9 Language of the artifacts

The script and storyboard are written in the language the user reviews in:
the language of the brief and the review conversation, not necessarily
English.

- `script.md` declares `language` (BCP 47). Declare it in front matter or in a
  document-level `**Language**: <tag>` / `**语言**：<tag>` line before the first
  section. One declaration is enough; a matching second declaration is fine.
- `storyboard.md` declares the same `language` in front matter or a
  `**Language**` line before the first section. If it declares none and
  `script.md` is available, it inherits the script's declared language; "read
  alone" means no `script.md` is available. A declared mismatch is a review
  defect.
- All human-facing prose is in that language: title, section titles,
  narration, facts, visual/camera/motion intent, notes, and review feedback.
- Structural tokens stay canonical: IDs, timecodes, production-mode values,
  and label keys. The CJK label, header, and fact-status aliases in this
  document are allowed; mixing forms is untidy but not a defect.
- Quoted material from another language (a source title, a cited line) may
  appear as prose; the working language of the document remains the declared
  one.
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
review_note: Optional extra key; readers ignore it.
---

# Example Video

A short opening note is ordinary prose. It is not narration, and no stage reads
it.

## Outline

| Section | Duration | Purpose | Assets | Owner |
|---|---|---|---|---|
| sec001 | 0:12 | Purpose of this section. | asset_example_01 | writer |

## sec001 · Section One Title

A context paragraph in the section is allowed. Only the lines below that match
the documented shapes are read.

> [n001] First narration line.
> [n002] Second narration line.

**Facts**

- [confirmed] A verified claim. (source: Source reference)
- [assumption] An assumption recorded as such.
- A contextual bullet without a status is prose, not a fact.

**Mood**: calm (an extra label; readers ignore it)

<!-- Writer comment; never read. -->
```

### 5.2 Front matter keys

| Key | Required | Meaning |
|---|---|---|
| `title` | no (front matter wins; H1 is a fallback; filename stem last) | Project title |
| `central_message` | no | The one idea the video leaves behind |
| `audience` | no | Who this is for |
| `narrative_approach` | no | How the argument is built |
| `target_duration` | no | Planning target; the storyboard must hit it |
| `language` | yes (front matter or `**Language**` line) | BCP 47 tag for all prose, review, TTS, and subtitles |
| `narrator` | no | Default speaker ID |
| `default_speaker` | no | Alias of `narrator`; use one |

`target_duration` is a planning target, not a measured narration duration.
The storyboard's actual duration is checked against it in review.

Any other key is allowed and ignored. A second `language` declaration that
disagrees with the first is a defect; one declaration is enough.

### 5.3 Outline

The outline is one or more tables before the first separator-shaped section
heading (§5.4) whose header names the planning columns. A table whose header
includes `Section`/`章节` and `Duration`/`时长` is an outline table. A table
after that heading is body content and is not read as the outline. This
boundary is why a bare-ID section works: the outline rows come first.

``` markdown
| Section | Duration | Purpose | Assets | Owner |
|---|---|---|---|---|
| sec001 | 0:12 | Purpose of this section. | asset_example_01, asset_example_02 | writer |
```

- Required columns: `Section`/`章节`, `Duration`/`时长`, `Purpose`/`目的`.
  `Assets` is optional. Column order is free; extra columns are allowed and
  ignored.
- `## 大纲` and the header `| 章节 | 时长 | 目的 | 素材 |` are accepted
  equivalents. Header matching and cell values ignore surrounding whitespace,
  case, and Markdown emphasis or code markers.
- Read a row by column name, not by position.
- Every recognized content section has a row. A section with no row is a
  review defect; an extra row whose `Section` cell is not a recognized section
  ID is ignored.
- Rows may appear in any order. Section order in the body is the narrative
  order.
- If a section has more than one row, in one table or several, merge by
  column: the last non-empty cell in each column wins. Review may note the
  repetition.
- `Duration` is a planning estimate, not a measured narration duration.
- `Purpose` is required and reviewed. One phrase is enough; a longer purpose
  belongs in `**Notes**` or prose.
- `Assets` names inventory IDs, not filenames.

The `## Outline` heading is conventional. The reader needs the table, not the
heading; `outline` remains a reserved section ID.

### 5.4 Sections

``` markdown
## <section_id> · <title>
```

- The unambiguous separators are `·`, `|`, and `｜`, with optional spaces
  around them. A dash (`—`, `–`, `-`) or colon (`:`) is also accepted when the
  first token is a known section ID (an outline row in the script, or a
  script section in the storyboard). This keeps an ordinary heading such as
  `## 2024 — Year in review` out of the timeline. The canonical form is `·`.
- The title is the rest of the line and may contain the separator again. A
  missing title is a review note, not a parse failure.
- A `##` heading whose text is exactly a section ID listed in the outline's
  `Section` column is also a section heading, with no title. A bare ID is the
  only separator-free section shape; in a script it must be an outline row. It
  is why the outline is read before the body.
- A section begins at a recognized section heading and ends at the next
  recognized section heading or the end of the file. A `##` heading that does
  not meet the separator/known-ID rule is an ordinary heading and does not
  start or end a section, except for the bare outline-ID form above.
- Section order is the narrative order.
- `## Outline` and `## 大纲` are reserved; do not use `outline` as a section
  ID.

### 5.5 Narration

``` markdown
> [n001] First narration line.
> [n002 | host] Second narration line,
> continued on a second line.
```

- Each unit starts with optional spaces, `>`, optional spaces, and
  `[narration_id]`; `| speaker_id` optionally overrides the section or
  document speaker. Spaces around `|` are optional.
- A following `>` line without an ID continues the unit.
- A blank line or a line without `>` ends the unit. A `>` line without an ID
  when no unit is open is an ordinary quote; readers ignore it.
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
- If a line is meant as narration but lacks `> [id]`, it is prose and will not
  be read as narration. Add the marker rather than expecting a reader to
  guess.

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

- A fact is a bullet line whose first token after the bullet is a recognized
  status in square brackets. `-`, `*`, and `+` are all bullets.
- Fact bullets may appear anywhere in the section. A `**Facts**` line is a
  helpful prose heading, not a required container; the bullets are read with
  or without it.
- A bullet without a recognized status is prose and is ignored; it is not an
  error.
- Status and source markers are matched case-insensitively; write the
  canonical lower-case status. The optional trailing `(source: ...)` (or
  `（来源：...）`) records the source. A `confirmed` fact without a source is a
  review defect. `review` owns factual verification; the writer does not mark
  something confirmed without evidence.
- Fact bullets are read wherever they appear in the section, including between
  prose paragraphs.

### 5.7 Notes, speaker, and extra labels

`**Notes**: ...` (or `**备注**`) records production intent that is not
narration. `**Speaker**: id` (or `**讲述人**`) sets the section's default
speaker. Any other `**Label**: value` is allowed and ignored by readers; use it
for human context. The document-level `**Language**` line in §4.9 is the one
label read outside a section.

- A label line is `**Name**: value` or `**Name:** value`; the colon may sit
  inside or after the bold markers, and either `:` or `：` works. It may be
  indented. Label names are matched case-insensitively; English is canonical,
  CJK aliases are accepted.
- A label value is the rest of the line. It continues on following lines that
  are indented by at least two spaces and do not start another label, heading,
  bullet, or narration; a blank or unindented line ends it. The continuation
  is joined with a space.
- If a label repeats, the last non-empty value wins. Review may note the
  repetition, but it is not a parse failure.
- `Notes` is prose for humans; no stage depends on it.
- The speaker label may appear anywhere in the section. The last non-empty
  value wins.

### 5.8 Body content

A script section may contain any Markdown: paragraphs, bullet lists, tables,
blockquotes, images, links, subheadings, comments, and extra labels. The
reader finds the required constructs and ignores the rest.

The constructs read in a section are:

1. narration units (`> [id] ...`);
2. fact bullets (`- [status] ...`);
3. `**Speaker**` and `**Notes**` labels.

Everything else is prose. Do not reject a section because it contains prose.
Commentary may be prose, a heading, or an HTML comment; none of it is read.

The one failure this tolerance does not hide: a line that is meant to be
narration but lacks `> [id]` is not read as narration. Review it; do not let it
disappear.

### 5.9 What does not belong here

- Camera, lighting, materials, Blender geometry, AI prompts — those are
  `shot_design.json`.
- Subtitle text or timing — that is `captions.json`.
- Render paths, frame numbers, or output specs.
- A review status or approval field — that is `approval.json`.
- Extra planning context — open questions, references, rationale, a mood note
  — is welcome in prose, `**Notes**`, or a comment. Implementation detail
  still belongs to `shot_design.json`.

---

## 6. storyboard.md

### 6.1 Skeleton

``` markdown
---
title: Example Video
language: en
---

# Example Video — Storyboard

A short note about the board is ordinary prose.

## sec001 · Section One Title

### s001 · 0:00 · 0:06 · footage

**Visual**: Visual description placeholder.
**Elements**: element A, element B
**Camera**: Camera intent placeholder.
**Motion**: Motion intent placeholder.
**Transition**: dissolve 0:00.5
**Narration**: n001
**Mood**: restrained (an extra label; readers ignore it)

#### Optional detail

This subheading and paragraph are human context; they are not a shot.

## Production notes

This heading has no section ID and no separator, so it is ordinary prose, not
a section.
```

### 6.2 Front matter

| Key | Required | Meaning |
|---|---|---|
| `title` | no (front matter wins; H1 is a fallback; filename stem last) | Project title |
| `language` | no when `script.md` is available; yes when it is not | Must match `script.md` or inherit its declared language; all prose is in this language |

`fps`, resolution, and total duration are not read from the storyboard. The
frame rate and resolution come from `project.json`; the total duration is the
last shot's end. A value in an extra key is ignored. Any other key is allowed
and ignored. A `**Language**` line is read only before the first section; a
`Language` label inside a shot or section is ignored.

### 6.3 Sections

``` markdown
## <section_id> · <title>
```

The separator forms are the same as §5.4. A bare ID is also accepted when it
is a section in `script.md`; this is the storyboard's equivalent of the bare
outline-ID form. Every recognized section ID exists in `script.md`. Every
script section appears in the storyboard; a missing one is a review defect. A
storyboard section may contain no shots, but that must be explained in review.

A `##` heading without the section shape is ordinary prose, not a section. Use
it for production notes or other context.

### 6.4 Shots

``` markdown
### <shot_id> · <start> · <duration> · <production_mode>
```

- The unambiguous separators between fields are `·`, `|`, and `｜`, with
  optional spaces. A dash (`—`, `–`, `-`) is also accepted when the field
  after it parses as a start time. One field may use a different separator
  from another. The canonical form uses `·`. This keeps an ordinary
  subheading such as `### 2024 — Highlights` out of the timeline.
- `<start>` and `<duration>` follow §4.5.
- `<production_mode>` is `blender`, `ai_video`, `blender_ai`, `footage`, or
  `ffmpeg`. Values are matched case-insensitively; write the canonical
  lower-case form.
- The three fields follow the ID in that order. A `###` heading that starts
  with a shot ID and an unambiguous separator but lacks one of them is a
  malformed shot heading: review reports it, and it is not silently read as
  prose. With a dash, the heading is a shot only when the next field is a
  start time; otherwise it is ordinary prose. Use `####` for commentary under
  a shot, not `### <shot_id> ...`.
- A bare `### <shot_id>` with no separator is ordinary prose, not a shot.
- Text after the production mode is allowed as a note and is ignored. The ID
  and the three fields must still come first.
- Shots appear in timeline order; the first starts at frame `0`.
- The timeline is contiguous: each shot's start equals the previous shot's
  end. A gap or overlap is a storyboard defect; author a shot if a deliberate
  empty beat is wanted.
- A shot belongs to the most recent recognized `##` section heading. A
  commentary heading does not change the section.
- A shot ends at the next recognized shot heading, the next recognized section
  heading, or the end of the file. Commentary inside the shot is ignored.

### 6.5 Shot labels

`**Name**: value`, `**Name:** value`, or `**Name**：value`. The line may be
indented; label names are matched case-insensitively. English is canonical;
CJK aliases are accepted.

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

- Any other label is allowed and ignored by readers.
- A label may repeat; the last non-empty value wins, and review may note the
  repetition.
- Machine-read labels are read from the shot body until a `####` or deeper
  heading. A label under such a heading is commentary and is ignored. Keep
  machine-read labels at the shot's top level.
- A label value is the rest of the line. It continues on following lines that
  are indented by at least two spaces and do not start another label, heading,
  bullet, or narration; a blank or unindented line ends it. The continuation
  is joined with a space.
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
duration. The same timeline written with `|` or another accepted separator is
valid; the times and modes are what matter.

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
- Extra context — a rationale, a reference, an open question, a mood note — is
  welcome. Keep implementation detail out of the machine-read labels.

---

## 7. How downstream stages read these files

A reader does four things: find the recognized headings, read fields by name,
convert time, and resolve references. Everything else is ignored.

1. In the script, read the outline tables before the first separator-shaped
   section heading (§5.3), then find section headings by shape (§5.4); a bare
   ID is a section only when it is an outline row. In the storyboard, find
   section headings by shape (§6.3), and accept a bare ID that is a section in
   `script.md`. The known-ID dash and colon forms are included. Headings
   without the shape are prose; they do not open or close a section.
2. Find shot headings by shape (§6.4); a shot belongs to the nearest preceding
   recognized section heading. A bare `### <shot_id>` is prose. A heading with
   an unambiguous separator and missing fields, or a dash followed by a start
   time and missing fields, is a malformed shot heading: report it, do not
   read it as commentary.
3. Read a shot's fields from recognized labels (§6.5), case-insensitively and
   with `:` or `：`, inside or after the bold markers. Unknown labels are
   ignored. Labels under a `####` or deeper heading are commentary. A label
   value includes its indented continuation lines. If a label repeats, the
   last non-empty value wins.
4. Convert `<start>` and `<duration>` at `project.json` `target.fps`; compute
   `end = start + duration`.
5. Resolve `Narration` IDs against `script.md`; resolve `Captions` IDs against
   `captions.json`.
6. Treat the last shot's `end` as the film duration.

A stage that needs narration text reads the matching `[id]` unit from
`script.md`; it does not retype or paraphrase narration into another artifact.

There is no shared parser. A project-local reader is a few lines of regex or a
direct LLM read; it must implement this section, not invent a second grammar.
A reader that requires the example's exact punctuation, column order, or body
layout is too strict. The design stage may record the shot timing it used in
its own report, but the storyboard remains the authority.

---

## 8. Review and gates

### 8.1 What the review records

The review is a small structured summary plus free-form notes, not a
per-dimension status grid. The structured fields are the ones a later reader
can act on; human judgement lives in `notes`.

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

- `language` (script): `script.md` declares the review language (front matter
  or a `**Language**` line) and all its prose is in it.
- `facts` (script): every `confirmed` fact has a source, and every
  `needs_verification` claim is resolved or named in `notes`.
- `language` (storyboard): `storyboard.md` declares the same `language` as
  `script.md`, or declares none and inherits it; the storyboard prose is in it.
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

The structural checks in §8.3 are a review aid, but the record is one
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

Review the required content, not the arrangement. Extra prose, an extra
heading, an unknown label, or a longer explanation is not a defect. Check that
every line a human would read as narration is actually a `>` unit with an ID;
a plain paragraph is prose and will not be read.

### 8.3 Storyboard structural checks

These are the structural checks behind `review.structure`. Check them all;
record `passed` only when every one holds, otherwise record `failed` and name
the failure in `notes`.

| Check | Pass condition |
|---|---|
| Language | Both files declare the same `language`, or the storyboard inherits it; all prose is in it |
| Unique IDs | Shot, section, and narration IDs unique and stable |
| First shot at zero | The timeline starts at frame `0` |
| Timeline contiguous | No gap or overlap; every start equals the previous end |
| Section coverage | Every recognized script section has a recognized storyboard section, and every storyboard section exists in the script; commentary headings are not sections |
| Outline duration | For each recognized section, an outline row exists and its `Duration` equals the sum of that section's shot durations; the total also equals `project.json.target.duration_frames` (and the script's `target_duration` when authored), or a recorded exception |
| Narration binding | Every narration unit is bound to exactly one shot, in its own section; no dangling narration IDs |
| Caption references | Every `Captions` ID resolves in `captions.json` |
| Subtitle timing | No two caption events occupy the same range, and caption timing is not duplicated |
| Target duration | Last shot end equals `project.json.target.duration_frames`, or a recorded exception |
| Whole frames | Every timecode lands on a whole frame at the project FPS |
| Production modes | Every shot names one of the five modes |
| Visual present | Every shot has a non-empty `Visual` label |
| Transition valid | A non-`cut` transition has a duration and is no longer than its shot; an omitted transition is `cut` |
| Semantic only | No coordinates, lighting values, prompts, or subtitle text in a machine-read label; a short rationale or reference in prose is allowed |

A failure blocks approval. An empty section is allowed only when its reason is
in `notes`.

Format tolerance is a reading rule, not a check in the table. A document is
not failed because it contains extra prose, a commentary heading, a table, a
comment, an unknown label, an extra outline column, or an accepted separator
variant. The defect is missing or unreadable required content, not extra human
material.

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
| A JSON copy of the script or storyboard | Defect: delete it and regenerate nothing; the Markdown is the source |

An approval is a byte snapshot of the Markdown. Any edit to the approved bytes
needs a new record; a record whose hash does not match the current file is a
hard failure. Review notes live in `approval.json`, so editing a note does not
touch the script bytes. A formatting-only edit — adding a comment, reordering
an outline column, changing a separator — still changes the bytes: record a
new approval instead of rewriting the approved document to use a different
layout.

`manifest.json` records the Markdown path and hash, plus the hashes of the
structural artifacts. No derived script/storyboard artifact is tracked because
none exists.

---

## 10. Hard limits

These are defects, not formatting preferences:

- A generated `script.json`, `shots.json`, or `script_review.json`.
- A Markdown-to-JSON compiler, exporter, or cache.
- Writing the script or storyboard in a language the user cannot review, or
  defaulting to English when the user writes another language.
- A `*_preview.md` for a Markdown-authored artifact.
- Subtitle text or timing authored as storyboard data; it belongs to
  `captions.json`.
- Camera coordinates, lighting values, material parameters, or AI prompts in a
  machine-read label; a short rationale or reference in prose is allowed.
- Treating an `fps`, resolution, or total-duration value in the storyboard as
  authoritative.
- A second grammar in a build script that disagrees with this document.
- Renumbering IDs as a formatting change.
- Editing an approval record to match new bytes.
- A reader or validator that rejects a document for extra prose, a commentary
  heading, an unknown label, an extra outline column, or an accepted separator
  variant.
- Treating the example files as a required template.

---

## 11. Examples

| Example | Purpose |
|---|---|
| `examples/markdown-planning/script.md` | English, two sections, facts, wrapped narration |
| `examples/markdown-planning/storyboard.md` | English, six shots, all five production modes, 2:00 at 24 fps |

The examples are illustrations, not templates. They show the canonical
separators and a few extra elements — a comment, a prose paragraph, an extra
label, an extra outline column, a commentary heading, and a second accepted
separator. Your document may use a different arrangement; only the required
constructs from §5–§6 need to be present.

The examples assume 24 fps. There is no accompanying `project.json`; the
project supplies the frame rate, and the examples are format references, not a
build input.

Write your own in the user's language and declare it in `language`; the
examples are English because the file structure is language-independent, and
the CJK aliases remain available (§4.7, §5.6).
