# Blender MCP Bridge

Version: 1.0.2

Depends on: `STAGES.md` §3.7/§3.9; `3D-SCENE-GUIDELINES.md`; `SCENARIO-PLAYBOOKS.md`; `OPERATIONS-MISC.md`.
Required for: GUI Blender build or render.

Normative reference for the Blender MCP TCP bridge: setup, clients, code
execution, build recipes, render launch, device evidence, and troubleshooting.
It supplements the `build`, `blockout`, and `render` stages; it adds no stage,
gate, or artifact. Pipeline-side acceptance rules remain in `STAGES.md` §3.7 and
§3.9 and `3D-SCENE-GUIDELINES.md` §4–§5; runnable clients live in `scripts/`.

## 0. In-document index

Read this table first. This guide is a reference, not a linear tutorial.

Legend:

- **R** — required for the named task; read before acting.
- **C** — conditional; read only when the trigger applies.
- **S** — skip by default; read only when the listed symptom or decision
  matches.

| § | Level | Read when | Skip when |
|---|---|---|---|
| §1 Operating model | R | Any bridge use; deciding whether MCP is the right tool | The task is planning-only, FFmpeg-only, or pure 2D with no Blender |
| §2 Environment | C | First use on a host; bridge refuses connection; add-on/port changed | The host is known-good and a fresh preflight passed |
| §3 Client ownership | R | Deciding how to call the bridge | Not applicable: bridge work uses a shipped client; do not hand-roll sockets |
| §4 Preflight | R | Before any build or render through the bridge | A read-only inspection with a known-good bridge (still use a real execute) |
| §5 Execution rules | R | Authoring or editing Blender Python | Running an already-verified script unchanged |
| §6 Build scripts | C | Building, editing, saving, exporting, or rigging a scene | Render-only or inspect-only work |
| §7 Render path | C | Rendering, blockout previews, GPU/device evidence | Build-only, planning, or 2D-only work |
| §8 Inspect and viewport | C | Inspecting a scene or focusing the GUI viewport | The task already has a current scene report |
| §9 Protocol limits | C | Long scripts, timeouts, concurrent clients, large payloads | A short, known-good request |
| §10 Troubleshooting | C | Any bridge, script, render, or GPU symptom | Everything works; do not read speculatively |
| §11 Safety | R | Any write, save, export, or render | Pure read-only inspection that cannot modify user data |
| §12 Pipeline contract | R | Integrating the bridge into a stage or report | A one-off interactive inspection |
| §13 Verification | R | Claiming a build/render/preflight succeeded; handoff | Never before reporting success |
| §14 Command lookup | C | Choosing a command or its arguments | The command is already known |

### 0.1 Task router

- **Run an existing command** → §3, §14, `scripts/README.md`.
- **Inspect the current scene** → §1, §4, §5, §8.1.
- **Build or edit a scene** → §1, §4, §5, §6, §11, §12.
- **Save/export a `.blend` or GLB** → §6.3–§6.4, §11.
- **Render frames** → §4, §7, §12, §13.
- **Bridge is down / connection refused** → §10, then §2.
- **Add-on not installed** → §2.2.1; stop, print install steps, exit `3`.
- **Add-on behavior differs / protocol error** → §2.4, §9, §10.
- **Timeout, UI freeze, long script** → §9, §10.
- **Render is slow / GPU idle / device evidence missing** → §7.4, §10.
- **Add a new client or script** → §1, §3, §9, `scripts/README.md`.

### 0.2 Authority boundaries

| Topic | Owning file |
|---|---|
| Wire protocol, clients, preflight mechanics, GUI-child launch, bridge troubleshooting | This guide |
| Stage detail and stage gates | `STAGES.md` |
| JSON data contracts | `DATA-CONTRACTS.md` |
| Workflow, approval integrity, gate summary | `SKILL.md` |
| 3D orientation, lighting/exposure, device-evidence fields, keyframe acceptance | `3D-SCENE-GUIDELINES.md` |
| Render-host preflight in scenario workflows | This guide §4; `SCENARIO-PLAYBOOKS.md` §7 is a pointer |
| Environment-specific symptoms (no VCS, browser/print, shell GPU namespace) | `OPERATIONS-MISC.md` |
| Runnable implementations | `scripts/` (`scripts/README.md`) |

Do not copy a rule into a second file. If two files state the same limit,
threshold, or command, this table decides which one to change and which one to
replace with a link.

### 0.3 Non-negotiables

1. The endpoint is a raw TCP bridge, not HTTP, REST, SSE, or an MCP endpoint.
2. One request per connection; no state survives between requests.
3. A listening port, `curl`, or a bare TCP connect is not a health check.
4. Never render on the GUI main thread; use a separate process.
5. Never silently override a saved render setting in a worker.
6. A headless bridge response does not prove the GUI or its device namespace.
7. Do not treat the add-on's weak sandbox as a security boundary.

## 1. Operating model

