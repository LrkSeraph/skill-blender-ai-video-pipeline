# Scenario Playbooks

Version: 1.0.3

Depends on: `STAGES.md`; `2D-TEXT-SCENE-GUIDELINES.md`; `3D-SCENE-GUIDELINES.md`; `BLENDER-MCP-BRIDGE.md`; `INCREMENTAL.md`.
Required for: the high-variance scenarios it lists.

Normative companion to `SKILL.md` and `2D-TEXT-SCENE-GUIDELINES.md` for
high-variance scenarios that cause expensive rework when handled generically.

A rule conflicting with `SKILL.md`: the main skill wins; record the conflict
and the chosen exception. A recipe override requires the reason, the affected
`layout_revision`, and validation evidence.

## 1. Matrix and equation card layouts

### 1.1 Freeze the representation before animating

Freeze one representation before blockout in `shot_graphics.json`.

| Representation | Use when | Avoid when |
|---|---|---|
| Compact, one line | narration covers the whole identity | narration walks cells, rows, or columns |
| Expanded operands plus result block | narration compares operands or selects rows/columns | width cannot hold operands at readable size |
| Hybrid: compact header, expanded result | identity stated once, then result examined | header repeats the same cells at a second size |

For `C = A × B`, freeze: operand order and placement (A left, B right);
operator once in a header or between operands, never both unless deliberate;
bracket style (square, round, none) and thickness; result position (centered
below or third block in the row), no move without a revision; cell grid,
row and column gaps, baseline alignment; selection geometry; subtitle-safe
area and maximum text rows.

Narration length never justifies reflow: shorten narration, split the shot,
or drop non-essential labels.

### 1.2 Layout invariants

- Equal cell width/height per matrix; highlighting never changes grid
  geometry.
- Brackets belong to the matrix block; size them from full matrix bounds,
  never from the number of visible rows.
- Baselines align to the surrounding equation, not the card center by eye.
- Result block keeps fixed reserved bounds while invisible; entrances never
  push components.
- Width reserved for widest bracket and cell value at the active resolution.
- Full expression validated at the active resolution: 1080p-legible may
  fail at 720p after subtitle and outline scaling.
- 3D slab orientation is normative in `3D-SCENE-GUIDELINES.md` §1: a panel
  built flat (local normal +Z) with a camera on −Y reads as a ground grid,
  not as a card facing the viewer.

### 1.3 Approval keyframes

Design-freeze review includes at least: first visible beat (operands or
header); both operands visible; result block visible; row-selection state;
column-selection state; product/result-cell emphasis; exit or de-emphasis
state.

An indistinguishable still-frame state is not approved, regardless of
animation code.

### 1.4 State binding

Row, column, and product-emphasis roles never share one color token.

Bind each window to the semantic event it explains: product-cell emphasis
spans from the contributing row and column entries being present to before
the next unrelated selection window — never an approximate narration
timestamp that can drift after TTS.

Any change to operand order, bracket style, result position, cell grid, or
selection geometry creates a new `layout_revision` and invalidates approved
keyframes, sample, and full render.

## 2. Selection and emphasis states

General rules and approval gate: `2D-TEXT-SCENE-GUIDELINES.md` §6.1.
Scenario-specific deltas:

### 2.1 Visibility

- Prefer an outline, ring, bracket, underline, or marker outside the text
  bounds; put the indicator on a dedicated layer above the base, clear of
  glyphs, operators, decimal points, and data marks.
- A fill must contrast against the darkest and lightest shot backgrounds;
  close to card or canvas color fails even with a different hex.
- Color plus shape or position cue; color alone is not a state.
- Scale outline width with the active delivery profile, for example
  `max(3, round(4 * active_height / 1080))` px at render resolution.

### 2.2 Temporal exclusivity

At most one active state per role at a time. When windows derive from
narration or cell entry:

1. Sort same-role windows by start frame.
2. On overlap, trim earlier to end before later starts, or merge into one
   declared combined state.
3. Never emit overlapping same-role windows and let the renderer pick one.
4. Different roles overlap only for an intentional, reviewed combined state.

Record resolved intervals in the shot's timing report; the validator should
fail (not warn) on same-role overlap.

### 2.3 Binding to the explained event

Bind a window to the component or result cell whose meaning it explains —
never the shot start, section start, or a rough narration estimate when
measured narration is available.

For a row-and-column product the cell is the intersection; its emphasis never
starts before both contributing entries exist. If narration mentions the
product early, fix timing or narration, not the binding.

