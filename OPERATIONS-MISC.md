# Operations and Environment Notes

Version: 1.0.0

Environment-specific playbooks for the Linux workstation used by this
pipeline. Entries here describe *this environment*, not the production
contract. Read one section when its symptom matches; do not read this file by
default. It never relaxes a gate in `SKILL.md`, and it adds no stage.

Each entry states symptom, cause, action, and verification. Paths and
commands are examples to adapt, not universal constants. A deviation forced
by this file is recorded where the owning artifact records decisions.

## 1. Workspace without a VCS

This workspace is not a git repository: there is no diff, revert, or history.

- **Before a content edit**, copy the exact files you will touch into
  `.tmp/<task>/backup/` (workspace temp, not the volatile system `/tmp`) and
  keep `sha256sum` output for byte comparison. This is the only rollback.
- **Review changes with** `diff -ru` against the backup. Do not rely on
  memory of what changed.
- **Prove determinism by byte comparison.** Snapshot generated artifacts,
  rebuild, then `cmp` each file. A rebuild that is not byte-identical is not
  evidence of determinism, even when the visible result matches.
- **Never** `rm`/`mv` over the only copy of a deliverable, and never
  "clean up" files outside your declared write scope.
- **Final write ordering**: after the last content write, run the build and
  validator once more and confirm the artifact trees match the approved
  hashes.
- A failed test or experiment runs in an isolated copy, not in the deliverable
  tree.

Verification: `diff -ru .tmp/<task>/backup/ <path>` is empty for untouched
files, and the intended diff is exactly what you can explain.

## 2. Concurrent agents and shared artifacts

This workspace runs several agents against one filesystem. Edits are visible
immediately; there is no lock.

- **One declared writer per shared artifact.** `manifest.json`, review pages,
  README status sections, and report files are common collision points.
  Declare write scopes before starting; do not edit another agent's scope.
- **Do not run build + validator concurrently with another writer.** Some
  validators write the manifest even on failure (`status: invalid`), so a
  failing validation can overwrite a newer good manifest. Serialize the final
  build/validate, and re-read the file you are about to overwrite.
- **Leaf tasks go to subagents.** Delegate contained, verifiable work
  (single-file analysis, one asset, one test matrix) so the main session keeps
  decisions, integration, and the user conversation. Give the subagent its
  inputs, expected output paths, acceptance command, and write scope.
- **Subagent retrospectives stay separate.** Each subagent records problems,
  error-prone spots, and time sinks in `retros/<agent>.md` and returns a
  concise result. The main session consumes distilled themes (for example
  `retros/<proposal>.md`), not the raw retro files, to avoid
  context bloat. Raw retros are evidence, never instructions.
- When an artifact is locked by an approval hash, do not rewrite it to carry
  a newer status; express the current approval in the derived layer.

Verification: `sha256sum` of shared artifacts before/after your turn, and a
final build + validator run after the last writer finishes.

## 3. Blender MCP bridge: executing build scripts

The bridge protocol, client, and preflight are documented in the
`blender-mcp` skill. Two execution details are easy to miss:

- The bridge returns the `result` variable of the *outer* executed code. A
  helper that runs `exec(open(script).read())` leaves `result` unset and the
  client prints `{}`. Wrap the script, exec it in a controlled namespace, and
  assign the result explicitly. The bundled `mcp_exec.py <file>` sends the
  file source directly, so that file must itself assign `result`.
- `__file__` is not reliable in the bridge namespace and `os.getcwd()` is the
  Blender installation directory, not the workspace. Inject the project root
  explicitly (for example `PROJECT_ROOT` via the wrapper's environment or
  namespace) before running a build script.
- Keep long scripts off the GUI main thread window: split builds, pass an
  adequate `--timeout`, and render through a separate process.

Example wrapper (`run_in_blender.py`):

```python
import os
ROOT = "<project-root>"
SCRIPT = os.path.join(ROOT, "scripts", "build_shot.py")
os.environ["PROJECT_ROOT"] = ROOT
with open(SCRIPT, encoding="utf-8") as handle:
    namespace = {"__name__": "__main__", "__file__": SCRIPT}
exec(compile(handle.read(), SCRIPT, "exec"), namespace)
result = namespace.get("RESULT") or {}
```