### 1.1 When to use the bridge

Use the bridge when a running GUI Blender owns the scene and you need
deterministic, interactive control: inspect the open file, build or edit
objects, save deliverables, export assets, or launch a render child from the
GUI process.

Do not use the bridge when:

- the task is planning, captions, audio, or FFmpeg composition with no Blender
  scene;
- a headless `blender -b` process can do the work and no GUI state or GUI
  device namespace is required;
- you need a render: the bridge starts the render child, but the render itself
  belongs to a separate process (§7).

The bridge is a control channel, not a renderer and not a job runner.

### 1.2 Wire protocol

Each request uses one TCP connection:

1. Open a TCP connection to the configured host and port.
2. Send one UTF-8 JSON object followed by a null byte (`\0`).
3. Read one UTF-8 JSON response through its terminating null byte.
4. Close the connection.

Request:

```json
{
  "type": "execute",
  "code": "import bpy\nresult = {'ok': True}",
  "strict_json": true
}
```

Response shapes:

```json
{"status": "ok", "result": {"ok": true}, "stdout": "..."}
{"status": "error", "message": "Traceback ..."}
```

`strict_json` is required and must be a boolean. `type` must be `execute`.
`stdout` and `stderr` appear only when non-empty. On success, `result` must be
a JSON-serialisable Python `dict`; on error, `message` carries the traceback.
The server ignores a second execute request on the same connection.

### 1.3 Execution model

- Code runs on Blender's main thread in a fresh namespace; imports and
  variables from earlier requests do not persist.
- The namespace has no reliable `__file__`; `os.getcwd()` is the Blender
  installation directory, not the workspace.
- Long scripts freeze the GUI and block subsequent requests. Split work into
  stages and use a separate process for expensive renders.
- A traceback is returned as `status: error`; do not hide it behind a broad
  `try/except` that returns a success dict.
- `print()` output is captured in `stdout` and is the cheapest debug channel.

### 1.4 What the bridge is not

- Not an HTTP or SSE service; `curl` can hang.
- Not a liveness signal; use `scripts/bridge_preflight.py` or `--health`.
- Not a GPU namespace provider by itself; a child spawned by the GUI process
  inherits the GUI namespace (§7.3).
- Not a durable job system; a disconnected client does not cancel or own a
  spawned render child.
- Not a security boundary; inspect before writing and constrain paths yourself.

## 2. Environment and prerequisites

### 2.1 Verified reference environment

The following values were verified in the reference environment; they are
configurable, not universal.

| Item | Reference value |
|---|---|
| Blender | 5.3.0 (current validation: live GUI bridge + headless); 5.2.2 LTS is the earlier reference |
| Add-on | `bl_ext.lab_blender_org.mcp` (v1.0.3 in the 5.2.2 reference), enabled and autostart in GUI |
| Runtime protocol evidence | `mcp_to_blender_server.py` in the add-on directory; read only when behavior differs (§2.4) |
| Listener | `127.0.0.1:9876`, backlog 5; port is configurable |
| Availability | Only while the GUI Blender instance is running |
| Sandbox | `weak_sandbox.py` blocks a small set of operations; readable at runtime, not a security boundary |
| Typical idle round trip | ~0.25 s |

The add-on directory is normally under the Blender user configuration
directory, for example:

```text
<BLENDER_USER_DIR>/extensions/lab_blender_org/mcp/
```

Re-run the health probe after an add-on or Blender upgrade. If the response or
the limits differ from §1.2/§9, read the installed source as described in
§2.4; do not assume §9 is still accurate.

### 2.2 Prerequisites and startup

Before acting, confirm:

- [ ] GUI Blender is running.
- [ ] The MCP add-on is enabled and its socket server has started.
- [ ] The configured host and port reach the intended GUI instance.
- [ ] The current `.blend` and output directory are known.
- [ ] The current scene contains no unsaved user work that a save would move.

If the connection is refused, ask the user to start the GUI Blender and the
add-on server. Do not launch an unrelated background Blender hoping to
recreate the bridge or its device namespace. Starting Blender with `-b` does
not start this socket service by default, and the background CLI command for
the service is not reliable in the tested version.

#### 2.2.1 Installation check and hard stop

`scripts/bridge_preflight.py` is the **single required environment gate**. It
attempts a real execute first; a successful response is proof that the add-on
is installed and running, so the success path performs **no filesystem scan**.

Only when the TCP **connection cannot be established** does it probe the
add-on with two independent methods:

1. enumerate the exact Blender extension/legacy paths and validate the
   manifest `id = "mcp"`;
2. ask a headless Blender (`addon_utils.modules()`) which add-ons are
   installed, which covers custom locations the filesystem scan may not know.

It reports installed when either method confirms the add-on. It reports
`addon.status: "unavailable"` only when **both** methods fail.

