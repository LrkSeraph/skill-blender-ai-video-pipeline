#!/usr/bin/env python3
"""Capture render-host and color-management evidence from inside Blender.

Run this in the same process that renders, for example:

    blender -b /project/scenes/s001.blend \
        --python scripts/capture_render_evidence.py -- \
        --out /project/reports/render_evidence_s001.json

or import :func:`capture` from a render worker and add the result to the
stage report. The function is read-only: it never changes the scene, render
settings, or the open file. It captures the device/color subset; per-frame
seconds are a worker measurement, and the launch path is recorded only when
the caller supplies it.

Validated with Blender 5.3.0. If capture fails because this script's
assumptions about the installed Blender/add-on are wrong (not because of the
scene), read the installed Blender MCP add-on source and fix the script; see
``BLENDER-MCP-BRIDGE.md`` §2.4.

Why: a shell-side ``nvidia-smi`` or "GPU enabled" flag does not prove that the
render process can see the device. This script runs ``nvidia-smi`` and reads
the GPU backend from the render process itself, and records the effective
color-management values saved in the ``.blend``. A worker that overrides a
saved value must record the override separately.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import shutil
import socket
import subprocess
import sys
from datetime import datetime, timezone
from typing import Any, Callable

SCHEMA_VERSION = "1.0.1"
VALIDATED_BLENDER_VERSION = "5.3.0"
COMPATIBILITY_NOTE = (
    f"Validated with Blender {VALIDATED_BLENDER_VERSION}. If capture fails "
    "because this script's assumptions about the installed Blender/add-on are "
    "wrong, read the installed add-on source and fix the script; see "
    "BLENDER-MCP-BRIDGE.md §2.4."
)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _safe(
    label: str,
    getter: Callable[[], Any],
    warnings: list[str],
    default: Any = None,
) -> Any:
    try:
        return getter()
    except Exception as exc:  # evidence capture must not fail the render
        warnings.append(f"{label}: {type(exc).__name__}: {exc}")
        return default


def _jsonable(value: Any) -> Any:
    """Convert Blender values that json cannot encode (bytes, enums, sets)."""

    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, dict):
        return {str(key): _jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [_jsonable(item) for item in value]
    return str(value)


def _nvidia_smi() -> dict[str, Any]:
    if shutil.which("nvidia-smi") is None:
        return {"available": False, "reason": "nvidia-smi not found on PATH"}
    command = [
        "nvidia-smi",
        "--query-gpu=name,driver_version,memory.total,memory.used",
        "--format=csv,noheader",
    ]
    try:
        process = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
    except Exception as exc:
        return {
            "available": False,
            "reason": f"{type(exc).__name__}: {exc}",
            "command": command,
        }
    return {
        "available": process.returncode == 0,
        "returncode": process.returncode,
        "stdout": process.stdout.strip(),
        "stderr": process.stderr.strip(),
        "command": command,
    }


def _gpu_platform(warnings: list[str]) -> dict[str, Any]:
    try:
        import gpu
    except Exception as exc:
        warnings.append(f"import gpu: {type(exc).__name__}: {exc}")
        return {"available": False}

    try:
        backend = gpu.platform.backend_type_get()
    except Exception as exc:
        warnings.append(
            f"gpu.platform.backend_type_get: {type(exc).__name__}: {exc}; "
            "GPU functions are unavailable without an initialized GPU context"
        )
        return {"available": False, "reason": f"{type(exc).__name__}: {exc}"}

    return {
        "available": True,
        "backend": _jsonable(backend),
        "renderer": _jsonable(
            _safe("gpu.platform.renderer_get", gpu.platform.renderer_get, warnings)
        ),
        "vendor": _jsonable(
            _safe("gpu.platform.vendor_get", gpu.platform.vendor_get, warnings)
        ),
        "version": _jsonable(
            _safe("gpu.platform.version_get", gpu.platform.version_get, warnings)
        ),
    }


def _cycles_info(scene: Any, warnings: list[str]) -> dict[str, Any]:
    import bpy

    info: dict[str, Any] = {
        "engine_device": _safe("scene.cycles.device", lambda: scene.cycles.device, warnings),
    }
    addon = bpy.context.preferences.addons.get("cycles")
    if addon is None:
        info["addon_enabled"] = False
        return info
    info["addon_enabled"] = True
    preferences = addon.preferences
    info["compute_device_type"] = _safe(
        "cycles.compute_device_type",
        lambda: preferences.compute_device_type,
        warnings,
    )
    devices = _safe(
        "cycles.devices",
        lambda: [
            {"name": device.name, "type": device.type, "use": device.use}
            for device in preferences.devices
        ],
        warnings,
        default=[],
    )
    info["devices"] = devices
    return info


def capture(launch_path: str | None = None) -> dict[str, Any]:
    """Return a JSON-serialisable evidence report; do not mutate the scene."""

    import bpy

    warnings: list[str] = []
    scene = bpy.context.scene
    render = scene.render
    view = scene.view_settings
    display = scene.display_settings

    report: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "validated_blender_version": VALIDATED_BLENDER_VERSION,
        "generated_at": _now(),
        "note": (
            "captured from the saved scene without modifying it; worker overrides "
            "of saved values must be recorded separately"
        ),
        "process": {
            "pid": os.getpid(),
            "hostname": socket.gethostname(),
            "binary": bpy.app.binary_path,
            "background": bpy.app.background,
        },
        "blender": {
            "version": bpy.app.version_string,
            "version_tuple": _jsonable(bpy.app.version),
            "build_hash": _jsonable(bpy.app.build_hash),
        },
        "file": bpy.data.filepath,
        "scene": scene.name,
        "scenes": [item.name for item in bpy.data.scenes],
        "render": {
            "engine": render.engine,
            "resolution": [render.resolution_x, render.resolution_y],
            "resolution_percentage": render.resolution_percentage,
            "fps": render.fps,
            "fps_base": render.fps_base,
            "frame_start": scene.frame_start,
            "frame_end": scene.frame_end,
            "frame_current": scene.frame_current,
            "filepath": render.filepath,
            "file_format": render.image_settings.file_format,
            "film_transparent": render.film_transparent,
        },
        "color_management": {
            "display_device": display.display_device,
            "view_transform": view.view_transform,
            "look": view.look,
            "exposure": view.exposure,
            "gamma": view.gamma,
            "use_curve_mapping": view.use_curve_mapping,
        },
        "gpu": _gpu_platform(warnings),
        "cycles": _cycles_info(scene, warnings),
        "nvidia_smi": _nvidia_smi(),
        "nvidia_devices": sorted(glob.glob("/dev/nvidia*")),
        "launch_path": launch_path,
        "launch_path_source": "caller" if launch_path else None,
        "warnings": warnings,
    }
    if not launch_path:
        warnings.append(
            "launch_path not supplied; the render worker must record managed job, "
            "GUI child, or CPU fallback"
        )
    return report


def _args_after_double_dash(argv: list[str]) -> list[str]:
    if "--" not in argv:
        return []
    return argv[argv.index("--") + 1 :]


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv if argv is None else argv)
    parser = argparse.ArgumentParser(description=__doc__, epilog=COMPATIBILITY_NOTE)
    parser.add_argument(
        "--version",
        action="version",
        version=(
            f"capture_render_evidence.py 1.0.1 "
            f"(validated Blender {VALIDATED_BLENDER_VERSION})"
        ),
    )
    parser.add_argument("--out", help="write the JSON report to this path")
    parser.add_argument("--print", dest="print_json", action="store_true", help="print JSON")
    parser.add_argument(
        "--launch-path",
        help="caller-supplied launch path: managed job, GUI child, or CPU fallback",
    )
    args = parser.parse_args(_args_after_double_dash(argv))

    try:
        report = capture(args.launch_path)
    except Exception as exc:
        print(f"EVIDENCE ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1

    text = json.dumps(report, ensure_ascii=False, indent=2, default=_jsonable)
    if args.out:
        path = os.path.abspath(args.out)
        parent = os.path.dirname(path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text + "\n")
        print(f"evidence written: {path}", file=sys.stderr)
    if args.print_json or not args.out:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
