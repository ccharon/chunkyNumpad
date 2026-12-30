"""Scene setup and small modelling helpers. 1 Blender unit = 1 mm."""

import math

import bmesh
import bpy



def reset():
    """Empty scene with millimetre units."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.unit_settings.system = "METRIC"
    s.unit_settings.scale_length = 0.001
    s.unit_settings.length_unit = "MILLIMETERS"
    return s


def _link(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


def _from_bmesh(name, bm, location=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    obj.location = location
    return _link(obj)


def box(name, size, location=(0, 0, 0), centered=False):
    """Cuboid. By default `location` is the min corner (like OpenSCAD cube)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    sx, sy, sz = size
    off = (0, 0, 0) if centered else (sx / 2, sy / 2, sz / 2)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    bmesh.ops.translate(bm, vec=off, verts=bm.verts)
    return _from_bmesh(name, bm, location)


def cylinder(name, d, h, location=(0, 0, 0), segments=None, d2=None, axis="Z"):
    """Cylinder/cone standing on `location` along `axis`. Segments follow the
    size (about 0.5 mm per edge) unless given."""
    d2 = d if d2 is None else d2
    if segments is None:
        segments = max(24, min(256, int(math.pi * max(d, d2) / 0.5)))
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segments,
                          radius1=d / 2, radius2=d2 / 2, depth=h)
    bmesh.ops.translate(bm, vec=(0, 0, h / 2), verts=bm.verts)
    if axis != "Z":
        rot = {"X": ((0, 1, 0), math.pi / 2), "Y": ((1, 0, 0), -math.pi / 2)}[axis]
        from mathutils import Matrix
        bmesh.ops.rotate(bm, verts=bm.verts, matrix=Matrix.Rotation(rot[1], 3, rot[0]))
    return _from_bmesh(name, bm, location)


def boolean(target, *cutters, op="DIFFERENCE"):
    """target = target <op> cutters, via manifold3d; cutters are removed."""
    from p3d import mf
    return mf.boolean(op, target, list(cutters))


def union(target, *others):
    return boolean(target, *others, op="UNION")


def apply(obj):
    """Apply all modifiers of obj."""
    with bpy.context.temp_override(object=obj, active_object=obj,
                                   selected_objects=[obj]):
        for m in list(obj.modifiers):
            bpy.ops.object.modifier_apply(modifier=m.name)
    return obj


def weld(obj, dist=1e-4):
    """Merge duplicate vertices (imported STLs store every triangle apart)."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    bm.to_mesh(obj.data)
    bm.free()
    return obj


def bevel(obj, width, segments=3, angle_deg=30):
    """Round all edges sharper than angle_deg."""
    m = obj.modifiers.new("bevel", "BEVEL")
    m.width = width
    m.segments = segments
    m.limit_method = "ANGLE"
    m.angle_limit = math.radians(angle_deg)
    return apply(obj)


def colour(obj, rgba, name=None):
    """Give obj a material; its colour goes into the 3MF and the preview."""
    if len(rgba) == 3:
        rgba = (*rgba, 1.0)
    mat = bpy.data.materials.new(name or f"{obj.name}_mat")
    mat.diffuse_color = rgba
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    return obj


def mesh_objects():
    return [o for o in bpy.context.scene.objects if o.type == "MESH" and o.visible_get()]