## 3. Multi-resolution delivery

### 3.1 Resolve, do not copy

All output dimensions and dependent style values resolve from
`project.json`:

```text
active_resolution = project.delivery_profiles[project.active_profile].resolution
scale = active_resolution.height / project.target.resolution.height
```

Apply `scale` to subtitle font size, outline, shadow, and vertical margins
unless the profile declares an explicit scale; recompute ASS
`PlayResX`/`PlayResY` from the active resolution; never carry 1080p
`font_size: 50`/`margin_v: 110` into
720p:

```text
font_size 50  -> round(50  * 720 / 1080) = 33
margin_v 110  -> round(110 * 720 / 1080) = 73
margin_l 80   -> round(80  * 720 / 1080) = 53
```

Examples, not constants; re-measure glyph box and bottom margin per
resolution.

### 3.2 Audit the whole chain

Before a second profile, search for master-resolution and frame-rate
literals. Audit: scene/build config and render scripts; shot graphics planner
and keyframe renderer; caption builder, ASS style generation, sample ASS
filtering; contact-sheet, review PDF, preview generators; compose/encode
commands (`-s`, `-vf scale`, `-r`); README, reports, user-facing commands.

A literal `1920`, `1080`, or `50` in a script that produces a derived
deliverable is a defect unless it is explicitly a commented master-profile
constant with one source.

### 3.3 Revalidate at the target size

Downscaling does not prove legibility. Render one keyframe at the active
resolution with the real subtitle style and inspect: smallest label and
superscript/subscript; selection contrast and outline width; subtitle glyph
box, line count, bottom margin; bracket and cell spacing.

A failing 720p keyframe: fix the layout or split the shot; never shrink
subtitles below the readability threshold.

## 4. Long frame sequences and shortened samples

### 4.1 Numeric frame order

Never sort frame filenames lexicographically (`frame_10000.png` precedes
`frame_1000.png`); parse the numeric suffix, sort by integer.

Reject: duplicate indices; mixed padding schemes; missing indices inside
`[start, end)`; out-of-range frames extending the output. Report the first
missing and first unexpected index. A 10,800-frame render is normal; support
at least five-digit indices.

### 4.2 Chunked renders

Write a chunk manifest:

```json
{
  "shot_id": "s001",
  "revision": "rev_001",
  "start_frame": 0,
  "end_frame": 1200,
  "expected_count": 1200,
  "frame_pattern": "frame_%05d.png"
}
```

Verify count and contiguity per chunk before accepting; never infer success
from a directory or non-empty log.

### 4.3 Shortened samples

A sample is a new timeline interval, not a stream copy.

1. Choose `[sample_start, sample_end)` in project frames.
2. `sample_frames = sample_end - sample_start`.
3. Re-encode exactly that many frames from the full render.
4. Build or filter audio and ASS for the same interval.
5. Verify frame count, duration, first/last frame, subtitle range.

No stream-copy trimming when keyframe placement can move the first retained
frame or the count must be exact. 110 s at 30 fps is exactly 3,300 frames; a
110.0 s container duration proves nothing.

## 5. Sentence-level narration allocation

### 5.1 Allocate before synthesis

A narration unit is a sentence or breath group, not a section or whole shot;
split the text before TTS when a section spans shots.

Fields: `narration_id` (globally unique), `shot_id` (exactly one owner),
`text` (sentence or breath group), `order` (reading order in shot),
`planned_start` and `planned_end` (project frames), `audio_path` (output WAV
path).
Suffix split IDs with the shot or part (`n002_s04_s01`); never reuse
`n002_s01` for three audio files.

### 5.2 One clip, one shot

Never synthesize one section clip and reuse it across shots — it duplicates
speech or leaves a silent shot.

Every unit resolves to one shot; a shot may own several units; a unit never
spans shots.

### 5.3 Post-TTS coverage check

After synthesis: every unit has one audio file and one measured duration;
every narrated shot has at least one unit; every unit's `shot_id` is declared
by that shot; no unexplained silence beyond the approved pause budget; captions and
visual timing are recomputed from measured durations.

A shot silent from bad allocation: fix the allocation and regenerate; never
mask with music or an unmeasured caption.

## 6. Derived manifest and documentation state

### 6.1 One validator, no parallel status

Per `INCREMENTAL.md` §6.1: `manifest.json` status and counts validator-derived from
registries and artifacts, no
parallel `fixed_status`, manual count, or prose total; the check command
recomputes both, fails non-zero on missing/stale/invalid, and prints the first
actionable mismatch.