If the connection **was established** but no complete response arrived
(read timeout, peer closed, or malformed response), the add-on status is
`unknown`: return `2`, do not scan, and do not exit `3`. The GUI may simply be
busy; an incomplete response is not evidence that the add-on is missing.

`scripts/mcp_exec.py --health` is an optional diagnostic: it performs a real
execute but does not scan or act as a second gate. `run_in_blender.py` and
`gui_child_render.py` do not scan either; on a transport failure they return
`2` and point to `bridge_preflight.py`. Do not run `--health` and preflight as
two separate add-on checks.

If `addon.status == "unavailable"` (the report's top-level status is
`failed`, and preflight exits `3`):

The one exception is a report-write failure: if `--report` cannot be written,
preflight still prints the installation steps but exits `2`
(report-write failure), matching the exit-code table.

1. The client prints the installation steps and stops (exit `3`, or `2` if the
   report write failed).
2. The stage **stops immediately**. Do not continue with build/render, do not
   fall back to a different Blender process, and do not silently use a
   headless CPU path.
3. Ask the user to install/enable the add-on, then re-run the preflight.

Installation steps:

1. Open Blender 5.x in GUI mode.
2. `Edit > Preferences > Get Extensions`, search for MCP, install and enable
   `bl_ext.lab_blender_org.mcp`. Offline: use
   `Preferences > Add-ons/Extensions > Install from Disk` with the add-on zip.
3. In the add-on preferences, start the MCP server and enable autostart.
4. Confirm it listens on `127.0.0.1:9876`, or configure the intended port.
5. Re-run `python3 scripts/bridge_preflight.py`.

The filesystem method is deliberately narrow, not a general repository scan;
the headless Blender query is the fallback for custom locations. You can also
set `BLENDER_USER_EXTENSIONS` (or start the server) so the probe can find it;
an unreachable but installed add-on exits `2` with a start/enable message
instead of `3`.

### 2.3 Configuration and paths

Bridge clients accept command-line options and these environment variables:

| Setting | Default | Environment |
|---|---|---|
| Host | `127.0.0.1` | `BLENDER_MCP_HOST` |
| Port | `9876` | `BLENDER_MCP_PORT` |
| Execution timeout | `60` s (`mcp_exec`/`run_in_blender`); preflight `15`, GUI child `30` when unset | `BLENDER_MCP_TIMEOUT` (all clients) |
| Headless probe binary | `blender` on `PATH` | `BLENDER_BIN` |

Command-line options override environment values. Project-root injection is
separate: `scripts/run_in_blender.py --root <project>` sets `PROJECT_ROOT`
because the bridge working directory is not the workspace.

Use the project's designated workspace for scripts and deliverables. The
bridge process can read and write files outside the agent's file sandbox;
that is a reason to constrain paths, not a permission to write anywhere.

### 2.4 Runtime source inspection (allowed)

Reading the installed Blender MCP add-on source is **allowed and expected**
when the live bridge behaves differently from this guide or a script fails at
a protocol boundary. This is how script functionality is repaired at runtime
for the installed Blender/add-on version.

Use the add-on's own files as runtime evidence:

- `mcp_to_blender_server.py` — framing, `strict_json` behavior, request
  limits, error shapes, main-thread scheduling;
- `weak_sandbox.py` — the exact blocked operations in this build;
- `cli.py` — background-mode behavior and command registration.

Rules for using the source:

1. Read only the installed add-on's files; do not browse unrelated Blender or
   system files.
2. Record the add-on version, source path, and a content hash in the stage or
   bridge report whenever source inspection changed a decision.
3. Treat the source as version-specific evidence. If it contradicts §1.2 or
   §9, adapt the client or script to the installed behavior, then update
   §1.2/§9 and add a regression check (mock or direct execute) for the case.
4. Do not vendor or copy the add-on source into the skill. This document
   remains the default protocol description; the source is a runtime
   diagnostic.
5. Do not use source inspection as an excuse to skip the preflight or to
   trust an unverified assumption. The live execute remains the final check.

This allowance is deliberate: a self-contained protocol description can be
stale for a newer add-on, and repairing the script in place is preferable to
guessing.

The shipped scripts repeat the validated Blender version in their docstrings,
`--help` epilog, and `--version`, together with this self-repair rule.

## 3. Client ownership

Runnable clients live in `scripts/`. `scripts/README.md` is the single source
for their inventory, exact commands, options, exit codes, and examples; this
guide owns the protocol, connection defaults, and safety rules those clients
implement. Use the shipped library for new work and do not hand-roll a socket
client.

The client opens one connection per request and does not retry (§1.2–§1.3).
Add a bounded retry only for a transient transport failure, and never retry a
script that may have already performed side effects without an idempotent
cleanup contract. A success exit code means Blender returned `status: ok`; it
does not mean the scene or render is correct.

## 4. Preflight

### 4.1 Required checks

Run `scripts/bridge_preflight.py`; it performs the add-on gate owned by §2.2.1
and the checks below. Do not add a separate `--health` gate.

