#!/usr/bin/env python3
"""Pipeline preflight for the Blender MCP bridge.

The listening port, a bare TCP connect, or ``curl`` is not a health check.
This command executes a real request in the running Blender, requires a GUI
session unless explicitly allowed, can compare the Blender version/engine to
expected values, and can record the result as JSON. Device visibility and the
launch path are render-child evidence (§7.4/§7.6), not host-preflight checks.

Usage:
    python3 scripts/bridge_preflight.py --require-gui \
        --output-dir /project/frames/s001/rev_001 \
        --report /project/reports/bridge_preflight.json

Exit codes:
    0  preflight passed
    1  bridge answered but a required check failed (including a Blender-side error)
    2  transport/protocol/client or report-write failure
    3  Blender MCP add-on not installed; workflow must stop

Exit 3 is used only when the TCP connection cannot be established and both
independent add-on checks (filesystem paths and a headless Blender query) say
unavailable. If the connection was established but no complete response
arrived, the add-on status is unknown and the exit code is 2.

Validated with Blender 5.3.0 and the ``bl_ext.lab_blender_org.mcp`` add-on.
If the preflight fails because this script's protocol handling is wrong for
the installed add-on, read the add-on source and fix the script; see
``BLENDER-MCP-BRIDGE.md`` §2.4.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import blender_bridge

SCHEMA_VERSION = "1.0.1"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _check(checks: list[dict[str, Any]], check_id: str, status: str, detail: str) -> None:
    checks.append({"id": check_id, "status": status, "detail": detail})


def _write_report(path: Path, report: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _check_output_dir(
    checks: list[dict[str, Any]], output_dir: str, min_free_gb: float
) -> None:
    target = Path(output_dir).expanduser().resolve()
    if not target.exists():
        _check(checks, "output_dir", "failed", f"does not exist: {target}")
        return
    if not target.is_dir():
        _check(checks, "output_dir", "failed", f"not a directory: {target}")
        return
    try:
        with tempfile.NamedTemporaryFile(prefix=".mcp-preflight-", dir=target):
            pass
    except OSError as exc:
        _check(checks, "output_dir", "failed", f"not writable: {target}: {exc}")
        return
    try:
        usage = shutil.disk_usage(target)
    except OSError as exc:
        _check(checks, "output_dir", "failed", f"cannot read free space: {target}: {exc}")
        return
    free_gb = usage.free / 1024**3
    if min_free_gb and free_gb < min_free_gb:
        _check(
            checks,
            "output_dir",
            "failed",
            f"{target}: {free_gb:.2f} GiB free, below --min-free-gb {min_free_gb:.2f}",
        )
        return
    _check(
        checks,
        "output_dir",
        "passed",
        f"writable: {target} ({free_gb:.2f} GiB free)",
    )


def _build_report(
    args: argparse.Namespace,
    checks: list[dict[str, Any]],
    blender: dict[str, Any] | None,
    warnings: list[str],
    addon: dict[str, Any] | None,
) -> dict[str, Any]:
    failed = any(check["status"] == "failed" for check in checks)
    return {
        "schema_version": SCHEMA_VERSION,
        "generated_at": _now(),
        "status": "failed" if failed else "passed",
        "bridge": {"host": args.host, "port": args.port},
        "requirements": {
            "gui_session": args.require_gui,
            "output_dir": args.output_dir,
            "min_free_gb": args.min_free_gb,
            "expected_blender_version": args.expected_blender_version,
            "expected_engine": args.expected_engine,
        },
        "checks": checks,
        "blender": blender,
        "addon": addon,
        "warnings": warnings,
    }


def _emit(report: dict[str, Any], report_path: Path | None, quiet: bool) -> int:
    if report_path is not None:
        try:
            _write_report(report_path, report)
        except OSError as exc:
            print(f"REPORT ERROR: cannot write {report_path}: {exc}", file=sys.stderr)
            return 2
    if not quiet:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    gui = parser.add_mutually_exclusive_group()
    gui.add_argument(
        "--require-gui",
        dest="require_gui",
        action="store_true",
        default=True,
        help="require bpy.app.background == false (default)",
    )
    gui.add_argument(
        "--allow-background",
        dest="require_gui",
        action="store_false",
        help="accept a headless Blender; never use it to claim GUI device access",
    )
    parser.add_argument("--output-dir", help="render/output directory to verify")
    parser.add_argument(
        "--min-free-gb",
        type=float,
        default=0.0,
        help="minimum free space required in --output-dir",
    )
    parser.add_argument("--report", help="write the JSON report to this path")
    parser.add_argument("--quiet", action="store_true", help="do not print the report")
    parser.add_argument(
        "--expected-blender-version",
        help="fail when bpy.app.version_string does not exactly match this value",
    )
    parser.add_argument(
        "--expected-engine",
        help="fail when the active scene render engine does not exactly match this value",
    )
    blender_bridge.add_connection_arguments(parser, timeout_default=15.0)
    args = parser.parse_args(argv)

    report_path = Path(args.report).expanduser() if args.report else None
    checks: list[dict[str, Any]] = []
    warnings: list[str] = []
    blender: dict[str, Any] | None = None
    addon: dict[str, Any] | None = None

    try:
        response = blender_bridge.health(
            host=args.host, port=args.port, timeout=args.timeout
        )
    except blender_bridge.BridgeConnectError as exc:
        _check(checks, "execute", "failed", str(exc))
        addon = blender_bridge.probe_addon_installation()
        if addon["status"] != "installed":
            _check(
                checks,
                "addon_installed",
                "failed",
                f"{blender_bridge.ADDON_ID}: {addon['reason']}",
            )
            report = _build_report(args, checks, blender, warnings, addon)
            print(blender_bridge.ADDON_INSTALL_GUIDE, file=sys.stderr)
            if _emit(report, report_path, args.quiet) == 2:
                return 2
            return 3
        _check(
            checks,
            "addon_installed",
            "passed",
            f"found via {addon.get('method')}: {addon.get('path') or 'headless Blender'}",
        )
        report = _build_report(args, checks, blender, warnings, addon)
        print(f"BRIDGE ERROR: {exc}", file=sys.stderr)
        print(
            f"Blender MCP add-on found via {addon.get('method')}, but "
            f"{args.host}:{args.port} could not be reached. Start the GUI "
            "Blender and the add-on server; do not launch an unrelated "
            "background Blender.",
            file=sys.stderr,
        )
        if _emit(report, report_path, args.quiet) == 2:
            return 2
        return 2
    except blender_bridge.BridgeTransportError as exc:
        _check(checks, "execute", "failed", str(exc))
        addon = {
            "addon_id": blender_bridge.ADDON_ID,
            "status": "unknown",
            "installed": None,
            "evidence": "connection established but no complete response",
            "path": None,
            "version": None,
            "searched": [],
        }
        _check(
            checks,
            "addon_installed",
            "not_applicable",
            "connection was established; add-on status cannot be inferred "
            "from an incomplete response",
        )
        report = _build_report(args, checks, blender, warnings, addon)
        print(f"BRIDGE ERROR: {exc}", file=sys.stderr)
        print(
            "The bridge accepted the connection but did not return a complete "
            "response; the Blender main thread may be busy. Do not conclude "
            "that the add-on is missing; retry or inspect the running GUI.",
            file=sys.stderr,
        )
        _emit(report, report_path, args.quiet)
        return 2
    except blender_bridge.BridgeProtocolError as exc:
        _check(checks, "execute", "failed", str(exc))
        addon = {
            "addon_id": blender_bridge.ADDON_ID,
            "status": "unknown",
            "installed": None,
            "evidence": "bridge answered with a malformed response",
            "path": None,
            "version": None,
            "searched": [],
        }
        _check(
            checks,
            "addon_installed",
            "not_applicable",
            "bridge answered but the response was malformed; cannot confirm the add-on",
        )
        report = _build_report(args, checks, blender, warnings, addon)
        print(f"BRIDGE ERROR: {exc}", file=sys.stderr)
        _emit(report, report_path, args.quiet)
        return 2

    if not response.ok:
        _check(checks, "execute", "failed", response.message or "Blender returned an error")
        addon = {
            "addon_id": blender_bridge.ADDON_ID,
            "status": "available",
            "installed": True,
            "evidence": "bridge responded",
            "path": None,
            "version": None,
            "searched": [],
        }
        _check(checks, "addon_installed", "passed", "bridge responded")
        report = _build_report(args, checks, blender, warnings, addon)
        print(response.message or "Blender returned an error", file=sys.stderr)
        if _emit(report, report_path, args.quiet) == 2:
            return 2
        return 1

    result = response.result
    addon = {
        "addon_id": blender_bridge.ADDON_ID,
        "status": "available",
        "installed": True,
        "evidence": "real execute",
        "path": None,
        "version": None,
        "searched": [],
    }
    _check(
        checks,
        "addon_installed",
        "passed",
        "real execute succeeded; no filesystem scan needed",
    )
    background = result.get("background")
    blender = {
        "alive": result.get("alive") is True,
        "version": result.get("version"),
        "build_hash": result.get("build_hash"),
        "file": result.get("file"),
        "scene": result.get("scene"),
        "engine": result.get("engine"),
        "background": background,
        "pid": result.get("pid"),
    }

    _check(
        checks,
        "execute",
        "passed" if blender["alive"] else "failed",
        "real execute returned status=ok"
        if blender["alive"]
        else "response did not report alive=true",
    )

    if background is False:
        _check(checks, "gui_session", "passed", "bpy.app.background=false")
    elif background is True:
        if args.require_gui:
            _check(
                checks,
                "gui_session",
                "failed",
                "connected to a headless Blender; the GUI session and its device "
                "namespace are not proven",
            )
        else:
            _check(
                checks,
                "gui_session",
                "passed",
                "bpy.app.background=true accepted by --allow-background",
            )
            warnings.append(
                "background session accepted: do not launch a GUI-child render or "
                "claim the GUI device namespace"
            )
    else:
        _check(
            checks,
            "gui_session",
            "failed",
            "bridge did not report bpy.app.background",
        )

    if args.output_dir:
        _check_output_dir(checks, args.output_dir, args.min_free_gb)
    else:
        _check(checks, "output_dir", "not_applicable", "no --output-dir requested")

    if args.expected_blender_version:
        actual = blender.get("version")
        _check(
            checks,
            "blender_version",
            "passed" if actual == args.expected_blender_version else "failed",
            f"expected {args.expected_blender_version!r}, got {actual!r}",
        )
    else:
        _check(checks, "blender_version", "not_applicable", "no expected version supplied")

    if args.expected_engine:
        actual = blender.get("engine")
        _check(
            checks,
            "engine",
            "passed" if actual == args.expected_engine else "failed",
            f"expected {args.expected_engine!r}, got {actual!r}",
        )
    else:
        _check(checks, "engine", "not_applicable", "no expected engine supplied")

    _check(
        checks,
        "device_evidence",
        "not_applicable",
        "deferred to the render child; collect §7.4 fields and report §7.6",
    )

    report = _build_report(args, checks, blender, warnings, addon)
    if _emit(report, report_path, args.quiet) == 2:
        return 2
    if report["status"] != "passed":
        print(
            "PREFLIGHT FAILED: " + "; ".join(
                f"{check['id']}: {check['detail']}"
                for check in checks
                if check["status"] == "failed"
            ),
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
