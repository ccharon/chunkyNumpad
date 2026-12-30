"""Read a 3MF file back and check that every object is printable.

This checks the file that was written, not the Blender scene, so exporter
bugs show up too. Runs with plain Python (no Blender needed):

    python3 lib/p3d/check3mf.py out/foo/foo.3mf [--bed 256x256x256]
"""

import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter

NS = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}


def load(path):
    with zipfile.ZipFile(path) as z:
        names = set(z.namelist())
        for need in ("[Content_Types].xml", "_rels/.rels", "3D/3dmodel.model"):
            if need not in names:
                raise ValueError(f"missing part {need}")
        root = ET.fromstring(z.read("3D/3dmodel.model"))
    if root.get("unit", "millimeter") != "millimeter":
        raise ValueError(f"unit is {root.get('unit')}, expected millimeter")
    objs = []
    for o in root.iterfind("m:resources/m:object", NS):
        if o.find("m:components", NS) is not None:
            continue  # only groups the mesh objects; parts have no transform (export3mf.py)
        verts = [(float(v.get("x")), float(v.get("y")), float(v.get("z")))
                 for v in o.iterfind("m:mesh/m:vertices/m:vertex", NS)]
        tris = [(int(t.get("v1")), int(t.get("v2")), int(t.get("v3")))
                for t in o.iterfind("m:mesh/m:triangles/m:triangle", NS)]
        objs.append((o.get("name") or o.get("id"), verts, tris))
    return objs


def check_object(verts, tris):
    """Return (problems, stats) for one mesh."""
    problems = []
    n = len(verts)
    if any(not (0 <= i < n) for t in tris for i in t):
        return ["triangle index out of range"], {}
    degenerate = sum(1 for a, b, c in tris if a == b or b == c or a == c)

    # Watertight + consistently oriented: every directed edge exactly once,
    # and its reverse exactly once.
    directed = Counter()
    for a, b, c in tris:
        for e in ((a, b), (b, c), (c, a)):
            directed[e] += 1
    dup = sum(1 for k, v in directed.items() if v > 1)
    open_edges = sum(1 for (a, b) in directed if (b, a) not in directed)
    if degenerate:
        problems.append(f"{degenerate} degenerate triangles")
    if open_edges:
        problems.append(f"{open_edges} open/badly oriented edges (not watertight)")
    if dup:
        problems.append(f"{dup} edges used by more than two faces (non-manifold)")

    # Signed volume (divergence theorem); negative means normals point inward.
    vol = 0.0
    for a, b, c in tris:
        (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) = verts[a], verts[b], verts[c]
        vol += (x1 * (y2 * z3 - y3 * z2) - x2 * (y1 * z3 - y3 * z1)
                + x3 * (y1 * z2 - y2 * z1))
    vol /= 6.0
    if vol < 0:
        problems.append("normals point inward (negative volume)")

    used = {i for t in tris for i in t}
    if len(used) < n:
        problems.append(f"{n - len(used)} loose vertices")

    xs, ys, zs = zip(*verts) if verts else ((0,), (0,), (0,))
    stats = {
        "triangles": len(tris),
        "volume_cm3": abs(vol) / 1000.0,
        "min": (min(xs), min(ys), min(zs)),
        "max": (max(xs), max(ys), max(zs)),
    }
    return problems, stats


def overhangs(objs, bed_z):
    """Area (mm²) of downward faces by overhang angle from vertical
    (Bambu convention: 0° = wall, 90° = ceiling). Faces lying on the bed
    are skipped. Returns {(lo, hi): (area, z_min, z_max)}."""
    import math
    bins = [(45, 50), (50, 55), (55, 60), (60, 75), (75, 91)]
    out = {b: [0.0, math.inf, -math.inf] for b in bins}
    for _, v, tris in objs:
        for a, b, c in tris:
            (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) = v[a], v[b], v[c]
            ux, uy, uz = x2 - x1, y2 - y1, z2 - z1
            wx, wy, wz = x3 - x1, y3 - y1, z3 - z1
            nx, ny, nz = uy * wz - uz * wy, uz * wx - ux * wz, ux * wy - uy * wx
            ln = math.sqrt(nx * nx + ny * ny + nz * nz)
            if ln == 0 or nz >= 0:
                continue
            if max(z1, z2, z3) - bed_z < 0.01:
                continue
            ang = math.degrees(math.asin(min(1.0, -nz / ln)))
            for lo, hi in bins:
                if lo <= ang < hi:
                    e = out[(lo, hi)]
                    e[0] += ln / 2
                    e[1] = min(e[1], z1, z2, z3)
                    e[2] = max(e[2], z1, z2, z3)
    return out


