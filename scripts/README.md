# Bridge and Render Scripts

Version: 1.0.4

Invocation reference for the runnable clients in this directory. Protocol,
preflight requirements, render/worker rules, safety, and report fields are
owned by `../BLENDER-MCP-BRIDGE.md`; this file only documents how to run the
tools.

These files are **skill tooling**, not project artifacts. A project may copy
the scripts it needs into its own `scripts/` directory, or call them by the
skill path. Project-specific builders (`build_shot_*.py`), ASS generators, and
compose commands still live in the project's `scripts/` directory; do not
overwrite them with this directory.

The host-side CLI scripts import `blender_bridge.py`; copy that file with any
CLI script you relocate. Host-side scripts are standard-library Python.
Scripts that run inside Blender (`inspect_scene.py`,
`capture_render_evidence.py`) import `bpy` and are not imported by the bridge
client.

The `../BLENDER-MCP-BRIDGE.md` links resolve only inside the skill package. If
you copy only the scripts, copy the guide too (or read it in the package); the
link targets are not available in a bare project `scripts/` directory.

## Validated version and self-repair

Validated with **Blender 5.3.0** (GUI live bridge and headless) and the
`bl_ext.lab_blender_org.mcp` add-on. Blender 5.2.2 LTS is the earlier reference
environment; re-run the preflight after any version change.

The host CLI `--help` epilog carries the validated version. If a script fails
and the failure is in its own protocol/API assumptions rather than the scene
or user code, read the installed add-on source
(`mcp_to_blender_server.py`, `weak_sandbox.py`, `cli.py`), fix the script, and
update the affected contract and regression check. The full rule is in
`../BLENDER-MCP-BRIDGE.md` §2.4.

The add-on gate, its two independent checks, and the exit `3` hard stop are
owned by `../BLENDER-MCP-BRIDGE.md` §2.2.1. `mcp_exec.py --health` is only a
diagnostic; `run_in_blender.py`/`gui_child_render.py` do not scan and point to
`bridge_preflight.py` on a transport failure.

## Inventory

| Script | Runs where | Purpose |
|---|---|---|
| `blender_bridge.py` | host Python | Client library: protocol, health probe, script wrapper |
| `mcp_exec.py` | host Python | Execute inline code or a file through the bridge |
| `bridge_preflight.py` | host Python | Required preflight: real execute, GUI session, output dir, JSON report |
| `run_in_blender.py` | host Python | Run a workspace build script in a controlled namespace and return `RESULT` |
| `gui_child_render.py` | host Python → GUI Blender | Spawn a headless render child from the GUI process (GPU namespace workaround) |
| `capture_render_evidence.py` | Blender process | Read-only device/backend/`nvidia-smi`/color-management evidence; optional caller-supplied launch path |
| `inspect_scene.py` | bridge or Blender | Read-only scene summary for inventory and build checks |

## Options

Common bridge options on the host CLIs: `--host`, `--port`, `--timeout`,
`--quiet` (where supported), and `--version` (prints the validated Blender
version). Defaults are in `../BLENDER-MCP-BRIDGE.md` §2.3.

| Script | Options |
|---|---|
| `mcp_exec.py` | `-e/--expr`, positional script, `--health`, `--quiet` |
| `bridge_preflight.py` | `--require-gui` (default), `--allow-background`, `--output-dir`, `--min-free-gb`, `--expected-blender-version`, `--expected-engine`, `--report`, `--quiet` |
| `run_in_blender.py` | `--root` (required), `--env KEY=VALUE` (repeatable), `--quiet` |
| `gui_child_render.py` | `--blend`, `--python`, `--log` (required); `--blender-bin`, `--append-log`, `--no-new-session`, `--quiet` |
| `capture_render_evidence.py` | `--out`, `--print`, `--launch-path`, `--version` (after `--`) |
| `inspect_scene.py` | none |

Run `<script> --help` for the full parser text.

## Invocation contract

- Exit codes: `0` success, `1` Blender-side error / failed gate, `2`
  transport, protocol, client, or report-write failure. `3` is preflight-only:
  both the filesystem and headless-Blender checks say the add-on is
  unavailable; the workflow must stop.
- Commands print the `result` dict as JSON; `--quiet` suppresses the
  non-result banners.