1. Execute a real request; require `status: ok` and `alive: true`.
2. Require `bpy.app.background == false` for a GUI-child path. A `true`
   response reached a headless process and does not prove the GUI session or
   its device namespace.
3. Confirm the output directory exists, is a directory, accepts a write, and
   has space for the expected frames (pass `--min-free-gb` when the count is
   known).
4. Confirm the Blender version and engine match the recorded config. Pass
   `--expected-blender-version` and `--expected-engine` for an exact check, or
   compare the recorded values manually.
5. Device visibility and the launch path are **render-child** evidence, not
   host-preflight checks. The preflight reports them as `not_applicable` and
   defers them to §7.4/§7.6 after the child starts; a passed preflight is not
   GPU evidence.
6. Record the result in the stage report.

Port presence, `ss`, `curl`, and a bare TCP connect are not checks.

### 4.2 Preflight report

Use `scripts/bridge_preflight.py`; invocation and options are in
`scripts/README.md`. The report records:

- `status`: `passed` or `failed`;
- `generated_at`, `bridge.host`, `bridge.port`;
- `checks`: `addon_installed`, `execute`, `gui_session`, `output_dir`, each
  `passed`, `failed`, or `not_applicable`. When the health response is
  successful, `blender_version` and `engine` are present and are
  `not_applicable` when no expected value was supplied; early transport,
  protocol, or execution failures may contain only `execute` and
  `addon_installed`. `device_evidence` is a deferred `not_applicable` on
  completed checks;
- `blender`: `alive`, `version`, `build_hash`, `file`, `scene`, `engine`,
  `background`, `pid`;
- `addon`: `addon_id`, `status`, `installed`, `path`/`version` (one primary
  entry on the unreachable path), `evidence`, and up to ten searched paths;
  `reason` and `methods` are present when applicable (the success and
  connected-unknown paths may omit them). On success, `evidence` is
  `real execute` and `path` is `null`; no filesystem probe is performed. On a
  connected-but-incomplete response, `status` is `unknown` and no probe runs;
- `requirements`: `gui_session`, `output_dir`, `min_free_gb`, and the expected
  version/engine values;
- `warnings`.

Re-run the preflight after a GUI restart, a port change, a long idle period,
or a failed request. Do not reuse a pass from another host or another Blender
process.

A passed preflight proves the bridge, session mode, and output path only; it
does not prove a GPU render. Add the §7.4 device evidence and §7.6 launch path
after launching the render child.

### 4.3 Failure handling

- **Connection failure** (refused / host unreachable): stop. The preflight
  probes the add-on by filesystem enumeration and a headless Blender query.
  If both say unavailable, follow the add-on-missing rule; if installed, ask
  the user to start the GUI add-on server. Do not launch a background Blender
  as a substitute.
- **Connected but incomplete response** (read timeout, peer closed, malformed
  response): stop with exit `2` and `addon.status: "unknown"`. The GUI may be
  busy or the endpoint may be a different local service. Do not scan, do not
  conclude the add-on is missing, and do not exit `3`.
- **Add-on missing**: stop immediately, print the installation steps, and
  exit `3`. Do not continue the stage or substitute another Blender process.
- **Execution failure**: Blender is reachable but the probe raised. Read the
  traceback; fix the environment or the code before proceeding.
- **GUI check failure**: the response came from a headless process. Stop for
  GUI-child work; a headless response is the wrong process.
- **Output check failure**: fix the path, permissions, or free space before
  rendering. Do not render into a directory that was not validated.

A failed preflight blocks the stage. Record the exact failed check; do not
replace it with a generic "render failed".

## 5. Code execution rules

### 5.1 Execution rules

Always:

```python
import bpy

result = {"ok": True}
```

- Import `bpy`; import `bmesh` and `mathutils` when needed. The namespace is
  clean on every request.
- Assign `result` on every successful path and make it a plain dict of names,
  numbers, strings, lists, and dicts. Convert objects to names or coordinates.
- Let exceptions propagate when useful; the bridge returns the traceback.
- Use `print()` for debugging; captured output is returned as `stdout`.
- Keep scripts short enough not to freeze the UI for long. Stage large builds.
- Do not send a second request over the same connection.

Weak-sandbox limits in the tested version include `sys.exit()`,
`bpy.ops.wm.quit_blender`, and several factory/user-preference reset
operations. Do not rely on this as a security boundary.

### 5.2 Localization-safe access

Blender node labels are localized by the UI language. Never index nodes by
English display names:

```python
principled = next(
    node for node in material.node_tree.nodes
    if node.type == "BSDF_PRINCIPLED"
)
background = next(
    node for node in world.node_tree.nodes
    if node.type == "BACKGROUND"
)
```

Use `node.type`, data-block pointers, or stable custom properties. A
`KeyError: 'Principled BSDF'` means the display name was localized, not that
the material is missing.

### 5.3 Idempotency and ownership

