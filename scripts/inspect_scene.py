#!/usr/bin/env python3
"""Read-only scene summary for the Blender AI video pipeline.

Two ways to run it:

* through the bridge (the module-level ``result`` is returned):
    python3 scripts/mcp_exec.py scripts/inspect_scene.py --quiet
* inside a headless Blender (JSON is printed):
    blender -b scene.blend --python scripts/inspect_scene.py

It performs no writes, renders nothing, and does not modify the open file.
Use it for inventory, build verification, and before/after comparisons.

Validated with Blender 5.3.0. If the summary fails because this script's
assumptions about the installed Blender/add-on are wrong, read the installed
Blender MCP add-on source and fix the script; see
``BLENDER-MCP-BRIDGE.md`` §2.4.
"""

from __future__ import annotations

import json
import os

MAX_LIST = 200
VALIDATED_BLENDER_VERSION = "5.3.0"

import bpy


def _resolved_image_path(image: "bpy.types.Image") -> str | None:
    if not image.filepath:
        return None
    try:
        return bpy.path.abspath(image.filepath)
    except Exception:
        return image.filepath


def _build_result() -> dict:
    scene = bpy.context.scene
    render = scene.render
    objects = list(scene.objects)
    images = list(bpy.data.images)
    materials = list(bpy.data.materials)

    object_rows = []
    for obj in objects[:MAX_LIST]:
        collection = obj.users_collection[0].name if obj.users_collection else None
        object_rows.append(
            {
                "name": obj.name,
                "type": obj.type,
                "collection": collection,
                "hide_render": obj.hide_render,
                "hide_viewport": obj.hide_viewport,
            }
        )

    image_rows = []
    missing = []
    by_basename: dict[str, set[str]] = {}
    for image in images[:MAX_LIST]:
        resolved = _resolved_image_path(image)
        packed = bool(image.packed_file)
        exists = True if packed or resolved is None else os.path.isfile(resolved)
        image_rows.append(
            {
                "name": image.name,
                "source": image.source,
                "filepath": image.filepath,
                "resolved": resolved,
                "packed": packed,
                "exists": exists,
                "size": list(image.size),
            }
        )
        if resolved and not packed:
            by_basename.setdefault(os.path.basename(resolved), set()).add(resolved)
            if not exists:
                missing.append(resolved)

    collisions = {
        basename: sorted(paths)
        for basename, paths in by_basename.items()
        if len(paths) > 1
    }

    warnings = []
    if len(objects) > MAX_LIST:
        warnings.append(f"object list truncated at {MAX_LIST} of {len(objects)}")
    if len(images) > MAX_LIST:
        warnings.append(f"image list truncated at {MAX_LIST} of {len(images)}")
    if missing:
        warnings.append(f"{len(missing)} image file(s) missing on disk")
    if collisions:
        warnings.append(f"{len(collisions)} image basename collision(s)")

    view = scene.view_settings
    display = scene.display_settings
    active = bpy.context.view_layer.objects.active

    return {
        "validated_blender_version": VALIDATED_BLENDER_VERSION,
        "file": bpy.data.filepath,
        "scene": scene.name,
        "scenes": [item.name for item in bpy.data.scenes],
        "background": bpy.app.background,
        "blender": bpy.app.version_string,
        "engine": render.engine,
        "frame_range": [scene.frame_start, scene.frame_end, scene.frame_current],
        "fps": render.fps / render.fps_base if render.fps_base else render.fps,
        "resolution": [
            render.resolution_x,
            render.resolution_y,
            render.resolution_percentage,
        ],
        "color_management": {
            "display_device": display.display_device,
            "view_transform": view.view_transform,
            "look": view.look,
            "exposure": view.exposure,
            "gamma": view.gamma,
        },
        "collections": [
            {
                "name": collection.name,
                "objects": len(collection.all_objects),
                "children": [child.name for child in collection.children],
            }
            for collection in scene.collection.children
        ],
        "object_count": len(objects),
        "objects": object_rows,
        "objects_truncated": len(objects) > MAX_LIST,
        "active_object": active.name if active else None,
        "selected_objects": [obj.name for obj in bpy.context.selected_objects],
        "cameras": [obj.name for obj in objects if obj.type == "CAMERA"],
        "materials": [material.name for material in materials[:MAX_LIST]],
        "material_count": len(materials),
        "images": image_rows,
        "image_count": len(images),
        "missing_images": sorted(missing),
        "image_basename_collisions": collisions,
        "warnings": warnings,
    }


result = _build_result()
RESULT = result

if __name__ == "__main__":
    print(json.dumps(result, ensure_ascii=False, indent=2))