### 6.2 Generate counts and tables

All counts and tables in READMEs, reports, and reviews render from the
manifest or registries; "104 assets" or "122 components" comes from a
generator, not a hand edit. Regenerate derived documents on change; never
hand-patch numbers while sources stay stale.

### 6.3 Approval records

Record `layout_revision`, delivery profile, and content hash; an approval
citing only "the video" cannot prove a later render matches.

### 6.4 Approval-facing review documents

A review page, summary, or README status is a view of a machine-readable
report and the approval record, never a second source of truth.

- Cite the report `generated_at` on the page and re-read the current report
  before publishing. After a re-render every derived number changes together;
  never hand-patch one headline while frame cards, tables, palette chips, and
  checklist copy keep old values.
- Before publishing, check the report mtime, read `generated_at`, and grep
  for old values (previous hex, max luma, contrast ratio, render seconds). A
  stale number is a defect even when the page looks self-consistent.
- State wording is derived: a design-freeze review defaults to "awaiting
  design confirmation" and may factually say "revised per your feedback", but
  never "confirmed/approved" unless the approval record contains it. One
  status pill, one state note, and the footer are enough; do not repeat a
  disclaimer until it contradicts the page.
- Keep the report value as the single stored number. If a page needs a
  rounded display value, derive it and name it `display_*`; a rounded value
  must not become the number another page quotes.
- Label a reused artifact as reused (for example a caption-safety still on an
  existing frame); do not count it as an independently rendered frame in
  per-frame totals.

## 7. Render-host preflight

The host-preflight checks, required report, and failure handling are
single-sourced in `BLENDER-MCP-BRIDGE.md` §4; render-child device and
launch-path evidence is in §7.4/§7.6. The pipeline requirement is
`STAGES.md` §3.9. This playbook adds only the batch rule:

- For a multi-shot or multi-batch render, run the preflight once per batch,
  not once per project. A GUI restart, port change, or GUI-child failure
  invalidates the batch's earlier evidence; re-run before continuing.
- A sample render's preflight does not authorize the full range. Record the
  preflight report path and `generated_at` with each batch.

## 8. Cleanup after a long production

Keep masters, approved revisions, and source assets; clean only reproducible
intermediates:

- Temporary LaTeX/Matplotlib caches under the workspace temp directory.
- TTS provider downloads after WAVs and timing metadata validate.
- Orphaned narration clips not referenced by the allocation table.
- Mix and contact-sheet intermediates regenerable from retained sources.

Record removals and retentions; never delete the only copy of a rendered
master or approved revision to save space.

## 9. Design-freeze measured acceptance

Applies when target-resolution keyframes or a short sample are presented for
design approval, and to any report that claims a measured visual quality
(background, exposure, clearance, legibility, reproducibility). One report
field per metric; a human-readable page quotes it or derives a named
`display_*` value. Eyeballed claims ("centred", "no clipping", "clear gap")
are not evidence. This section is the single definition source: other files
link here instead of restating thresholds.

### 9.1 Metric dictionary

| Field | Definition | Measured on | Pass rule |
|---|---|---|---|
| `background_hex` | median RGB of the declared background patches, per frame | final composite (raw separately when the report claims raw quality) | inside the project's declared paper range (this project: `#F5EDDF–#FBF6EC`) |
| `raw_max_channel` | maximum single channel value over all pixels | raw render, before compositing | at or below the declared threshold (this project: ≤254) |
| `raw_pct_any_channel_ge_254` | percentage of pixels whose maximum R/G/B is ≥254 | raw render | at or below the declared threshold (this project: 0.1%; prefer 0.000%) |
| `final_max_channel`, `final_pct_any_channel_ge_254` | same metrics on the delivered composite | final PNG | at or below the declared threshold |
| `max_luma`, `pct_luma_gt_250` | maximum luma and percentage above a luma threshold, per stage | raw and final separately | reported for context only; never substitutes for per-channel clipping |
| `ink_paper_contrast` | measured WCAG contrast ratio between sampled ink and sampled paper | final composite | target ≥10:1; below 7:1 blocks approval; always report the measured value |
| `title_clearance_px` | gap between the title text box and the background object box, at delivery resolution | final at the reference resolution | 60–80 px target at 1920×1080; below 60 px fails unless the object is declared intentionally decorative and low-contrast; scale by `active_height / 1080` for other profiles |
| `card_content_center_delta` | (content-box left padding − right padding) / card inner width, per card | layout data and final | ≤2% of card inner width is the advisory target in this revision; record the measured delta; hard-fail only on content clipping/overlap or a project-declared stricter rule; legend/list/multi-column groups may be left-aligned when declared |
| `caption_box_px` | rendered caption block box as `[x, y, width, height]`, axis order stated | final | bottom edge inside the bottom safe line; overflow >1 px fails, 0–1 px is a warning recorded in the report; zero declared collisions |
| `glyph_coverage` | every rendered codepoint present in the resolved font's cmap | font files at render time | zero missing glyphs; fallback splits recorded with family and size |
| `pixel_diff_vs_previous` | max channel delta and percentage of pixels with delta >2 between two renders of the same configuration | two renders | max delta ≤2 and delta>2 fraction = 0 → `visually_identical`; PNG `sha256` identity is not claimed for GPU EEVEE |
| `report_generated_at` | ISO timestamp of the report the numbers came from | report | review pages cite it; numbers from an older report are stale |