Undo is not reliable for direct data-API changes. Make build scripts safe to
rerun:

- Tag every generated object and collection with a project-specific custom
  property, for example `obj["pipeline_owner"] = "s001:build"`.
- At the start of a rebuild, remove only content carrying that tag.
- Use dedicated collections for generated content.
- Never delete untagged or user-authored objects.
- Remove collection trees recursively and unlink objects; removing a parent
  link does not prove child removal.

```python
import bpy

TAG = "pipeline_owner"

for obj in [item for item in bpy.data.objects if item.get(TAG)]:
    bpy.data.objects.remove(obj, do_unlink=True)
```

Verify the active scene after a rebuild; do not promote a build that left
suffixed duplicates or stale animation targets.

### 5.4 Undo, saving, and file ownership

- `bpy.ops.wm.save_as_mainfile()` changes the file currently open in the GUI
  session. Treat it as a change to user state, not a background export.
- Confirm the target `.blend` before saving over an existing file.
- File writes occur in the Blender process; the agent's file sandbox does not
  apply. Still write only inside the designated project/workspace.
- A failed script may already have modified the scene. Report partial side
  effects accurately; do not claim a clean rollback.

## 6. Running build scripts

### 6.1 The outer-result trap

The bridge returns the `result` variable of the *outer* executed code. If a
helper runs another script with `exec(open(path).read())`, that inner
`result` never reaches the bridge and the client prints `{}`.

`__file__` is not reliable in the bridge namespace, and `os.getcwd()` is the
Blender installation directory. Inject the project root explicitly.

### 6.2 Wrapper contract

Use `scripts/run_in_blender.py`; invocation and options are in
`scripts/README.md`. The wrapper:

- resolves the script and project root to absolute paths;
- injects `PROJECT_ROOT` into the environment and the namespace;
- injects `__file__` as the script path;
- executes the script with `__name__ = "__main__"`;
- accepts `RESULT` or `result` and requires a dict;
- restores the Blender process environment after execution.

The script must assign a module-level `RESULT` (preferred) or `result` dict.
Assigning neither is an error, not an empty success; an empty dict is a legal
summary only when it is explicitly assigned.
Raising an exception is the failure channel; a success dict with
`{"ok": false}` is not a substitute for a traceback unless the stage contract
explicitly defines it.

`--env` is repeatable. `PROJECT_ROOT` is owned by the wrapper and is rejected
inside `--env`. Use a documented prefix such as `PIPELINE_` for project
variables; do not leak GUI or MCP session variables into render children.
The wrapper does not synthesize `sys.argv`; pass parameters through `--env` or
project configuration, not through command-line flags.

### 6.3 Build script contract

A build script should:

- read configuration from the project (JSON/config), not hardcode machine
  paths or output specifications;
- resolve files to canonical absolute paths before loading;
- remove only owned content at the start (idempotent rerun);
- tag generated collections and objects with ownership metadata;
- return a summary dict containing at least: shot/scene ID, `.blend` path,
  object/collection counts, Blender version, and any warnings;
- support a non-destructive dry run when practical (`DRY_RUN=1`);
- leave the scene in a state that can be saved and rendered;
- never clear the whole scene or delete untagged objects.

The pipeline's `build` stage owns the artifact contract; this guide owns how
the script reaches Blender.

### 6.4 Build recipes

**BMesh tube between two points.** Use `bmesh` when predictable topology and
reduced operator-context dependence matter:

```python
import bmesh
from mathutils import Vector, Matrix

def create_tube(bm, point_a, point_b, radius_a, radius_b=None, segments=20):
    a = Vector(point_a)
    b = Vector(point_b)
    axis = b - a
    if axis.length == 0:
        raise ValueError("Tube endpoints must be different")

    geom = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segments,
        radius1=radius_a,
        radius2=radius_b if radius_b is not None else radius_a,
        depth=axis.length,
    )
    rotation = Vector((0, 0, 1)).rotation_difference(axis.normalized())
    transform = Matrix.Translation((a + b) * 0.5) @ rotation.to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=transform, verts=geom["verts"])
    return geom
```

BMesh primitive argument names have changed across versions (for example UV
sphere radius vs diameter). Check the installed API or use a narrow
compatibility fallback instead of assuming one signature.

**Save a `.blend` and export selected geometry as GLB.**

```python
import bpy

bpy.ops.wm.save_as_mainfile(
    filepath="/absolute/path/scene.blend",
    check_existing=False,
)

obj = bpy.context.view_layer.objects.active
if obj is None:
    raise RuntimeError("No active object to export")

bpy.ops.object.select_all(action="DESELECT")
obj.select_set(True)
bpy.context.view_layer.objects.active = obj

bpy.ops.export_scene.gltf(
    filepath="/absolute/path/model.glb",
    export_format="GLB",
    use_selection=True,
    export_yup=True,
    export_apply=True,
)

result = {"blend": bpy.data.filepath, "exported_object": obj.name}
```

