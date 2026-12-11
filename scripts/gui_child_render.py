#!/usr/bin/env python3
"""Spawn a headless render child from the running GUI Blender.

In the tested Linux environment a background Blender launched from the tool
shell could not see ``/dev/nvidia*`` and silently fell back to CPU, while a
child spawned by the GUI Blender inherited the GUI process's device namespace.
Use this only when that environment-specific condition is confirmed; otherwise
a managed background job is simpler.

The child is started and the bridge call returns immediately. This command
does **not** render on the GUI main thread and does **not** wait: poll the log
and the process, then capture device evidence from the render process.

Usage:
    python3 scripts/gui_child_render.py \
        --blend /project/scenes/s001.blend \
        --python /project/scripts/render_s001.py \
        --log /project/reports/render_s001.log

Exit codes:
    0  child spawned (status=ok)
    1  Blender-side error, including a non-GUI session
    2  transport/protocol/client failure

Validated with Blender 5.3.0 and the ``bl_ext.lab_blender_org.mcp`` add-on.
If the launch fails because this script's bridge handling is wrong for the
installed add-on, read the add-on source and fix the script; see
``BLENDER-MCP-BRIDGE.md`` §2.4.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import blender_bridge


def _build_code(
    blend: Path,
    script: Path,
    log: Path,
    *,
    binary: str | None,
    append_log: bool,
    new_session: bool,
) -> str:
    return (
        "import bpy, os, subprocess\n"
        "from datetime import datetime, timezone\n"
        f"blend = {str(blend)!r}\n"
        f"script = {str(script)!r}\n"
        f"log = {str(log)!r}\n"
        f"binary = {binary!r} or bpy.app.binary_path\n"
        "if bpy.app.background:\n"
        "    raise RuntimeError(\n"
        "        'gui_child_render requires a GUI Blender session; a headless '\n"
        "        'session does not provide the GUI device namespace'\n"
        "    )\n"
        "for _label, _path in (('blend', blend), ('render script', script)):\n"
        "    if not os.path.isfile(_path):\n"
        "        raise FileNotFoundError(f'{_label} not found: {_path}')\n"
        "_log_dir = os.path.dirname(log)\n"
        "if _log_dir and not os.path.isdir(_log_dir):\n"
        "    raise FileNotFoundError(f'log directory not found: {_log_dir}')\n"
        f"_mode = 'ab' if {append_log!r} else 'wb'\n"
        "with open(log, _mode) as _log_file:\n"
        "    _command = [binary, '-b', blend, '--python', script]\n"
        "    _process = subprocess.Popen(\n"
        "        _command,\n"
        "        stdout=_log_file,\n"
        "        stderr=subprocess.STDOUT,\n"
        f"        start_new_session={new_session!r},\n"
        "    )\n"
        "result = {\n"
        "    'pid': _process.pid,\n"
        "    'gui_pid': os.getpid(),\n"
        "    'background': bpy.app.background,\n"
        "    'command': _command,\n"
        "    'blend': blend,\n"
        "    'script': script,\n"
        "    'log': log,\n"
        "    'running': _process.poll() is None,\n"
        "    'returncode': _process.poll(),\n"
        "    'started_at': datetime.now(timezone.utc)\n"
        "        .isoformat(timespec='seconds')\n"
        "        .replace('+00:00', 'Z'),\n"
        "}\n"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blend", required=True, help="saved .blend file to render")
    parser.add_argument("--python", dest="python_script", required=True, help="render script")
    parser.add_argument("--log", required=True, help="render log path")
    parser.add_argument(
        "--blender-bin",
        help=(
            "Blender executable for the child: absolute path or a name the GUI "
            "process resolves on PATH (default: bpy.app.binary_path)"
        ),
    )
    parser.add_argument(
        "--append-log",
        action="store_true",
        help="append to the log instead of overwriting it",
    )
    parser.add_argument(
        "--no-new-session",
        dest="new_session",
        action="store_false",
        default=True,
        help="do not detach the child into a new session",
    )
    parser.add_argument("--quiet", action="store_true", help="print only the result JSON")
    blender_bridge.add_connection_arguments(parser, timeout_default=30.0)
    args = parser.parse_args(argv)

    blend = Path(args.blend).expanduser().resolve()
    script = Path(args.python_script).expanduser().resolve()
    log = Path(args.log).expanduser().resolve()
    if args.blender_bin:
        candidate = Path(args.blender_bin).expanduser()
        binary = (
            str(candidate.resolve())
            if candidate.is_absolute() or candidate.exists()
            else args.blender_bin
        )
    else:
        binary = None

    for label, path in (("blend", blend), ("render script", script)):
        if not path.is_file():
            print(f"CLIENT ERROR: {label} not found: {path}", file=sys.stderr)
            return 2
    if not log.parent.is_dir():
        print(f"CLIENT ERROR: log directory not found: {log.parent}", file=sys.stderr)
        return 2

    code = _build_code(
        blend,
        script,
        log,
        binary=binary,
        append_log=args.append_log,
        new_session=args.new_session,
    )
    try:
        response = blender_bridge.execute(
            code, host=args.host, port=args.port, timeout=args.timeout
        )
    except blender_bridge.BridgeTransportError as exc:
        print(f"BRIDGE ERROR: {exc}", file=sys.stderr)
        print(
            "Run python3 scripts/bridge_preflight.py to check the Blender MCP "
            "add-on installation and GUI session.",
            file=sys.stderr,
        )
        return 2
    except blender_bridge.BridgeProtocolError as exc:
        print(f"BRIDGE ERROR: {exc}", file=sys.stderr)
        return 2

    if not response.ok:
        print(response.message or "Blender returned an error", file=sys.stderr)
        if response.stdout:
            print("--- stdout ---", file=sys.stderr)
            print(response.stdout, file=sys.stderr)
        if response.stderr:
            print("--- stderr ---", file=sys.stderr)
            print(response.stderr, file=sys.stderr)
        return 1

    print(json.dumps(response.result, ensure_ascii=False, indent=2))
    if not args.quiet and response.stdout:
        print("--- stdout ---", file=sys.stderr)
        print(response.stdout, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