Definitions that were historically conflated:

- **Luma clipping is not per-channel clipping.** A warm-white paper can
  saturate R and G while luma stays below the threshold. Report per-channel
  percentages for the raw render, not only luma.
- **Raw is not final.** Compositor highlight shoulder, grain, or vignette can
  change final numbers; every metric states which stage it measured. Never use
  a final-composite metric to excuse raw channel clipping, and never use a
  compositor shoulder as the fix for raw clipping.
- **One metric, one field.** Camera/lens, frame-to-shot mapping, durations,
  and counts each have one authoritative field; prose must not restate a
  value with a different precision or unit (`lens_mm` vs a prose "46mm").
  When a display value is needed, derive and name it `display_*`.

### 9.2 Evidence delivery

- The machine-readable report is the source; the approval page, summary, and
  README quote it. Rendered pages must not be hand-patched from an older
  report (see §6.4).
- A conditional pass states its declared threshold. An absolute statement
  ("0.000%") is used only when the field is exactly zero; a nonzero measured
  value must be shown as nonzero, not rounded to zero.
- A frame derived from another frame (a caption-safety still on an existing
  layout) is labeled as reused and excluded from per-frame totals; counts
  match the actual rendered list, not the displayed tile count.
- A measurement the pipeline cannot make is reported as `not_measured`, not
  as `passed`.

## 10. Review samples, low-resolution proxies, and the head sample

Review material is an artifact with a contract, not a convenience export.
This section owns how a sample identifies itself and what it may be used to
approve; stage gates stay in `SKILL.md`.

### 10.1 Every review sample identifies itself

A review video, contact sheet, or keyframe set carries, on the artifact and in
its report:

- project title and shot IDs with absolute timeline range (for example
  `s007 · <shot title> · 00:00:30–00:00:45`);
- stage and revision (`design freeze`, `blockout rev2`, `render proxy`);
- a visible "not final" marker when it is not a delivery master;
- what it does **not** contain (2D text, subtitles, narration, music);
- generation date and the report it derives from.

Burn the identification into the first seconds and keep a small persistent tag
so a paused frame still says which segment it is. A sample without a slate is a
review-deliverable defect: the viewer cannot tell a mid-film test from the
opening.

### 10.2 Low-resolution proxies

A proxy is rendered natively at its lower resolution (never a scaled master)
and is allowed only for motion, pacing, and continuity review.

Declare in the report: master resolution, proxy resolution, frame rate, frame
range, and every effective override. The saved `.blend` exposure and color
management stay untouched unless a documented override is required. A proxy
does not approve typography, glyph weight, subtitle safe areas, selection
contrast, or fine line quality; those need target-resolution frames.

Compare a proxy against approved target-resolution keyframes **on the same
frames** (correlation / mean absolute difference after scaling), never against
a neighbouring keyframe, and record the comparison.

### 10.3 The head sample

Before deep mid-film production, produce one reviewable sample that starts at
frame 0 and includes the opening and the title beat. It does not need every shot
finished, but the viewer must be able to see how the film starts.

A segment that begins mid-timeline is labeled with its shot IDs and range and
is not presented as "the sample". User-facing plans state which part of the
timeline a sample covers.

### 10.4 A sample is not an approval

Record the decision in the approval record (`SKILL.md` §7), citing the reviewed
report and frame hashes; a changed sample needs a new record. Do not let a
sample's existence or an automated check imply a decision.