- Default host/port/timeout and the `BLENDER_MCP_*` environment variables are
  documented in `../BLENDER-MCP-BRIDGE.md` §2.3. Command-line options override
  them.
- Protocol behavior, retry policy, health-check rules, and render safety are
  in the guide; this file does not restate them.

## blender_bridge.py

```python
import blender_bridge

response = blender_bridge.health()
if not response.ok:
    raise SystemExit(response.message)
print(response.result["version"])

response = blender_bridge.execute_script(
    "scripts/build_shot.py", "/project", env={"DRY_RUN": "1"}, timeout=180
)
```

`execute_script` is the library form of the wrapper; its contract is in
`../BLENDER-MCP-BRIDGE.md` §6.2.

## mcp_exec.py

```bash
python3 scripts/mcp_exec.py --health --quiet
python3 scripts/mcp_exec.py -e "import bpy; result={'scene': bpy.context.scene.name}"
python3 scripts/mcp_exec.py build_scene.py --timeout 120
```

A file sent by this command is executed verbatim, so it must itself assign
`result` at module level. Use `run_in_blender.py` for scripts that assign
`RESULT`, need `PROJECT_ROOT`, or need a clean environment. `--health` is a
diagnostic only; it does not scan for or gate the add-on.

## bridge_preflight.py

```bash
python3 scripts/bridge_preflight.py \
  --output-dir /project/frames/s001/rev_001 \
  --min-free-gb 5 \
  --expected-blender-version 5.3.0 \
  --expected-engine BLENDER_EEVEE \
  --report /project/reports/bridge_preflight.json
```

Implements the add-on prerequisite and the host-evaluable checks in
`../BLENDER-MCP-BRIDGE.md` §2.2.1/§4.1, and writes/prints the report defined in
§4.2. Device visibility and launch path are render-child evidence (§7.4/§7.6),
not this command's checks. `--allow-background` accepts a headless session for
non-GUI work; the default requires a GUI.

## run_in_blender.py

```bash
python3 scripts/run_in_blender.py scripts/build_shot.py \
  --root /project --env DRY_RUN=1 --timeout 180
```

`--env` is repeatable. The wrapper contract, `RESULT` requirement, and
environment handling are in `../BLENDER-MCP-BRIDGE.md` §6.2. A transport
failure returns `2` and points to preflight; this script does not scan for the
add-on.

## gui_child_render.py

```bash
python3 scripts/gui_child_render.py \
  --blend /project/scenes/s001.blend \
  --python /project/scripts/render_s001.py \
  --log /project/reports/render_s001.log
```

Spawns and returns immediately; it never waits. The result contains the child
PID, GUI PID, command, log path, and immediate `running`/`returncode`. Use it
only when the condition in `../BLENDER-MCP-BRIDGE.md` §7.3 applies; the worker
contract is in §7.5. A transport failure returns `2` and points to preflight;
this script does not scan for the add-on.

## capture_render_evidence.py

```bash
blender -b /project/scenes/s001.blend \
  --python scripts/capture_render_evidence.py -- \
  --out /project/reports/render_evidence_s001.json
```

Writes the device/color subset defined in `../BLENDER-MCP-BRIDGE.md` §7.4 from
the process that runs it, including `validated_blender_version`.
`--launch-path` records a caller-supplied value; the render worker must add
`per_frame_seconds` to the stage report.

## inspect_scene.py

```bash
python3 scripts/mcp_exec.py scripts/inspect_scene.py --quiet
blender -b /project/scenes/s001.blend --python scripts/inspect_scene.py
```

Read-only summary: validated/actual Blender version, file, scene, engine,
frames, FPS, resolution, color management, collections, objects,
active/selected objects, cameras, materials, images (resolved path, packed,
exists, size), missing images, and image basename collisions. Lists are capped
at 200 entries with a warning; counts remain complete.

## Validation

```bash
python3 -m py_compile scripts/*.py
python3 scripts/mcp_exec.py --help
python3 scripts/bridge_preflight.py --help
blender -b /path/scene.blend --python scripts/inspect_scene.py
blender -b /path/scene.blend --python scripts/capture_render_evidence.py -- --out /project/reports/evidence.json
```

This release's validation exercised the client against a mock TCP bridge and
ran the two Blender-side scripts in Blender 5.3 headless. Re-run the commands
above on the target workstation; a stale pass from another host is not
evidence.
