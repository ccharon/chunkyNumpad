"""Preview renders with Workbench (works headless without a GPU)."""

import bpy
from mathutils import Matrix, Vector

VIEWS = {
    "iso": Vector((1.0, -1.2, 0.9)),
    "top": Vector((0.0, 0.0, 1.0)),
    "bottom": Vector((0.8, -1.0, -0.9)),
}


def _bbox(objects):
    pts = [o.matrix_world @ Vector(c) for o in objects for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return pts, lo, hi


def _look(forward):
    """Camera rotation looking along `forward`, world Z up (world Y up when
    looking straight down, so the top view shows +X right, +Y up)."""
    up = Vector((0, 0, 1)) if abs(forward.z) < 0.99 else Vector((0, 1, 0))
    right = forward.cross(up).normalized()
    cam_up = right.cross(forward)
    return Matrix((right, cam_up, -forward)).transposed().to_quaternion()


def render(objects, path_stem, views=("iso", "top"), size=900):
    s = bpy.context.scene
    s.render.engine = "BLENDER_WORKBENCH"
    sh = s.display.shading
    sh.light = "STUDIO"
    sh.color_type = "MATERIAL"
    sh.show_cavity = True
    sh.cavity_type = "BOTH"
    sh.show_shadows = False
    sh.show_object_outline = True
    sh.background_type = "VIEWPORT"
    sh.background_color = (0.82, 0.84, 0.87)
    s.render.film_transparent = False
    s.world = s.world or bpy.data.worlds.new("World")
    s.render.resolution_x = s.render.resolution_y = size
    s.render.image_settings.file_format = "PNG"

    # from the vertices: bound_box is stale after mesh transforms
    pts = [o.matrix_world @ v.co for o in objects for v in o.data.vertices]
    lo, hi = (Vector([f(p[i] for p in pts) for i in range(3)]) for f in (min, max))
    centre = (lo + hi) / 2
    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.type = "ORTHO"
    cam = bpy.data.objects.new("PreviewCam", cam_data)
    s.collection.objects.link(cam)
    s.camera = cam
    dist = (hi - lo).length * 2 + 10
    cam_data.clip_end = dist * 4

    written = []
    for name in views:
        d = VIEWS[name].normalized()
        cam.location = centre + d * dist
        cam.rotation_euler = _look(-d).to_euler()
        bpy.context.view_layer.update()
        inv = cam.matrix_world.inverted()
        local = [inv @ p for p in pts]
        w = max(p.x for p in local) - min(p.x for p in local)
        h = max(p.y for p in local) - min(p.y for p in local)
        cam_data.ortho_scale = max(w, h) * 1.12
        cam_data.shift_x = ((max(p.x for p in local) + min(p.x for p in local)) / 2) / cam_data.ortho_scale
        cam_data.shift_y = ((max(p.y for p in local) + min(p.y for p in local)) / 2) / cam_data.ortho_scale
        s.render.filepath = f"{path_stem}_{name}.png"
        bpy.ops.render.render(write_still=True)
        written.append(s.render.filepath)

    bpy.data.objects.remove(cam, do_unlink=True)
    return written
