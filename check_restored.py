"""Read-only Blender 4.5.3 check of a restored BB-0544 directory."""
import bpy
import csv
import hashlib
import json
import struct
import sys
from pathlib import Path

root = Path(sys.argv[sys.argv.index("--") + 1]).resolve(strict=True)

def require(ok, message):
    if not ok:
        raise ValueError(message)

def check_file(path, expected):
    require(root in path.resolve(strict=True).parents, path)
    sha = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            sha.update(block)
    require(sha.hexdigest() == expected, path)

manifest = json.loads((root / "manifest.json").read_text("utf8"))
scenes = [f"SH0{i}0" for i in range(1, 7)]
require(manifest["scenes"] == scenes and manifest["order"] == 5698, "Project ID")
records = {}
for line in (root / "SHA256SUMS.txt").read_text("utf8").splitlines():
    checksum, name = line.split("  ", 1)
    require(name not in records, name)
    check_file(root / name, checksum)
    records[name] = checksum
require(len(records) == 1499, "Incomplete file list")
require({item["path"]: item["sha256"] for item in manifest["files"]} ==
        {k: v for k, v in records.items() if k != "manifest.json"}, "Manifest mismatch")
print("SHA-256 OK", len(records), flush=True)

bpy.ops.wm.open_mainfile(filepath=str(root / manifest["source"]), use_scripts=False)
require(not list(bpy.utils.blend_paths(absolute=True)), "External dependency")
require(sorted(bpy.data.scenes.keys()) == scenes, "Scene list")
maximum = 0.0
for name in scenes:
    scene = bpy.data.scenes[name]
    bpy.context.window.scene = scene
    scene.frame_set(2)
    bpy.context.view_layer.update()
    render = scene.render
    require((scene.frame_start, scene.frame_end, render.fps, render.fps_base,
             render.resolution_x, render.resolution_y, render.resolution_percentage) ==
            (1, 240, 24, 1, 1920, 1080, 100), name)
    require(scene.rigidbody_world.point_cache.is_baked and scene.camera.animation_data.action, name)
    require(any(o.type == "ARMATURE" and len(o.data.bones) == 4 for o in scene.objects), name)
    objects = {o["piece_id"]: o for o in scene.objects if o.get("piece_id")}
    require(len(objects) == 12 and all(o.data.materials for o in objects.values()), name)
    with (root / "03_cache" / (name + ".csv")).open(newline="") as stream:
        rows = csv.reader(stream)
        next(rows)
        positions = set()
        for frame in range(1, 241):
            scene.frame_set(frame)
            positions.add(tuple(scene.camera.matrix_world.translation))
            seen = set()
            for _ in range(12):
                f, part, *expected = next(rows)
                require(int(f) == frame and part not in seen and len(expected) == 7, name)
                seen.add(part)
                matrix = objects[part].matrix_world
                actual = [*matrix.translation, *matrix.to_quaternion()]
                delta = max(abs(a - float(b)) for a, b in zip(actual, expected))
                require(delta < 0.0001, (name, frame, part, delta))
                maximum = max(maximum, delta)
        require(next(rows, None) is None and len(positions) > 1, name)
    print(name, "240 frames, moving camera, baked, 2880 transforms OK", flush=True)

bpy.ops.wm.open_mainfile(filepath=str(root / manifest["edit"]), use_scripts=False)
scene = bpy.context.scene
require((scene.frame_start, scene.frame_end, scene.render.fps, scene.render.fps_base) ==
        (1, 1440, 24, 1), "Edit timeline")
strips = list(scene.sequence_editor.strips)
images = sorted((s for s in strips if s.type == "IMAGE"), key=lambda s: s.frame_final_start)
audio = [s for s in strips if s.type == "SOUND"]
require(len(strips) == 8 and len(images) == 6 and len(audio) == 2, "Tracks")
for i, strip in enumerate(images):
    name = scenes[i]
    folder = Path(bpy.path.abspath(strip.directory)).resolve()
    require(folder == root / "04_render" / name and len(strip.elements) == 240, name)
    require((strip.frame_final_start, strip.frame_final_duration) == (i * 240 + 1, 240), name)
    for f, element in enumerate(strip.elements, 1):
        require(element.filename == f"{name}_{f:04d}.png", element.filename)
        with (folder / element.filename).open("rb") as stream:
            header = stream.read(26)
        require(header[:8] == bytes.fromhex("89504e470d0a1a0a") and
                struct.unpack(">IIBB", header[16:]) == (1920, 1080, 16, 2), element.filename)
for strip in audio:
    path = Path(bpy.path.abspath(strip.sound.filepath)).resolve(strict=True)
    require(path.parent == root / "06_audio" and path.is_file(), path.name)
print("BB-0544 OK | 1440 RGB16 frames | 2 audio tracks | max transform error", maximum)
