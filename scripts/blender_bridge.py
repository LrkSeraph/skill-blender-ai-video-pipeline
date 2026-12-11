#!/usr/bin/env python3
"""Standard-library client for the Blender MCP TCP bridge.

This module is the shared client used by the other scripts in this directory.
It implements the protocol documented in ``BLENDER-MCP-BRIDGE.md`` for the
``blender-ai-video-pipeline`` skill (v1.0.4):

* one UTF-8 JSON object plus ``\\0`` per TCP connection;
* one response JSON object plus ``\\0``;
* the executed code must assign a JSON-serialisable ``dict`` to ``result``;
* the request is executed on Blender's main thread in a fresh namespace.

The library never retries: a caller that wants bounded retries must implement
them explicitly. A fresh connection is opened for every request.

Validated with Blender 5.3.0 and the ``bl_ext.lab_blender_org.mcp`` add-on.
If a call fails because this client's protocol assumptions are wrong for the
installed add-on, read the add-on source (``mcp_to_blender_server.py``,
``weak_sandbox.py``, ``cli.py``) and fix the script; see
``BLENDER-MCP-BRIDGE.md`` §2.4.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping

DEFAULT_HOST = os.environ.get("BLENDER_MCP_HOST", "127.0.0.1")
DEFAULT_PORT = int(os.environ.get("BLENDER_MCP_PORT", "9876"))
DEFAULT_TIMEOUT = float(os.environ.get("BLENDER_MCP_TIMEOUT", "60"))
CONNECT_TIMEOUT = 10.0
MAX_REQUEST_BYTES = 10 * 1024 * 1024  # verified add-on limit
MAX_RESPONSE_BYTES = 64 * 1024 * 1024  # defensive local cap
VALIDATED_BLENDER_VERSION = "5.3.0"
VALIDATED_ADDON = "bl_ext.lab_blender_org.mcp"
ADDON_ID = "bl_ext.lab_blender_org.mcp"
ADDON_REPO = "lab_blender_org"
ADDON_PACKAGE = "mcp"
ADDON_INSTALL_GUIDE = (
    "WORKFLOW ABORTED: the Blender MCP add-on is not installed (or was not "
    "found in the standard extension locations).\n"
    "Install it before any bridge build/render:\n"
    "  1. Open Blender 5.x in GUI mode.\n"
    "  2. Edit > Preferences > Get Extensions, search for MCP, and install/\n"
    "     enable 'bl_ext.lab_blender_org.mcp'.\n"
    "     Offline alternative: Preferences > Add-ons/Extensions > Install from\n"
    "     Disk and choose the add-on zip.\n"
    "  3. In the add-on preferences, start the MCP server and enable autostart.\n"
    "  4. Confirm the bridge listens on 127.0.0.1:9876 (or set BLENDER_MCP_PORT).\n"
    "  5. Re-run: python3 scripts/bridge_preflight.py\n"
    "Do not continue the stage until this check passes. See\n"
    "BLENDER-MCP-BRIDGE.md §2.2.1 for installation and startup details."
)
COMPATIBILITY_NOTE = (
    f"Validated with Blender {VALIDATED_BLENDER_VERSION} and {VALIDATED_ADDON}. "
    "If a bridge call fails because this script's protocol handling is wrong "
    "for the installed add-on, read the installed add-on source "
    "(mcp_to_blender_server.py, weak_sandbox.py, cli.py) and fix the script; "
    "see BLENDER-MCP-BRIDGE.md §2.4. Do not guess or silently downgrade."
)


def _addon_candidates() -> list[Path]:
    """Return the exact standard add-on paths; never scan arbitrary repos."""

    config_roots: list[Path] = []
    extension_roots: list[Path] = []
    script_roots: list[Path] = []

    for name, bucket in (
        ("BLENDER_USER_CONFIG", config_roots),
        ("BLENDER_USER_EXTENSIONS", extension_roots),
        ("BLENDER_USER_SCRIPTS", script_roots),
        ("BLENDER_SYSTEM_EXTENSIONS", extension_roots),
        ("BLENDER_SYSTEM_SCRIPTS", script_roots),
    ):
        value = os.environ.get(name)
        if value:
            bucket.append(Path(value).expanduser())

    try:
        home = Path.home()
    except RuntimeError:
        home = None
    if home is not None:
        if sys.platform == "darwin":
            base = home / "Library" / "Application Support" / "Blender"
        elif os.name == "nt":
            base = (
                Path(os.environ.get("APPDATA", str(home)))
                / "Blender Foundation"
                / "Blender"
            )
        else:
            base = home / ".config" / "blender"
        config_roots.append(base)
        if base.is_dir():
            try:
                config_roots.extend(child for child in base.iterdir() if child.is_dir())
            except OSError:
                pass

    candidates: list[Path] = []
    for root in config_roots:
        candidates.extend(
            [
                root / "extensions" / ADDON_REPO / ADDON_PACKAGE,
                root / "scripts" / "addons" / "bl_ext_lab_blender_org_mcp",
                root / "scripts" / "addons" / ADDON_PACKAGE,
            ]
        )
    for root in extension_roots:
        candidates.append(root / ADDON_REPO / ADDON_PACKAGE)
    for root in script_roots:
        candidates.extend(
            [
                root / "addons" / "bl_ext_lab_blender_org_mcp",
                root / "addons" / ADDON_PACKAGE,
            ]
        )

    unique: list[Path] = []
    seen: set[Path] = set()
    for candidate in candidates:
        try:
            resolved = candidate.resolve()
        except OSError:
            resolved = candidate
        if resolved not in seen:
            seen.add(resolved)
            unique.append(candidate)
    return unique


def _manifest_value(path: Path, key: str) -> str | None:
    manifest = path / "blender_manifest.toml"
    if not manifest.is_file():
        return None
    pattern = re.compile(rf"\s*{re.escape(key)}\s*=\s*['\"]([^'\"]+)['\"]")
    try:
        for line in manifest.read_text(encoding="utf-8").splitlines():
            match = pattern.match(line)
            if match:
                return match.group(1)
    except OSError:
        return None
    return None


def _looks_like_addon(path: Path) -> bool:
    """Accept the official extension manifest or the known legacy path."""

    try:
        if not path.is_dir():
            return False
        manifest = path / "blender_manifest.toml"
        if manifest.is_file():
            return _manifest_value(path, "id") == ADDON_PACKAGE
        return (
            path.name in {ADDON_PACKAGE, "bl_ext_lab_blender_org_mcp"}
            and (path / "__init__.py").is_file()
        )
    except OSError:
        return False


def _path_version_key(path: str) -> tuple[int, int, int]:
    match = re.search(r"[\\/](\d+)\.(\d+)(?:\.(\d+))?[\\/]", path)
    if not match:
        return (0, 0, 0)
    return (int(match.group(1)), int(match.group(2)), int(match.group(3) or 0))


def find_addon_installation() -> dict[str, Any]:
    """Narrow, best-effort search for the installed Blender MCP add-on.

    The bridge response is authoritative when reachable; this search is only
    for the unreachable case. It checks known extension/legacy paths and
    validates the manifest ``id = "mcp"``; it does not scan arbitrary
    repositories. Returns one primary installation (or ``status:
    "unavailable"``) so the caller can stop with installation guidance.
    """

    candidates = _addon_candidates()
    found: list[dict[str, Any]] = []
    for candidate in candidates:
        if _looks_like_addon(candidate):
            found.append(
                {
                    "path": str(candidate),
                    "version": _manifest_value(candidate, "version"),
                }
            )

    # Prefer the newest version directory when several Blender versions have
    # the add-on; the exact active version is unknown while the bridge is down.
    found.sort(
        key=lambda item: (_path_version_key(item["path"]), item["path"]),
        reverse=True,
    )
    primary = found[0] if found else None
    return {
        "addon_id": ADDON_ID,
        "status": "installed" if primary else "unavailable",
        "installed": primary is not None,
        "path": primary["path"] if primary else None,
        "version": primary["version"] if primary else None,
        "reason": None if primary else "not found in standard Blender extension locations",
        "searched": [str(candidate) for candidate in candidates[:10]],
    }


def _blender_binary() -> str | None:
    configured = os.environ.get("BLENDER_BIN")
    if configured:
        return configured
    return shutil.which("blender")


def probe_addon_via_blender() -> dict[str, Any]:
    """Alternate check: ask a headless Blender which add-ons are installed.

    This is the second, independent method used when the TCP bridge cannot be
    reached. It does not use ``--factory-startup`` so user extensions are
    loaded; it does not modify preferences or the open file.
    """

    binary = _blender_binary()
    if not binary:
        return {
            "method": "blender_headless",
            "status": "unavailable",
            "installed": False,
            "path": None,
            "version": None,
            "binary": None,
            "detail": "blender executable not found (set BLENDER_BIN or PATH)",
        }

    code = (
        "import addon_utils, bpy, json\n"
        f"name = {ADDON_ID!r}\n"
        "modules = sorted(module.__name__ for module in addon_utils.modules())\n"
        "print('DSH_ADDON ' + json.dumps({\n"
        "    'name': name,\n"
        "    'installed': name in modules,\n"
        "    'enabled': name in bpy.context.preferences.addons,\n"
        "}))\n"
    )
    try:
        # Run in a temporary cwd: Blender may create .cache files, and the
        # probe must not litter the project tree.
        with tempfile.TemporaryDirectory(prefix="blender-addon-probe-") as temp_dir:
            process = subprocess.run(
                [binary, "-b", "--python-expr", code],
                capture_output=True,
                text=True,
                timeout=20,
                check=False,
                cwd=temp_dir,
            )
    except Exception as exc:
        return {
            "method": "blender_headless",
            "status": "unavailable",
            "installed": False,
            "path": None,
            "version": None,
            "binary": binary,
            "detail": f"{type(exc).__name__}: {exc}",
        }

    payload = None
    for line in process.stdout.splitlines():
        if line.startswith("DSH_ADDON "):
            try:
                payload = json.loads(line[len("DSH_ADDON ") :])
            except json.JSONDecodeError:
                payload = None
            break
    installed = bool(payload and payload.get("installed"))
    detail = (
        "add-on found in headless Blender extension list"
        if installed
        else "add-on not present in headless Blender extension list"
    )
    if process.returncode != 0:
        detail = f"blender probe exited {process.returncode}: {process.stderr[-300:].strip()}"
    return {
        "method": "blender_headless",
        "status": "installed" if installed else "unavailable",
        "installed": installed,
        "path": None,
        "version": None,
        "binary": binary,
        "enabled": bool(payload and payload.get("enabled")),
        "detail": detail,
    }


def probe_addon_installation() -> dict[str, Any]:
    """Check add-on status with independent methods (filesystem + Blender).

    Used only when the TCP connection could not be established. The filesystem
    enumeration runs first; a headless Blender query is the fallback, so a
    custom install location does not produce a false "unavailable" verdict.
    """

    filesystem = find_addon_installation()
    methods: list[dict[str, Any]] = [
        {
            "method": "filesystem",
            "status": filesystem["status"],
            "path": filesystem["path"],
            "version": filesystem["version"],
        }
    ]
    if filesystem["status"] == "installed":
        return {
            **filesystem,
            "method": "filesystem",
            "methods": methods,
        }

    blender = probe_addon_via_blender()
    methods.append(
        {
            "method": blender["method"],
            "status": blender["status"],
            "path": blender.get("path"),
            "version": blender.get("version"),
            "detail": blender.get("detail"),
        }
    )
    if blender["status"] == "installed":
        return {
            "addon_id": ADDON_ID,
            "status": "installed",
            "installed": True,
            "path": blender.get("path"),
            "version": blender.get("version"),
            "reason": None,
            "method": "blender_headless",
            "methods": methods,
            "searched": filesystem["searched"],
        }

    return {
        "addon_id": ADDON_ID,
        "status": "unavailable",
        "installed": False,
        "path": None,
        "version": None,
        "reason": "not found by filesystem enumeration or headless Blender query",
        "method": "none",
        "methods": methods,
        "searched": filesystem["searched"],
    }


HEALTH_CODE = (
    "import bpy, os\n"
    "result = {\n"
    "    'alive': True,\n"
    "    'version': bpy.app.version_string,\n"
    "    'build_hash': (\n"
    "        bpy.app.build_hash.decode('utf-8', 'replace')\n"
    "        if isinstance(bpy.app.build_hash, bytes)\n"
    "        else bpy.app.build_hash\n"
    "    ),\n"
    "    'file': bpy.data.filepath,\n"
    "    'scene': bpy.context.scene.name,\n"
    "    'engine': bpy.context.scene.render.engine,\n"
    "    'background': bpy.app.background,\n"
    "    'pid': os.getpid(),\n"
    "}\n"
)


class BridgeError(RuntimeError):
    """Base class for bridge failures."""


class BridgeTransportError(BridgeError):
    """The socket was opened but the request/response did not complete."""

    def __init__(self, message: str, *, connected: bool = True) -> None:
        super().__init__(message)
        self.connected = connected


class BridgeConnectError(BridgeTransportError):
    """The TCP connection itself could not be established."""

    def __init__(self, message: str) -> None:
        super().__init__(message, connected=False)


class BridgeProtocolError(BridgeError):
    """The peer answered, but not with a valid bridge response."""


@dataclass
class BridgeResponse:
    """A parsed bridge response.

    ``status`` is ``ok`` or ``error``. ``result`` is an empty dict on error.
    ``raw`` keeps the complete decoded response so callers can record
    diagnostics without re-parsing.
    """

    status: str
    result: dict[str, Any]
    stdout: str
    stderr: str
    raw: dict[str, Any] = field(repr=False)

    @property
    def ok(self) -> bool:
        return self.status == "ok"

    @property
    def message(self) -> str:
        return str(self.raw.get("message", "") or "")


def add_connection_arguments(
    parser: argparse.ArgumentParser,
    *,
    timeout_default: float = DEFAULT_TIMEOUT,
) -> None:
    """Add the common ``--host/--port/--timeout`` options to a parser."""

    configured_timeout = os.environ.get("BLENDER_MCP_TIMEOUT")
    if configured_timeout:
        timeout_default = float(configured_timeout)
    parser.epilog = (
        f"{parser.epilog}\n\n{COMPATIBILITY_NOTE}"
        if parser.epilog
        else COMPATIBILITY_NOTE
    )
    parser.add_argument(
        "--version",
        action="version",
        version=(
            f"%(prog)s 1.0.1 (validated Blender {VALIDATED_BLENDER_VERSION}; "
            f"{VALIDATED_ADDON})"
        ),
    )
    parser.add_argument("--host", default=DEFAULT_HOST, help="bridge host")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="bridge port")
    parser.add_argument(
        "--timeout",
        type=float,
        default=timeout_default,
        help="execution timeout in seconds",
    )


def _read_response(sock: socket.socket) -> bytes:
    buffer = b""
    while b"\0" not in buffer:
        try:
            chunk = sock.recv(65536)
        except TimeoutError as exc:
            raise BridgeTransportError(
                "timed out waiting for the bridge response; the Blender main "
                "thread may be busy",
                connected=True,
            ) from exc
        if not chunk:
            raise BridgeTransportError(
                "Blender closed the connection before sending a complete response",
                connected=True,
            )
        buffer += chunk
        if len(buffer) > MAX_RESPONSE_BYTES:
            raise BridgeProtocolError("bridge response exceeds the local size cap")
    return buffer[: buffer.index(b"\0")]


def execute(
    code: str,
    *,
    host: str = DEFAULT_HOST,
    port: int = DEFAULT_PORT,
    timeout: float = DEFAULT_TIMEOUT,
) -> BridgeResponse:
    """Execute ``code`` in the running Blender instance and return the response.

    Raises:
        BridgeConnectError: the TCP connection could not be established.
        BridgeTransportError: the connection was established but the
            request/response did not complete.
        BridgeProtocolError: malformed response or oversized request.
        ValueError: ``code`` is not a non-empty string.
    """

    if not isinstance(code, str) or not code.strip():
        raise ValueError("code must be a non-empty string")

    payload = (
        json.dumps(
            {"type": "execute", "code": code, "strict_json": True},
            ensure_ascii=False,
        ).encode("utf-8")
        + b"\0"
    )
    if len(payload) > MAX_REQUEST_BYTES:
        raise BridgeProtocolError(
            f"request is {len(payload)} bytes; the verified limit is "
            f"{MAX_REQUEST_BYTES} bytes"
        )

    try:
        sock = socket.create_connection((host, port), timeout=CONNECT_TIMEOUT)
    except (TimeoutError, OSError) as exc:
        raise BridgeConnectError(
            f"cannot connect to {host}:{port}: {exc}; the GUI Blender add-on "
            "server may not be running"
        ) from exc

    try:
        with sock:
            sock.settimeout(timeout)
            sock.sendall(payload)
            raw_bytes = _read_response(sock)
    except BridgeError:
        raise
    except TimeoutError as exc:
        raise BridgeTransportError(
            f"connection to {host}:{port} was established but the response "
            "timed out; the Blender main thread may be busy",
            connected=True,
        ) from exc
    except OSError as exc:
        raise BridgeTransportError(
            f"connection to {host}:{port} was established but the request "
            f"failed: {exc}",
            connected=True,
        ) from exc

    try:
        raw = json.loads(raw_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise BridgeProtocolError(f"response is not valid UTF-8 JSON: {exc}") from exc
    if not isinstance(raw, dict):
        raise BridgeProtocolError("response JSON is not an object")

    status = raw.get("status")
    if status not in {"ok", "error"}:
        raise BridgeProtocolError(f"unknown response status: {status!r}")

    result = raw.get("result")
    if status == "ok":
        if not isinstance(result, dict):
            raise BridgeProtocolError("status=ok response has no dict 'result'")
    else:
        result = {}

    stdout = raw.get("stdout", "")
    stderr = raw.get("stderr", "")
    return BridgeResponse(
        status=status,
        result=result,
        stdout=stdout if isinstance(stdout, str) else str(stdout),
        stderr=stderr if isinstance(stderr, str) else str(stderr),
        raw=raw,
    )


def health(
    *,
    host: str = DEFAULT_HOST,
    port: int = DEFAULT_PORT,
    timeout: float = 15.0,
) -> BridgeResponse:
    """Run the real health probe; a TCP connect or a listening port is not one."""

    return execute(HEALTH_CODE, host=host, port=port, timeout=timeout)


def read_script(path: str | os.PathLike[str]) -> str:
    """Read a UTF-8 Python script, rejecting an empty file."""

    script = Path(path)
    if not script.is_file():
        raise FileNotFoundError(f"script not found: {script}")
    code = script.read_text(encoding="utf-8")
    if not code.strip():
        raise ValueError(f"script is empty: {script}")
    return code


def build_wrapper_code(
    script_path: str | os.PathLike[str],
    project_root: str | os.PathLike[str],
    *,
    env: Mapping[str, str] | None = None,
) -> str:
    """Build code that executes a script in a controlled namespace.

    The bridge returns ``result`` from the *outer* executed code, so a script
    read with ``exec(open(...).read())`` cannot return its own ``result``.
    The wrapper injects ``PROJECT_ROOT`` and ``__file__``, restores the
    process environment afterwards, and accepts either ``RESULT`` or
    ``result`` as the script's summary dict.
    """

    script = Path(script_path).resolve()
    root = Path(project_root).resolve()
    if not script.is_file():
        raise FileNotFoundError(f"script not found: {script}")
    if not root.is_dir():
        raise NotADirectoryError(f"project root is not a directory: {root}")

    env_items = {}
    for key, value in (env or {}).items():
        if not isinstance(key, str) or not isinstance(value, str):
            raise TypeError("env keys and values must be strings")
        if not key or "=" in key:
            raise ValueError(f"invalid environment variable name: {key!r}")
        if key == "PROJECT_ROOT":
            raise ValueError("PROJECT_ROOT is owned by the wrapper; pass --root instead")
        env_items[key] = value

    env_literal = json.dumps(env_items, ensure_ascii=False, sort_keys=True)
    return (
        "import os\n"
        f"ROOT = {str(root)!r}\n"
        f"SCRIPT = {str(script)!r}\n"
        f"ENV = {env_literal}\n"
        "_previous = {'PROJECT_ROOT': os.environ.get('PROJECT_ROOT')}\n"
        "for _key in ENV:\n"
        "    _previous[_key] = os.environ.get(_key)\n"
        "try:\n"
        "    os.environ['PROJECT_ROOT'] = ROOT\n"
        "    for _key, _value in ENV.items():\n"
        "        os.environ[_key] = _value\n"
        "    with open(SCRIPT, encoding='utf-8') as _handle:\n"
        "        _source = _handle.read()\n"
        "    namespace = {\n"
        "        '__name__': '__main__',\n"
        "        '__file__': SCRIPT,\n"
        "        'PROJECT_ROOT': ROOT,\n"
        "    }\n"
        "    exec(compile(_source, SCRIPT, 'exec'), namespace)\n"
        "    if 'RESULT' in namespace:\n"
        "        result = namespace['RESULT']\n"
        "    elif 'result' in namespace:\n"
        "        result = namespace['result']\n"
        "    else:\n"
        "        raise TypeError(\n"
        "            'script did not assign RESULT (or result); use a dict summary, '\n"
        "            'even an empty one'\n"
        "        )\n"
        "    if not isinstance(result, dict):\n"
        "        raise TypeError(\n"
        "            'script must assign a dict to RESULT (or result); got '\n"
        "            + type(result).__name__\n"
        "        )\n"
        "finally:\n"
        "    for _key, _previous_value in _previous.items():\n"
        "        if _previous_value is None:\n"
        "            os.environ.pop(_key, None)\n"
        "        else:\n"
        "            os.environ[_key] = _previous_value\n"
    )


def execute_script(
    script_path: str | os.PathLike[str],
    project_root: str | os.PathLike[str],
    *,
    env: Mapping[str, str] | None = None,
    host: str = DEFAULT_HOST,
    port: int = DEFAULT_PORT,
    timeout: float = DEFAULT_TIMEOUT,
) -> BridgeResponse:
    """Execute a workspace script through the bridge wrapper."""

    code = build_wrapper_code(script_path, project_root, env=env)
    return execute(code, host=host, port=port, timeout=timeout)


def format_result(result: Mapping[str, Any] | None) -> str:
    """Return a stable, human-readable JSON rendering of a result dict."""

    return json.dumps(result or {}, ensure_ascii=False, indent=2, sort_keys=False)
