#!/usr/bin/env python3
"""Execute Python through the Blender MCP TCP bridge.

Usage:
    python3 scripts/mcp_exec.py -e "import bpy; result={'v': bpy.app.version_string}"
    python3 scripts/mcp_exec.py build_shot.py --timeout 120
    python3 scripts/mcp_exec.py --health --quiet

Exit codes follow ``scripts/README.md``:
    0  Blender returned status=ok
    1  Blender returned status=error
    2  transport/protocol/client failure

Validated with Blender 5.3.0 and the ``bl_ext.lab_blender_org.mcp`` add-on.
If execution fails because this script's protocol handling is wrong for the
installed add-on, read the add-on source and fix the script; see
``BLENDER-MCP-BRIDGE.md`` §2.4.
"""

from __future__ import annotations

import argparse
import sys

import blender_bridge


def _print_diagnostics(response: blender_bridge.BridgeResponse) -> None:
    if response.stdout:
        print("--- stdout ---", file=sys.stderr)
        print(response.stdout, file=sys.stderr)
    if response.stderr:
        print("--- stderr ---", file=sys.stderr)
        print(response.stderr, file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("script", nargs="?", help="Python file to send verbatim")
    parser.add_argument("-e", "--expr", help="inline Python code")
    parser.add_argument("--health", action="store_true", help="run the real bridge health probe")
    parser.add_argument("--quiet", action="store_true", help="print only the result JSON")
    blender_bridge.add_connection_arguments(parser)
    args = parser.parse_args(argv)

    sources = [value for value in (args.script, args.expr, args.health) if value]
    if len(sources) != 1:
        parser.error("provide exactly one of: a script, --expr, --health")

    try:
        if args.health:
            response = blender_bridge.health(
                host=args.host, port=args.port, timeout=args.timeout
            )
        else:
            code = args.expr if args.expr else blender_bridge.read_script(args.script)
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
    except (OSError, ValueError, UnicodeDecodeError) as exc:
        print(f"CLIENT ERROR: {exc}", file=sys.stderr)
        return 2

    if not response.ok:
        print(response.message or "Blender returned an error", file=sys.stderr)
        _print_diagnostics(response)
        return 1

    print(blender_bridge.format_result(response.result))
    if not args.quiet:
        _print_diagnostics(response)
    return 0


if __name__ == "__main__":
    sys.exit(main())