Set the selection and active object explicitly before a selection-based
export; otherwise the GLB can be empty. Confirm the glTF exporter is enabled.

**Rigging and walk-cycle notes.**

- For rigid character parts, use vertex groups named exactly like the bones,
  weight `1.0`.
- Place joint spheres at joint pivots; rotating a child bone around the pivot
  keeps the joint center covered without smooth weights.
- Record generated vertices during mesh construction; after
  `bm.verts.index_update()`, use indices to build vertex groups.
- Build the rest mesh in the intended rest pose. Do not construct a raised-arm
  mesh and force it down only through animation.
- For a leg chain rotating around the same world X axis, the foot's world
  pitch is the sum of thigh, shin, and foot rotations. Use the sum when
  reasoning about sole contact.
- For automatic ground correction, evaluate the mesh's lowest point per frame
  and offset the hips by `-minZ`. Compute the offset before attaching the
  action/keyframes so animation evaluation does not overwrite it.
- Blender 4.4+ uses layered Actions; `action.fcurves` may be empty. Traverse
  layers → strips → channelbags when inspecting animation curves.
- Validate gait from a side-view camera to distinguish leg crossing and foot
  contact.

**Camera-relative orientation.** A panel, card, slab, or grid intended to face
the camera must have its world normal pointing at the camera, not a default
`+Z`. The basis, verification dot product, and evaluation-order trap are owned
by `3D-SCENE-GUIDELINES.md` §1; do not restate or approximate them here.

**Viewport focus.** See §8.2. It is GUI-only and requires an active screen and
3D View area.

## 7. Render path

### 7.1 Never render on the GUI main thread

Do not call `bpy.ops.render.render()` through the bridge for normal
rendering. It blocks Blender's main thread, freezes the UI, and prevents the
socket bridge from serving requests.

Blockout previews may use a short render, but the same rule applies: use a
separate process for anything longer than a trivial still, and never present a
GUI-thread render as a reproducible pipeline render.

### 7.2 Managed background process

Prefer a managed background job when the render child does not need the GUI
device namespace:

```bash
blender -b /absolute/path/scene.blend --python-expr \
"import bpy; s=bpy.context.scene; s.render.filepath='/absolute/path/out.png'; bpy.ops.render.render(write_still=True)"
```

Details that are easy to miss:

- Use `write_still=True` for the exact configured filename; `-f 1` may append
  a frame number.
- For a contiguous sequence, set `scene.render.filepath` to the exact
  per-frame path (`frame_%05d.png`) instead of relying on automatic numbering.
- A saved `.blend` can contain several scenes. Select the intended scene
  explicitly (`bpy.context.window.scene = bpy.data.scenes[name]`) and assert
  `bpy.context.scene.name` before rendering; `-b` does not guarantee the
  expected active scene.
- Do not use `nohup blender ... &` as a substitute for a managed job. In the
  tested environment the detached process was terminated and the log was
  empty.
- Frame sequence discovery and encoding sort by numeric index, never
  lexicographically; the full frame contract is owned by `STAGES.md` §3.11.

### 7.3 GUI-child launch

In the tested Linux environment, a background Blender launched from the tool
shell could not see `/dev/nvidia*` and silently fell back to CPU, while a
child spawned by the running GUI Blender inherited the GUI process's device
namespace.

Use this only after confirming that condition:

`scripts/gui_child_render.py` performs this launch (invocation in
`scripts/README.md`).

The equivalent spawn is:

```python
import bpy
import subprocess

with open(log_path, "wb") as log_file:
    process = subprocess.Popen(
        [bpy.app.binary_path, "-b", blend_path, "--python", script_path],
        stdout=log_file,
        stderr=subprocess.STDOUT,
        start_new_session=True,
    )
```

The child is detached; poll its log and process rather than waiting on the
GUI. The render script must configure Cycles GPU rendering as appropriate for
the installed hardware and Blender version (set the compute device type,
enumerate and enable devices, set `scene.cycles.device = "GPU"`), and it must
capture device evidence. Verify the actual log/device; do not assume GPU use.
The child PID may be invisible from a different PID namespace or due to
permission limits; verify the log and output files, not `ps -p <pid>` alone.

### 7.4 Device and color-management evidence

The acceptance fields, CPU-fallback rule, and exposure authority are owned by
`3D-SCENE-GUIDELINES.md` §3–§5. Use `scripts/capture_render_evidence.py` to
capture the device/backend/`nvidia-smi`/color-management subset from inside the
render process (invocation in `scripts/README.md`); pass `--launch-path` to
record the caller-supplied launch path. The script cannot measure per-frame
seconds; the render worker must add that field. It is read-only.

### 7.5 Worker contract

Render-setting authority, override recording, and the no-silent-override rule
are owned by `3D-SCENE-GUIDELINES.md` §3. On the bridge side, record the
`launch_path`, device evidence, and effective color-management values in the
§7.6 report; do not add a second copy of the override policy here.

