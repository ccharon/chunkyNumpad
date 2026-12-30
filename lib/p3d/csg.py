"""OpenSCAD-style CSG on Blender objects, for porting .scad files 1:1.

Same semantics as OpenSCAD: cube() starts at the origin corner unless
center=True, rotate([x,y,z]) rotates about X, then Y, then Z (degrees),
transforms are baked into the mesh, booleans run through manifold3d (see mf.py).

    from p3d.csg import cube, cylinder, translate, rotate, union, difference, hull
    part = difference(cube([10, 10, 5]), translate([5, 5, -1], cylinder(h=7, d=3)))
"""

import math

import bmesh
import bpy
from mathutils import Matrix, Vector

_count = 0



def _new(bm, name):
    global _count
    _count += 1
    me = bpy.data.meshes.new(f"{name}{_count}")
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(me.name, me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def _remove(obj):
    me = obj.data
    bpy.data.objects.remove(obj, do_unlink=True)
    if me.users == 0:
        bpy.data.meshes.remove(me)


def cube(size, center=False):
    if not isinstance(size, (list, tuple)):
        size = (size, size, size)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if not center:
        bmesh.ops.translate(bm, vec=[s / 2 for s in size], verts=bm.verts)
    return _new(bm, "cube")


def cylinder(h, r=None, d=None, r1=None, r2=None, d1=None, d2=None, fn=64, center=False):
    r = d / 2 if d is not None else r
    r1 = d1 / 2 if d1 is not None else (r1 if r1 is not None else r)
    r2 = d2 / 2 if d2 is not None else (r2 if r2 is not None else r)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=fn, radius1=r1, radius2=r2, depth=h)
    # OpenSCAD puts the first vertex on +X; Blender starts there too.
    if not center:
        bmesh.ops.translate(bm, vec=(0, 0, h / 2), verts=bm.verts)
    return _new(bm, "cyl")


def multmatrix(m, *objs):
    for o in objs:
        o.data.transform(m)
        o.data.update()
    return objs[0] if len(objs) == 1 else list(objs)


def translate(v, *objs):
    return multmatrix(Matrix.Translation(Vector(v)), *objs)


def rotate(a, *objs):
    if not isinstance(a, (list, tuple)):
        a = (0, 0, a)
    rx, ry, rz = (math.radians(x) for x in a)
    m = (Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(ry, 4, "Y")
         @ Matrix.Rotation(rx, 4, "X"))
    return multmatrix(m, *objs)


def scale(v, *objs):
    m = Matrix.Diagonal((*v, 1.0))
    res = multmatrix(m, *objs)
    if v[0] * v[1] * v[2] < 0:  # mirrored: flip normals back outward
        for o in objs:
            o.data.flip_normals()
    return res


def mirror(v, *objs):
    n = Vector(v).normalized()
    m = Matrix.Identity(3) - 2 * n.outer_product(n)
    res = multmatrix(m.to_4x4(), *objs)
    for o in objs:
        o.data.flip_normals()
    return res


def _flatten(objs):
    out = []
    for o in objs:
        out.extend(_flatten(o) if isinstance(o, (list, tuple)) else [o])
    return out


def _boolean(op, target, others):
    from p3d import mf
    return mf.boolean(op, target, list(others))


def union(*objs):
    objs = _flatten(objs)
    return _boolean("UNION", objs[0], objs[1:])


def difference(target, *cutters):
    return _boolean("DIFFERENCE", union(target) if isinstance(target, (list, tuple))
                    else target, _flatten(cutters))


def intersection(*objs):
    objs = _flatten(objs)
    return _boolean("INTERSECT", objs[0], objs[1:])


def hull(*objs):
    objs = _flatten(objs)
    bm = bmesh.new()
    for o in objs:
        for v in o.data.vertices:
            bm.verts.new(v.co)
    res = bmesh.ops.convex_hull(bm, input=bm.verts)
    junk = list({*res["geom_interior"], *res["geom_unused"]})
    bmesh.ops.delete(bm, geom=[g for g in junk if isinstance(g, bmesh.types.BMVert)],
                     context="VERTS")
    bmesh.ops.dissolve_limit(bm, angle_limit=1e-4, verts=bm.verts, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for o in objs:
        _remove(o)
    return _new(bm, "hull")