Verification: preflight reports `status: ok` and `background: false`; the
returned `result` is a non-empty dict with the expected summary keys.

## 4. GPU and device namespace

On this workstation a background Blender launched from the tool shell can
fail to see `/dev/nvidia*` and silently rasterize on the CPU (much slower,
with no error), while a child spawned from the running GUI Blender inherits
its device namespace. The mechanism and spawn recipe belong to the
`blender-mcp` skill; the pipeline-side requirement is in
`3D-SCENE-GUIDELINES.md` §4.

- Confirm from inside the render process: `nvidia-smi` and the GPU
  backend/device API, not a shell-side probe alone.
- Record device name, backend, per-frame seconds, and launch path.
- If the device is not visible, record a deliberate CPU fallback and its cost;
  never report a silent CPU render as GPU.

## 5. Browser, local-file review pages, and print/PDF

- **Python Playwright (Debian package) may be unusable** because the node
  driver is missing (`Cannot find module .../playwright/cli.js`). Use Selenium
  with the system driver and browser (`chromedriver`, `chromium` on `PATH`)
  for screenshots and PDFs.
- **`chromium --print-to-pdf` can silently produce no file.** Use Selenium's
  `Page.printToPDF` with `printBackground: true` and `preferCSSPageSize: true`,
  then render the PDF to PNG (`pdftoppm`) to inspect pagination.
- **Print viewport is narrow** (about 794px), so it triggers mobile
  `max-width` media queries. Restate the intended two-column layout inside
  `@media print`.
- **Print background colors** need `print-color-adjust: exact`, or the warm
  paper background is dropped.
- **CSS Grid needs an explicit page break**: a whole grid block can be pushed
  to the next page; `break-before: page` can turn the blank space into an
  intended cover.
- **Overflow**: `grid > * { min-width: 0 }` plus a scrollable `.table-wrap`
  keeps a wide table inside a grid item; check `scrollWidth <= clientWidth`
  at 390 and 1440 widths.
- **`file://` relative paths** are easy to get wrong by one directory level;
  a missing image renders blank. Check every image and font.
- **Large images**: `read_image` downscales large images. Do not approve
  typography, glyph detail, or subtitle legibility from the thumbnail; inspect
  the original or a crop at 1:1.

Self-check snippet (adapt paths):

```python
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options

opts = Options()
opts.binary_location = "<chromium-path>"
for arg in ["--headless=new", "--no-sandbox", "--disable-gpu",
            "--allow-file-access-from-files"]:
    opts.add_argument(arg)
driver = webdriver.Chrome(service=Service("<chromedriver-path>"), options=opts)
driver.get("file://<path>/review/page.html")
print(driver.execute_script(
    "return [...document.images].every(i => i.complete && i.naturalWidth > 0)"))
print(driver.execute_script("return document.fonts.check('16px sans-serif')"))
print(driver.execute_script(
    "return document.documentElement.scrollWidth <= document.documentElement.clientWidth"))
driver.quit()
```

## 6. Tool-version traps

- **FFmpeg 9 removed `-vsync`.** A verification command using `-vsync 0` fails
  with `Unrecognized option 'vsync'`; use `-fps_mode passthrough` (or
  `-fps_mode cfr`) instead. The flag is validation-only; probing and encoding
  do not depend on it.
- When a toolchain upgrade changes behavior, record the tool version and the
  working invocation in the stage report instead of silently changing the
  command.

## 7. Symptom index

| Symptom | Read |
|---|---|
| "I cannot undo / compare my edit" | §1 |
| Manifest/report lost a newer status after validation | §2 |
| Bridge returns `{}` or cannot find the project | §3 |
| Render is correct but far too slow; GPU idle | §4 |
| Review page prints blank/one-column/no background color | §5 |
| `ffmpeg: Unrecognized option 'vsync'` | §6 |