### 7.6 Render report

Record at least:

| Field | Value |
|---|---|
| `bridge_alive` | Preflight result |
| `background` | `false` for a GUI-child path |
| `blender_version` | Exact version/build |
| `file` / `scene` | `.blend` and active scene |
| `bridge_host` / `bridge_port` | Endpoint used |
| `launch_path` | managed job, GUI child, or CPU fallback |
| `device` / `backend` | Device name and backend |
| `nvidia_smi` | Output captured inside the render process |
| `per_frame_seconds` | Measured, not estimated |
| `color_management` | Effective values actually used |
| `fallback_reason` | Present only for a deliberate CPU fallback |

The pipeline-side acceptance fields and metric definitions remain in
`3D-SCENE-GUIDELINES.md` §4–§5 and `SCENARIO-PLAYBOOKS.md` §9.

### 7.7 Failure handling

- **Bridge dies mid-run or GUI closes**: the child may be detached. Check the
  render log and process directly. Reopen the GUI for new bridge commands; do
  not assume the old job control survived.
- **Child exits immediately**: inspect the log; the command or render script
  failed. The returned `running`/`returncode` is a snapshot, not a completion
  check.
- **No log output**: the child may have failed before opening the log, or the
  log path was wrong. Verify the directory and command.
- **Render is correct but too slow**: check the device evidence; a silent CPU
  fallback is the common cause. Do not "fix" it by raising exposure.
- **Missing frames**: verify the scene selection, frame range, and exact
  `frame_%05d` path; the numeric frame contract is in `STAGES.md` §3.11.

## 8. Inspecting and user-facing operations

### 8.1 Scene inspection

Use `scripts/inspect_scene.py` through the bridge or Blender; invocation and
returned fields are in `scripts/README.md`.

Use it before a build, after a rebuild, and when an image resolves by
basename to an unexpected path. A missing image is a build defect, not a
render-time surprise.

### 8.2 Viewport focus

GUI-only; requires an active screen and a 3D View area.

```python
import bpy

obj = bpy.data.objects["GeneratedObject"]

for area in bpy.context.screen.areas:
    if area.type != "VIEW_3D":
        continue

    area.spaces.active.shading.type = "MATERIAL"
    window_region = next(region for region in area.regions if region.type == "WINDOW")

    with bpy.context.temp_override(area=area, region=window_region):
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.view3d.view_selected()
        bpy.ops.object.select_all(action="DESELECT")
    break

result = {"viewport_focused": True, "object": obj.name}
```

Do not use viewport operations in a headless render path.

### 8.3 Safe rerun and cleanup

Inspect the current scene first (§8.1), then rebuild. Ownership tagging,
scoped removal, idempotency, and the prohibition on deleting untagged content
are owned by §5.3; do not duplicate the checklist here.

## 9. Protocol limits and cautions

Verified in the reference environment. If an add-on upgrade changes behavior,
inspect the installed source per §2.4 and update this table; do not assume the
old limits hold.

The numeric limits were measured on the 5.2.2 reference; the 5.3 live
validation confirmed the protocol but did not re-measure every limit.

| Item | Observed behavior |
|---|---|
| Maximum request | 10 MiB |
| Requests per connection | 1 |
| Request timeout | ~10 s by polling tick; idle conditions may stretch it |
| Response write timeout | 30 s |
| Execution thread | Blender main thread |
| Typical idle round trip | ~0.25 s |
| Empty connection | May remain open for several seconds; do not probe with it |
| Concurrent clients | Not stress-tested; long tasks occupy the main thread |

A long script can freeze the GUI and block subsequent requests. Split work
into sensible stages, pass an adequate `--timeout`, and render in a separate
process.

## 10. Troubleshooting

Diagnose in this order: transport → protocol response → Blender-side
execution → GUI/session → device. Do not start by changing render settings.

