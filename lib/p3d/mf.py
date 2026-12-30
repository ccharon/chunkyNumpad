"""Booleans through the manifold3d library directly.

Blender's own Manifold solver merges the result into n-gons. Triangulating
those again (for 3MF) can produce zero-area slivers that share an edge
between two n-gons, which makes the mesh non-manifold. Going through
manifold3d keeps triangles end to end, so the output stays watertight.
manifold3d is installed by setup.sh.

Results are cached per mesh (keyed by a digest of vertices, triangles and
world matrix) and reused for the next boolean. Reading a result back is
lossy where two bodies touch: Manifold then keeps two vertices at the same
position, and building a Manifold from such a mesh again lost volume
(seen with the ISA bracket's screw tab: 2772 -> 2420 mm³).
"""

import hashlib

import numpy as np

import bpy
import manifold3d as m3d


_cache = {}  # mesh pointer -> (digest, Manifold)


def _arrays(obj):
    me = obj.data
    me.calc_loop_triangles()
    nv, nt = len(me.vertices), len(me.loop_triangles)
    co = np.empty(nv * 3, dtype=np.float32)
    me.vertices.foreach_get("co", co)
    tri = np.empty(nt * 3, dtype=np.int32)
    me.loop_triangles.foreach_get("vertices", tri)
    mw = np.array(obj.matrix_world, dtype=np.float64)
    return co.reshape(nv, 3), tri.reshape(nt, 3), mw


def _digest(co, tri, mw):
    h = hashlib.blake2b(digest_size=16)
    for a in (co, tri, mw):
        h.update(np.ascontiguousarray(a).tobytes())
    return h.digest()


def to_manifold(obj):
    co, tri, mw = _arrays(obj)
    key, dig = obj.data.as_pointer(), _digest(co, tri, mw)
    hit = _cache.get(key)
    if hit and hit[0] == dig:
        return hit[1]
    co = co.astype(np.float64) @ mw[:3, :3].T + mw[:3, 3]
    tri = tri.astype(np.uint32)
    if np.linalg.det(mw[:3, :3]) < 0:
        tri = tri[:, ::-1].copy()
    m = m3d.Manifold(m3d.Mesh(vert_properties=co.astype(np.float32), tri_verts=tri))
    st = m.status()
    if st != m3d.Error.NoError:
        raise ValueError(f"{obj.name}: not a closed solid for manifold3d ({st})")
    return m


def set_mesh(obj, m):
    """Replace obj's mesh with the manifold m (materials kept)."""
    mesh = m.to_mesh()
    co = np.asarray(mesh.vert_properties)[:, :3].astype(np.float32)
    tri = np.asarray(mesh.tri_verts).astype(np.int32)
    old = obj.data
    me = bpy.data.meshes.new(old.name)
    me.vertices.add(len(co))
    me.vertices.foreach_set("co", co.ravel())
    me.loops.add(len(tri) * 3)
    me.loops.foreach_set("vertex_index", tri.ravel())
    me.polygons.add(len(tri))
    me.polygons.foreach_set("loop_start", np.arange(0, len(tri) * 3, 3, dtype=np.int32))
    me.update(calc_edges=True)
    me.shade_flat()  # new meshes default to smooth, which makes flat walls look dented
    for mat in old.materials:
        me.materials.append(mat)
    obj.data = me
    obj.matrix_world.identity()
    _cache.pop(old.as_pointer(), None)
    if old.users == 0:
        bpy.data.meshes.remove(old)
    bpy.context.view_layer.update()
    _cache[me.as_pointer()] = (_digest(*_arrays(obj)), m)
    return obj


OPS = {
    "UNION": m3d.OpType.Add,
    "DIFFERENCE": m3d.OpType.Subtract,
    "INTERSECT": m3d.OpType.Intersect,
}


def boolean(op, target, others):
    """target = target <op> others (removes the other objects)."""
    if not others:
        return target
    bpy.context.view_layer.update()  # matrix_world is stale after setting .location
    parts = [to_manifold(target)] + [to_manifold(o) for o in others]
    if op == "DIFFERENCE":
        result = parts[0] - m3d.Manifold.batch_boolean(parts[1:], m3d.OpType.Add)
    else:
        result = m3d.Manifold.batch_boolean(parts, OPS[op])
    for o in others:
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if me.users == 0:
            bpy.data.meshes.remove(me)
    return set_mesh(target, result)
