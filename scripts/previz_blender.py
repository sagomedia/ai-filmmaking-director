"""Headless Blender (bpy) 3D greybox previz generator for Mechanism #4.

Run inside Blender:
  blender -b -P scripts/previz_blender.py -- --out-dir ./previz --duration 3.0 --lens 35 --vehicle-sphere

Outputs:
  previz_start.png  (Frame 1 — feed into Nano Banana 2.1 to restyle Start Frame)
  previz_end.png    (Final frame — feed into Nano Banana 2.1 to restyle End Frame)
  previz_3s.mp4     (720p/24fps playblast; <=3.0s matches Omni Ingredients cap)
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys
import bpy  # type: ignore[import-not-found]


def make_mat(name: str, rgba: tuple[float, float, float, float]):
    m = bpy.data.materials.new(name)
    m.diffuse_color = rgba
    return m


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description="Headless Blender 3D greybox previz generator.")
    parser.add_argument("--out-dir", type=Path, default=Path("./previz"))
    parser.add_argument("--duration", type=float, default=3.0, help="Seconds (<=3.0s for Omni Ingredients).")
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--lens", type=float, default=35.0, help="Camera focal length in mm (default: 35).")
    parser.add_argument("--vehicle-sphere", action="store_true", help="Add cosmicbison1038 floating red sphere proxy.")
    return parser.parse_args(argv)


def main() -> None:
    args = parse_args()
    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    scene.render.fps = args.fps
    end_frame = max(2, int(round(args.duration * args.fps)))
    scene.frame_start, scene.frame_end = 1, end_frame

    # 1. Grounded real-meter terrain + architectural color-zone walls (no floating void)
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
    bpy.context.active_object.data.materials.append(make_mat("Ground", (0.35, 0.35, 0.35, 1.0)))

    bpy.ops.mesh.primitive_cube_add(size=1, location=(-3.5, 4.0, 1.5))
    w_left = bpy.context.active_object
    w_left.scale = (0.3, 12.0, 3.0)
    w_left.data.materials.append(make_mat("ZoneOrangeWall", (0.85, 0.42, 0.15, 1.0)))

    bpy.ops.mesh.primitive_cube_add(size=1, location=(3.5, 6.0, 1.5))
    w_right = bpy.context.active_object
    w_right.scale = (0.3, 10.0, 3.0)
    w_right.data.materials.append(make_mat("ZonePurpleWall", (0.45, 0.22, 0.68, 1.0)))

    # 2. Hero 1.75m smooth capsule/cylinder proxy (never stiff humanoid limbs)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.28, depth=1.75, location=(0.0, 2.0, 0.875))
    hero = bpy.context.active_object
    hero.data.materials.append(make_mat("HeroRed", (0.85, 0.12, 0.12, 1.0)))
    hero.keyframe_insert("location", frame=1)
    hero.location = (0.4, 5.2, 0.875)
    hero.keyframe_insert("location", frame=end_frame)

    if args.vehicle_sphere:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.35, location=(0.0, 2.0, 0.4))
        sphere = bpy.context.active_object
        sphere.data.materials.append(make_mat("VehicleRedSphere", (0.95, 0.08, 0.08, 1.0)))
        sphere.keyframe_insert("location", frame=1)
        sphere.location = (0.4, 5.2, 0.4)
        sphere.keyframe_insert("location", frame=end_frame)

    # 3. Physical 3D camera + focus target
    bpy.ops.object.empty_add(location=(0.0, 2.5, 1.45))
    tgt = bpy.context.active_object
    tgt.keyframe_insert("location", frame=1)
    tgt.location = (0.4, 5.2, 1.45)
    tgt.keyframe_insert("location", frame=end_frame)

    bpy.ops.object.camera_add(location=(-1.4, -0.5, 1.5))
    cam = bpy.context.active_object
    cam.data.lens = args.lens
    con = cam.constraints.new(type="TRACK_TO")
    con.target, con.track_axis, con.up_axis = tgt, "TRACK_NEGATIVE_Z", "UP_Y"
    cam.keyframe_insert("location", frame=1)
    cam.location = (1.1, 2.4, 1.35)
    cam.keyframe_insert("location", frame=end_frame)
    scene.camera = cam

    for f, name in [(1, "previz_start.png"), (end_frame, "previz_end.png")]:
        scene.frame_set(f)
        scene.render.image_settings.file_format = "PNG"
        scene.render.filepath = str(out_dir / name)
        bpy.ops.render.render(write_still=True)

    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.filepath = str(out_dir / "previz_3s.mp4")
    bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