| Symptom | Likely cause | Action |
|---|---|---|
| `ConnectionRefusedError` | GUI Blender closed or add-on server not running | Start Blender; enable/start the add-on |
| `curl` hangs or `nc` gives no useful response | Endpoint is raw TCP, not HTTP | Use `scripts/mcp_exec.py` |
| No response / timeout | Missing null terminator, invalid request, or the main thread is busy | Use the bundled client; check for a previous long task |
| Socket connected, then timeout/close | The GUI main thread is busy, or the port belongs to another local service | Exit `2` with add-on `unknown`; retry/inspect the GUI. Do not classify as "not installed" |
| Preflight reports `addon.status: unavailable` | Both filesystem enumeration and headless Blender query failed | Install per §2.2.1; exit `3` and stop |
| `NameError: bpy is not defined` | Missing import in a fresh namespace | Add `import bpy` |
| `KeyError: 'Principled BSDF'` | Localized node label | Find the node by `node.type` |
| `result` is not JSON serializable | Blender object or unsupported value in `result` | Convert to names, numbers, strings, lists, dictionaries |
| Client prints `{}` | Inner script's `result` never reached the bridge | Use `run_in_blender.py` or assign the outer `result` |
| Script cannot find the project | Bridge cwd is the Blender install directory | Inject `PROJECT_ROOT`; use absolute paths |
| Objects partially created before an error | Script is not safely repeatable | Add ownership tags and cleanup at script start |
| Background render process disappears | Detached process lifecycle is unmanaged | Use a managed job or confirm the GUI-child process |
| GLB export is empty | Selection/active object not set | Select the object and set it active before export |
| GPU idle in a shell-launched render | Child cannot see GPU devices | Verify device visibility; use the GUI-child path if confirmed |
| Preflight says `background=true` | Reached a headless process | Use the GUI instance; do not claim its namespace |
| Bridge dies mid-run / GUI closed | GUI or add-on stopped; child may be detached | Check the log/process; reopen the GUI for new commands |
| Evidence report has no GPU backend | Headless process has no initialized GPU context | Record the warning; capture from the actual render process |
| `nvidia-smi` fails inside the process | Driver/device not visible in this namespace | Record the failure and a deliberate CPU fallback |

## 11. Safety and user-data preservation

- Inspect the current scene before modifying it.
- Never clear the whole scene or delete untagged objects unless the user
  explicitly requests it.
- Do not overwrite an existing `.blend`, render, or export without checking
  the target and obtaining confirmation when overwrite intent is ambiguous.
- Treat `save_as_mainfile()` as a change to the currently open GUI session's
  file path.
- Keep generated files inside the designated workspace.
- Do not assume the weak sandbox is a security boundary.
- Report execution errors and partial side effects accurately; a failed script
  may already have modified the scene.
- Never put credentials or tokens in bridge code, logs, or reports.
- Do not submit private source assets to external services without
  authorization.

## 12. Pipeline integration contract

### 12.1 Stage mapping

| Stage | Bridge role | Required record |
|---|---|---|
| `build` | Execute the tested builder; save the `.blend` | Bridge alive, Blender version, `.blend` path, scene, build summary |
| `blockout` | Build/update preview and launch the preview render | Preflight, launch path, frame range, output paths |
| `render` | Preflight, then launch a managed job or GUI child | All §7.6 fields; device evidence from inside the process |
| `verify` | Consume the render evidence and reports | No bridge claim without a current report |

The bridge is not used by planning, captions, audio mixing, or final FFmpeg
composition unless a Blender scene is actually being built or rendered.

### 12.2 Report fields

Stage reports should include the fields in §7.6 plus:

- `bridge_preflight` report path and `generated_at`;
- `script` path and its content hash;
- `result` summary returned by the builder;
- any environment variables passed to the child;
- warnings and fallback reasons.

A report is current only for the exact host, process, and configuration it
measured. Reusing a report across a GUI restart or a different machine is not
evidence.

### 12.3 Authority and isolation

- This guide owns bridge mechanics; `STAGES.md` owns stage detail and gates;
  `DATA-CONTRACTS.md` owns the JSON contract semantics;
  `3D-SCENE-GUIDELINES.md` owns 3D acceptance metrics.
- A bridge session is a long-lived GUI process. Do not mutate its environment
  for an unrelated child; `run_in_blender.py` restores what it sets.
- Scope child environment variables with a documented prefix or allowlist.
- One declared writer per shared artifact; serialize the final build/validate
  when multiple agents share a workspace (`OPERATIONS-MISC.md` §2).

### 12.4 Failure behavior

- Stop the stage and report the exact prerequisite; do not substitute a
  different Blender process silently.
- Do not change production mode on failure (`blender_ai` → `blender` needs
  review; see `STAGES.md` §3.10).
- Preserve failed outputs and diagnostics; do not overwrite the only valid
  revision.
- Bound retries; an idempotent builder may be retried, a non-idempotent one
  must be cleaned up first.

## 13. Verification and handoff

Before claiming success:

- [ ] `bridge_preflight.py` passed on the current GUI process.
- [ ] The build script returned a dict with the expected keys.
- [ ] The `.blend` exists at the recorded path and opens.
- [ ] The render child was launched by the recorded path (not the GUI thread).
- [ ] Device evidence was captured inside the render process, or a deliberate
      CPU fallback is recorded with its cost.
- [ ] The effective color-management values are recorded; no silent override.
- [ ] Frame count, resolution, and scene name match the expected contract.
- [ ] The render report cites the current preflight and evidence timestamps.
- [ ] No user-authored or untagged content was deleted.
- [ ] The stage report identifies warnings and partial side effects.

Run the validation commands in `scripts/README.md` before handoff.

## 14. Command lookup

Every invocation detail — inventory, flags, exit codes, and examples — is
single-sourced in `scripts/README.md`. Connection defaults and environment
variables are in §2.3. This guide does not restate the command lines. Open
`scripts/README.md` to choose or run a client; return here for the rule the
client implements.