def islands(objs, bed_z, tol=0.01):
    """Vertices where printing would start in mid-air: lower than all their
    neighbours, above the bed, with material above them (surface facing
    down). Returns a list of (x, y, z)."""
    found = []
    for _, v, tris in objs:
        nbrs = [set() for _ in v]
        nrm = [[0.0, 0.0, 0.0] for _ in v]
        for a, b, c in tris:
            nbrs[a].update((b, c)); nbrs[b].update((a, c)); nbrs[c].update((a, b))
            (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) = v[a], v[b], v[c]
            nz = (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1)
            for i in (a, b, c):
                nrm[i][2] += nz
        for i, (x, y, z) in enumerate(v):
            if z - bed_z < tol or nrm[i][2] >= 0:
                continue
            if all(v[j][2] > z + 1e-6 for j in nbrs[i]):
                found.append((x, y, z))
    return found


def check_lib3mf(path):
    """Strict read with lib3mf, the 3MF consortium's reference library.
    Returns None if lib3mf is not installed (see setup.sh)."""
    try:
        import lib3mf
    except ImportError:
        return None
    w = lib3mf.get_wrapper()
    m = w.CreateModel()
    r = m.QueryReader("3mf")
    r.SetStrictModeActive(True)
    r.ReadFromFile(path)
    problems = [r.GetWarning(i)[1] for i in range(r.GetWarningCount())]
    it = m.GetMeshObjects()
    while it.MoveNext():
        o = it.GetCurrentMeshObject()
        if not o.IsManifoldAndOriented():
            problems.append(f"{o.GetName()}: not manifold/oriented")
    return problems


def check(path, bed=None):
    """Print a report; return True if the file is printable."""
    ok = True
    objs = load(path)
    if not objs:
        print("  FAIL: no objects")
        return False
    hi = [max(v[i] for o in objs for v in o[1]) for i in range(3)]
    lo = [min(v[i] for o in objs for v in o[1]) for i in range(3)]
    for name, verts, tris in objs:
        problems, st = check_object(verts, tris)
        state = "ok" if not problems else "FAIL"
        ok &= not problems
        size = " x ".join(f"{st['max'][i] - st['min'][i]:.2f}" for i in range(3)) if st else "?"
        print(f"  [{state}] {name}: {st.get('triangles', 0)} tris, "
              f"{st.get('volume_cm3', 0):.2f} cm³, {size} mm")
        for p in problems:
            print(f"         - {p}")
    size = [hi[i] - lo[i] for i in range(3)]
    print(f"  total size {size[0]:.2f} x {size[1]:.2f} x {size[2]:.2f} mm")
    if abs(lo[2]) > 0.01:
        print(f"  note: lowest point is z={lo[2]:.3f}, not on the bed (slicer will drop it)")
    if bed:
        fits = all(s <= b for s, b in zip(size, bed))
        # also try turned by 90° on the bed
        fits |= size[0] <= bed[1] and size[1] <= bed[0] and size[2] <= bed[2]
        bedtxt = "x".join(f"{b:g}" for b in bed)
        if fits:
            print(f"  fits build volume {bedtxt} mm")
        else:
            print(f"  FAIL: larger than build volume {bedtxt} mm")
            ok = False
    oh = overhangs(objs, lo[2])
    parts = [f"{a:g}-{b if b < 91 else 90:g}°: {e[0]:.0f} mm² (z {e[1]:.0f}-{e[2]:.0f})"
             for (a, b), e in oh.items() if e[0] >= 1]
    print("  overhangs >45° (from vertical): " + ("; ".join(parts) if parts else "none"))
    isl = islands(objs, lo[2])
    if isl:
        ok = False
        print(f"  FAIL: {len(isl)} island(s), print would start in mid-air at:")
        for x, y, z in isl[:8]:
            print(f"         - ({x:.1f}, {y:.1f}, {z:.1f})")
    else:
        print("  islands: none (every layer grows from the bed or the layer below)")
    l3 = check_lib3mf(path)
    if l3 is None:
        print("  lib3mf: not installed, skipped")
    elif l3:
        ok = False
        print("  lib3mf: FAIL")
        for p in l3:
            print(f"         - {p}")
    else:
        print("  lib3mf: strict read ok, all objects manifold")
    return ok


def main(argv):
    bed = None
    if "--bed" in argv:
        i = argv.index("--bed")
        bed = tuple(float(x) for x in argv[i + 1].split("x"))
        del argv[i:i + 2]
    ok = True
    for p in argv:
        print(p)
        ok &= check(p, bed)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
