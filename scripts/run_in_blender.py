#!/usr/bin/env python3
"""Run a workspace Python script inside the GUI Blender through the bridge.

The bridge returns the ``result`` of the outer executed code, not of a script
run with ``exec(open(...).read())``. This wrapper injects ``PROJECT_ROOT`` and
``__file__``, restores the Blender process environment afterwards, and accepts
``RESULT`` or ``result`` from the script.

Usage:
    python3 scripts/run_in_blender.py build_shot.py --root /project
    python3 scripts/run_in_blender.py build_shot.py --root /project \
        --env DRY_RUN=1 --timeout 180

Exit codes:
    0  Blender returned status=ok
    1  Blender returned status=error (including a script traceback)
    2  transport/protocol/client failure

Validated with Blender 5.3.0 and the ``bl_ext.lab_blender_org.mcp`` add-on.
If the wrapper fails because its bridge handling is wrong for the installed
add-on, read the add-on source and fix the script; see
``BLENDER-MCP-BRIDGE.md`` §2.4.
"""

from __future__ import annotations

import argparse
import sys

import blender_bridge


def _parse_env(values: list[str]) -> dict[str, str]:
    env: dict[str, str] = {}
    for item in values:
        if "=" not in item:
            raise ValueError(f"--env expects KEY=VALUE, got {item!r}")
        key, value = item.split("=", 1)
        if not key:
            raise ValueError(f"--env has an empty name: {item!r}")
        env[key] = value
    return env


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("script", help="workspace script to execute")
    parser.add_argument(
        "--root",
        required=True,
        help="project root injected as PROJECT_ROOT (the bridge cwd is not the workspace)",
    )
    parser.add_argument(
        "--env",
        action="append",
        default=[],
        metavar="KEY=VALUE",
        help="extra environment variable visible to the script (repeatable)",
    )
    parser.add_argument("--quiet", action="store_true", help="print only the result JSON")
    blender_bridge.add_connection_arguments(parser)
    args = parser.parse_args(argv)

    try:
        env = _parse_env(args.env)
        response = blender_bridge.execute_script(
            args.script,
            args.root,
            env=env,
            host=args.host,
            port=args.port,
            timeout=args.timeout,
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
    except (OSError, ValueError) as exc:
        print(f"CLIENT ERROR: {exc}", file=sys.stderr)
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

    print(blender_bridge.format_result(response.result))
    if not args.quiet:
        if response.stdout:
            print("--- stdout ---", file=sys.stderr)
            print(response.stdout, file=sys.stderr)
        if response.stderr:
            print("--- stderr ---", file=sys.stderr)
            print(response.stderr, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
